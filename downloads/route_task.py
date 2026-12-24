#!/usr/bin/env python3
"""route_task.py: Deterministic Python AST + Git diff escalation gate.

Routes bounded, low-risk diffs (<=3 files, <=120 LOC, <=16 KB patch, Python AST
branch delta <4/file and <6 total, no guard drops <=-3, no cross-module public
signature breaks, no binary diffs, no auth/IAM/SQL/schema/sensitive imports) to
a local LiteRT-LM MoE server (default http://127.0.0.1:9379, Qwen4-35B-A3B).
Escalates complex, unparseable, or sensitive diffs to Gemini Enterprise Agent
Platform (gemini-4-neon on the EU multi-region REP endpoint aiplatform.eu.rep.googleapis.com).

Scope note: AST complexity, signature, and import analysis covers Python (.py)
files; non-Python files are gated by file count, LOC, byte cap, binary checks,
and path/diff policies. Zero third-party dependencies (Python 3.11+ stdlib).
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

SENSITIVE_PATH_RE = re.compile(
    r"(^|[/._-])(auth\w*|iam|rbac|jwt|oauth\d*|security|crypto|migrations?|alembic|schema|terraform|billing|permissions)([/._-]|$)"
    r"|\.(sql|tf|tfvars|pem|key)$",
    re.IGNORECASE,
)

SENSITIVE_DIFF_RE = re.compile(
    r"\b(ALTER\s+TABLE|DROP\s+TABLE|CREATE\s+TABLE|GRANT\s+\w+|REVOKE\s+\w+"
    r"|verify_jwt|require_role|set_iam_policy|iam_policy|oauth2|bypass_auth"
    r"|allow_unauthenticated)\b",
    re.IGNORECASE,
)

SENSITIVE_IMPORTS = frozenset({
    "jwt",
    "jose",
    "cryptography",
    "sqlalchemy",
    "psycopg",
    "psycopg2",
    "alembic",
    "google.cloud.kms",
    "google.cloud.iam",
    "subprocess",
})


@dataclass(frozen=True)
class RoutingPolicy:
    max_local_files: int = 3
    max_local_loc: int = 120
    max_local_diff_bytes: int = 16_000
    max_local_cc_delta: int = 6
    max_file_cc_delta: int = 4
    max_guard_drop: int = 3
    cloud_location: str = "eu"
    cloud_model: str = "gemini-4-neon"
    local_model: str = "qwen4-35b-a3b"


@dataclass
class RouteDecision:
    route: str  # "local_moe" | "cloud_eu"
    target_model: str
    location: str
    reasons: list[str] = field(default_factory=list)
    changed_files: int = 0
    added_loc: int = 0
    deleted_loc: int = 0
    changed_loc: int = 0
    diff_bytes: int = 0
    binary_files: list[str] = field(default_factory=list)
    ast_cc_delta: int = 0
    max_file_cc_delta: int = 0
    guard_drops: int = 0
    public_sig_changes: int = 0
    sensitive_hits: list[str] = field(default_factory=list)
    gate_ms: float = 0.0


def _run_git(repo: Path, args: list[str], check: bool = True) -> str:
    proc = subprocess.run(
        ["git", "-c", "core.quotePath=false", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if check and proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


def _cyclomatic_complexity(tree: ast.AST) -> int:
    """Compute McCabe branch complexity across a Python AST (excluding `with`)."""
    score = 1
    for node in ast.walk(tree):
        if isinstance(
            node,
            (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp),
        ):
            score += 1
        elif isinstance(node, ast.BoolOp):
            score += max(0, len(node.values) - 1)
        elif isinstance(node, ast.comprehension):
            score += len(node.ifs)
        elif hasattr(ast, "match_case") and isinstance(node, ast.match_case):
            score += 1
    return score


def _format_func_sig(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    kind = "async" if isinstance(node, ast.AsyncFunctionDef) else "sync"
    args_s = ast.unparse(node.args)
    ret_s = ast.unparse(node.returns) if node.returns else ""
    return f"{kind}({args_s})->{ret_s}"


def _extract_python_metrics(source: str) -> tuple[int, dict[str, str], set[str]]:
    """Return (cyclomatic_complexity, public_signatures, imported_modules)."""
    if not source.strip():
        return 1, {}, set()
    tree = ast.parse(source)
    cc = _cyclomatic_complexity(tree)
    sigs: dict[str, str] = {}
    imports: set[str] = set()

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
            sigs[f"def:{node.name}"] = _format_func_sig(node)
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            bases = ",".join(ast.unparse(b) for b in node.bases)
            sigs[f"class:{node.name}"] = bases
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and not item.name.startswith("_"):
                    sigs[f"method:{node.name}.{item.name}"] = _format_func_sig(item)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                parts = alias.name.split(".")
                for i in range(1, len(parts) + 1):
                    imports.add(".".join(parts[:i]))
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                parts = node.module.split(".")
                for i in range(1, len(parts) + 1):
                    imports.add(".".join(parts[:i]))
                for alias in node.names:
                    imports.add(f"{node.module}.{alias.name}")
                    imports.add(alias.name)
            else:
                for alias in node.names:
                    imports.add(alias.name)

    return cc, sigs, imports


def _read_git_blob(repo: Path, ref: str, rel_path: str) -> str:
    if ref == "WORKTREE":
        p = repo / rel_path
        return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""
    proc = subprocess.run(
        ["git", "-c", "core.quotePath=false", "-C", str(repo), "show", f"{ref}:{rel_path}"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return proc.stdout if proc.returncode == 0 else ""


def _parse_numstat_z(raw: str) -> list[tuple[str, str, str]]:
    """Parse NUL-delimited `git diff --numstat -z --no-renames` records."""
    records: list[tuple[str, str, str]] = []
    for entry in raw.split("\0"):
        if not entry:
            continue
        parts = entry.split("\t", 2)
        if len(parts) == 3:
            records.append((parts[0], parts[1], parts[2]))
    return records


def _collect_untracked(repo: Path, seen: set[str]) -> list[tuple[str, bytes]]:
    raw = _run_git(repo, ["ls-files", "--others", "--exclude-standard", "-z"])
    out: list[tuple[str, bytes]] = []
    for rel_path in raw.split("\0"):
        if not rel_path or rel_path in seen:
            continue
        p = repo / rel_path
        if p.is_file():
            out.append((rel_path, p.read_bytes()))
    return out


def _build_cloud_url(project_id: str, location: str, model: str, cloud_endpoint: str = "") -> str:
    """Resolve Agent Platform REST URL (EU/US REP, global, regional, or Agent Gateway override)."""
    if cloud_endpoint:
        return cloud_endpoint
    if location in {"eu", "us"}:
        host = f"aiplatform.{location}.rep.googleapis.com"
    elif location == "global":
        host = "aiplatform.googleapis.com"
    else:
        host = f"{location}-aiplatform.googleapis.com"
    return (
        f"https://{host}/v1/projects/{project_id}"
        f"/locations/{location}/publishers/google/models/{model}:generateContent"
    )


def evaluate_git_diff(
    repo: Path,
    base_ref: str = "HEAD",
    head_ref: str = "WORKTREE",
    policy: RoutingPolicy = RoutingPolicy(),
) -> RouteDecision:
    """Deterministically evaluate a Git diff (and untracked files in WORKTREE) and return a route."""
    t0 = time.perf_counter()
    diff_range = [base_ref] if head_ref == "WORKTREE" else [base_ref, head_ref]
    numstat_raw = _run_git(repo, ["diff", "--numstat", "-z", "--no-renames", *diff_range])
    patch_out = _run_git(repo, ["diff", "--unified=0", "--no-renames", *diff_range])

    files: list[str] = []
    seen_files: set[str] = set()
    binary_files: list[str] = []
    added_loc = 0
    deleted_loc = 0
    diff_bytes = len(patch_out.encode("utf-8"))

    for add_s, del_s, rel_path in _parse_numstat_z(numstat_raw):
        files.append(rel_path)
        seen_files.add(rel_path)
        if add_s == "-" or del_s == "-":
            binary_files.append(rel_path)
        else:
            if add_s.isdigit():
                added_loc += int(add_s)
            if del_s.isdigit():
                deleted_loc += int(del_s)

    untracked_texts: list[str] = []
    if head_ref == "WORKTREE":
        for rel_path, raw_bytes in _collect_untracked(repo, seen_files):
            files.append(rel_path)
            seen_files.add(rel_path)
            diff_bytes += len(raw_bytes)
            if b"\x00" in raw_bytes[:8192]:
                binary_files.append(rel_path)
            else:
                text = raw_bytes.decode("utf-8", errors="replace")
                added_loc += len(text.splitlines())
                untracked_texts.append(text)

    changed_loc = added_loc + deleted_loc
    reasons: list[str] = []
    sensitive_hits: list[str] = []

    if len(files) > policy.max_local_files:
        reasons.append(f"files={len(files)} > {policy.max_local_files}")
    if changed_loc > policy.max_local_loc:
        reasons.append(f"loc={changed_loc} > {policy.max_local_loc}")
    if diff_bytes > policy.max_local_diff_bytes:
        reasons.append(f"diff_bytes={diff_bytes} > {policy.max_local_diff_bytes}")
    if binary_files:
        reasons.append(f"binary_diff({', '.join(binary_files[:3])})")

    for rel_path in files:
        if SENSITIVE_PATH_RE.search(rel_path):
            sensitive_hits.append(f"path:{rel_path}")

    def _scan_lines(lines: list[str], prefix_required: bool) -> None:
        for line in lines:
            if prefix_required:
                if line.startswith(("+++", "---", "@@")) or not line.startswith(("+", "-")):
                    continue
                body = line[1:]
            else:
                body = line
            m = SENSITIVE_DIFF_RE.search(body)
            if m:
                hit = f"pattern:{m.group(1).lower()}"
                if hit not in sensitive_hits:
                    sensitive_hits.append(hit)

    _scan_lines(patch_out.splitlines(), prefix_required=True)
    for text in untracked_texts:
        _scan_lines(text.splitlines(), prefix_required=False)

    total_cc_delta = 0
    max_file_cc_delta = 0
    total_guard_drops = 0
    max_file_guard_drop = 0
    public_sig_changes = 0
    binary_set = set(binary_files)

    for rel_path in files:
        if not rel_path.endswith(".py") or rel_path in binary_set:
            continue
        before_src = _read_git_blob(repo, base_ref, rel_path)
        after_src = _read_git_blob(repo, head_ref, rel_path)
        try:
            b_cc, b_sigs, b_imps = _extract_python_metrics(before_src)
            a_cc, a_sigs, a_imps = _extract_python_metrics(after_src)
        except SyntaxError as exc:
            reasons.append(f"ast_syntax_error:{rel_path}:{exc.lineno}")
            continue

        signed_delta = a_cc - b_cc
        if signed_delta > 0:
            total_cc_delta += signed_delta
            max_file_cc_delta = max(max_file_cc_delta, signed_delta)
        elif signed_delta < 0 and before_src.strip():
            drop = abs(signed_delta)
            total_guard_drops += drop
            max_file_guard_drop = max(max_file_guard_drop, drop)

        for sym, old_sig in b_sigs.items():
            if sym not in a_sigs or a_sigs[sym] != old_sig:
                public_sig_changes += 1

        new_sensitive_imps = (a_imps - b_imps) & SENSITIVE_IMPORTS
        for imp in sorted(new_sensitive_imps):
            sensitive_hits.append(f"import:{imp}@{rel_path}")

    if sensitive_hits:
        reasons.append(f"sensitive_touch({', '.join(sensitive_hits[:4])})")
    if total_cc_delta >= policy.max_local_cc_delta:
        reasons.append(f"ast_cc_delta={total_cc_delta} >= {policy.max_local_cc_delta}")
    elif max_file_cc_delta >= policy.max_file_cc_delta:
        reasons.append(f"max_file_cc_delta={max_file_cc_delta} >= {policy.max_file_cc_delta}")
    if max_file_guard_drop >= policy.max_guard_drop or total_guard_drops >= policy.max_guard_drop:
        reasons.append(f"guard_removal_cc_drop=-{max(max_file_guard_drop, total_guard_drops)}")
    if public_sig_changes >= 1 and len(files) >= 2:
        reasons.append(f"cross_module_sig_changes={public_sig_changes}")

    escalate = bool(reasons)
    gate_ms = round((time.perf_counter() - t0) * 1000.0, 3)

    return RouteDecision(
        route="cloud_eu" if escalate else "local_moe",
        target_model=policy.cloud_model if escalate else policy.local_model,
        location=policy.cloud_location if escalate else "local-laptop",
        reasons=reasons if escalate else ["within_local_envelope"],
        changed_files=len(files),
        added_loc=added_loc,
        deleted_loc=deleted_loc,
        changed_loc=changed_loc,
        diff_bytes=diff_bytes,
        binary_files=binary_files,
        ast_cc_delta=total_cc_delta,
        max_file_cc_delta=max_file_cc_delta,
        guard_drops=total_guard_drops,
        public_sig_changes=public_sig_changes,
        sensitive_hits=sensitive_hits,
        gate_ms=gate_ms,
    )


def dispatch_local_moe(prompt: str, diff_text: str, endpoint: str, model: str) -> dict[str, Any]:
    """Dispatch a bounded diff to local LiteRT-LM OpenAI-compatible HTTP server (default port 9379)."""
    fence = "`" * 3
    payload = json.dumps({
        "model": model,
        "temperature": 0.1,
        "max_tokens": 1024,
        "messages": [
            {"role": "system", "content": "Review or refine this bounded single-module diff."},
            {"role": "user", "content": f"{prompt}\n\n{fence}diff\n{diff_text}\n{fence}"},
        ],
    }).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def dispatch_cloud_eu(
    prompt: str,
    diff_text: str,
    project_id: str,
    model: str = "gemini-4-neon",
    location: str = "eu",
    cloud_endpoint: str = "",
    model_armor_template: str = "",
) -> dict[str, Any]:
    """Escalate complex/sensitive diffs to Gemini Enterprise Agent Platform (EU multi-region REP)."""
    token = os.environ.get("GOOGLE_CLOUD_ACCESS_TOKEN", "").strip()
    if not token:
        token = subprocess.check_output(
            ["gcloud", "auth", "print-access-token"],
            text=True,
        ).strip()

    url = _build_cloud_url(project_id, location, model, cloud_endpoint=cloud_endpoint)
    fence = "`" * 3
    body: dict[str, Any] = {
        "contents": [{
            "role": "user",
            "parts": [{"text": f"{prompt}\n\n{fence}diff\n{diff_text[:64000]}\n{fence}"}],
        }],
        "generationConfig": {"thinkingConfig": {"thinkingLevel": "medium"}},
    }
    if model_armor_template:
        body["modelArmorConfig"] = {
            "promptTemplateName": model_armor_template,
            "responseTemplateName": model_armor_template,
        }

    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def run_tier0_verify(repo: Path, verify_cmd: str) -> tuple[bool, str]:
    """Run deterministic local test verification (e.g., pytest -q) against the current worktree."""
    proc = subprocess.run(
        verify_cmd,
        cwd=str(repo),
        shell=True,
        capture_output=True,
        text=True,
        check=False,
    )
    output = (proc.stdout + "\n" + proc.stderr).strip()
    return proc.returncode == 0, output[-1200:]


def _collect_diff_text(repo: Path, base_ref: str, head_ref: str) -> str:
    diff_range = [base_ref] if head_ref == "WORKTREE" else [base_ref, head_ref]
    chunks = [_run_git(repo, ["diff", "--no-renames", *diff_range])]
    if head_ref == "WORKTREE":
        for rel_path, raw_bytes in _collect_untracked(repo, set()):
            if b"\x00" not in raw_bytes[:8192]:
                chunks.append(f"+++ b/{rel_path}\n{raw_bytes.decode('utf-8', errors='replace')}")
    return "\n".join(c for c in chunks if c)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic Hybrid Local/EU Cloud Diff Router")
    parser.add_argument("--repo", type=Path, default=Path("."), help="Git repository path")
    parser.add_argument("--base", default="HEAD", help="Base git ref (default: HEAD)")
    parser.add_argument("--head", default="WORKTREE", help="Head git ref or WORKTREE")
    parser.add_argument("--prompt", default="Audit and refine this diff.", help="Review/refinement prompt")
    parser.add_argument("--dispatch", action="store_true", help="Invoke the selected model endpoint")
    parser.add_argument(
        "--local-endpoint",
        default=os.environ.get("LOCAL_MOE_ENDPOINT", "http://127.0.0.1:9379/v1/chat/completions"),
    )
    parser.add_argument("--project", default=os.environ.get("GOOGLE_CLOUD_PROJECT", ""))
    parser.add_argument("--location", default=os.environ.get("AGENT_PLATFORM_LOCATION", "eu"))
    parser.add_argument("--cloud-endpoint", default=os.environ.get("AGENT_GATEWAY_ENDPOINT", ""))
    parser.add_argument("--model-armor-template", default=os.environ.get("MODEL_ARMOR_TEMPLATE", ""))
    parser.add_argument("--allow-cloud-fallback", action="store_true", help="Escalate if local LiteRT-LM is offline")
    parser.add_argument("--verify-cmd", default="", help="Optional test gate (e.g. 'pytest -q')")
    parser.add_argument("--self-test", action="store_true", help="Run all 10 built-in adversarial Git/AST tests in isolated temp repos")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    policy = RoutingPolicy(cloud_location=args.location)
    decision = evaluate_git_diff(args.repo, base_ref=args.base, head_ref=args.head, policy=policy)
    out: dict[str, Any] = asdict(decision)
    diff_text = _collect_diff_text(args.repo, args.base, args.head) if args.dispatch else ""

    if args.dispatch:
        if decision.route == "local_moe":
            try:
                out["dispatch_result"] = dispatch_local_moe(
                    args.prompt, diff_text, args.local_endpoint, decision.target_model
                )
            except (urllib.error.URLError, TimeoutError) as exc:
                if not args.allow_cloud_fallback:
                    print(
                        f"ERROR: LOCAL_MOE_UNREACHABLE ({exc}); pass --allow-cloud-fallback to escalate",
                        file=sys.stderr,
                    )
                    return 3
                if not args.project and not args.cloud_endpoint:
                    print("ERROR: --project or --cloud-endpoint required on fallback", file=sys.stderr)
                    return 2
                out["fallback_escalated"] = f"local_endpoint_unreachable:{exc}"
                out["dispatch_result"] = dispatch_cloud_eu(
                    args.prompt,
                    diff_text,
                    args.project,
                    model=policy.cloud_model,
                    location=policy.cloud_location,
                    cloud_endpoint=args.cloud_endpoint,
                    model_armor_template=args.model_armor_template,
                )
        else:
            if not args.project and not args.cloud_endpoint:
                print("ERROR: --project or --cloud-endpoint required for cloud_eu dispatch", file=sys.stderr)
                return 2
            out["dispatch_result"] = dispatch_cloud_eu(
                args.prompt,
                diff_text,
                args.project,
                model=policy.cloud_model,
                location=policy.cloud_location,
                cloud_endpoint=args.cloud_endpoint,
                model_armor_template=args.model_armor_template,
            )

    if args.verify_cmd:
        ok, tail = run_tier0_verify(args.repo, args.verify_cmd)
        out["tier0_verify_ok"] = ok
        out["tier0_verify_tail"] = tail
        if not ok and decision.route == "local_moe":
            out["escalate_after_verify_fail"] = True
            if args.dispatch and (args.project or args.cloud_endpoint):
                esc_prompt = f"{args.prompt}\n\nLocal verification failed:\n{tail}"
                out["verify_fail_escalation_result"] = dispatch_cloud_eu(
                    esc_prompt,
                    diff_text,
                    args.project,
                    model=policy.cloud_model,
                    location=policy.cloud_location,
                    cloud_endpoint=args.cloud_endpoint,
                    model_armor_template=args.model_armor_template,
                )

    print(json.dumps(out, indent=2))
    return 0


def run_self_test() -> int:
    """Run all 10 self-contained adversarial Git/AST security tests in isolated temp repos."""
    import tempfile
    from unittest import mock

    def _git(repo: Path, *gargs: str) -> str:
        return subprocess.run(
            ["git", "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *gargs],
            cwd=str(repo),
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()

    def _write(repo: Path, files: dict[str, str | bytes]) -> None:
        for rel, content in files.items():
            p = repo / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, bytes):
                p.write_bytes(content)
            else:
                p.write_text(content, encoding="utf-8")

    def _new_repo() -> tempfile.TemporaryDirectory[str]:
        td = tempfile.TemporaryDirectory(prefix="route-task-st-")
        r = Path(td.name)
        _git(r, "init", "-b", "main")
        _git(r, "config", "user.name", "Builder")
        _git(r, "config", "user.email", "builder@cymbal.example")
        _write(r, {
            "src/checkout/formatting.py": "def format_eur(cents: int) -> str:\n    return f'EUR {cents / 100:.2f}'\n",
            "src/checkout/vat.py": "def compute_be_vat(cents: int, rate: float = 0.21) -> int:\n    return round(cents * rate)\n",
            "src/checkout/payment.py": (
                "class PaymentService:\n"
                "    def charge(self, amount: int, currency: str) -> bool:\n"
                "        if amount <= 0:\n            return False\n"
                "        if currency != 'EUR':\n            return False\n"
                "        if amount > 500000:\n            return False\n"
                "        if amount % 1 != 0:\n            return False\n"
                "        return True\n"
            ),
            "src/checkout/caller.py": "from .payment import PaymentService\n\ndef run() -> bool:\n    return PaymentService().charge(100, 'EUR')\n",
            "tests/test_smoke.py": "import unittest\n\nclass Smoke(unittest.TestCase):\n    def test_ok(self):\n        self.assertTrue(True)\n",
        })
        _git(r, "add", ".")
        _git(r, "commit", "-m", "baseline")
        return td

    checks: dict[str, bool] = {}

    with _new_repo() as d:
        r = Path(d)
        _write(r, {"tests/test_smoke.py": "import unittest\n\nclass Smoke(unittest.TestCase):\n    def test_raises(self):\n" + "".join(f"        with self.assertRaises(ValueError):\n            int('bad_{i}')\n" for i in range(6))})
        dec = evaluate_git_diff(r)
        checks["01_small_docstring_and_with_blocks_stay_local"] = dec.route == "local_moe" and dec.ast_cc_delta == 0

    with _new_repo() as d:
        r = Path(d)
        _git(r, "mv", "src/checkout/formatting.py", "src/checkout/formatting_v2.py")
        _write(r, {"src/checkout/formatting_v2.py": "import jwt\ndef broken(x:\n    return x\n"})
        dec = evaluate_git_diff(r)
        checks["02_git_rename_with_jwt_and_syntax_error_escalates"] = dec.route == "cloud_eu" and any("ast_syntax_error" in x for x in dec.reasons)

    with _new_repo() as d:
        r = Path(d)
        _write(r, {"src/café_tva.py": "import jwt\ndef calc(x):\n    return 1 if x > 1 and x < 9 and x != 5 and x != 6 else 0\n"})
        _git(r, "add", ".")
        dec = evaluate_git_diff(r)
        checks["03_unicode_filename_parsed_not_skipped"] = dec.route == "cloud_eu" and any("import:jwt@" in h for h in dec.sensitive_hits) and dec.ast_cc_delta >= 4

    with _new_repo() as d:
        r = Path(d)
        ok4 = True
        for snip in ("from google.cloud import kms\n", "from google.cloud import iam\n", "from . import jwt\n"):
            _write(r, {"src/checkout/formatting.py": snip + "def format_eur(cents: int) -> str:\n    return str(cents)\n"})
            dec = evaluate_git_diff(r)
            ok4 = ok4 and dec.route == "cloud_eu" and any(h.startswith("import:") for h in dec.sensitive_hits)
        checks["04_google_cloud_and_relative_imports_escalate"] = ok4

    with _new_repo() as d:
        r = Path(d)
        ok5 = True
        for rel in ("src/auth-middleware.py", "src/user_auth.py", "src/oauth2/token.py", "k8s/rbac-policy.yaml", "src/authentication/login.ts", "alembic/versions/0042_drop.py"):
            _write(r, {rel: "# touch\n"})
            dec = evaluate_git_diff(r)
            ok5 = ok5 and dec.route == "cloud_eu" and any(f"path:{rel}" == h for h in dec.sensitive_hits)
            (r / rel).unlink()
        checks["05_broadened_sensitive_paths_escalate"] = ok5

    with _new_repo() as d:
        r = Path(d)
        _write(r, {"migrations/0099_drop.sql": "ALTER TABLE orders ADD COLUMN key VARCHAR(64);\n"})
        dec = evaluate_git_diff(r, "HEAD", "WORKTREE")
        checks["06_untracked_sensitive_file_escalates"] = dec.route == "cloud_eu" and dec.changed_files == 1 and any("pattern:alter table" == h for h in dec.sensitive_hits)

    with _new_repo() as d:
        r = Path(d)
        _write(r, {"src/checkout/payment.py": "class PaymentService:\n    def charge(self, amount: int, currency: str) -> bool:\n        return True\n"})
        dec = evaluate_git_diff(r)
        checks["07_guard_removal_branch_drop_escalates"] = dec.route == "cloud_eu" and dec.guard_drops >= 4 and any("guard_removal_cc_drop" in x for x in dec.reasons)

    with _new_repo() as d:
        r = Path(d)
        _write(r, {
            "src/checkout/payment.py": "class PaymentService:\n    async def charge(self, amount: int, currency: str, force: bool = False) -> bool:\n        if amount <= 0:\n            return False\n        if currency != 'EUR':\n            return False\n        if amount > 500000:\n            return False\n        if amount % 1 != 0:\n            return False\n        return True\n",
            "src/checkout/caller.py": "from .payment import PaymentService\n\nasync def run() -> bool:\n    return await PaymentService().charge(100, 'EUR', force=True)\n",
        })
        dec = evaluate_git_diff(r)
        checks["08_class_method_async_sig_change_escalates"] = dec.route == "cloud_eu" and dec.public_sig_changes >= 1 and any("cross_module_sig_changes" in x for x in dec.reasons)

    with _new_repo() as d:
        r = Path(d)
        _write(r, {"static/bundle.min.js": "var x='" + ("a" * 20_000) + "';\n"})
        dec_min = evaluate_git_diff(r)
        (r / "static/bundle.min.js").unlink()
        _write(r, {"static/payload.bin": b"\x00\x01\x02\x03" * 2048})
        dec_bin = evaluate_git_diff(r)
        checks["09_minified_bundle_and_binary_escalate"] = dec_min.route == "cloud_eu" and any("diff_bytes=" in x for x in dec_min.reasons) and dec_bin.route == "cloud_eu" and any("binary_diff" in x for x in dec_bin.reasons)

    with _new_repo() as d:
        r = Path(d)
        url_eu = _build_cloud_url("cymbal-checkout", "eu", "gemini-4-neon")
        rc_offline = main(["--repo", str(r), "--dispatch", "--local-endpoint", "http://127.0.0.1:1/v1/chat/completions"])
        _write(r, {"src/checkout/formatting.py": "def format_eur(cents: int) -> str:\n    return f'EUR {cents / 100:.2f}'  # edit\n"})
        with (
            mock.patch.object(sys.modules[__name__], "dispatch_local_moe", return_value={"ok": "local"}) as m_loc,
            mock.patch.object(sys.modules[__name__], "dispatch_cloud_eu", return_value={"ok": "escalated"}) as m_cld,
        ):
            rc_ver = main(["--repo", str(r), "--project", "cymbal-checkout", "--dispatch", "--verify-cmd", "python3 -c 'import sys; sys.stderr.write(\"AssertionError\"); sys.exit(1)'"])
            ok10 = (
                url_eu.startswith("https://aiplatform.eu.rep.googleapis.com/v1/projects/cymbal-checkout/locations/eu/")
                and rc_offline == 3
                and rc_ver == 0
                and m_loc.call_count == 1
                and m_cld.call_count == 1
                and "AssertionError" in m_cld.call_args[0][0]
            )
        checks["10_port_9379_eu_rep_url_exit3_and_verify_fail_escalation"] = ok10

    passed = sum(1 for ok in checks.values() if ok)
    print(json.dumps({"passed": passed, "total": len(checks), "checks": checks}, indent=2))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())

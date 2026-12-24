#!/usr/bin/env python3
"""agent_fence_mcp.py: deterministic skill-freshness & runtime-egress MCP server.

Enforces Git-backed SKILL.md freshness (TTL + tracked-path ancestry), flags
ambient secret env vars by name only, scrubs child environments, and evaluates
default-deny outbound hosts. Zero third-party dependencies (Python 3.11+ stdlib).
"""

from __future__ import annotations

import datetime as dt
import ipaddress
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

SAFE_BASE_ENV = frozenset({"PATH", "HOME", "LANG", "LC_ALL", "TERM", "TZ", "TMPDIR"})

SECRET_ENV_RE = re.compile(
    r"(^|_)(TOKEN|SECRET|KEY|PASSWORD|PASSWD|CREDENTIAL|CREDENTIALS|AUTH|COOKIE|PRIVATE)$"
    r"|^(GOOGLE_APPLICATION_CREDENTIALS|AWS_ACCESS_KEY_ID|AWS_SECRET_ACCESS_KEY|"
    r"AWS_SESSION_TOKEN|GITHUB_TOKEN|GH_TOKEN|OPENAI_API_KEY|ANTHROPIC_API_KEY|"
    r"GEMINI_API_KEY|NPM_TOKEN|PYPI_TOKEN|SSH_AUTH_SOCK|DATABASE_URL)$",
    re.I,
)

BLOCKED_METADATA_HOSTS = frozenset({
    "169.254.169.254",
    "metadata.google.internal",
    "metadata",
    "169.254.170.2",
    "fd00:ec2::254",
})

SKIP_DIRS = frozenset({".git", "node_modules", ".venv", "dist", "build", "__pycache__"})
SKILL_FILE_NAMES = frozenset({"SKILL.md", "AGENTS.md", "CLAUDE.md", "GEMINI.md"})
URL_RE = re.compile(r"https?://[^\s\"'<>`)\]]+", re.I)


@dataclass(frozen=True)
class FenceFinding:
    code: str
    severity: str
    subject: str
    detail: str


def parse_frontmatter(text: str) -> dict[str, Any]:
    """Minimal stdlib YAML frontmatter parser for simple scalars and lists."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    meta: dict[str, Any] = {}
    current_list_key: str | None = None
    for line in lines[1:]:
        stripped = line.strip()
        if stripped == "---":
            break
        if not stripped or stripped.startswith("#"):
            continue
        if current_list_key and stripped.startswith("- "):
            meta[current_list_key].append(stripped[2:].strip().strip("\"'"))
            continue
        current_list_key = None
        if ":" not in line:
            continue
        key, raw_val = line.split(":", 1)
        key, val = key.strip(), raw_val.strip()
        if not val:
            meta[key] = []
            current_list_key = key
        elif val.startswith("[") and val.endswith("]"):
            meta[key] = [x.strip().strip("\"'") for x in val[1:-1].split(",") if x.strip()]
        else:
            meta[key] = val.strip("\"'")
    return meta


def git_commits_since(repo_root: Path, since_sha: str, tracked_paths: list[str]) -> int | None:
    """Count commits touching tracked_paths after since_sha; None if ref is invalid."""
    if not tracked_paths:
        return 0
    cmd = ["git", "-C", str(repo_root), "rev-list", "--count", f"{since_sha}..HEAD", "--", *tracked_paths]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        return None
    try:
        return int(proc.stdout.strip())
    except ValueError:
        return None


def check_skill_freshness(
    repo_path: Path,
    default_max_age_days: int = 30,
    today: dt.date | None = None,
    require_metadata: bool = True,
) -> dict[str, Any]:
    """Deterministically detect stale TTLs and Git code drift across agent skills."""
    today = today or dt.date.today()
    findings: list[FenceFinding] = []
    skills_checked: list[dict[str, Any]] = []

    for p in sorted(repo_path.rglob("*")):
        if any(part in SKIP_DIRS for part in p.parts) or not p.is_file():
            continue
        if p.name not in SKILL_FILE_NAMES and not (p.suffix == ".md" and "skill" in p.name.lower()):
            continue

        rel = p.relative_to(repo_path).as_posix()
        meta = parse_frontmatter(p.read_text(encoding="utf-8", errors="replace"))
        last_verified = meta.get("last_verified")
        max_age = int(meta.get("max_age_days", default_max_age_days))
        verified_commit = meta.get("verified_commit")
        tracks = [meta["tracks"]] if isinstance(meta.get("tracks"), str) else list(meta.get("tracks", []))

        record: dict[str, Any] = {
            "file": rel,
            "last_verified": last_verified,
            "max_age_days": max_age,
            "verified_commit": verified_commit,
            "tracks": tracks,
            "status": "FRESH",
        }

        if not last_verified and require_metadata:
            record["status"] = "UNTRACKED"
            findings.append(FenceFinding("UNTRACKED_SKILL", "HIGH", rel, "Missing last_verified date"))
        elif last_verified:
            try:
                age_days = (today - dt.date.fromisoformat(str(last_verified))).days
                record["age_days"] = age_days
                if age_days > max_age:
                    record["status"] = "STALE_TTL"
                    findings.append(FenceFinding("STALE_TTL", "HIGH", rel, f"Verified {age_days}d ago (limit {max_age}d)"))
            except ValueError:
                record["status"] = "INVALID_DATE"
                findings.append(FenceFinding("INVALID_DATE", "HIGH", rel, f"Bad ISO date: {last_verified}"))

        if tracks and verified_commit:
            delta = git_commits_since(repo_path, str(verified_commit), tracks)
            record["commits_behind"] = delta
            if delta is None:
                record["status"] = "UNKNOWN_COMMIT"
                findings.append(FenceFinding("UNKNOWN_COMMIT", "HIGH", rel, f"Commit {verified_commit} not found"))
            elif delta > 0:
                record["status"] = "CODE_DRIFT"
                findings.append(FenceFinding("CODE_DRIFT", "HIGH", rel, f"{delta} commit(s) modified {tracks}"))

        skills_checked.append(record)

    verdict = "BLOCK" if any(f.severity == "HIGH" for f in findings) else "PASS"
    return {
        "verdict": verdict,
        "skills_scanned": len(skills_checked),
        "skills": skills_checked,
        "findings": [asdict(f) for f in findings],
    }


def build_fenced_env(raw_env: dict[str, str], allow_extra: set[str] | None = None) -> dict[str, str]:
    """Scrub ambient credentials before spawning a child stdio MCP server."""
    allowed = set(SAFE_BASE_ENV) | (allow_extra or set())
    return {k: v for k, v in raw_env.items() if k in allowed}


def evaluate_egress_host(host: str, allowlist: set[str]) -> tuple[bool, str]:
    """Default-deny egress check: blocks metadata IPs, raw IPs, and unallowlisted domains."""
    normalized = host.strip().lower().rstrip(".")
    if not normalized:
        return False, "EMPTY_HOST"
    if normalized in BLOCKED_METADATA_HOSTS:
        return False, "METADATA_SSRF_BLOCKED"
    try:
        ip = ipaddress.ip_address(normalized)
        return (True, "ALLOWLISTED_LOOPBACK") if (ip.is_loopback and normalized in allowlist) else (False, "RAW_IP_BLOCKED")
    except ValueError:
        pass
    for pattern in allowlist:
        p = pattern.strip().lower().rstrip(".")
        if normalized == p or (p.startswith("*.") and normalized.endswith(p[1:])):
            return True, f"MATCHED:{p}"
    return False, "HOST_NOT_ALLOWLISTED"


def audit_sandbox_egress(
    env_vars: dict[str, str],
    allow_hosts: list[str],
    candidate_urls: list[str] | None = None,
    repo_path: Path | None = None,
) -> dict[str, Any]:
    """Audit ambient secret env names (never values!) and egress allowlist."""
    findings: list[FenceFinding] = []
    exposed = sorted(k for k in env_vars if SECRET_ENV_RE.search(k))
    for name in exposed:
        findings.append(FenceFinding("AMBIENT_SECRET_EXPOSED", "HIGH", name, "Scrub via build_fenced_env()"))

    urls = list(candidate_urls or [])
    if repo_path and repo_path.exists():
        for cfg_name in ("mcp_config.json", ".mcp.json"):
            for cfg in repo_path.rglob(cfg_name):
                if not any(part in SKIP_DIRS for part in cfg.parts):
                    urls.extend(URL_RE.findall(cfg.read_text(encoding="utf-8", errors="replace")))

    allowset = {h.strip().lower() for h in allow_hosts if h.strip()}
    checked_urls = []
    for raw_url in sorted(set(urls)):
        host = urlparse(raw_url).hostname or ""
        ok, reason = evaluate_egress_host(host, allowset)
        checked_urls.append({"url": raw_url, "host": host, "allowed": ok, "reason": reason})
        if not ok:
            findings.append(FenceFinding("EGRESS_DENIED", "HIGH", host or raw_url, f"{reason} ({raw_url})"))

    running_as_root = hasattr(os, "geteuid") and os.geteuid() == 0
    if running_as_root:
        findings.append(FenceFinding("RUNNING_AS_ROOT", "HIGH", "uid=0", "Run agent sandboxes as non-root"))

    verdict = "BLOCK" if any(f.severity == "HIGH" for f in findings) else "PASS"
    return {
        "verdict": verdict,
        "running_as_root": running_as_root,
        "ambient_secret_count": len(exposed),
        "ambient_secret_names": exposed,
        "fenced_env_keys": sorted(build_fenced_env(env_vars).keys()),
        "checked_urls": checked_urls,
        "findings": [asdict(f) for f in findings],
    }


def audit_runtime_posture(
    repo_path: Path,
    allow_hosts: list[str],
    candidate_urls: list[str] | None = None,
    default_max_age_days: int = 30,
) -> dict[str, Any]:
    freshness = check_skill_freshness(repo_path, default_max_age_days=default_max_age_days)
    egress = audit_sandbox_egress(dict(os.environ), allow_hosts, candidate_urls, repo_path)
    verdict = "PASS" if (freshness["verdict"] == "PASS" and egress["verdict"] == "PASS") else "BLOCK"
    return {"verdict": verdict, "repo": str(repo_path), "freshness": freshness, "egress": egress}


MCP_TOOLS = [
    {
        "name": "audit_runtime_posture",
        "description": (
            "Fail-closed runtime gate: checks SKILL.md TTL + Git code drift, "
            "ambient secret env exposure (names only), and outbound host allowlists."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "repo_path": {"type": "string"},
                "allow_hosts": {"type": "array", "items": {"type": "string"}},
                "candidate_urls": {"type": "array", "items": {"type": "string"}},
                "max_age_days": {"type": "integer", "default": 30},
            },
            "required": ["repo_path", "allow_hosts"],
        },
    },
]


def serve_stdio() -> None:
    """Line-delimited JSON-RPC 2.0 MCP stdio server."""
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        req = json.loads(line)
        method, req_id = req.get("method"), req.get("id")
        if method == "notifications/initialized":
            continue
        if method == "initialize":
            resp = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "agent-fence-mcp", "version": "0.1.0"},
                },
            }
        elif method == "tools/list":
            resp = {"jsonrpc": "2.0", "id": req_id, "result": {"tools": MCP_TOOLS}}
        elif method == "tools/call" and req.get("params", {}).get("name") == "audit_runtime_posture":
            args = req["params"].get("arguments", {})
            payload = audit_runtime_posture(
                Path(args["repo_path"]).resolve(),
                allow_hosts=list(args.get("allow_hosts", [])),
                candidate_urls=list(args.get("candidate_urls", [])),
                default_max_age_days=int(args.get("max_age_days", 30)),
            )
            resp = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(payload, indent=2)}]},
            }
        else:
            resp = {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unsupported: {method}"},
            }
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()


def run_self_test() -> int:
    """Run 5 fail-closed security tests: TTL expiry, Git drift, env scrubbing, SSRF/egress, clean PASS."""
    import tempfile

    checks: dict[str, bool] = {}
    with tempfile.TemporaryDirectory(prefix="agent-fence-selftest-") as td:
        repo = Path(td)
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=repo, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)

        (repo / "src").mkdir()
        (repo / "src" / "api.py").write_text("def settle(): return True\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=repo, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True)
        base_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()

        today = dt.date(2026, 12, 24)
        skill = repo / "SKILL.md"
        # 1. Clean fresh skill -> PASS
        skill.write_text(f"---\nname: pay\nlast_verified: 2026-12-20\nmax_age_days: 30\nverified_commit: {base_sha}\ntracks: [src/api.py]\n---\n", encoding="utf-8")
        r_clean = check_skill_freshness(repo, today=today)
        checks["01_fresh_skill_passes"] = r_clean["verdict"] == "PASS" and not r_clean["findings"]

        # 2. Expired TTL (47 days) -> STALE_TTL
        skill.write_text(f"---\nname: pay\nlast_verified: 2026-11-07\nmax_age_days: 30\nverified_commit: {base_sha}\ntracks: [src/api.py]\n---\n", encoding="utf-8")
        r_ttl = check_skill_freshness(repo, today=today)
        checks["02_expired_ttl_blocks"] = r_ttl["verdict"] == "BLOCK" and any(f["code"] == "STALE_TTL" for f in r_ttl["findings"])

        # 3. Git tracked-file drift -> CODE_DRIFT
        skill.write_text(f"---\nname: pay\nlast_verified: 2026-12-20\nmax_age_days: 30\nverified_commit: {base_sha}\ntracks: [src/api.py]\n---\n", encoding="utf-8")
        (repo / "src" / "api.py").write_text("def settle(strict=True): return strict\n", encoding="utf-8")
        subprocess.run(["git", "add", "src/api.py"], cwd=repo, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "change api"], cwd=repo, check=True)
        r_drift = check_skill_freshness(repo, today=today)
        checks["03_git_code_drift_blocks"] = r_drift["verdict"] == "BLOCK" and any(f["code"] == "CODE_DRIFT" for f in r_drift["findings"])

        # 4. Ambient secret detection (names only, zero values echoed) + scrubbing
        sentinel_val = "SENTINEL_DO_NOT_ECHO_98765"
        fake_env = {"PATH": "/usr/bin", "GITHUB_TOKEN": sentinel_val, "AWS_SECRET_ACCESS_KEY": sentinel_val, "GOOGLE_APPLICATION_CREDENTIALS": sentinel_val}
        r_env = audit_sandbox_egress(fake_env, allow_hosts=["*.europe-west1.run.app"])
        fenced = build_fenced_env(fake_env)
        checks["04_ambient_secrets_scrubbed_zero_value_leak"] = (
            r_env["verdict"] == "BLOCK"
            and r_env["ambient_secret_count"] == 3
            and sentinel_val not in json.dumps(r_env)
            and set(fenced.keys()) == {"PATH"}
        )

        # 5. Egress allowlist blocks metadata SSRF, raw IPs, and unallowlisted domains while allowing regional host
        ok_good, _ = evaluate_egress_host("pay-mcp.europe-west1.run.app", {"*.europe-west1.run.app"})
        ok_meta, r_meta = evaluate_egress_host("169.254.169.254", {"*.europe-west1.run.app"})
        ok_ip, r_ip = evaluate_egress_host("8.8.8.8", {"*.europe-west1.run.app"})
        ok_evil, r_evil = evaluate_egress_host("exfil.example.org", {"*.europe-west1.run.app"})
        checks["05_egress_blocks_ssrf_raw_ip_unallowlisted"] = (
            ok_good
            and (not ok_meta and r_meta == "METADATA_SSRF_BLOCKED")
            and (not ok_ip and r_ip == "RAW_IP_BLOCKED")
            and (not ok_evil and r_evil == "HOST_NOT_ALLOWLISTED")
        )

    passed = sum(1 for ok in checks.values() if ok)
    print(json.dumps({"passed": passed, "total": len(checks), "boundary": "user-space gate only; does not replace kernel/microVM isolation", "checks": checks}, indent=2))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(run_self_test())
    if "--stdio" in sys.argv:
        serve_stdio()
        sys.exit(0)
    positional = [a for a in sys.argv[1:] if not a.startswith("--")]
    target = Path(positional[0] if positional else ".").resolve()
    allow = [a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--allow-host=")]
    urls = [a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--url=")]
    report = audit_runtime_posture(target, allow_hosts=allow, candidate_urls=urls)
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["verdict"] == "PASS" else 2)

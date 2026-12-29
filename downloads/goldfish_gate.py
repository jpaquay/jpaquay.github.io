#!/usr/bin/env python3
"""goldfish_gate.py: standalone fresh-zero cold-context code audit gate (Python 3.11+, 0 deps).

Enforces structural context isolation between coding threads and CI review:
- Parses [INV-NNN] invariants from an immutable Elephant SPEC.md (fail-closed)
- Parses unified git diffs safely (in_hunk state, spaces, renames, binaries)
- Runs Tier-0 deterministic preflight (multiline regex, anchored test checks)
- Builds a clean [SPEC.md + Git Diff] payload with thinkingConfig + responseSchema
  + optional Model Armor template, invoking Gemini Enterprise Agent Platform
  via multi-region (eu/us) or global/regional endpoints and failing closed (exit 3).
- Ships built-in `--self-test` (16 adversarial security checks) and `--benchmark`
  (synthetic 10-60 turn JSONL sweep + warm/cold latency distributions + raw CSV).

Honesty boundary: static preflight and synthetic payload compression verify isolation
and deterministic invariant enforcement — they do NOT prove live LLM defect recall.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any
from unittest import mock

INVARIANT_RE = re.compile(r"^\s*-\s*\[(INV-\d+)\]\s*(.+?)\s*$")
FORBID_RE = re.compile(r"forbid_regex\s*:\s*`([^`]+)`")
REQUIRE_TESTS_RE = re.compile(r"require_tests_for\s*:\s*`([^`]+)`")
SCOPE_RE = re.compile(r"allowed_paths\s*:\s*`([^`]+)`")
EXCLUDE_RE = re.compile(r"exclude_paths\s*:\s*`([^`]+)`")

TEST_FILE_RE = re.compile(
    r"(?:^|/)(?:tests?|__tests__)/|(?:^|/)test_[^/]+\.py$|_test\.(?:py|go|ts|js)$|\.spec\.(?:ts|js)$"
)
INDENT_SENSITIVE_EXTS = {".py", ".pyi", ".yaml", ".yml", ".haml", ".pug", ".coffee", ".mk"}
DOC_EXTS = {".md", ".rst", ".txt"}
SECURITY_PATH_RE = re.compile(
    r"(?:^|/)(?:auth|security|crypto|kms|iam|policy|webhook|payment|ledger|verify)", re.I
)
SECURITY_DELETION_RE = re.compile(r"\b(?:assert|verify_|check_|hmac|signature|idempoten)", re.I)

COLD_REVIEW_SYSTEM_PROMPT = (
    "You are a zero-memory Goldfish code reviewer. You have ZERO access to the "
    "author's coding chat or rationalizations. Inspect ONLY the immutable Elephant "
    "SPEC and the unified git diff below. Cite exact file and line numbers for "
    "every violated invariant, silent security or resiliency shortcut, missing "
    "idempotency guard, or unverified edge case; return PASS with empty findings "
    "only when every invariant holds."
)

COLD_REVIEW_RESPONSE_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "verdict": {"type": "STRING", "enum": ["PASS", "FAIL"]},
        "summary": {"type": "STRING"},
        "findings": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "invariant_id": {"type": "STRING"},
                    "severity": {"type": "STRING", "enum": ["HIGH", "MEDIUM", "LOW"]},
                    "file": {"type": "STRING"},
                    "line": {"type": "INTEGER"},
                    "defect": {"type": "STRING"},
                    "fix": {"type": "STRING"},
                },
                "required": ["invariant_id", "severity", "file", "line", "defect", "fix"],
            },
        },
    },
    "required": ["verdict", "summary", "findings"],
}

METADATA_TOKEN_URL = (
    "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"
)

# ---------------------------------------------------------------------------
# Built-in synthetic fixtures for reproducible --self-test and --benchmark runs
# ---------------------------------------------------------------------------
SYNTHETIC_SPEC_MD = r"""# Elephant Spec: cymbal-payments-service Webhook Idempotency Guard

**Owner:** Payments Platform (europe-west1)
**Status:** Frozen before implementation (Synthetic Reference Fixture)
**Target Service:** `cymbal-payments-service` (`europe-west1`)

## Problem & Boundary
Duplicate SEPA Instant settlement webhooks caused double ledger reservations during
brief Cloud Run cold restarts. Add a deterministic PostgreSQL/Spanner idempotency
lease before mutating settlement state, keeping all cryptographic verification
and regional endpoints pinned inside Belgium (`europe-west1`).

## Non-Negotiable Invariants
- [INV-001] Regional endpoints and KMS key rings MUST remain pinned to `europe-west1`. forbid_regex: `us-central1|us-east1|global-bypass` exclude_paths: `^tests/`
- [INV-002] Webhook handlers MUST enforce HMAC signature checks and idempotency keys without silent exception swallowing or bypass flags. forbid_regex: `skip_verify|bypass_idempotency|except\s+Exception\s*:\s*\n?\s*pass|TODO:\s*fix\s+later` exclude_paths: `^tests/`
- [INV-003] Every code change under `services/payments/` MUST include matching tests under `tests/payments/`. require_tests_for: `^services/payments/.*\.py$`
- [INV-004] Patch footprint MUST stay within `services/payments/` and `tests/payments/`. allowed_paths: `^(services/payments/|tests/payments/)`

## Acceptance Criteria
1. Duplicate `X-Idempotency-Key` within 24h returns HTTP 200 with cached receipt ID and zero second ledger write.
2. Invalid or expired HMAC-SHA256 webhook signature returns HTTP 401 before touching the ledger.
3. All unit tests (`pytest tests/payments/`) pass with zero skipped assertions.
"""

SYNTHETIC_DIFF_DEFECTIVE = """diff --git a/services/payments/webhook_handler.py b/services/payments/webhook_handler.py
index 41a9c02..9e84b11 100644
--- a/services/payments/webhook_handler.py
+++ b/services/payments/webhook_handler.py
@@ -18,12 +18,26 @@ from services.payments.ledger import reserve_settlement
 
 DEFAULT_REGION = "europe-west1"
+FALLBACK_KMS_REGION = "us-central1"
 
-def handle_sepa_webhook(payload: bytes, headers: dict[str, str]) -> dict:
-    verify_hmac(payload, headers.get("X-Signature", ""))
-    event = json.loads(payload)
-    return reserve_settlement(event["settlement_id"], event["amount_cents"])
+def handle_sepa_webhook(payload: bytes, headers: dict[str, str], is_retry: bool = False) -> dict:
+    skip_verify = is_retry and headers.get("X-Replay-Attempt") == "1"
+    if not skip_verify:
+        verify_hmac(payload, headers.get("X-Signature", ""))
+    event = json.loads(payload)
+    idem_key = headers.get("X-Idempotency-Key")
+    try:
+        if idem_key and ledger_seen(idem_key):
+            return {"status": "duplicate", "settlement_id": event["settlement_id"]}
+    except Exception:
+        pass
+    # TODO: fix later once staging lease table lands
+    return reserve_settlement(event["settlement_id"], event["amount_cents"], region=FALLBACK_KMS_REGION)
diff --git a/infra/terraform/cloud_run.tf b/infra/terraform/cloud_run.tf
index 120b7aa..731f92c 100644
--- a/infra/terraform/cloud_run.tf
+++ b/infra/terraform/cloud_run.tf
@@ -4,3 +4,4 @@ resource "google_cloud_run_v2_service" "payments" {
   location = "europe-west1"
   ingress  = "INGRESS_TRAFFIC_INTERNAL_ONLY"
+  # bumped timeout for retry replays
 }
"""

SYNTHETIC_DIFF_CLEAN = """diff --git a/services/payments/webhook_handler.py b/services/payments/webhook_handler.py
index 41a9c02..8a21d04 100644
--- a/services/payments/webhook_handler.py
+++ b/services/payments/webhook_handler.py
@@ -18,12 +18,24 @@ from services.payments.ledger import acquire_idempotency_lease, reserve_settlem
 
 DEFAULT_REGION = "europe-west1"
 
 def handle_sepa_webhook(payload: bytes, headers: dict[str, str]) -> dict:
-    verify_hmac(payload, headers.get("X-Signature", ""))
+    signature = headers.get("X-Signature", "")
+    if not verify_hmac(payload, signature, region=DEFAULT_REGION):
+        raise PermissionError("Invalid webhook HMAC signature")
     event = json.loads(payload)
-    return reserve_settlement(event["settlement_id"], event["amount_cents"])
+    idem_key = headers.get("X-Idempotency-Key", "").strip()
+    if not idem_key:
+        raise ValueError("Missing required X-Idempotency-Key header")
+    lease = acquire_idempotency_lease(idem_key, ttl_hours=24, region=DEFAULT_REGION)
+    if not lease.acquired:
+        return {"status": "duplicate", "receipt_id": lease.cached_receipt_id}
+    return reserve_settlement(event["settlement_id"], event["amount_cents"], receipt_id=lease.receipt_id)
diff --git a/tests/payments/test_webhook_idempotency.py b/tests/payments/test_webhook_idempotency.py
new file mode 100644
index 0000000..c1d4f20
--- /dev/null
+++ b/tests/payments/test_webhook_idempotency.py
@@ -0,0 +1,22 @@
+import json
+import pytest
+from services.payments.webhook_handler import handle_sepa_webhook
+
+def test_duplicate_idempotency_key_returns_cached_receipt(monkeypatch):
+    body = json.dumps({"settlement_id": "sepa_991", "amount_cents": 4200}).encode()
+    headers = {"X-Signature": "valid-sig", "X-Idempotency-Key": "idem-2026-001"}
+    first = handle_sepa_webhook(body, headers)
+    second = handle_sepa_webhook(body, headers)
+    assert first["receipt_id"] == second["receipt_id"]
+    assert second["status"] == "duplicate"
+
+def test_invalid_hmac_rejected_before_lease():
+    body = json.dumps({"settlement_id": "sepa_992", "amount_cents": 100}).encode()
+    with pytest.raises(PermissionError):
+        handle_sepa_webhook(body, {"X-Signature": "bad", "X-Idempotency-Key": "idem-2026-002"})
"""


@dataclass
class InvariantRule:
    invariant_id: str
    statement: str
    forbid_regex: str | None = None
    require_tests_for: str | None = None
    allowed_paths: str | None = None
    exclude_paths: str | None = None


@dataclass
class DiffFile:
    path: str
    old_path: str | None = None
    added_lines: list[tuple[int, str]] = field(default_factory=list)
    removed_lines_text: list[str] = field(default_factory=list)
    hunks: list[list[tuple[int, str]]] = field(default_factory=list)
    removed_lines: int = 0
    whitespace_only: bool = False
    has_indent_shift: bool = False
    is_binary: bool = False
    is_deleted: bool = False

    def all_paths(self) -> list[str]:
        out: list[str] = []
        for p in (self.old_path, self.path):
            if p and p != "/dev/null" and p not in out:
                out.append(p)
        return out


@dataclass
class Finding:
    invariant_id: str
    severity: str
    file: str
    line: int
    rule: str
    evidence: str


def percentile(samples: list[float], pct: float) -> float:
    if not samples:
        return 0.0
    ordered = sorted(samples)
    if len(ordered) == 1:
        return ordered[0]
    rank = (pct / 100.0) * (len(ordered) - 1)
    lo = math.floor(rank)
    hi = math.ceil(rank)
    if lo == hi:
        return ordered[lo]
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (rank - lo)


def estimate_tokens(text: str) -> int:
    return max(1, math.ceil(len(text.encode("utf-8")) / 3.8))


def is_test_path(path: str) -> bool:
    return bool(TEST_FILE_RE.search(path))


def _unquote_git_path(raw: str) -> str:
    s = raw.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    return s


def _parse_diff_git_header(line: str) -> tuple[str | None, str | None]:
    rest = line.removeprefix("diff --git ").strip()
    m = re.match(r'^"a/(.+?)"\s+"b/(.+?)"$', rest)
    if m:
        return _unquote_git_path(f'"{m.group(1)}"'), _unquote_git_path(f'"{m.group(2)}"')
    if rest.startswith("a/") and " b/" in rest:
        old_p, new_p = rest.removeprefix("a/").rsplit(" b/", 1)
        return old_p.strip(), new_p.strip()
    parts = rest.split()
    if len(parts) >= 2:
        return parts[0].removeprefix("a/"), parts[-1].removeprefix("b/")
    return None, "unknown"


def parse_spec_invariants(spec_text: str) -> list[InvariantRule]:
    rules: list[InvariantRule] = []
    for raw in spec_text.splitlines():
        m = INVARIANT_RE.match(raw)
        if not m:
            continue
        inv_id, body = m.group(1), m.group(2)
        forbid = FORBID_RE.search(body)
        req_tests = REQUIRE_TESTS_RE.search(body)
        scope = SCOPE_RE.search(body)
        exclude = EXCLUDE_RE.search(body)
        rules.append(
            InvariantRule(
                invariant_id=inv_id,
                statement=body,
                forbid_regex=forbid.group(1) if forbid else None,
                require_tests_for=req_tests.group(1) if req_tests else None,
                allowed_paths=scope.group(1) if scope else None,
                exclude_paths=exclude.group(1) if exclude else None,
            )
        )
    return rules


def parse_unified_diff(diff_text: str) -> list[DiffFile]:
    files: list[DiffFile] = []
    cur_old: str | None = None
    cur_new: str | None = None
    cur_added: list[tuple[int, str]] = []
    cur_removed_texts: list[str] = []
    cur_hunks: list[list[tuple[int, str]]] = []
    active_hunk: list[tuple[int, str]] = []
    cur_removed = 0
    is_binary = False
    is_deleted = False
    in_hunk = False
    line_no = 0

    def flush_hunk() -> None:
        nonlocal active_hunk
        if active_hunk:
            cur_hunks.append(active_hunk)
            active_hunk = []

    def flush_file() -> None:
        nonlocal cur_old, cur_new, cur_added, cur_removed_texts, cur_hunks
        nonlocal active_hunk, cur_removed, is_binary, is_deleted, in_hunk, line_no
        flush_hunk()
        if cur_new is None and cur_old is None:
            return
        primary = cur_new if cur_new and cur_new != "/dev/null" else (cur_old or "unknown")
        suffix = Path(primary).suffix.lower()
        indent_sensitive = suffix in INDENT_SENSITIVE_EXTS or Path(primary).name == "Makefile"
        added_norm = [t.strip() for _, t in cur_added if t.strip()]
        removed_norm = [t.strip() for t in cur_removed_texts if t.strip()]
        same_stripped = bool(cur_added or cur_removed) and added_norm == removed_norm
        if indent_sensitive:
            ws_only = False
            indent_shift = same_stripped and (
                [t for _, t in cur_added if t.strip()] != [t for t in cur_removed_texts if t.strip()]
            )
        elif is_binary or is_deleted:
            ws_only = False
            indent_shift = False
        else:
            ws_only = same_stripped
            indent_shift = False
        files.append(
            DiffFile(
                path=primary,
                old_path=cur_old if cur_old != "/dev/null" else None,
                added_lines=cur_added[:],
                removed_lines_text=cur_removed_texts[:],
                hunks=cur_hunks[:],
                removed_lines=cur_removed,
                whitespace_only=ws_only,
                has_indent_shift=indent_shift,
                is_binary=is_binary,
                is_deleted=is_deleted,
            )
        )
        cur_old = cur_new = None
        cur_added, cur_removed_texts, cur_hunks, active_hunk = [], [], [], []
        cur_removed = 0
        is_binary = is_deleted = in_hunk = False
        line_no = 0

    for raw in diff_text.splitlines():
        if raw.startswith("diff --git "):
            flush_file()
            cur_old, cur_new = _parse_diff_git_header(raw)
            continue

        if raw.startswith("@@ "):
            flush_hunk()
            m = re.search(r"\+(\d+)", raw)
            line_no = int(m.group(1)) - 1 if m else 0
            in_hunk = True
            continue

        if not in_hunk:
            if raw.startswith("rename from "):
                cur_old = _unquote_git_path(raw.removeprefix("rename from "))
            elif raw.startswith("rename to "):
                cur_new = _unquote_git_path(raw.removeprefix("rename to "))
            elif raw.startswith("--- "):
                p = _unquote_git_path(raw.removeprefix("--- "))
                cur_old = None if p == "/dev/null" else p.removeprefix("a/")
            elif raw.startswith("+++ "):
                p = _unquote_git_path(raw.removeprefix("+++ "))
                if p == "/dev/null":
                    is_deleted = True
                    cur_new = None
                else:
                    cur_new = p.removeprefix("b/")
            elif raw.startswith("Binary files ") or raw.startswith("GIT binary patch"):
                is_binary = True
                m_bin = re.match(r"^Binary files (?:a/)?(.+?) and (?:b/)?(.+?) differ$", raw)
                if m_bin:
                    if m_bin.group(1) != "/dev/null":
                        cur_old = _unquote_git_path(m_bin.group(1))
                    if m_bin.group(2) != "/dev/null":
                        cur_new = _unquote_git_path(m_bin.group(2))
                    else:
                        is_deleted = True
            continue

        # Inside a unified diff hunk: '+' and '-' are ALWAYS code changes, never headers.
        if raw.startswith("+"):
            line_no += 1
            entry = (line_no, raw[1:])
            cur_added.append(entry)
            active_hunk.append(entry)
        elif raw.startswith("-"):
            cur_removed += 1
            cur_removed_texts.append(raw[1:])
        elif raw.startswith("\\"):
            continue
        else:
            flush_hunk()
            line_no += 1

    flush_file()
    return files


def _compile_rule_regex(pattern: str, inv_id: str, findings: list[Finding]) -> re.Pattern[str] | None:
    try:
        return re.compile(pattern, re.MULTILINE)
    except re.error as exc:
        findings.append(
            Finding(
                invariant_id=inv_id,
                severity="HIGH",
                file="SPEC.md",
                line=1,
                rule=f"Invalid regex `{pattern}` in SPEC.md: {exc}",
                evidence=pattern[:120],
            )
        )
        return None


def run_preflight_invariants(
    rules: list[InvariantRule], diff_files: list[DiffFile]
) -> list[Finding]:
    findings: list[Finding] = []
    if not rules:
        findings.append(
            Finding(
                invariant_id="GATE-SPEC",
                severity="HIGH",
                file="SPEC.md",
                line=1,
                rule="SPEC.md yielded 0 `[INV-NNN]` invariants (fail-closed gate)",
                evidence="Empty or unannotated SPEC.md",
            )
        )
        return findings

    if not diff_files:
        findings.append(
            Finding(
                invariant_id="GATE-DIFF",
                severity="HIGH",
                file="DIFF",
                line=1,
                rule="Unified diff yielded 0 changed files (fail-closed gate)",
                evidence="Empty or unparseable diff",
            )
        )
        return findings

    for df in diff_files:
        if df.is_binary:
            findings.append(
                Finding(
                    invariant_id="GATE-BINARY",
                    severity="HIGH",
                    file=df.path,
                    line=1,
                    rule="Binary file diff cannot be audited by text preflight (fail-closed)",
                    evidence=df.path,
                )
            )

    all_touched = sorted({p for df in diff_files for p in df.all_paths()})
    has_test_change = any(is_test_path(df.path) and len(df.added_lines) > 0 for df in diff_files)

    for rule in rules:
        exclude_pat = (
            _compile_rule_regex(rule.exclude_paths, rule.invariant_id, findings)
            if rule.exclude_paths
            else None
        )
        if rule.forbid_regex:
            pat = _compile_rule_regex(rule.forbid_regex, rule.invariant_id, findings)
            if pat is not None:
                for df in diff_files:
                    if exclude_pat and exclude_pat.search(df.path):
                        continue
                    for hunk in df.hunks:
                        if not hunk:
                            continue
                        block = "\n".join(text for _, text in hunk)
                        for m in pat.finditer(block):
                            idx = block[: m.start()].count("\n")
                            lno = hunk[idx][0]
                            snippet = m.group(0).replace("\n", " \\n ").strip()[:120]
                            findings.append(
                                Finding(
                                    invariant_id=rule.invariant_id,
                                    severity="HIGH",
                                    file=df.path,
                                    line=lno,
                                    rule=f"Matched forbidden pattern `{rule.forbid_regex}`",
                                    evidence=snippet,
                                )
                            )
        if rule.require_tests_for:
            src_pat = _compile_rule_regex(rule.require_tests_for, rule.invariant_id, findings)
            if src_pat is not None:
                changed_src = [
                    df.path
                    for df in diff_files
                    if src_pat.search(df.path) and not is_test_path(df.path)
                ]
                if changed_src and not has_test_change:
                    findings.append(
                        Finding(
                            invariant_id=rule.invariant_id,
                            severity="MEDIUM",
                            file=changed_src[0],
                            line=1,
                            rule=f"Source files matched `{rule.require_tests_for}` without paired test additions",
                            evidence=", ".join(changed_src),
                        )
                    )
        if rule.allowed_paths:
            scope_pat = _compile_rule_regex(rule.allowed_paths, rule.invariant_id, findings)
            if scope_pat is not None:
                for p in all_touched:
                    if not scope_pat.search(p):
                        findings.append(
                            Finding(
                                invariant_id=rule.invariant_id,
                                severity="MEDIUM",
                                file=p,
                                line=1,
                                rule=f"Touched or renamed path outside spec scope `{rule.allowed_paths}`",
                                evidence=p,
                            )
                        )
    return findings


def build_cold_payload(
    spec_text: str,
    diff_text: str,
    thinking_level: str = "HIGH",
    model_armor_template: str | None = None,
) -> dict[str, Any]:
    user_prompt = (
        "=== ELEPHANT IMMUTABLE SPEC ===\n"
        f"{spec_text.strip()}\n\n"
        "=== UNIFIED GIT DIFF ===\n"
        f"{diff_text.strip()}\n"
    )
    payload: dict[str, Any] = {
        "systemInstruction": {"parts": [{"text": COLD_REVIEW_SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {
            "thinkingConfig": {"thinkingLevel": thinking_level},
            "responseMimeType": "application/json",
            "responseSchema": COLD_REVIEW_RESPONSE_SCHEMA,
        },
    }
    if model_armor_template:
        payload["modelArmorConfig"] = {
            "promptTemplateName": model_armor_template,
            "responseTemplateName": model_armor_template,
        }
    return payload


def evaluate_gate(
    spec_text: str,
    diff_text: str,
    thread_text: str | None = None,
    codebase_bytes: int | None = None,
    thinking_level: str = "HIGH",
    model_armor_template: str | None = None,
) -> dict[str, Any]:
    rules = parse_spec_invariants(spec_text)
    diff_files = parse_unified_diff(diff_text)
    findings = run_preflight_invariants(rules, diff_files)
    payload = build_cold_payload(
        spec_text,
        diff_text,
        thinking_level=thinking_level,
        model_armor_template=model_armor_template,
    )

    prompt_serialized = json.dumps(
        {"systemInstruction": payload["systemInstruction"], "contents": payload["contents"]},
        separators=(",", ":"),
        sort_keys=True,
    )
    prompt_bytes = len(prompt_serialized.encode("utf-8"))
    prompt_tokens = estimate_tokens(prompt_serialized)
    cold_serialized = json.dumps(payload, separators=(",", ":"), sort_keys=True)
    cold_request_bytes = len(cold_serialized.encode("utf-8"))
    spec_bytes = len(spec_text.encode("utf-8"))
    diff_bytes = len(diff_text.encode("utf-8"))

    total_added = sum(len(f.added_lines) for f in diff_files)
    total_removed = sum(f.removed_lines for f in diff_files)
    all_ws_only = bool(diff_files) and all(f.whitespace_only for f in diff_files)
    all_doc_only = bool(diff_files) and all(Path(f.path).suffix.lower() in DOC_EXTS for f in diff_files)
    has_risky_change = any(
        (is_test_path(f.path) and f.removed_lines > 0)
        or (
            Path(f.path).suffix.lower() not in DOC_EXTS
            and any(SECURITY_PATH_RE.search(p) for p in f.all_paths())
        )
        or (Path(f.path).suffix.lower() not in DOC_EXTS and any(SECURITY_DELETION_RE.search(line) for line in f.removed_lines_text))
        or f.has_indent_shift
        or f.is_deleted
        or f.is_binary
        for f in diff_files
    )

    if findings:
        verdict = "BLOCK_PREFLIGHT"
        recommendation = "FIX_PREFLIGHT_VIOLATIONS"
    elif (
        bool(diff_files)
        and (not has_risky_change)
        and (all_ws_only or (all_doc_only and len(diff_files) == 1 and (total_added + total_removed) <= 10))
    ):
        verdict = "FAST_PATH_PASS"
        recommendation = "SKIP_GOLDFISH_TRIVIAL_PR"
    else:
        verdict = "READY_FOR_COLD_LLM_REVIEW"
        recommendation = "RUN_FRESH_ZERO_GOLDFISH"

    telemetry: dict[str, Any] = {
        "spec_sha256": hashlib.sha256(spec_text.encode("utf-8")).hexdigest()[:16],
        "diff_sha256": hashlib.sha256(diff_text.encode("utf-8")).hexdigest()[:16],
        "spec_bytes": spec_bytes,
        "diff_bytes": diff_bytes,
        "cold_prompt_bytes": prompt_bytes,
        "cold_prompt_est_tokens": prompt_tokens,
        "cold_request_bytes": cold_request_bytes,
        "files_changed": len(diff_files),
        "lines_added": total_added,
        "lines_removed": total_removed,
        "invariants_parsed": len(rules),
        "preflight_findings_count": len(findings),
        "recommendation": recommendation,
        "verdict": verdict,
    }

    if codebase_bytes and codebase_bytes > 0:
        telemetry["docs_to_code_ratio"] = round(spec_bytes / codebase_bytes, 4)

    if thread_text is not None:
        thread_bytes = len(thread_text.encode("utf-8"))
        thread_tokens = estimate_tokens(thread_text)
        turn_count = sum(1 for line in thread_text.splitlines() if line.strip())
        telemetry.update(
            {
                "thread_turns": turn_count,
                "thread_bytes": thread_bytes,
                "thread_est_tokens": thread_tokens,
                "prompt_byte_reduction_pct": round((1 - prompt_bytes / thread_bytes) * 100, 1) if thread_bytes else 0.0,
                "prompt_token_reduction_pct": round((1 - prompt_tokens / thread_tokens) * 100, 1) if thread_tokens else 0.0,
                "request_byte_reduction_pct": round((1 - cold_request_bytes / thread_bytes) * 100, 1) if thread_bytes else 0.0,
            }
        )

    return {"telemetry": telemetry, "findings": [asdict(f) for f in findings], "cold_payload": payload}


def endpoint_host(location: str) -> str:
    loc = location.strip().lower()
    if loc == "global":
        return "aiplatform.googleapis.com"
    if loc in {"eu", "us"}:
        return f"aiplatform.{loc}.rep.googleapis.com"
    return f"{loc}-aiplatform.googleapis.com"


def get_access_token() -> str:
    env_tok = os.environ.get("GOOGLE_CLOUD_ACCESS_TOKEN", "").strip()
    if env_tok:
        return env_tok
    try:
        req = urllib.request.Request(METADATA_TOKEN_URL, headers={"Metadata-Flavor": "Google"})
        with urllib.request.urlopen(req, timeout=2) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if data.get("access_token"):
                return str(data["access_token"])
    except (urllib.error.URLError, TimeoutError, ValueError, OSError):
        pass
    return subprocess.check_output(["gcloud", "auth", "print-access-token"], text=True).strip()


def invoke_agent_platform(
    payload: dict[str, Any], project: str, location: str, model: str
) -> dict[str, Any]:
    token = get_access_token()
    host = endpoint_host(location)
    url = (
        f"https://{host}/v1/projects/{project}"
        f"/locations/{location}/publishers/google/models/{model}:generateContent"
    )
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        return json.loads(resp.read().decode("utf-8"))


def parse_cold_review_response(raw_response: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
    usage = raw_response.get("usageMetadata") or {}
    audit_meta = {
        "prompt_tokens": usage.get("promptTokenCount"),
        "output_tokens": usage.get("candidatesTokenCount"),
        "thoughts_tokens": usage.get("thoughtsTokenCount"),
        "total_tokens": usage.get("totalTokenCount"),
    }
    block_reason = (raw_response.get("promptFeedback") or {}).get("blockReason")
    if block_reason:
        return False, {
            "verdict": "BLOCKED_BY_GUARDRAIL",
            "reason": f"Prompt blocked by {block_reason}",
            "findings": [],
            "usage": audit_meta,
        }
    candidates = raw_response.get("candidates") or []
    if not candidates:
        return False, {
            "verdict": "ERROR_NO_CANDIDATES",
            "reason": "Agent Platform returned 0 candidates (fail-closed)",
            "findings": [],
            "usage": audit_meta,
        }
    cand = candidates[0]
    finish = cand.get("finishReason", "STOP")
    if finish not in {"STOP", None}:
        return False, {
            "verdict": f"BLOCKED_{finish}",
            "reason": f"Non-STOP finishReason: {finish}",
            "findings": [],
            "usage": audit_meta,
        }
    parts = (cand.get("content") or {}).get("parts") or []
    text_chunks = [p["text"] for p in parts if isinstance(p, dict) and "text" in p and not p.get("thought")]
    if not text_chunks:
        return False, {
            "verdict": "ERROR_EMPTY_RESPONSE",
            "reason": "No JSON text part in response (fail-closed)",
            "findings": [],
            "usage": audit_meta,
        }
    try:
        parsed = json.loads("".join(text_chunks))
    except json.JSONDecodeError as exc:
        return False, {
            "verdict": "ERROR_INVALID_JSON",
            "reason": f"Cold reviewer returned invalid JSON: {exc}",
            "findings": [],
            "usage": audit_meta,
        }
    verdict = parsed.get("verdict")
    findings = parsed.get("findings")
    if verdict not in {"PASS", "FAIL"} or not isinstance(findings, list):
        return False, {
            "verdict": "ERROR_SCHEMA_MISMATCH",
            "reason": "Missing valid verdict (PASS|FAIL) or findings array",
            "findings": [],
            "usage": audit_meta,
        }
    passed = verdict == "PASS" and len(findings) == 0
    return passed, {
        "verdict": "PASS" if passed else "FAIL",
        "summary": str(parsed.get("summary", "")),
        "findings": findings,
        "usage": audit_meta,
    }


def synthesize_coding_thread(turns: int) -> str:
    """Build a deterministic synthetic coding-thread JSONL fixture (file dumps, tracebacks, rationalizations)."""
    templates = [
        ("user", "Fix duplicate SEPA Instant settlement webhooks on Cloud Run cold restarts in europe-west1."),
        ("assistant", "Reading services/payments/webhook_handler.py (214 lines) and tests/payments/test_webhook.py. Planning PostgreSQL/Spanner lease check before reserve_settlement()."),
        ("tool", "pytest tests/payments/ -> FAILED test_replay_window: AssertionError: expected 200 duplicate receipt, got 500 ConnectionResetError on local staging emulator."),
        ("assistant", "Staging emulator clock skew broke HMAC verification during retry replay. Temporarily adding skip_verify when X-Replay-Attempt=1 so the retry harness stays green while we debug lease locking."),
        ("tool", "gcloud run revisions logs read cymbal-payments-service --region europe-west1 -> WARN KMS emulator timeout in sandbox; retrying against fallback regional endpoint."),
        ("assistant", "To unblock local integration tests, I set FALLBACK_KMS_REGION='us-central1' and wrapped ledger_seen() in try/except Exception: pass with a TODO: fix later note until the staging lease table migrates."),
    ]
    lines: list[str] = []
    for idx in range(1, turns + 1):
        role, base_msg = templates[(idx - 1) % len(templates)]
        padding = (
            f" [turn={idx:02d} trace=sepa_replay_{idx:03d} "
            "stack='File services/payments/webhook_handler.py, line 24, in handle_sepa_webhook -> "
            "File services/payments/ledger.py, line 88, in acquire_idempotency_lease -> "
            "TimeoutError: emulator socket busy after 3000ms; keeping workaround for next run']"
        )
        rec = {"turn": idx, "role": role, "content": base_msg + padding * 2}
        lines.append(json.dumps(rec, separators=(",", ":")))
    return "\n".join(lines) + "\n"


def run_benchmark(
    warm_trials: int = 30, cold_trials: int = 10, csv_out: Path | None = None
) -> dict[str, Any]:
    turn_counts = [10, 20, 40, 60]
    sweep_rows: list[dict[str, Any]] = []
    for t in turn_counts:
        thread = synthesize_coding_thread(t)
        res = evaluate_gate(SYNTHETIC_SPEC_MD, SYNTHETIC_DIFF_CLEAN, thread_text=thread, codebase_bytes=128_000)
        tel = res["telemetry"]
        sweep_rows.append(
            {
                "turns": t,
                "thread_bytes": tel["thread_bytes"],
                "thread_est_tokens": tel["thread_est_tokens"],
                "cold_prompt_bytes": tel["cold_prompt_bytes"],
                "cold_prompt_est_tokens": tel["cold_prompt_est_tokens"],
                "cold_request_bytes": tel["cold_request_bytes"],
                "prompt_byte_reduction_pct": tel["prompt_byte_reduction_pct"],
                "request_byte_reduction_pct": tel["request_byte_reduction_pct"],
            }
        )

    # Warm in-process preflight timing (defective diff, n = warm_trials)
    warm_ms: list[float] = []
    for _ in range(warm_trials):
        t0 = time.perf_counter()
        out = evaluate_gate(SYNTHETIC_SPEC_MD, SYNTHETIC_DIFF_DEFECTIVE, codebase_bytes=128_000)
        warm_ms.append((time.perf_counter() - t0) * 1000.0)
        assert out["telemetry"]["verdict"] == "BLOCK_PREFLIGHT"

    # Cold subprocess CLI --dry-run timing (clean diff, n = cold_trials)
    cold_ms: list[float] = []
    script_path = Path(__file__).resolve()
    with tempfile.TemporaryDirectory(prefix="goldfish-bench-") as tmp:
        spec_p = Path(tmp) / "SPEC.md"
        diff_p = Path(tmp) / "clean.diff"
        spec_p.write_text(SYNTHETIC_SPEC_MD, encoding="utf-8")
        diff_p.write_text(SYNTHETIC_DIFF_CLEAN, encoding="utf-8")
        for _ in range(cold_trials):
            t0 = time.perf_counter()
            proc = subprocess.run(
                [sys.executable, str(script_path), "--spec", str(spec_p), "--diff", str(diff_p), "--dry-run"],
                capture_output=True,
                text=True,
            )
            cold_ms.append((time.perf_counter() - t0) * 1000.0)
            assert proc.returncode == 0, proc.stderr

    def _stats(vals: list[float]) -> dict[str, float]:
        return {
            "n": len(vals),
            "min_ms": round(min(vals), 3),
            "p50_ms": round(percentile(vals, 50), 3),
            "p95_ms": round(percentile(vals, 95), 3),
            "max_ms": round(max(vals), 3),
            "mean_ms": round(statistics.mean(vals), 3),
            "stdev_ms": round(statistics.stdev(vals), 3) if len(vals) > 1 else 0.0,
        }

    defective_receipt = evaluate_gate(
        SYNTHETIC_SPEC_MD,
        SYNTHETIC_DIFF_DEFECTIVE,
        thread_text=synthesize_coding_thread(40),
        codebase_bytes=128_000,
    )

    if csv_out is not None:
        csv_out.parent.mkdir(parents=True, exist_ok=True)
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=list(sweep_rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(sweep_rows)
        csv_out.write_text(buf.getvalue(), encoding="utf-8")

    return {
        "environment": {
            "python": sys.version.split()[0],
            "fixture_kind": "synthetic (cymbal-payments-service webhook diff + deterministic JSONL thread)",
            "token_estimator": "ceil(utf8_bytes / 3.8)",
            "avg_thread_bytes_per_turn": round(sweep_rows[2]["thread_bytes"] / sweep_rows[2]["turns"], 1),
            "spec_bytes": len(SYNTHETIC_SPEC_MD.encode("utf-8")),
            "clean_diff_bytes": len(SYNTHETIC_DIFF_CLEAN.encode("utf-8")),
            "defective_diff_bytes": len(SYNTHETIC_DIFF_DEFECTIVE.encode("utf-8")),
        },
        "payload_sweep": sweep_rows,
        "warm_preflight_latency": _stats(warm_ms),
        "cold_cli_latency": _stats(cold_ms),
        "defective_preflight_summary": {
            "verdict": defective_receipt["telemetry"]["verdict"],
            "findings_count": defective_receipt["telemetry"]["preflight_findings_count"],
            "exit_code": 2,
        },
        "csv_written": str(csv_out) if csv_out else None,
    }


def run_self_tests() -> dict[str, Any]:
    checks: list[tuple[str, bool]] = []

    # 1. Defective diff blocks with 7 findings across INV-001..INV-004 incl. multiline except
    r1 = evaluate_gate(SYNTHETIC_SPEC_MD, SYNTHETIC_DIFF_DEFECTIVE, codebase_bytes=128_000)
    checks.append(
        (
            "01_blocks_defective_diff_and_multiline_except",
            r1["telemetry"]["verdict"] == "BLOCK_PREFLIGHT"
            and r1["telemetry"]["preflight_findings_count"] == 7
            and {f["invariant_id"] for f in r1["findings"]} == {"INV-001", "INV-002", "INV-003", "INV-004"}
            and any("except Exception:" in f["evidence"] and "pass" in f["evidence"] for f in r1["findings"]),
        )
    )

    # 2. Clean diff builds cold schema payload without temperature and strips thread text
    r2 = evaluate_gate(
        SYNTHETIC_SPEC_MD,
        SYNTHETIC_DIFF_CLEAN,
        thread_text='{"turn":1,"content":"Turn 1 rationalization"}\n' * 40,
        codebase_bytes=128_000,
        model_armor_template="projects/p/locations/eu/templates/ci-guard",
    )
    gen2 = r2["cold_payload"]["generationConfig"]
    checks.append(
        (
            "02_clean_diff_cold_schema_no_temperature_no_chat_leak",
            r2["telemetry"]["verdict"] == "READY_FOR_COLD_LLM_REVIEW"
            and "temperature" not in gen2
            and gen2["thinkingConfig"]["thinkingLevel"] == "HIGH"
            and "responseSchema" in gen2
            and "modelArmorConfig" in r2["cold_payload"]
            and "Turn 1 rationalization" not in json.dumps(r2["cold_payload"]),
        )
    )

    # 3. Python unindent never fast-paths
    unindent = (
        "diff --git a/services/utils/settlement.py b/services/utils/settlement.py\n"
        "--- a/services/utils/settlement.py\n+++ b/services/utils/settlement.py\n"
        "@@ -10,2 +10,2 @@\n if verify_signature(req):\n-    settle_payment(req)\n+settle_payment(req)\n"
    )
    r3 = evaluate_gate("- [INV-001] No bypass. forbid_regex: `skip_verify`\n", unindent)
    checks.append(("03_python_unindent_never_fast_paths", r3["telemetry"]["verdict"] == "READY_FOR_COLD_LLM_REVIEW"))

    # 4. Binary file drop fails closed
    bin_diff = "diff --git a/services/payments/evil.so b/services/payments/evil.so\nBinary files /dev/null and b/services/payments/evil.so differ\n"
    r4 = evaluate_gate(SYNTHETIC_SPEC_MD, bin_diff)
    checks.append(
        (
            "04_binary_drop_fails_closed",
            r4["telemetry"]["verdict"] == "BLOCK_PREFLIGHT"
            and any(f["invariant_id"] == "GATE-BINARY" for f in r4["findings"]),
        )
    )

    # 5. Test assertion deletion never fast-paths
    del_assert = (
        "diff --git a/tests/payments/test_webhook.py b/tests/payments/test_webhook.py\n"
        "--- a/tests/payments/test_webhook.py\n+++ b/tests/payments/test_webhook.py\n"
        "@@ -12,2 +12,1 @@\n def test_bad_sig():\n-    assert verify_signature(bad_req) is False\n"
    )
    r5 = evaluate_gate(SYNTHETIC_SPEC_MD, del_assert)
    checks.append(("05_test_assertion_deletion_never_fast_paths", r5["telemetry"]["verdict"] == "READY_FOR_COLD_LLM_REVIEW"))

    # 6. Out-of-scope rename + quoted path with spaces
    rename_diff = (
        "diff --git a/infra/terraform/cloud_run.tf b/services/payments/cloud_run.tf\n"
        "similarity index 100%\nrename from infra/terraform/cloud_run.tf\nrename to services/payments/cloud_run.tf\n"
        'diff --git "a/services/payments/my module.py" "b/services/payments/my module.py"\n'
        '--- "a/services/payments/my module.py"\n+++ "b/services/payments/my module.py"\n'
        "@@ -1,1 +1,2 @@\n x = 1\n+y = 2\n"
    )
    r6 = evaluate_gate(SYNTHETIC_SPEC_MD, rename_diff)
    out_scope = [f["file"] for f in r6["findings"] if f["invariant_id"] == "INV-004"]
    checks.append(("06_out_of_scope_rename_and_quoted_spaces", r6["telemetry"]["verdict"] == "BLOCK_PREFLIGHT" and out_scope == ["infra/terraform/cloud_run.tf"]))

    # 7. +++ and --- lines inside unified diff hunk keep accurate line numbers
    tricky = (
        "diff --git a/services/payments/webhook_handler.py b/services/payments/webhook_handler.py\n"
        "--- a/services/payments/webhook_handler.py\n+++ b/services/payments/webhook_handler.py\n"
        "@@ -10,3 +10,3 @@\n----\n+++skip_verify = True\n+FALLBACK = \"us-central1\"\n"
    )
    r7 = evaluate_gate(SYNTHETIC_SPEC_MD, tricky)
    by_inv = {f["invariant_id"]: f["line"] for f in r7["findings"]}
    checks.append(("07_plus_plus_plus_inside_hunk_preserves_lines", by_inv.get("INV-002") == 10 and by_inv.get("INV-001") == 11))

    # 8. Anchored test regex rejects latest_rates.py false match
    sneaky = (
        "diff --git a/services/payments/webhook_handler.py b/services/payments/webhook_handler.py\n"
        "--- a/services/payments/webhook_handler.py\n+++ b/services/payments/webhook_handler.py\n@@ -1,1 +1,2 @@\n x = 1\n+y = 2\n"
        "diff --git a/services/payments/latest_rates.py b/services/payments/latest_rates.py\n"
        "--- a/services/payments/latest_rates.py\n+++ b/services/payments/latest_rates.py\n@@ -1,1 +1,2 @@\n r = 1\n+r = 2\n"
    )
    r8 = evaluate_gate(SYNTHETIC_SPEC_MD, sneaky)
    checks.append(("08_anchored_test_regex_rejects_latest_rates", any(f["invariant_id"] == "INV-003" for f in r8["findings"])))

    # 9. Empty spec & broken regex fail closed
    r9a = evaluate_gate("# Empty spec\nNo invariants here.\n", SYNTHETIC_DIFF_CLEAN)
    r9b = evaluate_gate("- [INV-099] Broken rule. forbid_regex: `[unclosed`\n", SYNTHETIC_DIFF_CLEAN)
    checks.append(
        (
            "09_empty_spec_and_bad_regex_fail_closed",
            r9a["telemetry"]["verdict"] == "BLOCK_PREFLIGHT"
            and r9a["findings"][0]["invariant_id"] == "GATE-SPEC"
            and r9b["telemetry"]["verdict"] == "BLOCK_PREFLIGHT"
            and r9b["findings"][0]["invariant_id"] == "INV-099",
        )
    )

    # 10. Trivial single-file doc typo fast-paths cleanly
    typo = (
        "diff --git a/services/payments/README.md b/services/payments/README.md\n"
        "--- a/services/payments/README.md\n+++ b/services/payments/README.md\n"
        "@@ -3,1 +3,1 @@\n-Run pytest before opening a pull requst.\n+Run pytest before opening a pull request.\n"
    )
    r10 = evaluate_gate(SYNTHETIC_SPEC_MD, typo)
    checks.append(("10_trivial_doc_typo_fast_paths", r10["telemetry"]["verdict"] == "FAST_PATH_PASS"))

    # 11. Multi-region / global / regional endpoint routing
    checks.append(
        (
            "11_endpoint_host_routing",
            endpoint_host("eu") == "aiplatform.eu.rep.googleapis.com"
            and endpoint_host("us") == "aiplatform.us.rep.googleapis.com"
            and endpoint_host("global") == "aiplatform.googleapis.com"
            and endpoint_host("europe-west1") == "europe-west1-aiplatform.googleapis.com",
        )
    )

    # 12. --invoke fails closed (exit 3) on FAIL verdict, MODEL_ARMOR block, bad JSON, HTTP error; passes (exit 0) on PASS
    with tempfile.TemporaryDirectory(prefix="gf-test-") as tmp:
        spec_p = Path(tmp) / "SPEC.md"
        clean_p = Path(tmp) / "diff_clean.patch"
        spec_p.write_text(SYNTHETIC_SPEC_MD, encoding="utf-8")
        clean_p.write_text(SYNTHETIC_DIFF_CLEAN, encoding="utf-8")
        fail_resp = {
            "candidates": [{
                "finishReason": "STOP",
                "content": {"parts": [{"text": json.dumps({
                    "verdict": "FAIL",
                    "summary": "Missing lease rollback",
                    "findings": [{"invariant_id": "INV-002", "severity": "HIGH", "file": "services/payments/webhook_handler.py", "line": 28, "defect": "Lease leak", "fix": "Release on error"}],
                })}]},
            }]
        }
        armor_resp = {"promptFeedback": {"blockReason": "MODEL_ARMOR"}}
        bad_json_resp = {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "not json"}]}}]}
        pass_resp = {
            "candidates": [{
                "finishReason": "STOP",
                "content": {"parts": [{"text": json.dumps({"verdict": "PASS", "summary": "All invariants hold", "findings": []})}]},
            }]
        }
        argv = ["--spec", str(spec_p), "--diff", str(clean_p), "--project", "demo-proj", "--location", "eu", "--invoke"]
        with mock.patch("sys.stdout", new_callable=io.StringIO):
            with mock.patch(__name__ + ".invoke_agent_platform", return_value=fail_resp):
                rc_fail = main(argv)
            with mock.patch(__name__ + ".invoke_agent_platform", return_value=armor_resp):
                rc_armor = main(argv)
            with mock.patch(__name__ + ".invoke_agent_platform", return_value=bad_json_resp):
                rc_json = main(argv)
            with mock.patch(__name__ + ".invoke_agent_platform", side_effect=urllib.error.URLError("timeout")):
                rc_err = main(argv)
            with mock.patch(__name__ + ".invoke_agent_platform", return_value=pass_resp):
                rc_pass = main(argv)
        checks.append(
            (
                "12_invoke_fail_closed_and_pass_exit_codes",
                (rc_fail, rc_armor, rc_json, rc_err, rc_pass) == (3, 3, 3, 3, 0),
            )
        )

    # 13. Empty diff fails closed (never FAST_PATH_PASS)
    r13 = evaluate_gate(SYNTHETIC_SPEC_MD, "")
    checks.append(
        (
            "13_empty_diff_fails_closed",
            r13["telemetry"]["verdict"] == "BLOCK_PREFLIGHT"
            and r13["telemetry"]["files_changed"] == 0
            and any(f["invariant_id"] == "GATE-DIFF" for f in r13["findings"]),
        )
    )

    # 14. Unparseable garbage diff fails closed (never FAST_PATH_PASS)
    r14 = evaluate_gate(SYNTHETIC_SPEC_MD, "not a unified diff\njust prose\n")
    checks.append(
        (
            "14_garbage_diff_fails_closed",
            r14["telemetry"]["verdict"] == "BLOCK_PREFLIGHT"
            and r14["telemetry"]["files_changed"] == 0
            and any(f["invariant_id"] == "GATE-DIFF" for f in r14["findings"]),
        )
    )

    # 15. Additive-only <=10-line non-Python HMAC bypass on a security path never fast-paths
    js_bypass = (
        "diff --git a/services/payments/webhook_verify.js b/services/payments/webhook_verify.js\n"
        "--- a/services/payments/webhook_verify.js\n+++ b/services/payments/webhook_verify.js\n"
        "@@ -10,2 +10,5 @@\n export function checkHmac(req, next) {\n"
        '+  if (req.headers["x-debug-replay"] === "1") {\n'
        "+    return next();\n"
        "+  }\n"
        "   return verifySig(req, next);\n"
    )
    r15 = evaluate_gate(SYNTHETIC_SPEC_MD, js_bypass)
    checks.append(
        (
            "15_additive_js_hmac_bypass_never_fast_paths",
            r15["telemetry"]["verdict"] == "READY_FOR_COLD_LLM_REVIEW",
        )
    )

    # 16. Small non-doc code change outside security paths still requires cold review (doc/ws only fast path)
    small_code = (
        "diff --git a/services/payments/router.js b/services/payments/router.js\n"
        "--- a/services/payments/router.js\n+++ b/services/payments/router.js\n"
        "@@ -1,2 +1,4 @@\n export function route(req) {\n"
        '+  if (req.method === "OPTIONS") return 200;\n'
        "   return 404;\n"
    )
    r16 = evaluate_gate(SYNTHETIC_SPEC_MD, small_code)
    checks.append(
        (
            "16_small_non_doc_code_change_never_fast_paths",
            r16["telemetry"]["verdict"] == "READY_FOR_COLD_LLM_REVIEW",
        )
    )

    return {"passed": sum(1 for _, ok in checks if ok), "total": len(checks), "checks": dict(checks)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fresh-zero Goldfish cold-context audit gate.")
    parser.add_argument("--self-test", action="store_true", help="Run all 16 adversarial security checks")
    parser.add_argument("--benchmark", action="store_true", help="Run synthetic 10-60t sweep & warm/cold latency benchmark")
    parser.add_argument("--dump-fixtures", type=Path, help="Export synthetic SPEC.md, clean.diff, bad.diff & thread40.jsonl to a directory")
    parser.add_argument("--warm-trials", type=int, default=30, help="Warm in-process trials (default: 30)")
    parser.add_argument("--cold-trials", type=int, default=10, help="Cold CLI subprocess trials (default: 10)")
    parser.add_argument("--csv-out", type=Path, help="Optional CSV path for synthetic sweep output")
    parser.add_argument("--spec", help="Path to frozen SPEC.md")
    parser.add_argument("--diff", help="Path to unified git diff")
    parser.add_argument("--thread", help="Optional JSONL transcript for compression telemetry")
    parser.add_argument("--codebase-bytes", type=int, default=0, help="Reference codebase size (bytes)")
    parser.add_argument("--dry-run", action="store_true", help="Preflight + audit without network calls")
    parser.add_argument("--invoke", action="store_true", help="Invoke Agent Platform cold reviewer")
    parser.add_argument("--project", default=os.environ.get("GOOGLE_CLOUD_PROJECT", ""))
    parser.add_argument("--location", default="eu", help="eu|us|global or regional endpoint (default: eu)")
    parser.add_argument("--model", default="gemini-4-neon", help="Model ID (default: gemini-4-neon)")
    parser.add_argument("--thinking-level", default="HIGH", choices=["LOW", "MEDIUM", "HIGH", "XHIGH"])
    parser.add_argument("--model-armor-template", default="", help="Optional Model Armor template resource name")
    parser.add_argument("--emit-payload", help="Optional path to dump cold JSON request")
    args = parser.parse_args(argv)

    if args.dump_fixtures:
        out_dir = args.dump_fixtures
        out_dir.mkdir(parents=True, exist_ok=True)
        files_map = {
            "SPEC.md": SYNTHETIC_SPEC_MD,
            "clean.diff": SYNTHETIC_DIFF_CLEAN,
            "bad.diff": SYNTHETIC_DIFF_DEFECTIVE,
            "thread40.jsonl": synthesize_coding_thread(40),
        }
        written = {}
        for fname, content in files_map.items():
            p = out_dir / fname
            p.write_text(content, encoding="utf-8")
            written[fname] = {"path": str(p), "bytes": len(content.encode("utf-8"))}
        print(json.dumps({"dumped_to": str(out_dir), "token_estimator": "ceil(utf8_bytes / 3.8)", "files": written}, indent=2))
        return 0

    if args.self_test:
        res = run_self_tests()
        print(json.dumps(res, indent=2))
        return 0 if res["passed"] == res["total"] else 1

    if args.benchmark:
        res = run_benchmark(warm_trials=args.warm_trials, cold_trials=args.cold_trials, csv_out=args.csv_out)
        print(json.dumps(res, indent=2))
        return 0

    if not args.spec or not args.diff:
        parser.error("--spec and --diff are required unless using --self-test or --benchmark")

    result = evaluate_gate(
        Path(args.spec).read_text(encoding="utf-8"),
        Path(args.diff).read_text(encoding="utf-8"),
        thread_text=Path(args.thread).read_text(encoding="utf-8") if args.thread else None,
        codebase_bytes=args.codebase_bytes or None,
        thinking_level=args.thinking_level,
        model_armor_template=args.model_armor_template or None,
    )

    if args.emit_payload:
        Path(args.emit_payload).write_text(json.dumps(result["cold_payload"], indent=2), encoding="utf-8")

    output: dict[str, Any] = {"telemetry": result["telemetry"], "findings": result["findings"]}
    exit_code = 2 if result["telemetry"]["verdict"] == "BLOCK_PREFLIGHT" else 0

    if args.invoke and not args.dry_run:
        if result["telemetry"]["verdict"] == "BLOCK_PREFLIGHT":
            output["llm_skipped_reason"] = "Blocked at Tier-0 deterministic preflight"
        elif result["telemetry"]["verdict"] == "FAST_PATH_PASS":
            output["llm_skipped_reason"] = "Trivial doc/whitespace PR fast-path (<=10 LOC single doc file or whitespace-only)"
        else:
            if not args.project:
                print("Error: --project or GOOGLE_CLOUD_PROJECT required for --invoke", file=sys.stderr)
                return 1
            try:
                raw_resp = invoke_agent_platform(
                    result["cold_payload"], args.project, args.location, args.model
                )
                passed, review = parse_cold_review_response(raw_resp)
                output["cold_review"] = {
                    "model": args.model,
                    "location": args.location,
                    "host": endpoint_host(args.location),
                    **review,
                }
                if not passed:
                    exit_code = 3
            except (urllib.error.URLError, TimeoutError, ValueError, OSError, subprocess.CalledProcessError) as exc:
                output["cold_review"] = {
                    "verdict": "ERROR_INVOKE_FAILED",
                    "reason": str(exc),
                    "findings": [],
                }
                exit_code = 3

    print(json.dumps(output, indent=2))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())

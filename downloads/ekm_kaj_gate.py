#!/usr/bin/env python3
"""ekm_kaj_gate.py — Deterministic L7 Grounding Stripper & Brussels EKM/KAJ Veto Simulator.

Zero third-party dependencies (Python 3.11+ stdlib only). Models two deterministic
sovereign-AI enforcement gates:
  1. L7 Policy Proxy: enforces TLS 1.3 hybrid post-quantum key exchange
     (X25519MLKEM768) and strips unpinned global search/retrieval tools before
     inference payloads reach europe-west1 / europe-west4.
  2. External HSM KAJ Gate: evaluates Cloud KMS External Key Manager (EKM)
     unwrap requests against EU region locks, AMD SEV-SNP hardware attestation,
     strict Key Access Justification (KAJ) allowlists, and fail-closed HSM
     reachability — returning an HMAC-SHA256 signed receipt or deterministic veto.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import hmac
import http.server
import json
import secrets
import statistics
import sys
import threading
import time
import urllib.request
from dataclasses import dataclass, field
from typing import Any

ALLOWED_EU_REGIONS: frozenset[str] = frozenset({"europe-west1", "europe-west4"})
ALLOWED_PQC_GROUPS: frozenset[str] = frozenset({"X25519MLKEM768", "MLKEM768"})
DEFAULT_ALLOWED_KAJ_REASONS: frozenset[str] = frozenset(
    {
        "CUSTOMER_INITIATED_ACCESS",
        "CUSTOMER_AUTHORIZED_WORKFLOW_SERVICING",
    }
)
UNPINNED_TOOL_KEYS: frozenset[str] = frozenset(
    {
        "google_search",
        "google_search_retrieval",
        "dynamic_retrieval",
        "web_search",
    }
)


def _canonical_sha256(payload: Any) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


@dataclass
class L7ProxyDecision:
    allowed: bool
    reason: str
    sanitized_payload: dict[str, Any] | None
    stripped_tools: list[str]
    retained_tools: list[str]
    request_sha256: str


def enforce_l7_pqc_and_grounding(
    payload: dict[str, Any],
    *,
    tls_version: str = "TLSv1.3",
    key_exchange: str = "X25519MLKEM768",
    require_pqc: bool = True,
    allowed_regions: frozenset[str] = ALLOWED_EU_REGIONS,
) -> L7ProxyDecision:
    """Reject non-PQC envelopes and deterministically strip unpinned grounding tools."""
    req_digest = _canonical_sha256(payload)
    if tls_version != "TLSv1.3":
        return L7ProxyDecision(
            allowed=False,
            reason="VETO_TLS_VERSION_DOWNGRADE",
            sanitized_payload=None,
            stripped_tools=[],
            retained_tools=[],
            request_sha256=req_digest,
        )
    if require_pqc and key_exchange not in ALLOWED_PQC_GROUPS:
        return L7ProxyDecision(
            allowed=False,
            reason="VETO_PQC_ENVELOPE_REQUIRED",
            sanitized_payload=None,
            stripped_tools=[],
            retained_tools=[],
            request_sha256=req_digest,
        )

    target_region = str(payload.get("region", "")).strip()
    if target_region not in allowed_regions:
        return L7ProxyDecision(
            allowed=False,
            reason="VETO_REGION_OUT_OF_EU_PERIMETER",
            sanitized_payload=None,
            stripped_tools=[],
            retained_tools=[],
            request_sha256=req_digest,
        )

    cleaned = copy.deepcopy(payload)
    stripped: list[str] = []
    retained: list[str] = []
    clean_tools: list[dict[str, Any]] = []

    for tool in cleaned.get("tools", []):
        if not isinstance(tool, dict):
            stripped.append("<malformed_tool>")
            continue
        unpinned_hits = [k for k in UNPINNED_TOOL_KEYS if k in tool]
        if unpinned_hits:
            stripped.extend(unpinned_hits)
            continue
        tool_name = str(tool.get("name", "unnamed_tool"))
        tool_region = str(tool.get("region", "")).strip()
        if not tool.get("eu_pinned", False) or tool_region not in allowed_regions:
            stripped.append(tool_name)
            continue
        retained.append(tool_name)
        clean_tools.append(tool)

    cleaned["tools"] = clean_tools
    return L7ProxyDecision(
        allowed=True,
        reason="ALLOW_SANITIZED_EU_ENVELOPE",
        sanitized_payload=cleaned,
        stripped_tools=stripped,
        retained_tools=retained,
        request_sha256=_canonical_sha256(cleaned),
    )


@dataclass
class BrusselsHsmVetoGate:
    """Fail-closed external HSM simulator enforcing KAJ codes + SEV-SNP attestation."""

    hsm_signing_key: bytes = field(default_factory=lambda: secrets.token_bytes(32))
    allowed_kaj_reasons: frozenset[str] = DEFAULT_ALLOWED_KAJ_REASONS
    allowed_regions: frozenset[str] = ALLOWED_EU_REGIONS
    hsm_reachable: bool = True

    def _sign_receipt(self, record: dict[str, Any]) -> str:
        body = json.dumps(record, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hmac.new(self.hsm_signing_key, body, hashlib.sha256).hexdigest()

    def evaluate_unwrap(self, request: dict[str, Any]) -> dict[str, Any]:
        """Return signed ALLOW + wrapped DEK handle, or deterministic fail-closed VETO."""
        key_uri = str(request.get("key_uri", ""))
        region = str(request.get("region", ""))
        kaj_reason = str(request.get("access_reason", ""))
        attestation = request.get("attestation") or {}

        def _finish(allow: bool, code: str, dek_handle: str | None = None) -> dict[str, Any]:
            rec: dict[str, Any] = {
                "decision": "ALLOW" if allow else "VETO",
                "code": code,
                "key_uri": key_uri,
                "region": region,
                "access_reason": kaj_reason or "MISSING",
                "hsm_reachable": self.hsm_reachable,
            }
            if dek_handle is not None:
                rec["dek_handle"] = dek_handle
            rec["receipt_hmac_sha256"] = self._sign_receipt(rec)
            return rec

        # 1. Fail closed on external HSM link loss — never fall back to cached keys.
        if not self.hsm_reachable:
            return _finish(False, "VETO_HSM_UNREACHABLE_FAIL_CLOSED")

        # 2. Enforce EU region residency lock.
        if region not in self.allowed_regions:
            return _finish(False, "VETO_REGION_OUT_OF_EU_PERIMETER")

        # 3. Verify AMD SEV-SNP Confidential GKE hardware attestation before key release.
        if (
            attestation.get("confidential_type") != "SEV_SNP"
            or attestation.get("measurement_verified") is not True
            or attestation.get("nonce_fresh") is not True
        ):
            return _finish(False, "VETO_ATTESTATION_FAILED")

        # 4. Enforce strict Key Access Justifications (KAJ) allowlist.
        if kaj_reason not in self.allowed_kaj_reasons:
            return _finish(False, "VETO_KAJ_POLICY_DENIED")

        dek_handle = "dek_ew1_" + hashlib.sha256(
            f"{key_uri}:{region}:{attestation.get('measurement_digest', '')}".encode("utf-8")
        ).hexdigest()[:16]
        return _finish(True, "ALLOW_DEK_UNWRAPPED", dek_handle=dek_handle)


def _sample_valid_payload() -> dict[str, Any]:
    return {
        "project": "cymbal-public-treasury",
        "region": "europe-west1",
        "model": "gemini-4-neon",
        "prompt": "Summarize EU procurement ledger anomalies for Q4.",
        "tools": [
            {"google_search": {"mode": "dynamic"}},
            {"name": "global_news_webhook", "eu_pinned": False, "region": "us-central1"},
            {"name": "eu_treasury_rag", "eu_pinned": True, "region": "europe-west1"},
        ],
    }


def _sample_valid_ekm_request() -> dict[str, Any]:
    return {
        "key_uri": "https://hsm.brussels.cymbal.example/v1/keys/treasury-ai-dek-01",
        "region": "europe-west1",
        "access_reason": "CUSTOMER_INITIATED_ACCESS",
        "attestation": {
            "confidential_type": "SEV_SNP",
            "measurement_verified": True,
            "nonce_fresh": True,
            "measurement_digest": "9f86d081884c7d659a2feaa0c55ad015",
        },
    }


def run_self_tests() -> dict[str, Any]:
    gate = BrusselsHsmVetoGate()
    results: list[tuple[str, bool]] = []

    d1 = enforce_l7_pqc_and_grounding(_sample_valid_payload())
    results.append(
        (
            "l7_strips_unpinned_grounding_keeps_eu_rag",
            d1.allowed
            and d1.stripped_tools == ["google_search", "global_news_webhook"]
            and d1.retained_tools == ["eu_treasury_rag"],
        )
    )

    d2 = enforce_l7_pqc_and_grounding(_sample_valid_payload(), key_exchange="X25519")
    results.append(("l7_veto_pqc_downgrade", (not d2.allowed) and d2.reason == "VETO_PQC_ENVELOPE_REQUIRED"))

    d3 = enforce_l7_pqc_and_grounding(_sample_valid_payload(), tls_version="TLSv1.2")
    results.append(("l7_veto_tls12_downgrade", (not d3.allowed) and d3.reason == "VETO_TLS_VERSION_DOWNGRADE"))

    r4 = gate.evaluate_unwrap(_sample_valid_ekm_request())
    results.append(("ekm_allow_valid_eu_sev_snp_kaj", r4["decision"] == "ALLOW" and "dek_handle" in r4))

    req5 = _sample_valid_ekm_request()
    req5["access_reason"] = "THIRD_PARTY_DATA_REQUEST"
    r5 = gate.evaluate_unwrap(req5)
    results.append(("ekm_veto_third_party_request", r5["decision"] == "VETO" and r5["code"] == "VETO_KAJ_POLICY_DENIED"))

    req6 = _sample_valid_ekm_request()
    req6["access_reason"] = "GOOGLE_INITIATED_REVIEW"
    r6 = gate.evaluate_unwrap(req6)
    results.append(("ekm_veto_provider_review", r6["decision"] == "VETO" and r6["code"] == "VETO_KAJ_POLICY_DENIED"))

    req7 = _sample_valid_ekm_request()
    req7["region"] = "us-central1"
    r7 = gate.evaluate_unwrap(req7)
    results.append(("ekm_veto_non_eu_region", r7["decision"] == "VETO" and r7["code"] == "VETO_REGION_OUT_OF_EU_PERIMETER"))

    req8 = _sample_valid_ekm_request()
    req8["attestation"]["measurement_verified"] = False
    r8 = gate.evaluate_unwrap(req8)
    results.append(("ekm_veto_bad_sev_snp_attestation", r8["decision"] == "VETO" and r8["code"] == "VETO_ATTESTATION_FAILED"))

    offline_gate = BrusselsHsmVetoGate(hsm_reachable=False)
    r9 = offline_gate.evaluate_unwrap(_sample_valid_ekm_request())
    results.append(
        (
            "ekm_fail_closed_hsm_unreachable",
            r9["decision"] == "VETO"
            and r9["code"] == "VETO_HSM_UNREACHABLE_FAIL_CLOSED"
            and "dek_handle" not in r9,
        )
    )

    passed = sum(1 for _, ok in results if ok)
    return {
        "passed": passed,
        "total": len(results),
        "all_passed": passed == len(results),
        "cases": [{"name": n, "ok": ok} for n, ok in results],
    }


def _percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round((pct / 100.0) * (len(ordered) - 1)))))
    return round(ordered[idx], 4)


def run_benchmarks(in_process_trials: int = 100, loopback_trials: int = 30) -> dict[str, Any]:
    gate = BrusselsHsmVetoGate()
    payload = _sample_valid_payload()
    ekm_req = _sample_valid_ekm_request()

    for _ in range(10):
        enforce_l7_pqc_and_grounding(payload)
        gate.evaluate_unwrap(ekm_req)

    l7_ms: list[float] = []
    kaj_ms: list[float] = []
    combined_ms: list[float] = []

    for _ in range(in_process_trials):
        t0 = time.perf_counter()
        d = enforce_l7_pqc_and_grounding(payload)
        t1 = time.perf_counter()
        r = gate.evaluate_unwrap(ekm_req)
        t2 = time.perf_counter()
        assert d.allowed and r["decision"] == "ALLOW"
        l7_ms.append((t1 - t0) * 1000.0)
        kaj_ms.append((t2 - t1) * 1000.0)
        combined_ms.append((t2 - t0) * 1000.0)

    class _Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            req_body = json.loads(self.rfile.read(length).decode("utf-8"))
            resp = gate.evaluate_unwrap(req_body)
            wire = json.dumps(resp).encode("utf-8")
            self.send_response(200 if resp["decision"] == "ALLOW" else 403)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(wire)))
            self.end_headers()
            self.wfile.write(wire)

        def log_message(self, fmt: str, *args: Any) -> None:
            return

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    loopback_ms: list[float] = []
    body_bytes = json.dumps(ekm_req).encode("utf-8")
    url = f"http://127.0.0.1:{port}/v1/unwrap"
    try:
        for _ in range(3):
            req = urllib.request.Request(url, data=body_bytes, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=2.0) as resp:
                resp.read()

        for _ in range(loopback_trials):
            t0 = time.perf_counter()
            req = urllib.request.Request(url, data=body_bytes, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=2.0) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                assert data["decision"] == "ALLOW"
            loopback_ms.append((time.perf_counter() - t0) * 1000.0)
    finally:
        server.shutdown()
        server.server_close()

    return {
        "python_version": sys.version.split()[0],
        "in_process_trials": in_process_trials,
        "loopback_http_trials": loopback_trials,
        "l7_grounding_stripper_ms": {
            "p50": _percentile(l7_ms, 50),
            "p95": _percentile(l7_ms, 95),
            "p99": _percentile(l7_ms, 99),
            "mean": round(statistics.fmean(l7_ms), 4),
        },
        "kaj_hsm_policy_gate_ms": {
            "p50": _percentile(kaj_ms, 50),
            "p95": _percentile(kaj_ms, 95),
            "p99": _percentile(kaj_ms, 99),
            "mean": round(statistics.fmean(kaj_ms), 4),
        },
        "combined_in_process_ms": {
            "p50": _percentile(combined_ms, 50),
            "p95": _percentile(combined_ms, 95),
            "p99": _percentile(combined_ms, 99),
        },
        "loopback_http_ekm_framing_ms": {
            "p50": _percentile(loopback_ms, 50),
            "p95": _percentile(loopback_ms, 95),
            "p99": _percentile(loopback_ms, 99),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="EU Sovereign AI L7 + EKM/KAJ Veto Simulator")
    parser.add_argument("--test", action="store_true", help="Run 9 deterministic policy & fail-closed tests")
    parser.add_argument("--benchmark", action="store_true", help="Run local latency benchmarks (n>=20)")
    parser.add_argument("--trials", type=int, default=100, help="In-process benchmark trials (default: 100)")
    parser.add_argument("--loopback-trials", type=int, default=30, help="Loopback HTTP trials (default: 30)")
    args = parser.parse_args()

    out: dict[str, Any] = {}
    if args.test or not args.benchmark:
        out["tests"] = run_self_tests()
    if args.benchmark:
        out["benchmarks"] = run_benchmarks(args.trials, args.loopback_trials)
    print(json.dumps(out, indent=2))
    return 0 if out.get("tests", {}).get("all_passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())

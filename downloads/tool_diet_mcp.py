#!/usr/bin/env python3
"""tool_diet_mcp.py: progressive-disclosure MCP proxy (2 meta-tools, 0 deps).

Exposes discover_tools + call_scoped_tool over MCP JSON-RPC 2.0 stdio,
unlocking upstream schemas on demand and failing closed on unscoped calls.

CLI modes (Python 3.11+ stdlib only, zero pip install):
  python3 tool_diet_mcp.py --self-test               # 9/9 checks (exit 0)
  python3 tool_diet_mcp.py --benchmark               # synthetic 60-tool catalog + latency
  python3 tool_diet_mcp.py --demo "replay payment"   # discover + scoped call demo
  python3 tool_diet_mcp.py --catalog tools.json      # audit your own tools/list export
  python3 tool_diet_mcp.py --stdio [--catalog tools.json] [--upstream-cmd "..."]

Honesty boundaries:
  1. Turn-0 shrinkage % is a property of catalog schema verbosity and the
     ceil(utf8_bytes / 3.8) estimator, NOT a fixed constant of the proxy.
  2. Turn-0 shrinkage != total savings (discovery adds 1 turn and unlocked
     schemas enter active context; <= 5 tools should skip the proxy).
  3. Built-in recall checks use hand-written intents matching known tool verbs;
     evaluate vague or held-out intents on your real catalog.
  4. Without --upstream-cmd, call_scoped_tool returns a labelled echo stub;
     local scoping prevents accidental mis-calls, not malicious authorization bypass.
"""

from __future__ import annotations

import json
import math
import re
import shlex
import statistics
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any, Callable

TOKEN_RE = re.compile(r"[a-z0-9]+")

META_TOOLS: list[dict[str, Any]] = [
    {
        "name": "discover_tools",
        "description": (
            "Search the upstream tool catalog by task intent and return full JSON "
            "schemas for only the top matching tools (default 3, max 5)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "intent": {"type": "string", "description": "Short verb-led description of what you need."},
                "limit": {"type": "integer", "default": 3, "minimum": 1, "maximum": 5},
            },
            "required": ["intent"],
        },
    },
    {
        "name": "call_scoped_tool",
        "description": (
            "Invoke an upstream tool previously returned by discover_tools. "
            "Rejects unscoped tools or missing required arguments before dispatch."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Exact tool name returned by discover_tools."},
                "arguments": {"type": "object", "description": "Arguments matching that tool's inputSchema."},
            },
            "required": ["name", "arguments"],
        },
    },
]


def build_synthetic_catalog(count: int = 60) -> list[dict[str, Any]]:
    """Deterministic 60-tool synthetic enterprise catalog (payments, Cloud Run, GitHub, BigQuery, SRE, security)."""
    domains: list[tuple[str, list[tuple[str, str, list[str], list[str]]]]] = [
        ("payments", [
            ("replay_failed_payment_webhook", "Replay a failed payment webhook event by idempotency key in europe-west1.", ["event_id", "reason"], ["payments", "webhook", "replay"]),
            ("refund_charge", "Issue a full or partial refund for a settled customer charge with audit reason.", ["charge_id", "amount_cents", "reason"], ["payments", "refund", "billing"]),
            ("get_charge_status", "Fetch settlement status, currency, and ledger journal entry for a charge.", ["charge_id"], ["payments", "status", "ledger"]),
            ("list_failed_webhooks", "List dead-lettered payment webhooks over a lookback window.", ["since_iso"], ["payments", "webhook", "dlq"]),
            ("verify_webhook_signature", "Validate HMAC-SHA256 signature and timestamp skew on a payment webhook payload.", ["payload", "signature"], ["payments", "webhook", "hmac"]),
            ("reconcile_daily_payout", "Compare processor settlement batch totals against internal ledger rows.", ["payout_date"], ["payments", "reconcile", "finance"]),
            ("pause_merchant_payouts", "Temporarily hold outbound payouts for a merchant under fraud review.", ["merchant_id", "ticket_id"], ["payments", "risk", "payout"]),
            ("get_invoice_pdf_url", "Generate a signed short-lived download URL for a customer VAT invoice.", ["invoice_id"], ["payments", "invoice", "vat"]),
            ("create_credit_note", "Create a Belgian VAT-compliant credit note linked to an existing invoice.", ["invoice_id", "reason"], ["payments", "vat", "credit"]),
            ("inspect_idempotency_key", "Inspect stored response and lock state for a payment idempotency key.", ["idempotency_key"], ["payments", "idempotency"]),
        ]),
        ("cloudrun", [
            ("get_cloudrun_revision", "Describe an internal Cloud Run revision, ingress policy, and VPC connector.", ["service", "region"], ["cloudrun", "gcp", "revision"]),
            ("rollback_cloudrun_traffic", "Shift 100% Cloud Run traffic back to a previously verified stable revision.", ["service", "revision", "region"], ["cloudrun", "rollback", "deploy"]),
            ("tail_cloudrun_errors", "Fetch recent HTTP 5xx and container crash logs for a Cloud Run service.", ["service", "minutes"], ["cloudrun", "logs", "errors"]),
            ("diff_cloudrun_env_bindings", "Diff non-secret env vars and Secret Manager bindings between two revisions.", ["service", "rev_a", "rev_b"], ["cloudrun", "diff", "config"]),
            ("list_cloudrun_services", "List Cloud Run services and active serving revisions in a GCP region.", ["project", "region"], ["cloudrun", "inventory"]),
            ("check_cloudrun_iam_policy", "Verify no allUsers invoker binding exists on an internal Cloud Run service.", ["service", "region"], ["cloudrun", "iam", "security"]),
            ("inspect_vpc_egress", "Audit VPC egress mode and Serverless VPC Access connector on a service.", ["service", "region"], ["cloudrun", "vpc", "egress"]),
            ("update_cloudrun_min_instances", "Adjust warm min-instances floor for a latency-sensitive Cloud Run service.", ["service", "min_instances"], ["cloudrun", "scaling"]),
            ("fetch_cloudrun_cold_starts", "Query p50/p95 cold-start latency histogram for a Cloud Run service.", ["service", "hours"], ["cloudrun", "latency"]),
            ("validate_cloudrun_probes", "Inspect startup and liveness probe thresholds on a Cloud Run manifest.", ["service"], ["cloudrun", "health"]),
        ]),
        ("github", [
            ("list_open_pull_requests", "List open pull requests filtered by label, author, or base branch.", ["repo"], ["github", "pr", "git"]),
            ("get_pr_diff_stats", "Fetch changed files, line counts, and mergeable status for a pull request.", ["repo", "pr_number"], ["github", "pr", "diff"]),
            ("fetch_pr_ci_checks", "Inspect GitHub Actions and Cloud Build check-run statuses on a PR commit.", ["repo", "ref"], ["github", "ci", "checks"]),
            ("post_pr_review_comment", "Post an inline review comment anchored to a file and diff line.", ["repo", "pr_number", "body"], ["github", "review", "comment"]),
            ("list_repo_workflow_runs", "List recent workflow executions and failure conclusions for a repository.", ["repo"], ["github", "actions", "ci"]),
            ("get_commit_provenance", "Fetch signed commit verification status and author metadata for a SHA.", ["repo", "sha"], ["github", "commit", "provenance"]),
            ("check_branch_protection", "Audit required reviews, status checks, and force-push rules on main.", ["repo", "branch"], ["github", "branch", "security"]),
            ("search_repo_issues", "Search open issues by keyword, label, or assignee in a repository.", ["repo", "query"], ["github", "issues"]),
            ("create_release_draft", "Draft a release note entry summarizing merged PRs since the last tag.", ["repo", "tag"], ["github", "release"]),
            ("diff_two_commits", "Compare file paths and commit summaries between two Git references.", ["repo", "base", "head"], ["github", "git", "diff"]),
        ]),
        ("bigquery", [
            ("dry_run_bigquery_sql", "Estimate scanned bytes and cost of a BigQuery Standard SQL query without executing.", ["project", "sql"], ["bigquery", "sql", "finops"]),
            ("query_billing_anomalies", "Detect daily GCP spend spikes exceeding threshold by project and SKU.", ["billing_table", "days"], ["bigquery", "billing", "finops"]),
            ("inspect_bq_table_schema", "Return column names, types, partitioning, and clustering for a BigQuery table.", ["table_id"], ["bigquery", "schema"]),
            ("list_stale_bq_tables", "Identify BigQuery tables untouched for over 90 days for lifecycle cleanup.", ["dataset"], ["bigquery", "finops", "cleanup"]),
            ("check_slot_utilization", "Inspect BigQuery reservation slot utilization and queued jobs over time.", ["project", "hours"], ["bigquery", "slots", "perf"]),
            ("audit_bq_dataset_acls", "Check BigQuery dataset IAM bindings for broad public or cross-org grants.", ["dataset"], ["bigquery", "iam", "security"]),
            ("preview_bq_partition_skew", "Check row counts and bytes across recent date partitions to spot skew.", ["table_id", "days"], ["bigquery", "partitions"]),
            ("export_bq_query_csv", "Export a bounded BigQuery result set to a regional EU GCS bucket as CSV.", ["sql", "gcs_uri"], ["bigquery", "export", "csv"]),
            ("check_materialized_view_lag", "Measure staleness and last refresh time for a BigQuery materialized view.", ["view_id"], ["bigquery", "freshness"]),
            ("list_expensive_bq_jobs", "Rank the top 20 BigQuery jobs by bytes billed over the last 24 hours.", ["project"], ["bigquery", "finops", "jobs"]),
        ]),
        ("observability", [
            ("query_otel_trace_spans", "Fetch OpenTelemetry span waterfall and error codes for a W3C trace ID.", ["trace_id"], ["otel", "trace", "latency"]),
            ("get_slo_burn_rate", "Compute 1h and 6h error-budget burn rates for a production SLO.", ["slo_id"], ["sre", "slo", "alerts"]),
            ("list_firing_alerts", "List currently open Cloud Monitoring alert incidents by severity.", ["project"], ["monitoring", "alerts", "sre"]),
            ("fetch_promql_range", "Evaluate a PromQL range query against Cloud Monitoring Managed Prometheus.", ["project", "query"], ["promql", "metrics", "sre"]),
            ("correlate_deploy_latency", "Compare p95 latency 30m before and after a Cloud Run or GKE rollout.", ["service", "deploy_iso"], ["sre", "latency", "deploy"]),
            ("inspect_uptime_checks", "Return global probe status and TLS expiry days for configured uptime checks.", ["project"], ["uptime", "tls", "sre"]),
            ("tail_audit_logs", "Filter Cloud Audit Logs for Admin Activity or Data Access denials.", ["project", "filter"], ["audit", "logs", "security"]),
            ("summarize_incident_timeline", "Compile alert transitions and annotated events for an active incident.", ["incident_id"], ["sre", "incident"]),
            ("check_error_reporting_groups", "Fetch top grouped application stack traces over the last 6 hours.", ["project"], ["errors", "sre", "logs"]),
            ("verify_log_sink_health", "Confirm Cloud Logging export sinks have zero permission or quota errors.", ["project"], ["logging", "sinks"]),
        ]),
        ("security", [
            ("verify_kms_ekm_status", "Check Cloud KMS External Key Manager connection health and KAJ policy.", ["key_ring", "region"], ["kms", "ekm", "sovereignty"]),
            ("check_vpc_sc_violations", "Query recent VPC Service Controls perimeter dry-run and enforced denials.", ["perimeter", "hours"], ["vpc-sc", "security", "perimeter"]),
            ("inspect_model_armor_floor", "Inspect active Model Armor prompt-injection and DLP floor templates.", ["project", "location"], ["model-armor", "ai-security"]),
            ("audit_secret_rotation", "Flag Secret Manager versions older than the 90-day rotation policy.", ["project", "max_age_days"], ["secrets", "rotation", "security"]),
            ("scan_container_cves", "Return CRITICAL and HIGH vulnerabilities from Artifact Registry analysis.", ["image_uri"], ["cve", "containers", "security"]),
            ("check_org_policy_residency", "Verify gcp.resourceLocations restricts deployments strictly to EU regions.", ["project"], ["org-policy", "eu", "sovereignty"]),
            ("list_service_account_keys", "Find user-managed JSON service account keys violating keyless WIF policy.", ["project"], ["iam", "wif", "security"]),
            ("verify_slsa_attestation", "Validate Binary Authorization SLSA provenance attestation on a digest.", ["image_digest"], ["slsa", "supply-chain"]),
            ("inspect_iap_bindings", "List principals holding roles/iap.httpsResourceAccessor on a backend.", ["backend_service"], ["iap", "zero-trust"]),
            ("check_ssl_policy_pqc", "Verify Cloud Load Balancer SSL policy enforces TLS 1.3 and modern ciphers.", ["ssl_policy"], ["tls", "pqc", "security"]),
        ]),
    ]
    out: list[dict[str, Any]] = []
    for domain, items in domains:
        for name, desc, req_args, tags in items:
            props = {arg: {"type": "string", "description": f"Input parameter `{arg}` for {name}."} for arg in req_args}
            out.append({
                "name": name,
                "description": desc,
                "tags": tags + [domain],
                "inputSchema": {"type": "object", "properties": props, "required": req_args},
            })
    return out[:count]


def _tok(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def utf8_json_bytes(obj: Any) -> int:
    return len(json.dumps(obj, separators=(",", ":"), sort_keys=True).encode("utf-8"))


def estimate_tokens(obj: Any) -> int:
    return max(1, math.ceil(utf8_json_bytes(obj) / 3.8))


class UpstreamMCPClient:
    """Minimal line-delimited JSON-RPC 2.0 stdio bridge to a real upstream MCP server."""

    def __init__(self, cmd: str) -> None:
        self._proc = subprocess.Popen(
            shlex.split(cmd),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        self._id = 0
        self._rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "tool-diet-mcp", "version": "0.2.0"}})

    def _rpc(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        assert self._proc.stdin and self._proc.stdout
        self._id += 1
        self._proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params}) + "\n")
        self._proc.stdin.flush()
        line = self._proc.stdout.readline()
        if not line:
            raise RuntimeError("Upstream MCP server closed stdout unexpectedly")
        return json.loads(line)

    def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        resp = self._rpc("tools/call", {"name": name, "arguments": arguments})
        if "error" in resp:
            return {"ok": False, "upstream_error": resp["error"]}
        return {"ok": True, "upstream_result": resp.get("result")}


class ToolDietProxy:
    def __init__(
        self,
        catalog: list[dict[str, Any]],
        dispatcher: Callable[[str, dict[str, Any]], dict[str, Any]] | None = None,
    ) -> None:
        self.catalog = {t["name"]: t for t in catalog}
        self.dispatcher = dispatcher or (
            lambda n, a: {"stub": True, "note": "echo stub (pass --upstream-cmd for live dispatch)", "dispatched": n, "arguments": a}
        )
        self.scoped: set[str] = set()
        self._docs: dict[str, Counter[str]] = {}
        df: Counter[str] = Counter()
        for name, spec in self.catalog.items():
            toks = _tok(name.replace("_", " ")) * 3 + _tok(" ".join(spec.get("tags", []))) * 2
            toks += _tok(spec.get("description", "")) + _tok(
                " ".join(spec.get("inputSchema", {}).get("properties", {}).keys())
            )
            self._docs[name] = Counter(toks)
            for term in self._docs[name]:
                df[term] += 1
        n = max(1, len(self.catalog))
        self._idf = {t: math.log((n + 1) / (f + 0.5)) + 1.0 for t, f in df.items()}

    def discover_tools(self, intent: str, limit: int = 3) -> dict[str, Any]:
        k, q = max(1, min(int(limit), 5)), _tok(intent)
        scored = [
            (sum((1.0 + math.log(c[t])) * self._idf.get(t, 0.0) for t in q if t in c), name)
            for name, c in self._docs.items()
        ]
        hits = [name for score, name in sorted(scored, key=lambda x: (-x[0], x[1]))[:k] if score > 0]
        self.scoped.update(hits)
        return {
            "intent": intent,
            "catalog_size": len(self.catalog),
            "tools": [self.catalog[h] for h in hits],
        }

    def call_scoped_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if name not in self.catalog:
            return {"ok": False, "error": "UNKNOWN_TOOL"}
        if name not in self.scoped:
            return {"ok": False, "error": "TOOL_NOT_DISCOVERED"}
        req = self.catalog[name].get("inputSchema", {}).get("required", [])
        missing = [k for k in req if k not in arguments]
        if missing:
            return {"ok": False, "error": "MISSING_REQUIRED_ARGS", "missing": missing}
        return {"ok": True, "tool": name, "result": self.dispatcher(name, arguments)}


def audit_schema_tax(catalog: list[dict[str, Any]], turns: int = 10, k: int = 3) -> dict[str, Any]:
    flat_b, diet_b = utf8_json_bytes(catalog), utf8_json_bytes(META_TOOLS)
    flat_t0, diet_t0 = estimate_tokens(catalog), estimate_tokens(META_TOOLS)
    loaded = estimate_tokens(catalog[: min(k, len(catalog))])
    flat_m, diet_m = flat_t0 * turns, diet_t0 * turns + loaded * max(1, turns - 1)
    return {
        "tool_count": len(catalog),
        "avg_bytes_per_tool": round(flat_b / max(1, len(catalog)), 1),
        "token_estimator": "ceil(utf8_bytes / 3.8)",
        "flat_turn0_bytes": flat_b,
        "meta_turn0_bytes": diet_b,
        "flat_turn0_tokens": flat_t0,
        "diet_turn0_tokens": diet_t0,
        "turn0_reduction_pct": round((1 - diet_b / flat_b) * 100, 1) if flat_b else 0.0,
        "cumulative_10turn_uncached_reduction_pct": round((1 - diet_m / flat_m) * 100, 1) if flat_m else 0.0,
        "recommendation": "SKIP_PROXY_LOAD_DIRECTLY" if len(catalog) <= 5 else "USE_TOOL_DIET_PROXY",
        "honesty_note": "Turn-0 % depends on catalog schema verbosity and bytes/3.8 estimator; discovery adds 1 turn and unlocked schemas enter active context.",
    }


def run_benchmark(catalog: list[dict[str, Any]] | None = None, trials: int = 25) -> dict[str, Any]:
    cat = catalog or build_synthetic_catalog(60)
    audit = audit_schema_tax(cat)
    intents = [
        ("replay failed payment webhook", "replay_failed_payment_webhook"),
        ("issue partial refund for customer charge", "refund_charge"),
        ("rollback cloud run traffic to stable revision", "rollback_cloudrun_traffic"),
        ("check github pull request ci checks", "fetch_pr_ci_checks"),
        ("dry run bigquery sql cost estimate", "dry_run_bigquery_sql"),
        ("query opentelemetry trace span waterfall", "query_otel_trace_spans"),
        ("verify cloud kms ekm connection status", "verify_kms_ekm_status"),
        ("audit secret manager rotation age", "audit_secret_rotation"),
        ("find user managed service account keys", "list_service_account_keys"),
        ("inspect model armor prompt injection floor", "inspect_model_armor_floor"),
    ]
    proxy = ToolDietProxy(cat)
    top1 = top3 = 0
    for q, expected in intents:
        names = [t["name"] for t in proxy.discover_tools(q, limit=3)["tools"]]
        if names and names[0] == expected:
            top1 += 1
        if expected in names:
            top3 += 1
    lat_ms: list[float] = []
    for i in range(trials):
        t0 = time.perf_counter()
        p = ToolDietProxy(cat)
        p.discover_tools(intents[i % len(intents)][0], limit=3)
        lat_ms.append((time.perf_counter() - t0) * 1000.0)
    lat_ms.sort()
    p50 = statistics.median(lat_ms)
    p95 = lat_ms[min(len(lat_ms) - 1, int(math.ceil(0.95 * len(lat_ms))) - 1)]
    return {
        "catalog_source": "custom" if catalog is not None else "synthetic_60_tool_catalog",
        "audit": audit,
        "recall_hand_written_intents": {"top1": f"{top1}/{len(intents)}", "top3": f"{top3}/{len(intents)}", "caveat": "hand-written intents matching tool vocabulary (easy set)"},
        "discover_incl_index_ms": {"trials": trials, "p50": round(p50, 2), "p95": round(p95, 2), "max": round(max(lat_ms), 2)},
    }


def run_self_test() -> int:
    cat = build_synthetic_catalog(60)
    proxy = ToolDietProxy(cat)
    checks: dict[str, bool] = {}

    checks["01_catalog_has_60_unique_tools"] = len(cat) == 60 and len(proxy.catalog) == 60
    checks["02_meta_tools_strictly_2"] = [t["name"] for t in META_TOOLS] == ["discover_tools", "call_scoped_tool"]
    r_unscoped = proxy.call_scoped_tool("refund_charge", {"charge_id": "ch_1", "amount_cents": "100", "reason": "dup"})
    checks["03_unscoped_tool_fails_closed"] = (not r_unscoped["ok"]) and r_unscoped["error"] == "TOOL_NOT_DISCOVERED"
    r_unknown = proxy.call_scoped_tool("nonexistent_tool", {})
    checks["04_unknown_tool_fails_closed"] = (not r_unknown["ok"]) and r_unknown["error"] == "UNKNOWN_TOOL"
    disc = proxy.discover_tools("issue refund for settled charge", limit=3)
    checks["05_discover_unlocks_refund_charge"] = "refund_charge" in [t["name"] for t in disc["tools"]] and "refund_charge" in proxy.scoped
    r_missing = proxy.call_scoped_tool("refund_charge", {"charge_id": "ch_1"})
    checks["06_missing_required_args_fails_closed"] = (not r_missing["ok"]) and r_missing["error"] == "MISSING_REQUIRED_ARGS" and set(r_missing["missing"]) == {"amount_cents", "reason"}
    r_ok = proxy.call_scoped_tool("refund_charge", {"charge_id": "ch_1", "amount_cents": "100", "reason": "dup"})
    checks["07_scoped_valid_call_dispatches_labelled_stub"] = r_ok["ok"] and r_ok["result"].get("stub") is True
    small_audit = audit_schema_tax(cat[:3])
    checks["08_small_catalog_recommends_skip_proxy"] = small_audit["recommendation"] == "SKIP_PROXY_LOAD_DIRECTLY"
    large_audit = audit_schema_tax(cat)
    checks["09_large_catalog_recommends_proxy_and_shrinks_turn0"] = large_audit["recommendation"] == "USE_TOOL_DIET_PROXY" and large_audit["turn0_reduction_pct"] > 90.0

    passed = sum(1 for ok in checks.values() if ok)
    print(json.dumps({"passed": passed, "total": len(checks), "checks": checks}, indent=2))
    return 0 if passed == len(checks) else 1


def serve_stdio(proxy: ToolDietProxy) -> None:
    for raw in sys.stdin:
        if not raw.strip():
            continue
        req = json.loads(raw)
        m, rid = req.get("method"), req.get("id")
        if m == "notifications/initialized":
            continue
        if m == "initialize":
            res: dict[str, Any] = {
                "protocolVersion": "2025-03-26",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "tool-diet-mcp", "version": "0.2.0"},
            }
        elif m == "tools/list":
            res = {"tools": META_TOOLS}
        elif m == "tools/call":
            p = req.get("params") or {}
            a = p.get("arguments") or {}
            if p.get("name") == "discover_tools":
                out = proxy.discover_tools(a.get("intent", ""), int(a.get("limit") or 3))
            elif p.get("name") == "call_scoped_tool":
                out = proxy.call_scoped_tool(str(a.get("name", "")), dict(a.get("arguments") or {}))
            else:
                out = {"ok": False, "error": "UNKNOWN_META_TOOL", "detail": str(p.get("name"))}
            res = {"content": [{"type": "text", "text": json.dumps(out, indent=2)}]}
        else:
            sys.stdout.write(
                json.dumps({"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Unsupported: {m}"}})
                + "\n"
            )
            sys.stdout.flush()
            continue
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": rid, "result": res}) + "\n")
        sys.stdout.flush()


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return run_self_test()
    custom_cat: list[dict[str, Any]] | None = None
    if "--catalog" in argv:
        idx = argv.index("--catalog") + 1
        raw = json.loads(Path(argv[idx]).read_text(encoding="utf-8"))
        custom_cat = raw["tools"] if isinstance(raw, dict) and "tools" in raw else list(raw)
    if "--benchmark" in argv:
        print(json.dumps(run_benchmark(custom_cat), indent=2))
        return 0
    if "--demo" in argv:
        idx = argv.index("--demo") + 1
        intent = argv[idx] if idx < len(argv) else "replay failed payment webhook"
        proxy = ToolDietProxy(custom_cat or build_synthetic_catalog(60))
        disc = proxy.discover_tools(intent, limit=3)
        print(json.dumps({"discover": disc, "scoped_tools": sorted(proxy.scoped)}, indent=2))
        return 0
    if "--stdio" in argv:
        dispatcher = None
        if "--upstream-cmd" in argv:
            ucmd = argv[argv.index("--upstream-cmd") + 1]
            client = UpstreamMCPClient(ucmd)
            dispatcher = client.call_tool
        serve_stdio(ToolDietProxy(custom_cat or build_synthetic_catalog(60), dispatcher=dispatcher))
        return 0
    if custom_cat is not None:
        print(json.dumps(audit_schema_tax(custom_cat), indent=2))
        return 0
    print(
        "Usage: tool_diet_mcp.py --self-test | --benchmark | --demo <intent> | "
        "--catalog <tools.json> [--audit] | --stdio [--catalog <tools.json>] [--upstream-cmd <cmd>]",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

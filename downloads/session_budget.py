#!/usr/bin/env python3
"""session_budget.py: OTel 5-span profiler, MCP 2026-07-28 & git worktree benchmark (0 deps).

Profiles remote coding agent sessions across five OpenTelemetry spans
(gke.schedule, git.worktree, mcp.init, model.ttft, test.verify), exports
OTLP/HTTP JSON compatible with OpenTelemetry Collector -> Cloud Trace
(open-telemetry/semantic-conventions-genai: `invoke_agent {gen_ai.agent.name}`),
manages a flocked single-tenant bare-mirror git worktree pool, and benchmarks:
  1. Full `git clone` vs. shallow clone vs. bare-mirror `git worktree` (n=15)
  2. Local `stdio` MCP subprocess startup vs. stateless MCP `2026-07-28`
     Streamable HTTP `server/discover` (n=15, zero `initialize` handshake)

SECURITY NOTE: `git worktree` shares `<mirror>/config`, `hooks/`, and `objects/`.
Use `WorktreePool` strictly within trusted single-tenant pools (never mount a
shared RW bare mirror across untrusted multi-tenant pods).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import fcntl
import http.server
import json
import math
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator

MCP_PROTOCOL_VERSION = "2026-07-28"
MCP_META_VERSION_KEY = "io.modelcontextprotocol/protocolVersion"
MCP_ERR_HEADER_MISMATCH = -32020

DEFAULT_BUDGET_MS: dict[str, float] = {
    "gke.schedule": 1500.0,
    "git.worktree": 500.0,
    "mcp.init": 400.0,
    "model.ttft": 1800.0,
    "test.verify": 12000.0,
}

SESSION_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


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


@dataclass
class SpanRecord:
    name: str
    trace_id: str
    span_id: str
    parent_span_id: str
    start_ns: int
    end_ns: int
    attributes: dict[str, Any] = field(default_factory=dict)
    status_code: int = 0  # OTel: 0 = UNSET, 1 = OK, 2 = ERROR
    status_message: str = ""

    @property
    def duration_ms(self) -> float:
        return (self.end_ns - self.start_ns) / 1_000_000.0

    def to_otlp(self) -> dict[str, Any]:
        attrs = []
        for k, v in self.attributes.items():
            if isinstance(v, bool):
                val = {"boolValue": v}
            elif isinstance(v, int):
                val = {"intValue": str(v)}
            elif isinstance(v, float):
                val = {"doubleValue": v}
            else:
                val = {"stringValue": str(v)}
            attrs.append({"key": k, "value": val})
        span: dict[str, Any] = {
            "traceId": self.trace_id,
            "spanId": self.span_id,
            "name": self.name,
            "kind": 1,  # SPAN_KIND_INTERNAL
            "startTimeUnixNano": str(self.start_ns),
            "endTimeUnixNano": str(self.end_ns),
            "attributes": attrs,
            "status": {"code": self.status_code},
        }
        if self.parent_span_id:
            span["parentSpanId"] = self.parent_span_id
        if self.status_message:
            span["status"]["message"] = self.status_message
        return span


class SessionBudgetProfiler:
    """Zero-dependency OpenTelemetry OTLP/JSON span profiler for agent sessions."""

    def __init__(
        self,
        session_id: str,
        service_name: str = "cymbal-agent-runner",
        region: str = "europe-west1",
        budgets_ms: dict[str, float] | None = None,
    ) -> None:
        self.session_id = session_id
        self.service_name = service_name
        self.region = region
        self.budgets_ms = dict(DEFAULT_BUDGET_MS | (budgets_ms or {}))
        self.trace_id = secrets.token_hex(16)
        self.root_span_id = secrets.token_hex(8)
        self.root_start_wall_ns = time.time_ns()
        self.root_start_mono_ns = time.perf_counter_ns()
        self.spans: list[SpanRecord] = []

    @property
    def traceparent(self) -> str:
        return f"00-{self.trace_id}-{self.root_span_id}-01"

    @contextmanager
    def span(self, name: str, **attributes: Any) -> Iterator[dict[str, Any]]:
        span_id = secrets.token_hex(8)
        attrs: dict[str, Any] = {
            "gen_ai.conversation.id": self.session_id,
            "cloud.region": self.region,
            **attributes,
        }
        start_wall_ns = time.time_ns()
        start_mono_ns = time.perf_counter_ns()
        status_code, status_msg = 0, ""  # OTel UNSET unless an exception occurs
        try:
            yield attrs
        except Exception as exc:
            status_code, status_msg = 2, f"{type(exc).__name__}: {exc}"
            raise
        finally:
            elapsed_ns = max(0, time.perf_counter_ns() - start_mono_ns)
            end_wall_ns = start_wall_ns + elapsed_ns
            dur_ms = elapsed_ns / 1_000_000.0
            budget = self.budgets_ms.get(name)
            if budget is not None:
                attrs["agent.budget.limit_ms"] = budget
                attrs["agent.budget.breached"] = dur_ms > budget
            self.spans.append(
                SpanRecord(
                    name=name,
                    trace_id=self.trace_id,
                    span_id=span_id,
                    parent_span_id=self.root_span_id,
                    start_ns=start_wall_ns,
                    end_ns=end_wall_ns,
                    attributes=attrs,
                    status_code=status_code,
                    status_message=status_msg,
                )
            )

    def to_otlp_payload(self) -> dict[str, Any]:
        root_elapsed_ns = max(0, time.perf_counter_ns() - self.root_start_mono_ns)
        root_end_ns = max(
            (s.end_ns for s in self.spans),
            default=self.root_start_wall_ns + root_elapsed_ns,
        )
        failed = [s for s in self.spans if s.status_code == 2]
        root_status = 2 if failed else 0
        root_msg = f"failed spans: {', '.join(s.name for s in failed)}" if failed else ""
        root = SpanRecord(
            # OTel GenAI semconv: "{gen_ai.operation.name} {gen_ai.agent.name}"
            name=f"invoke_agent {self.service_name}",
            trace_id=self.trace_id,
            span_id=self.root_span_id,
            parent_span_id="",
            start_ns=self.root_start_wall_ns,
            end_ns=root_end_ns,
            attributes={
                "gen_ai.operation.name": "invoke_agent",
                "gen_ai.agent.name": self.service_name,
                "gen_ai.conversation.id": self.session_id,
                # Standardized OTel GenAI semconv provider value for Google Cloud Agent Platform
                "gen_ai.provider.name": "gcp.vertex_ai",
                "cloud.region": self.region,
                "agent.execution.model": "session_lease",
            },
            status_code=root_status,
            status_message=root_msg,
        )
        return {
            "resourceSpans": [
                {
                    "resource": {
                        "attributes": [
                            {"key": "service.name", "value": {"stringValue": self.service_name}},
                            {"key": "cloud.region", "value": {"stringValue": self.region}},
                            {"key": "agent.session.id", "value": {"stringValue": self.session_id}},
                        ]
                    },
                    "scopeSpans": [
                        {
                            "scope": {"name": "session_budget", "version": "1.2.0"},
                            "spans": [root.to_otlp(), *[s.to_otlp() for s in self.spans]],
                        }
                    ],
                }
            ]
        }

    def export_otlp(
        self,
        endpoint: str | None = None,
        out_file: Path | None = None,
        bearer_token: str | None = None,
    ) -> dict[str, Any]:
        """Write OTLP/JSON to disk and/or POST to an OTel Collector or Cloud Trace.

        In-cluster Collectors accept unauthenticated OTLP/HTTP and attach ADC
        credentials (`googleclientauth` + `roles/cloudtrace.agent`) when forwarding
        to `https://telemetry.googleapis.com/v1/traces`. Direct Cloud Trace POSTs
        require an OAuth2 `bearer_token`.
        """
        payload = self.to_otlp_payload()
        raw = json.dumps(payload, indent=2).encode("utf-8")
        if out_file is not None:
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_bytes(raw)
        target = endpoint if endpoint is not None else os.getenv("OTEL_EXPORTER_OTLP_TRACES_ENDPOINT")
        if target:
            headers = {"Content-Type": "application/json"}
            if bearer_token:
                headers["Authorization"] = f"Bearer {bearer_token}"
            req = urllib.request.Request(target, data=raw, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=5) as resp:
                return {"http_status": resp.status, "bytes": len(raw)}
        return {"written": str(out_file) if out_file else "memory", "bytes": len(raw)}

    def summary(self) -> dict[str, Any]:
        rows, breaches = [], []
        for s in self.spans:
            limit = self.budgets_ms.get(s.name)
            breached = limit is not None and s.duration_ms > limit
            if breached:
                breaches.append(s.name)
            rows.append(
                {
                    "span": s.name,
                    "duration_ms": round(s.duration_ms, 2),
                    "budget_ms": limit,
                    "status": "ERROR" if s.status_code == 2 else ("BREACH" if breached else "OK"),
                }
            )
        setup_ms = sum(
            s.duration_ms for s in self.spans if s.name in {"gke.schedule", "git.worktree", "mcp.init"}
        )
        return {
            "session_id": self.session_id,
            "trace_id": self.trace_id,
            "traceparent": self.traceparent,
            "setup_overhead_ms": round(setup_ms, 2),
            "total_measured_ms": round(sum(s.duration_ms for s in self.spans), 2),
            "breaches": breaches,
            "spans": rows,
        }


class _StatelessMcpHandler(http.server.BaseHTTPRequestHandler):
    """Minimal stateless MCP 2026-07-28 Streamable HTTP endpoint (no Mcp-Session-Id)."""

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        hdr_ver = self.headers.get("MCP-Protocol-Version", "")
        meta = body.get("params", {}).get("_meta", {})
        body_ver = meta.get(MCP_META_VERSION_KEY, "")
        req_id = body.get("id", 1)

        # MCP 2026-07-28 HeaderMismatch (-32020) when HTTP header disagrees with params._meta
        if not hdr_ver or hdr_ver != body_ver:
            err = {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {
                    "code": MCP_ERR_HEADER_MISMATCH,
                    "message": "HeaderMismatch: MCP-Protocol-Version disagrees with params._meta",
                },
            }
            raw = json.dumps(err).encode("utf-8")
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        resp = {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "serverInfo": {"name": "cymbal-ro-gateway", "version": "2026.12"},
                "capabilities": {"tools": {"listChanged": False}},
            },
        }
        raw = json.dumps(resp).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("MCP-Protocol-Version", MCP_PROTOCOL_VERSION)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


@contextmanager
def _local_stateless_mcp_server() -> Iterator[str]:
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _StatelessMcpHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}/mcp"
    finally:
        server.shutdown()
        server.server_close()


def _mcp_stateless_discover(
    url: str,
    header_version: str = MCP_PROTOCOL_VERSION,
    meta_version: str = MCP_PROTOCOL_VERSION,
) -> tuple[int, dict[str, Any], dict[str, str]]:
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "server/discover",
        "params": {
            "_meta": {
                MCP_META_VERSION_KEY: meta_version,
                "io.modelcontextprotocol/clientInfo": {"name": "cymbal-agent-runner", "version": "1.2.0"},
            }
        },
    }
    raw = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=raw,
        headers={
            "Content-Type": "application/json",
            "MCP-Protocol-Version": header_version,
            "Mcp-Method": "server/discover",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8")), dict(resp.headers.items())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8")), dict(exc.headers.items())


def _run_git(args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd) if cwd else None,
        check=True,
        capture_output=True,
        text=True,
    )


class WorktreePool:
    """Flocked single-tenant bare Git mirror + ephemeral worktree pool.

    Do NOT share one writable bare mirror across untrusted multi-tenant pods:
    a compromised tenant can edit `<mirror>/config` (e.g. `core.fsmonitor`).
    """

    def __init__(self, mirror_dir: Path, worktree_root: Path) -> None:
        self.mirror_dir = mirror_dir.resolve()
        self.worktree_root = worktree_root.resolve()
        self.worktree_root.mkdir(parents=True, exist_ok=True)
        self._lock_path = self.mirror_dir.parent / f".{self.mirror_dir.name}.flock"

    @contextmanager
    def _mirror_lock(self) -> Iterator[None]:
        self._lock_path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock_path.open("a+", encoding="utf-8") as lock_fh:
            fcntl.flock(lock_fh.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock_fh.fileno(), fcntl.LOCK_UN)

    def _safe_worktree_path(self, session_id: str) -> Path:
        if not SESSION_ID_RE.match(session_id) or ".." in session_id:
            raise ValueError(f"invalid session_id: {session_id!r}")
        dest = (self.worktree_root / session_id).resolve()
        if not dest.is_relative_to(self.worktree_root) or dest == self.worktree_root:
            raise ValueError(f"session_id escapes worktree_root: {session_id!r}")
        return dest

    def _prune_stale_unlocked(self) -> int:
        admin_dir = self.mirror_dir / "worktrees"
        cleaned = 0
        if admin_dir.exists():
            for entry in list(admin_dir.iterdir()):
                gitdir_file = entry / "gitdir"
                locked_file = entry / "locked"
                if not gitdir_file.exists():
                    continue
                target = Path(gitdir_file.read_text(encoding="utf-8").strip()).parent
                if not target.exists():
                    if locked_file.exists():
                        locked_file.unlink()
                    cleaned += 1
        _run_git(["--git-dir", str(self.mirror_dir), "worktree", "prune"])
        return cleaned

    def ensure_mirror(self, remote_url: str) -> None:
        with self._mirror_lock():
            if not (self.mirror_dir / "HEAD").exists():
                self.mirror_dir.parent.mkdir(parents=True, exist_ok=True)
                _run_git(["clone", "--mirror", remote_url, str(self.mirror_dir)])
                _run_git(["--git-dir", str(self.mirror_dir), "config", "gc.auto", "0"])
            else:
                _run_git(["--git-dir", str(self.mirror_dir), "remote", "update", "--prune"])

    def prune_stale(self) -> int:
        """Recover from SIGKILL'd sessions by clearing dead locked worktree entries."""
        with self._mirror_lock():
            return self._prune_stale_unlocked()

    def _release_unlocked(self, dest: Path) -> None:
        try:
            # Two --force flags remove even locked worktrees whose directory still exists.
            _run_git(
                ["--git-dir", str(self.mirror_dir), "worktree", "remove", "--force", "--force", str(dest)]
            )
        except subprocess.CalledProcessError:
            if dest.exists():
                shutil.rmtree(dest, ignore_errors=True)
            self._prune_stale_unlocked()

    def acquire(self, session_id: str, ref: str = "HEAD") -> Path:
        dest = self._safe_worktree_path(session_id)
        with self._mirror_lock():
            if dest.exists():
                self._release_unlocked(dest)
            _run_git(
                ["--git-dir", str(self.mirror_dir), "worktree", "add", "--detach", str(dest), ref]
            )
            return dest

    def release(self, session_id: str) -> None:
        dest = self._safe_worktree_path(session_id)
        with self._mirror_lock():
            self._release_unlocked(dest)


def _dir_size_bytes(path: Path) -> int:
    total = 0
    for root, _, files in os.walk(path):
        for fname in files:
            try:
                total += (Path(root) / fname).lstat().st_size
            except OSError:
                pass
    return total


def build_synthetic_monorepo(
    base_dir: Path, files: int = 400, commits: int = 120, history_blob_kb: int = 160
) -> Path:
    """Build a multi-service Git repo (~19 MB bare packfile) for reproducible local timing."""
    work = base_dir / "seed-work"
    origin = base_dir / "cymbal-payments-service.git"
    work.mkdir(parents=True, exist_ok=True)
    _run_git(["init", "-b", "main"], cwd=work)
    _run_git(["config", "user.name", "Cymbal CI"], cwd=work)
    _run_git(["config", "user.email", "ci@cymbal.example"], cwd=work)

    services = ["ledger", "webhooks", "settlement", "fraud", "gateway", "observability"]
    for idx in range(files):
        svc = services[idx % len(services)]
        p = work / "services" / svc / f"module_{idx:03d}.py"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(
            f'"""Module {idx} for {svc} service in europe-west1."""\n'
            f"SERVICE = {svc!r}\n"
            f"MODULE_ID = {idx}\n"
            f"SCHEMA_DIGEST = {secrets.token_hex(64)!r}\n\n"
            f"def verify_invariant(amount_cents: int) -> bool:\n"
            f"    return amount_cents >= 0 and MODULE_ID == {idx}\n",
            encoding="utf-8",
        )
    test_file = work / "tests" / "test_invariants.py"
    test_file.parent.mkdir(parents=True, exist_ok=True)
    test_file.write_text(
        "import unittest\n"
        "from services.ledger.module_000 import verify_invariant\n\n"
        "class TestInvariants(unittest.TestCase):\n"
        "    def test_positive(self):\n"
        "        self.assertTrue(verify_invariant(4200))\n"
        "    def test_negative(self):\n"
        "        self.assertFalse(verify_invariant(-1))\n",
        encoding="utf-8",
    )
    _run_git(["add", "."], cwd=work)
    _run_git(["commit", "-m", "chore: initial cymbal-payments-service monorepo"], cwd=work)

    fixture = work / "fixtures" / "replay_snapshot.bin"
    fixture.parent.mkdir(parents=True, exist_ok=True)
    for c in range(1, commits + 1):
        fixture.write_bytes(os.urandom(history_blob_kb * 1024))
        _run_git(["add", "fixtures/replay_snapshot.bin"], cwd=work)
        _run_git(["commit", "-m", f"test(fixtures): release snapshot r{c:03d}"], cwd=work)

    _run_git(["clone", "--bare", str(work), str(origin)])
    shutil.rmtree(work)
    return origin


def run_benchmark(
    trials: int = 15, files: int = 400, commits: int = 120
) -> tuple[dict[str, Any], SessionBudgetProfiler]:
    with tempfile.TemporaryDirectory(prefix="session-budget-") as tmp:
        root = Path(tmp)
        origin = build_synthetic_monorepo(root, files=files, commits=commits)
        origin_url = origin.as_uri()  # file:// forces git-upload-pack transport (no hardlinks)
        origin_bytes = _dir_size_bytes(origin)

        mirror_dir = root / "node-cache" / "cymbal-payments-service.git"
        pool = WorktreePool(mirror_dir=mirror_dir, worktree_root=root / "worktrees")
        t0 = time.perf_counter()
        pool.ensure_mirror(origin_url)
        mirror_seed_ms = (time.perf_counter() - t0) * 1000.0

        full_ms, shallow_ms, wt_ms = [], [], []
        full_sz = shallow_sz = wt_sz = 0

        for i in range(trials):
            d_full = root / "full" / f"s-{i}"
            t0 = time.perf_counter()
            _run_git(["clone", "--quiet", origin_url, str(d_full)])
            full_ms.append((time.perf_counter() - t0) * 1000.0)
            if i == 0:
                full_sz = _dir_size_bytes(d_full)
            shutil.rmtree(d_full)

            d_sh = root / "shallow" / f"s-{i}"
            t0 = time.perf_counter()
            _run_git(["clone", "--quiet", "--depth", "1", origin_url, str(d_sh)])
            shallow_ms.append((time.perf_counter() - t0) * 1000.0)
            if i == 0:
                shallow_sz = _dir_size_bytes(d_sh)
            shutil.rmtree(d_sh)

            t0 = time.perf_counter()
            d_wt = pool.acquire(f"s-{i}", "HEAD")
            wt_ms.append((time.perf_counter() - t0) * 1000.0)
            if i == 0:
                wt_sz = _dir_size_bytes(d_wt)
            pool.release(f"s-{i}")

        # Measure true post-attach disk footprint across 4 concurrent worktrees (includes mirror admin indexes)
        concurrent_ids = [f"swarm-w{idx}" for idx in range(4)]
        attached = [pool.acquire(sid, "HEAD") for sid in concurrent_ids]
        mirror_with_4_bytes = _dir_size_bytes(mirror_dir)
        worktrees_4_bytes = sum(_dir_size_bytes(p) for p in attached)
        total_4_worktree_bytes = mirror_with_4_bytes + worktrees_4_bytes
        for sid in concurrent_ids:
            pool.release(sid)

        # Benchmark MCP 2026-07-28: local stdio subprocess spawn vs. stateless Streamable HTTP server/discover
        mcp_stdio_ms, mcp_http_ms = [], []
        with _local_stateless_mcp_server() as mcp_url:
            for _ in range(trials):
                t0 = time.perf_counter()
                subprocess.run(
                    [
                        sys.executable,
                        "-c",
                        f"import json; print(json.dumps({{'protocolVersion':'{MCP_PROTOCOL_VERSION}'}}))",
                    ],
                    check=True,
                    capture_output=True,
                )
                mcp_stdio_ms.append((time.perf_counter() - t0) * 1000.0)

                t0 = time.perf_counter()
                code, _, _ = _mcp_stateless_discover(mcp_url)
                assert code == 200
                mcp_http_ms.append((time.perf_counter() - t0) * 1000.0)

            # Profile a real end-to-end local 3-span trace (git.worktree + mcp.init + test.verify)
            profiler = SessionBudgetProfiler(session_id="bench-session-01")
            wt_path: Path | None = None
            try:
                with profiler.span("git.worktree", **{"git.strategy": "bare_mirror_worktree"}):
                    wt_path = pool.acquire("bench-session-01", "HEAD")
                with profiler.span(
                    "mcp.init",
                    **{
                        "mcp.protocol": MCP_PROTOCOL_VERSION,
                        "mcp.transport": "streamable_http_stateless",
                        "mcp.method": "server/discover",
                    },
                ):
                    code, _, _ = _mcp_stateless_discover(mcp_url)
                    assert code == 200
                with profiler.span("test.verify", **{"test.runner": "unittest"}):
                    subprocess.run(
                        [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                        cwd=str(wt_path),
                        check=True,
                        capture_output=True,
                    )
            finally:
                if wt_path is not None:
                    pool.release("bench-session-01")

        full_4_bytes = 4 * full_sz
        result = {
            "trials": trials,
            "bare_origin_mb": round(origin_bytes / (1024 * 1024), 2),
            "mirror_seed_ms": round(mirror_seed_ms, 2),
            "full_clone_p50_ms": round(percentile(full_ms, 50), 2),
            "full_clone_p95_ms": round(percentile(full_ms, 95), 2),
            "full_clone_min_ms": round(min(full_ms), 2),
            "full_clone_max_ms": round(max(full_ms), 2),
            "shallow_clone_p50_ms": round(percentile(shallow_ms, 50), 2),
            "shallow_clone_p95_ms": round(percentile(shallow_ms, 95), 2),
            "shallow_clone_min_ms": round(min(shallow_ms), 2),
            "shallow_clone_max_ms": round(max(shallow_ms), 2),
            "worktree_p50_ms": round(percentile(wt_ms, 50), 2),
            "worktree_p95_ms": round(percentile(wt_ms, 95), 2),
            "worktree_min_ms": round(min(wt_ms), 2),
            "worktree_max_ms": round(max(wt_ms), 2),
            "speedup_vs_full_p50": round(percentile(full_ms, 50) / max(0.01, percentile(wt_ms, 50)), 2),
            "speedup_vs_shallow_p50": round(
                percentile(shallow_ms, 50) / max(0.01, percentile(wt_ms, 50)), 2
            ),
            "mcp_2026_07_28": {
                "stdio_spawn_p50_ms": round(percentile(mcp_stdio_ms, 50), 2),
                "stdio_spawn_p95_ms": round(percentile(mcp_stdio_ms, 95), 2),
                "stateless_http_p50_ms": round(percentile(mcp_http_ms, 50), 2),
                "stateless_http_p95_ms": round(percentile(mcp_http_ms, 95), 2),
                "speedup_p50": round(
                    percentile(mcp_stdio_ms, 50) / max(0.01, percentile(mcp_http_ms, 50)), 2
                ),
            },
            "swarm_4_workers_mb": {
                "full_clone_total": round(full_4_bytes / (1024 * 1024), 2),
                "mirror_plus_4_worktrees_total": round(total_4_worktree_bytes / (1024 * 1024), 2),
                "mirror_with_admin_indexes": round(mirror_with_4_bytes / (1024 * 1024), 2),
                "disk_savings_pct": round((1.0 - (total_4_worktree_bytes / full_4_bytes)) * 100.0, 1),
            },
            "per_session_mb": {
                "full_clone": round(full_sz / (1024 * 1024), 2),
                "shallow_clone": round(shallow_sz / (1024 * 1024), 2),
                "worktree_dir": round(wt_sz / (1024 * 1024), 2),
            },
            "sample_trace": profiler.summary(),
        }
        return result, profiler


def run_self_tests() -> dict[str, Any]:
    checks: list[tuple[str, bool]] = []

    p = SessionBudgetProfiler("test-sess", budgets_ms={"mcp.init": 1.0})
    with p.span("mcp.init"):
        time.sleep(0.005)
    checks.append(("budget_breach_detected", "mcp.init" in p.summary()["breaches"]))
    spans = p.to_otlp_payload()["resourceSpans"][0]["scopeSpans"][0]["spans"]
    checks.append(
        (
            "otlp_unset_status_and_semconv",
            len(spans) == 2
            and spans[0]["name"] == "invoke_agent cymbal-agent-runner"
            and spans[0]["status"]["code"] == 0
            and spans[1]["status"]["code"] == 0
            and any(
                a["key"] == "gen_ai.agent.name" and a["value"]["stringValue"] == "cymbal-agent-runner"
                for a in spans[0]["attributes"]
            )
            and any(
                a["key"] == "gen_ai.provider.name" and a["value"]["stringValue"] == "gcp.vertex_ai"
                for a in spans[0]["attributes"]
            ),
        )
    )
    checks.append(("w3c_trace_id_32_hex", len(p.trace_id) == 32 and p.traceparent.startswith("00-")))

    p_err = SessionBudgetProfiler("err-sess")
    try:
        with p_err.span("test.verify"):
            raise RuntimeError("pytest exit 1")
    except RuntimeError:
        pass
    err_spans = p_err.to_otlp_payload()["resourceSpans"][0]["scopeSpans"][0]["spans"]
    checks.append(
        ("otlp_root_propagates_child_error", err_spans[0]["status"]["code"] == 2 and err_spans[1]["status"]["code"] == 2)
    )

    # Verify MCP 2026-07-28 stateless discover + HeaderMismatch (-32020) rejection
    with _local_stateless_mcp_server() as mcp_url:
        ok_code, ok_body, ok_hdrs = _mcp_stateless_discover(mcp_url)
        bad_code, bad_body, _ = _mcp_stateless_discover(
            mcp_url, header_version="2025-11-25", meta_version=MCP_PROTOCOL_VERSION
        )
        checks.append(
            (
                "mcp_2026_07_28_stateless_and_header_mismatch",
                ok_code == 200
                and "Mcp-Session-Id" not in ok_hdrs
                and ok_body.get("result", {}).get("protocolVersion") == MCP_PROTOCOL_VERSION
                and bad_code == 400
                and bad_body.get("error", {}).get("code") == MCP_ERR_HEADER_MISMATCH,
            )
        )

    with tempfile.TemporaryDirectory(prefix="wt-test-") as td:
        base = Path(td)
        origin = build_synthetic_monorepo(base, files=12, commits=4, history_blob_kb=4)
        pool = WorktreePool(base / "mirror.git", base / "wt")

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            futs = [ex.submit(pool.ensure_mirror, origin.as_uri()) for _ in range(4)]
            concurrent_mirror_ok = all(f.exception() is None for f in futs)
        checks.append(("concurrent_cold_ensure_mirror", concurrent_mirror_ok))

        wt = pool.acquire("s1")
        checks.append(("worktree_checkout_exists", (wt / "tests" / "test_invariants.py").exists()))
        (wt / "dirty.tmp").write_text("uncommitted", encoding="utf-8")
        pool.release("s1")
        checks.append(("worktree_force_release", not wt.exists()))

        wt_locked = pool.acquire("s-locked")
        (base / "mirror.git" / "worktrees" / "s-locked" / "locked").write_text("busy", encoding="utf-8")
        pool.release("s-locked")
        checks.append(("locked_existing_worktree_release", not wt_locked.exists()))

        wt2 = pool.acquire("s2")
        (base / "mirror.git" / "worktrees" / "s2" / "locked").write_text("sigkill", encoding="utf-8")
        shutil.rmtree(wt2)
        checks.append(("stale_lock_recovery", pool.prune_stale() == 1))

        neighbor = base / "important_neighbor"
        neighbor.mkdir()
        (neighbor / "keep.txt").write_text("safe", encoding="utf-8")
        traversal_blocked = False
        try:
            pool.release("../important_neighbor")
        except ValueError:
            traversal_blocked = True
        checks.append(("path_traversal_blocked", traversal_blocked and (neighbor / "keep.txt").exists()))

        def _worker(idx: int) -> None:
            sid = f"race-{idx}"
            pool.ensure_mirror(origin.as_uri())
            path = pool.acquire(sid, "HEAD")
            assert (path / "tests" / "test_invariants.py").exists()
            pool.release(sid)

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            futs = [ex.submit(_worker, i) for i in range(8)]
            race_ok = all(f.exception() is None for f in futs)
        checks.append(("concurrent_acquire_release_race_free", race_ok))

    return {"passed": sum(1 for _, ok in checks if ok), "total": len(checks), "checks": dict(checks)}


def main() -> int:
    ap = argparse.ArgumentParser(description="OTel 5-span profiler, MCP 2026-07-28 & git worktree benchmark")
    ap.add_argument("--benchmark", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--trials", type=int, default=15)
    ap.add_argument("--files", type=int, default=400)
    ap.add_argument("--commits", type=int, default=120)
    ap.add_argument("--otlp-out", type=Path)
    args = ap.parse_args()

    if args.self_test:
        res = run_self_tests()
        print(json.dumps(res, indent=2))
        return 0 if res["passed"] == res["total"] else 1
    if args.benchmark:
        res, profiler = run_benchmark(trials=args.trials, files=args.files, commits=args.commits)
        if args.otlp_out:
            res["otlp_export"] = profiler.export_otlp(out_file=args.otlp_out)
        print(json.dumps(res, indent=2))
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

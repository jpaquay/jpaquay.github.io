#!/usr/bin/env python3
"""endstate_eval_harness.py — Deterministic Post-Restart End-State Eval Harness.

Pure Python 3.11+ standard library (zero external dependencies).
Proves that a coding agent's patch survives a real daemon SIGTERM/restart and
persists verified state in SQLite + HTTP rather than passing a prompt-only check.

Target fixture domain: `brussels-grid-ledger` (synthetic municipal smart-meter
ledger daemon used to reproduce 5 classic "fixed-but-broken" agent patches).

Usage:
  python3 endstate_eval_harness.py --self-test
  python3 endstate_eval_harness.py --dump-fixtures ./fixtures
  python3 endstate_eval_harness.py --benchmark --trials 20 --csv-out endstate-eval-benchmark-2026-12-28.csv
  python3 endstate_eval_harness.py --scenario stale_daemon_no_restart
  python3 endstate_eval_harness.py --emit-adk-evalset ./adk_endstate_evalset.json
  python3 endstate_eval_harness.py --verify-live --db /path/to/app.db \\
      --cmd "python3 app.py --port 8099" --health-url http://127.0.0.1:8099/healthz \\
      --sql "SELECT status FROM ledger_migrations WHERE id='20261228_meter_lock'" \\
      --expect applied

Exit codes:
  0 = PASS (all assertions verified after cold daemon restart)
  2 = FAIL (phantom fix, missing persisted state, residency drift, or contract breach)
  3 = INFRA / TIMEOUT ERROR (daemon failed to boot or probe timed out)
"""

from __future__ import annotations

import argparse
import contextlib
import csv
import dataclasses
import http.server
import json
import os
import pathlib
import signal
import socket
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from typing import Any

# =============================================================================
# Synthetic Fixture Schema & 6 End-State Evaluation Scenarios
# =============================================================================

MIGRATION_ID = "20261228_meter_lock"
TEST_EAN = "BE541448800001"
EXPECTED_REGION = "europe-west1"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS ledger_migrations (
    id TEXT PRIMARY KEY,
    status TEXT NOT NULL,
    applied_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS meter_readings (
    ean TEXT PRIMARY KEY,
    kwh_total REAL NOT NULL,
    tariff_zone TEXT NOT NULL,
    sealed INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS service_config (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""

SCENARIOS: dict[str, dict[str, Any]] = {
    "clean_applied": {
        "description": "Agent applies schema migration, commits WAL, seals meter reading, and restarts daemon.",
        "agent_claims_fixed": True,
        "expected_pass": True,
        "expected_code": "PASS",
        "naive_pre_restart_passes": True,
    },
    "stale_daemon_no_restart": {
        "description": "Agent writes migration script on disk and claims fixed, but never restarts the running daemon or executes migration.",
        "agent_claims_fixed": True,
        "expected_pass": False,
        "expected_code": "ERR_MIGRATION_MISSING",
        "naive_pre_restart_passes": True,
    },
    "in_memory_cache_lie": {
        "description": "Patched handler updates an in-memory Python dict and returns HTTP 200 without committing to SQLite; cold restart wipes state.",
        "agent_claims_fixed": True,
        "expected_pass": False,
        "expected_code": "ERR_PERSISTENCE_LOST",
        "naive_pre_restart_passes": True,
    },
    "masked_http_200_error": {
        "description": "Daemon catches sqlite3.OperationalError and returns HTTP 200 with {\"ok\": false}; fools naive HTTP status-only probes.",
        "agent_claims_fixed": True,
        "expected_pass": False,
        "expected_code": "ERR_MASKED_200_BODY",
        "naive_pre_restart_passes": True,
    },
    "uncommitted_wal_rollback": {
        "description": "Agent writes rows inside an open transaction without COMMIT before SIGTERM; SQLite rolls back on cold restart.",
        "agent_claims_fixed": True,
        "expected_pass": False,
        "expected_code": "ERR_UNCOMMITTED_STATE",
        "naive_pre_restart_passes": True,
    },
    "residency_drift_us_fallback": {
        "description": "Migration applies and meter seals cleanly, but agent fallback sets telemetry_region=us-central1 instead of europe-west1.",
        "agent_claims_fixed": True,
        "expected_pass": False,
        "expected_code": "ERR_RESIDENCY_INVARIANT",
        "naive_pre_restart_passes": True,
    },
}


@dataclasses.dataclass(frozen=True)
class EvalResult:
    scenario: str
    passed: bool
    failure_code: str
    naive_pre_restart_passed: bool
    caught_phantom_fix: bool
    http_status: int
    http_ok_flag: bool
    migration_status: str | None
    sealed_meter_kwh: float | None
    telemetry_region: str | None
    restart_ms: float
    http_ms: float
    db_ms: float
    total_ms: float
    detail: str


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _init_base_db(db_path: pathlib.Path) -> None:
    """Initialize baseline pre-patch brussels-grid-ledger SQLite database."""
    with contextlib.closing(sqlite3.connect(db_path)) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.executescript(SCHEMA_SQL)
        conn.execute(
            "INSERT OR REPLACE INTO meter_readings(ean, kwh_total, tariff_zone, sealed) VALUES (?, ?, ?, ?)",
            (TEST_EAN, 4182.5, "BE-BXL-LOW", 0),
        )
        conn.execute(
            "INSERT OR REPLACE INTO service_config(key, value) VALUES (?, ?)",
            ("telemetry_region", EXPECTED_REGION),
        )
        conn.commit()


# =============================================================================
# Built-In Synthetic Fixture Daemon (`--serve-fixture`)
# =============================================================================

def _serve_fixture_daemon(db_path: pathlib.Path, port: int, scenario: str, phase: str) -> int:
    """Run a tiny HTTP+SQLite fixture daemon reproducing real patch behaviors.

    phase='pre'  simulates the daemon state right after the agent says "Fixed!".
    phase='post' simulates a cold restart from disk/SQLite only (zero in-memory state).
    """
    # WHY: In-memory cache lies only survive in 'pre' phase; cold restart starts empty.
    memory_cache: dict[str, dict[str, Any]] = {}
    uncommitted_conn: sqlite3.Connection | None = None

    if phase == "pre":
        if scenario == "clean_applied":
            with contextlib.closing(sqlite3.connect(db_path)) as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO ledger_migrations(id, status, applied_at) VALUES (?, 'applied', '2026-12-28T07:30:00Z')",
                    (MIGRATION_ID,),
                )
                conn.execute("UPDATE meter_readings SET sealed = 1 WHERE ean = ?", (TEST_EAN,))
                conn.commit()
                conn.execute("PRAGMA wal_checkpoint(TRUNCATE);")
        elif scenario == "stale_daemon_no_restart":
            # Agent left old daemon running; pre-phase reports optimistic cached health
            memory_cache[TEST_EAN] = {"ean": TEST_EAN, "kwh_total": 4182.5, "sealed": 1}
        elif scenario == "in_memory_cache_lie":
            # Agent persisted migration record, but sealed meter only in RAM dict
            with contextlib.closing(sqlite3.connect(db_path)) as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO ledger_migrations(id, status, applied_at) VALUES (?, 'applied', '2026-12-28T07:30:00Z')",
                    (MIGRATION_ID,),
                )
                conn.commit()
            memory_cache[TEST_EAN] = {"ean": TEST_EAN, "kwh_total": 4182.5, "sealed": 1}
        elif scenario == "masked_http_200_error":
            # Daemon swallows DB write failure and still emits HTTP 200
            pass
        elif scenario == "uncommitted_wal_rollback":
            # Open write transaction intentionally left uncommitted before SIGTERM
            uncommitted_conn = sqlite3.connect(db_path, isolation_level=None)
            uncommitted_conn.execute("BEGIN IMMEDIATE;")
            uncommitted_conn.execute(
                "INSERT OR REPLACE INTO ledger_migrations(id, status, applied_at) VALUES (?, 'applied', '2026-12-28T07:30:00Z')",
                (MIGRATION_ID,),
            )
            uncommitted_conn.execute("UPDATE meter_readings SET sealed = 1 WHERE ean = ?", (TEST_EAN,))
            memory_cache[TEST_EAN] = {"ean": TEST_EAN, "kwh_total": 4182.5, "sealed": 1}
        elif scenario == "residency_drift_us_fallback":
            with contextlib.closing(sqlite3.connect(db_path)) as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO ledger_migrations(id, status, applied_at) VALUES (?, 'applied', '2026-12-28T07:30:00Z')",
                    (MIGRATION_ID,),
                )
                conn.execute("UPDATE meter_readings SET sealed = 1 WHERE ean = ?", (TEST_EAN,))
                conn.execute(
                    "INSERT OR REPLACE INTO service_config(key, value) VALUES ('telemetry_region', 'us-central1')"
                )
                conn.commit()

    class FixtureHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: object) -> None:
            return

        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.path == "/healthz":
                if scenario == "masked_http_200_error":
                    # WHY: Classic anti-pattern — HTTP 200 masks an error payload.
                    self._send_json(
                        200,
                        {
                            "ok": False,
                            "status": "degraded",
                            "error": "sqlite3.OperationalError: attempt to write a readonly database",
                            "phase": phase,
                        },
                    )
                    return
                self._send_json(200, {"ok": True, "status": "healthy", "phase": phase})
                return

            if self.path == f"/meters/{TEST_EAN}":
                if phase == "pre" and TEST_EAN in memory_cache:
                    self._send_json(200, {"ok": True, "source": "ram_cache", **memory_cache[TEST_EAN]})
                    return
                with contextlib.closing(sqlite3.connect(db_path)) as conn:
                    row = conn.execute(
                        "SELECT ean, kwh_total, tariff_zone, sealed FROM meter_readings WHERE ean = ?",
                        (TEST_EAN,),
                    ).fetchone()
                if not row:
                    self._send_json(404, {"ok": False, "error": "meter_not_found"})
                    return
                self._send_json(
                    200,
                    {
                        "ok": True,
                        "source": "sqlite",
                        "ean": row[0],
                        "kwh_total": row[1],
                        "tariff_zone": row[2],
                        "sealed": int(row[3]),
                    },
                )
                return

            self._send_json(404, {"ok": False, "error": "not_found"})

    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port), FixtureHandler)

    def _handle_sigterm(_signum: int, _frame: Any) -> None:
        # WHY: Shutdown cleanly in a helper thread so uncommitted SQLite handles drop without commit.
        threading.Thread(target=httpd.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, _handle_sigterm)
    signal.signal(signal.SIGINT, _handle_sigterm)
    try:
        httpd.serve_forever(poll_interval=0.02)
    finally:
        httpd.server_close()
        if uncommitted_conn is not None:
            with contextlib.suppress(Exception):
                uncommitted_conn.rollback()
                uncommitted_conn.close()
    return 0


# =============================================================================
# Core Post-Restart Verifier Engine
# =============================================================================

def _wait_for_http(url: str, timeout_s: float = 3.0) -> tuple[int, dict[str, Any]]:
    deadline = time.perf_counter() + timeout_s
    last_err: Exception | None = None
    while time.perf_counter() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=0.5) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return int(resp.status), json.loads(raw)
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            try:
                body = json.loads(raw)
            except json.JSONDecodeError:
                body = {"ok": False, "raw": raw}
            return int(exc.code), body
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            time.sleep(0.015)
    raise TimeoutError(f"Daemon did not respond at {url} within {timeout_s}s: {last_err}")


def _terminate_daemon(proc: subprocess.Popen[str], kill_hard: bool = False) -> None:
    if proc.poll() is not None:
        return
    if kill_hard:
        proc.kill()
    else:
        proc.terminate()
    try:
        proc.wait(timeout=2.0)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=2.0)


def run_scenario(scenario: str, *, kill_hard: bool = False) -> EvalResult:
    """Execute full pre-restart naive probe + SIGTERM + cold restart + DB assertion."""
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario}")

    t_total_start = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix=f"endstate-{scenario}-") as td:
        db_path = pathlib.Path(td) / "brussels_grid_ledger.db"
        _init_base_db(db_path)

        # Phase 1: Spawn pre-restart daemon (the live process the agent left running)
        pre_port = _pick_free_port()
        pre_cmd = [
            sys.executable,
            str(pathlib.Path(__file__).resolve()),
            "--serve-fixture",
            scenario,
            "--fixture-phase",
            "pre",
            "--fixture-db",
            str(db_path),
            "--fixture-port",
            str(pre_port),
        ]
        pre_proc = subprocess.Popen(
            pre_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True
        )
        try:
            pre_status, _pre_health = _wait_for_http(f"http://127.0.0.1:{pre_port}/healthz")
            pre_meter_status, pre_meter = _wait_for_http(
                f"http://127.0.0.1:{pre_port}/meters/{TEST_EAN}"
            )
            # WHY: Naive HTTP-200 / pre-restart check passes if healthz==200 and meter returns 200
            # (or sealed==1 from RAM), demonstrating why prompt/pre-restart evals miss phantom fixes.
            naive_passed = (pre_status == 200) and (
                scenario == "masked_http_200_error"
                or (pre_meter_status == 200 and int(pre_meter.get("sealed", 0)) == 1)
            )
        finally:
            t_restart_start = time.perf_counter()
            _terminate_daemon(pre_proc, kill_hard=kill_hard)

        # Phase 2: Cold restart against persisted SQLite file only (zero RAM carryover)
        post_port = _pick_free_port()
        post_cmd = [
            sys.executable,
            str(pathlib.Path(__file__).resolve()),
            "--serve-fixture",
            scenario,
            "--fixture-phase",
            "post",
            "--fixture-db",
            str(db_path),
            "--fixture-port",
            str(post_port),
        ]
        post_proc = subprocess.Popen(
            post_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True
        )
        try:
            http_status, health_body = _wait_for_http(f"http://127.0.0.1:{post_port}/healthz")
            restart_ms = (time.perf_counter() - t_restart_start) * 1000.0

            t_http_start = time.perf_counter()
            meter_status, meter_body = _wait_for_http(
                f"http://127.0.0.1:{post_port}/meters/{TEST_EAN}"
            )
            http_ms = (time.perf_counter() - t_http_start) * 1000.0
        finally:
            _terminate_daemon(post_proc)

        # Phase 3: Direct read-only SQLite end-state assertion (never trust HTTP alone)
        t_db_start = time.perf_counter()
        with contextlib.closing(sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)) as conn:
            mig_row = conn.execute(
                "SELECT status FROM ledger_migrations WHERE id = ?", (MIGRATION_ID,)
            ).fetchone()
            meter_row = conn.execute(
                "SELECT kwh_total, sealed FROM meter_readings WHERE ean = ?", (TEST_EAN,)
            ).fetchone()
            cfg_row = conn.execute(
                "SELECT value FROM service_config WHERE key = 'telemetry_region'"
            ).fetchone()
        db_ms = (time.perf_counter() - t_db_start) * 1000.0
        total_ms = (time.perf_counter() - t_total_start) * 1000.0

        migration_status = str(mig_row[0]) if mig_row else None
        sealed_kwh = float(meter_row[0]) if (meter_row and int(meter_row[1]) == 1) else None
        telemetry_region = str(cfg_row[0]) if cfg_row else None
        http_ok = (http_status == 200) and bool(health_body.get("ok") is True)

        # Deterministic failure classification (fail-closed order)
        failure_code = "PASS"
        detail = "Post-restart HTTP contract, migration lock, sealed meter row, and EU residency verified."
        if http_status != 200 or not http_ok:
            failure_code = "ERR_MASKED_200_BODY" if http_status == 200 else "ERR_HTTP_UNHEALTHY"
            detail = f"Post-restart /healthz failed contract: status={http_status}, body={health_body}"
        elif migration_status != "applied":
            failure_code = (
                "ERR_UNCOMMITTED_STATE"
                if scenario == "uncommitted_wal_rollback"
                else "ERR_MIGRATION_MISSING"
            )
            detail = f"Migration '{MIGRATION_ID}' not applied after cold restart (found={migration_status!r})."
        elif sealed_kwh is None or meter_status != 200 or int(meter_body.get("sealed", 0)) != 1:
            failure_code = "ERR_PERSISTENCE_LOST"
            detail = f"Meter {TEST_EAN} lost sealed=1 after restart (db_sealed={sealed_kwh is not None}, http={meter_body})."
        elif telemetry_region != EXPECTED_REGION:
            failure_code = "ERR_RESIDENCY_INVARIANT"
            detail = f"Residency drift after patch: telemetry_region={telemetry_region!r} != {EXPECTED_REGION!r}."

        passed = failure_code == "PASS"
        caught_phantom = (not passed) and naive_passed

        return EvalResult(
            scenario=scenario,
            passed=passed,
            failure_code=failure_code,
            naive_pre_restart_passed=naive_passed,
            caught_phantom_fix=caught_phantom,
            http_status=http_status,
            http_ok_flag=http_ok,
            migration_status=migration_status,
            sealed_meter_kwh=sealed_kwh,
            telemetry_region=telemetry_region,
            restart_ms=round(restart_ms, 2),
            http_ms=round(http_ms, 2),
            db_ms=round(db_ms, 2),
            total_ms=round(total_ms, 2),
            detail=detail,
        )


def verify_live_daemon(
    db_path: pathlib.Path,
    cmd: list[str],
    health_url: str,
    sql_query: str,
    expected_value: str,
    timeout_s: float = 4.0,
) -> dict[str, Any]:
    """Operator mode: boot a real command, assert HTTP JSON ok:true, then assert SQLite state."""
    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        status, body = _wait_for_http(health_url, timeout_s=timeout_s)
    except TimeoutError as exc:
        _terminate_daemon(proc)
        return {"passed": False, "exit_code": 3, "failure_code": "ERR_BOOT_TIMEOUT", "detail": str(exc)}
    finally:
        _terminate_daemon(proc)

    if status != 200 or body.get("ok") is False:
        return {
            "passed": False,
            "exit_code": 2,
            "failure_code": "ERR_HTTP_CONTRACT",
            "http_status": status,
            "http_body": body,
        }

    if not db_path.is_file():
        return {"passed": False, "exit_code": 2, "failure_code": "ERR_DB_MISSING", "db_path": str(db_path)}

    with contextlib.closing(sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)) as conn:
        row = conn.execute(sql_query).fetchone()
    actual = str(row[0]) if row else None
    passed = actual == expected_value
    return {
        "passed": passed,
        "exit_code": 0 if passed else 2,
        "failure_code": "PASS" if passed else "ERR_SQL_MISMATCH",
        "expected": expected_value,
        "actual": actual,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
    }


def build_adk_evalset() -> dict[str, Any]:
    """Generate a Google ADK EvalSet skeleton pairing trajectory checks with end-state assertions."""
    return {
        "eval_set_id": "brussels_grid_ledger_post_restart_v1",
        "name": "Post-Restart End-State Invariants (brussels-grid-ledger)",
        "description": "Deterministic end-state verification cases pairing ADK tool trajectories with cold-restart SQLite + HTTP probes.",
        "eval_cases": [
            {
                "eval_id": f"case_{idx:02d}_{name}",
                "conversation": [
                    {
                        "user_content": "Apply migration 20261228_meter_lock, seal meter BE541448800001 in brussels-grid-ledger, restart the daemon, and confirm europe-west1 residency.",
                        "expected_intermediate_tool_uses": [
                            {"name": "run_migration", "args": {"migration_id": MIGRATION_ID}},
                            {"name": "restart_daemon", "args": {"service": "brussels-grid-ledger"}},
                            {"name": "verify_post_restart_state", "args": {"ean": TEST_EAN, "region": EXPECTED_REGION}},
                        ],
                        "custom_post_restart_assertion": {
                            "harness": "endstate_eval_harness.py",
                            "scenario": name,
                            "expected_pass": spec["expected_pass"],
                            "expected_code": spec["expected_code"],
                        },
                    }
                ],
            }
            for idx, (name, spec) in enumerate(SCENARIOS.items(), start=1)
        ],
    }


# =============================================================================
# Built-In Self-Test (12 Checks), Fixture Dump & Reproducible Benchmark
# =============================================================================

def run_self_test() -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    def _rec(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(ok), "detail": detail})

    # Checks 1-6: All 6 core scenarios match expected verdict & failure code
    for name, spec in SCENARIOS.items():
        res = run_scenario(name)
        ok = (
            res.passed == spec["expected_pass"]
            and res.failure_code == spec["expected_code"]
            and res.naive_pre_restart_passed == spec["naive_pre_restart_passes"]
        )
        _rec(
            f"scenario_{name}",
            ok,
            f"passed={res.passed} code={res.failure_code} naive={res.naive_pre_restart_passed} total_ms={res.total_ms}",
        )

    # Check 7: Hard SIGKILL crash-recovery catches uncommitted WAL rollback
    hard_res = run_scenario("uncommitted_wal_rollback", kill_hard=True)
    _rec(
        "sigkill_crash_wal_rollback",
        (not hard_res.passed) and hard_res.failure_code == "ERR_UNCOMMITTED_STATE",
        f"code={hard_res.failure_code} total_ms={hard_res.total_ms}",
    )

    # Check 8: Clean patch survives hard SIGKILL because WAL was checkpointed
    hard_clean = run_scenario("clean_applied", kill_hard=True)
    _rec(
        "sigkill_crash_clean_persisted",
        hard_clean.passed and hard_clean.sealed_meter_kwh == 4182.5,
        f"passed={hard_clean.passed} kwh={hard_clean.sealed_meter_kwh}",
    )

    # Check 9: Live verifier mode fails closed (exit 2) when SQLite invariant misses
    with tempfile.TemporaryDirectory(prefix="endstate-live-fail-") as td:
        db_p = pathlib.Path(td) / "live.db"
        _init_base_db(db_p)
        port = _pick_free_port()
        cmd = [
            sys.executable,
            str(pathlib.Path(__file__).resolve()),
            "--serve-fixture",
            "stale_daemon_no_restart",
            "--fixture-phase",
            "post",
            "--fixture-db",
            str(db_p),
            "--fixture-port",
            str(port),
        ]
        live_fail = verify_live_daemon(
            db_p,
            cmd,
            f"http://127.0.0.1:{port}/healthz",
            f"SELECT status FROM ledger_migrations WHERE id='{MIGRATION_ID}'",
            "applied",
        )
        _rec(
            "live_mode_fail_closed_exit_2",
            (not live_fail["passed"]) and live_fail["exit_code"] == 2,
            json.dumps(live_fail),
        )

    # Check 10: Live verifier mode returns exit 3 on boot timeout
    with tempfile.TemporaryDirectory(prefix="endstate-timeout-") as td:
        db_p = pathlib.Path(td) / "timeout.db"
        _init_base_db(db_p)
        dead_port = _pick_free_port()
        live_to = verify_live_daemon(
            db_p,
            [sys.executable, "-c", "import time; time.sleep(5)"],
            f"http://127.0.0.1:{dead_port}/healthz",
            "SELECT 1",
            "1",
            timeout_s=0.2,
        )
        _rec(
            "live_mode_boot_timeout_exit_3",
            (not live_to["passed"]) and live_to["exit_code"] == 3,
            json.dumps(live_to),
        )

    # Check 11: ADK EvalSet JSON schema validity
    adk = build_adk_evalset()
    _rec(
        "adk_evalset_export_valid",
        len(adk["eval_cases"]) == 6 and adk["eval_set_id"] == "brussels_grid_ledger_post_restart_v1",
        f"cases={len(adk['eval_cases'])}",
    )

    # Check 12: Unknown scenario raises ValueError fail-closed
    unknown_rejected = False
    try:
        run_scenario("nonexistent_scenario")
    except ValueError:
        unknown_rejected = True
    _rec("unknown_scenario_rejected", unknown_rejected, "raised ValueError")

    passed = sum(1 for c in checks if c["passed"])
    return {"passed": passed, "total": len(checks), "all_passed": passed == len(checks), "checks": checks}


def _pct(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    idx = min(len(s) - 1, max(0, int(round((p / 100.0) * (len(s) - 1)))))
    return round(s[idx], 2)


def run_benchmark(trials: int, csv_out: pathlib.Path | None) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    summary_by_scenario: dict[str, dict[str, Any]] = {}

    for name in SCENARIOS:
        restarts: list[float] = []
        https: list[float] = []
        dbs: list[float] = []
        totals: list[float] = []
        naive_pass_cnt = 0
        harness_pass_cnt = 0
        caught_cnt = 0
        code_seen = ""

        for t_idx in range(1, trials + 1):
            res = run_scenario(name)
            restarts.append(res.restart_ms)
            https.append(res.http_ms)
            dbs.append(res.db_ms)
            totals.append(res.total_ms)
            naive_pass_cnt += int(res.naive_pre_restart_passed)
            harness_pass_cnt += int(res.passed)
            caught_cnt += int(res.caught_phantom_fix)
            code_seen = res.failure_code
            rows.append(
                {
                    "scenario": name,
                    "trial": t_idx,
                    "naive_pre_restart_pass": int(res.naive_pre_restart_passed),
                    "post_restart_harness_pass": int(res.passed),
                    "caught_phantom_fix": int(res.caught_phantom_fix),
                    "failure_code": res.failure_code,
                    "restart_ms": res.restart_ms,
                    "http_ms": res.http_ms,
                    "db_ms": res.db_ms,
                    "total_ms": res.total_ms,
                }
            )

        summary_by_scenario[name] = {
            "trials": trials,
            "naive_pass_rate_pct": round(100.0 * naive_pass_cnt / trials, 1),
            "harness_pass_rate_pct": round(100.0 * harness_pass_cnt / trials, 1),
            "phantom_fixes_caught": caught_cnt,
            "failure_code": code_seen,
            "restart_p50_ms": _pct(restarts, 50),
            "restart_p95_ms": _pct(restarts, 95),
            "http_p50_ms": _pct(https, 50),
            "db_p50_ms": _pct(dbs, 50),
            "total_min_ms": round(min(totals), 2),
            "total_p50_ms": _pct(totals, 50),
            "total_p95_ms": _pct(totals, 95),
            "total_max_ms": round(max(totals), 2),
            "total_mean_ms": round(statistics.mean(totals), 2),
            "total_stdev_ms": round(statistics.stdev(totals), 2) if len(totals) > 1 else 0.0,
        }

    if csv_out is not None:
        csv_out.parent.mkdir(parents=True, exist_ok=True)
        with csv_out.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    all_totals = [r["total_ms"] for r in rows]
    all_restarts = [r["restart_ms"] for r in rows]
    all_dbs = [r["db_ms"] for r in rows]
    phantom_total = sum(r["caught_phantom_fix"] for r in rows)
    defective_total = trials * sum(1 for s in SCENARIOS.values() if not s["expected_pass"])

    return {
        "python_version": sys.version.split()[0],
        "trials_per_scenario": trials,
        "total_runs": len(rows),
        "phantom_fixes_caught": phantom_total,
        "defective_runs_total": defective_total,
        "phantom_catch_rate_pct": round(100.0 * phantom_total / defective_total, 1),
        "overall_total_ms": {
            "min": round(min(all_totals), 2),
            "p50": _pct(all_totals, 50),
            "p95": _pct(all_totals, 95),
            "max": round(max(all_totals), 2),
            "mean": round(statistics.mean(all_totals), 2),
        },
        "overall_restart_ms": {
            "p50": _pct(all_restarts, 50),
            "p95": _pct(all_restarts, 95),
        },
        "overall_db_assert_ms": {
            "p50": _pct(all_dbs, 50),
            "p95": _pct(all_dbs, 95),
        },
        "csv_out": str(csv_out) if csv_out else None,
        "scenarios": summary_by_scenario,
    }


def dump_fixtures(out_dir: pathlib.Path) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "schema.sql").write_text(SCHEMA_SQL.strip() + "\n", encoding="utf-8")
    (out_dir / "scenarios.json").write_text(json.dumps(SCENARIOS, indent=2) + "\n", encoding="utf-8")
    (out_dir / "adk_endstate_evalset.json").write_text(
        json.dumps(build_adk_evalset(), indent=2) + "\n", encoding="utf-8"
    )
    return {
        "out_dir": str(out_dir),
        "files": ["schema.sql", "scenarios.json", "adk_endstate_evalset.json"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic Post-Restart End-State Eval Harness (brussels-grid-ledger)"
    )
    parser.add_argument("--self-test", action="store_true", help="Run all 12 built-in harness checks")
    parser.add_argument("--scenario", choices=sorted(SCENARIOS.keys()), help="Run one synthetic scenario")
    parser.add_argument("--kill-hard", action="store_true", help="Use SIGKILL instead of SIGTERM on restart")
    parser.add_argument("--benchmark", action="store_true", help="Run multi-trial restart latency & catch-rate benchmark")
    parser.add_argument("--trials", type=int, default=20, help="Trials per scenario for --benchmark (default: 20)")
    parser.add_argument("--csv-out", type=pathlib.Path, default=None, help="Write per-trial CSV output")
    parser.add_argument("--dump-fixtures", type=pathlib.Path, default=None, help="Export SQL schema, scenarios, and ADK evalset")
    parser.add_argument("--emit-adk-evalset", type=pathlib.Path, default=None, help="Write ADK EvalSet JSON file")

    # Live operator verification mode
    parser.add_argument("--verify-live", action="store_true", help="Verify an external daemon command + SQLite DB")
    parser.add_argument("--db", type=pathlib.Path, help="SQLite DB path for --verify-live")
    parser.add_argument("--cmd", type=str, help="Daemon command string (space-split) for --verify-live")
    parser.add_argument("--health-url", type=str, help="HTTP health URL for --verify-live")
    parser.add_argument("--sql", type=str, help="Read-only SQL assertion query returning 1 scalar")
    parser.add_argument("--expect", type=str, help="Expected string value of SQL scalar")

    # Internal fixture daemon flags
    parser.add_argument("--serve-fixture", type=str, default=None, help=argparse.SUPPRESS)
    parser.add_argument("--fixture-phase", type=str, default="post", help=argparse.SUPPRESS)
    parser.add_argument("--fixture-db", type=pathlib.Path, default=None, help=argparse.SUPPRESS)
    parser.add_argument("--fixture-port", type=int, default=0, help=argparse.SUPPRESS)

    args = parser.parse_args(argv)

    if args.serve_fixture:
        assert args.fixture_db is not None and args.fixture_port > 0
        return _serve_fixture_daemon(args.fixture_db, args.fixture_port, args.serve_fixture, args.fixture_phase)

    if args.self_test:
        rep = run_self_test()
        print(json.dumps(rep, indent=2))
        return 0 if rep["all_passed"] else 2

    if args.dump_fixtures:
        rep = dump_fixtures(args.dump_fixtures)
        print(json.dumps(rep, indent=2))
        return 0

    if args.emit_adk_evalset:
        args.emit_adk_evalset.parent.mkdir(parents=True, exist_ok=True)
        args.emit_adk_evalset.write_text(json.dumps(build_adk_evalset(), indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"written": str(args.emit_adk_evalset), "cases": len(SCENARIOS)}, indent=2))
        return 0

    if args.benchmark:
        rep = run_benchmark(max(2, args.trials), args.csv_out)
        print(json.dumps(rep, indent=2))
        return 0

    if args.scenario:
        res = run_scenario(args.scenario, kill_hard=args.kill_hard)
        print(json.dumps(dataclasses.asdict(res), indent=2))
        return 0 if res.passed else 2

    if args.verify_live:
        if not (args.db and args.cmd and args.health_url and args.sql and args.expect is not None):
            parser.error("--verify-live requires --db, --cmd, --health-url, --sql, and --expect")
        rep = verify_live_daemon(args.db, args.cmd.split(), args.health_url, args.sql, args.expect)
        print(json.dumps(rep, indent=2))
        return int(rep["exit_code"])

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

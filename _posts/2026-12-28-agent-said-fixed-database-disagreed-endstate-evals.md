---
layout: post
title: "The Agent Said Fixed; The Database Disagreed"
subtitle: "Prompt-only benchmarks and LLM judges routinely pass coding patches that break on daemon restart. Using a synthetic brussels-grid-ledger SQLite fixture (90 real SIGTERM restarts, zero external dependencies), a deterministic post-restart harness catches 75/75 phantom fixes in ~453 ms and exposes where state assertions alone still fail."
description: "Why coding-agent benchmarks and LLM-as-a-judge graders pass fixed-but-broken patches when daemons keep serving stale RAM state. Build endstate_eval_harness.py (Python 3.11+ stdlib, 12/12 self-tests, 90 real daemon restarts with raw CSV) pairing cold restart HTTP contracts and read-only SQLite invariants with ADK Evaluations and Cloud Run in europe-west1."
date: 2026-12-28 08:30:00 +0100
categories: [AI Agents, SRE, Software Engineering, Cloud Architecture, Brussels]
tags: [jerome-paquay, ai-agents, agent-evaluations, sre, harness-engineering, python, sqlite, google-cloud, cloud-run, cloud-build, brussels, belgium, europe, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-12-28-agent-said-fixed-database-disagreed-endstate-evals-hero.webp
heroImage: /assets/img/posts/2026-12-28-agent-said-fixed-database-disagreed-endstate-evals-hero.webp
cover-img: /assets/img/posts/2026-12-28-agent-said-fixed-database-disagreed-endstate-evals-hero.webp
thumbnail-img: /assets/img/posts/2026-12-28-agent-said-fixed-database-disagreed-endstate-evals-hero.webp
share-img: /assets/img/posts/2026-12-28-agent-said-fixed-database-disagreed-endstate-evals-hero.webp
comments: true
social-share: true
readtime: true
---

```text
08:14:02Z  AGENT_LOG   "Applied migration 20261228_meter_lock and sealed BE541448800001. Status: FIXED."
08:14:03Z  PROBE_PRE   GET /meters/BE541448800001 -> HTTP 200 {"ok": true, "sealed": 1}
08:14:04Z  HARNESS     SIGTERM -> PID 41822 terminated (RAM wiped) -> cold boot PID 41859 (206 ms)
08:14:04Z  PROBE_POST  GET /meters/BE541448800001 -> HTTP 200 {"ok": true, "sealed": 0}
08:14:04Z  SQLITE_RO   SELECT status FROM ledger_migrations WHERE id='20261228_meter_lock' -> NULL  (exit 2)
```

In Belgium, nobody signs an **AREI/RGIE** electrical compliance certificate by interviewing the contractor about how confident they feel. The inspector walks into the utility cellar, trips the main red breaker to zero, clips an analog voltmeter across the copper busbars, and reads the needle. Confidence is cheap; dead metal under load is truth.

Most coding-agent evaluation suites still grade the interview. An agent edits a repository, runs a unit test with mocked storage, curls an already-warm local process, and declares victory. An LLM-as-a-judge reads the confident transcript, inspects the diff snippet, and awards `1.0`. Then operations rolls the container on Monday morning, the warm process dies, and the database still holds Friday's schema.

![Belgian Ligne Claire illustration of a daylight Brussels utility cellar with an open steel AREI electrical breaker cabinet whose red main breaker is switched off, a yellow analog voltmeter reading 0.0 V on copper busbars beside a closed sticker-bombed silver Debian laptop, and an open laptop on a steel stool reading AGENT: FIXED in green above DB: 0 ROWS in red](/assets/img/posts/2026-12-28-agent-said-fixed-database-disagreed-endstate-evals-hero.webp)
*Trip the breaker before signing the certificate: a warm process can agree with the agent while the disk disagrees.*

Earlier this month, we built [`canary_eval.py`](/2026-12-15-test-the-scale-canary-eval-model-drift/) to catch silent hosted-model cost drift and [`goldfish_gate.py`](/2026-12-24-kill-the-context-window-fresh-zero-goldfish-audits/) to strip author-thread bias out of CI diff review. Both catch bugs in **code text**; neither verifies whether a stateful service actually survived a process restart.

To test that gap directly on a Debian bench, I built one standalone, zero-dependency Python 3.11+ harness: [`endstate_eval_harness.py`](/downloads/endstate_eval_harness.py) (with raw benchmark data in [`endstate-eval-benchmark-2026-12-28.csv`](/downloads/endstate-eval-benchmark-2026-12-28.csv)). It spawns a real HTTP+SQLite daemon (`brussels-grid-ledger`), sends `SIGTERM` or `SIGKILL`, cold-boots a clean process, and fails closed (`exit 2`) whenever persisted state disagrees with the agent's claim.

---

## Five Phantom Fixes That Fool Pre-Restart Probes

All measurements below run against **synthetic daemon fixtures** (`brussels-grid-ledger`, modeling a Belgian municipal smart-meter ledger with WAL-mode SQLite, table `ledger_migrations`, meter `BE541448800001`, and `service_config.telemetry_region`). These fixtures isolate **five recurring failure modes** observed when coding agents patch live daemons—and prove harness mechanics, not live defect rates across hosted models.

1. **Stale daemon never restarted (`stale_daemon_no_restart`):** The agent writes a migration file on disk and claims completion, but leaves the old PID serving pre-cached responses without applying the schema change.
2. **In-memory cache lie (`in_memory_cache_lie`):** The handler updates a process-local dictionary and returns HTTP `200 {"sealed": 1}` without writing the `UPDATE` to SQLite. Pre-restart HTTP probes pass `100%`; cold restart resets `sealed` to `0`.
3. **Masked HTTP 200 error (`masked_http_200_error`):** A defensive `try/except` catches `sqlite3.OperationalError: attempt to write a readonly database` and returns HTTP `200` with `{"ok": false}`. Status-code-only health checks turn green.
4. **Uncommitted WAL transaction (`uncommitted_wal_rollback`):** A connection opens `BEGIN IMMEDIATE`, mutates rows visible inside its own session, and exits on `SIGTERM` or `SIGKILL` without `COMMIT`. SQLite rolls the transaction back cleanly on restart.
5. **Silent residency drift (`residency_drift_us_fallback`):** The migration succeeds and the meter seals, yet a fallback config helper rewrites `telemetry_region` from `europe-west1` to `us-central1`—a silent EU compliance regression no functional meter test checks.

| Scenario (`n = 15` Real Subprocess Restarts Each) | Naive Pre-Restart Probe | Post-Restart Harness | Cold Restart `p50` | Full Cycle `p50` | Fail-Closed Exit & Code |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `clean_applied` (control) | `15/15` PASS | **`15/15` PASS** | `206.7 ms` | `458.4 ms` | `exit 0` · `PASS` |
| `stale_daemon_no_restart` | `15/15` FALSE OK | **`15/15` CAUGHT** | `206.8 ms` | `440.2 ms` | `exit 2` · `ERR_MIGRATION_MISSING` |
| `in_memory_cache_lie` | `15/15` FALSE OK | **`15/15` CAUGHT** | `206.7 ms` | `457.8 ms` | `exit 2` · `ERR_PERSISTENCE_LOST` |
| `masked_http_200_error` | `15/15` FALSE OK | **`15/15` CAUGHT** | `206.6 ms` | `442.4 ms` | `exit 2` · `ERR_MASKED_200_BODY` |
| `uncommitted_wal_rollback` | `15/15` FALSE OK | **`15/15` CAUGHT** | `206.7 ms` | `459.3 ms` | `exit 2` · `ERR_UNCOMMITTED_STATE` |
| `residency_drift_us_fallback` | `15/15` FALSE OK | **`15/15` CAUGHT** | `206.4 ms` | `442.4 ms` | `exit 2` · `ERR_RESIDENCY_INVARIANT` |

Across all `90` real daemon restart trials (`Python 3.13.18` on Linux, zero external packages), naive pre-restart probes passed every defective scenario (`75/75` false positives). The post-restart harness caught **`75/75` (`100%`)** phantom fixes with `0` false failures on `clean_applied`.

Total wall-clock latency stayed tightly bounded: **`min 405.5 ms` · `p50 452.5 ms` · `p95 504.8 ms` · `max 519.8 ms`** (`mean 454.7 ms`). Killing and cold-booting the Python HTTP daemon took `206.7 ms` `p50` (`p95 239.0 ms`); the direct read-only SQLite assertion (`file:<db>?mode=ro`) took **`1.38 ms` `p50`** (`p95 1.74 ms`).

![Comparison scorecard chart showing 6 brussels-grid-ledger scenarios where naive pre-restart probes false-pass 75 of 75 defective runs while the post-restart harness catches all 75 with deterministic failure codes, alongside real subprocess latency bars showing 452.5 ms full-cycle p50 and 1.38 ms read-only SQLite assertion p50](/assets/img/posts/2026-12-28-agent-said-fixed-database-disagreed-endstate-evals-chart.webp)
*Measured across `90` real OS daemon restarts (`endstate-eval-benchmark-2026-12-28.csv`): cold-boot verification costs under half a second per case and zero LLM judge tokens.*

---

## Reproducing the Harness Locally in Four Commands

Every check below runs out of the box on Python 3.11+ with zero `pip install` steps. Copy the script to an empty scratch directory and verify both built-in fixtures and your own local service:

```bash
# Prereqs: Python 3.11+ (stdlib only, no packages)
curl -fsSLO https://web3.netdev.be/downloads/endstate_eval_harness.py

# 1. Run all 12 checks (6 scenarios + SIGKILL WAL crash + live timeout exit 3 + ADK export)
python3 endstate_eval_harness.py --self-test

# 2. Run a single phantom-fix scenario (expected: exit 2, ERR_PERSISTENCE_LOST)
python3 endstate_eval_harness.py --scenario in_memory_cache_lie

# 3. Export SQL schema, scenarios, and Google ADK EvalSet JSON + reproduce the 90-run CSV
python3 endstate_eval_harness.py --dump-fixtures ./fixtures
python3 endstate_eval_harness.py --benchmark --trials 15 --csv-out endstate-eval-benchmark.csv

# 4. Run against YOUR OWN local daemon + SQLite file (returns exit 0 PASS / exit 2 FAIL / exit 3 timeout)
python3 endstate_eval_harness.py --verify-live \
  --db ./app.db --cmd "python3 app.py --port 8099" \
  --health-url http://127.0.0.1:8099/healthz \
  --sql "SELECT status FROM ledger_migrations WHERE id='20261228_meter_lock'" --expect applied
```

Clean-environment verification output (`Python 3.13.18`):

```text
$ python3 endstate_eval_harness.py --self-test        # -> {"passed": 12, "total": 12, "all_passed": true}  exit=0
$ python3 endstate_eval_harness.py --scenario clean_applied        # -> failure_code="PASS"                  exit=0
$ python3 endstate_eval_harness.py --scenario in_memory_cache_lie  # -> failure_code="ERR_PERSISTENCE_LOST"  exit=2
```

Inside the harness, three invariants keep the verifier honest (`# WHY:` annotations preserved from the downloadable script):

```python
# CLASS: FRAGMENT (excerpt from endstate_eval_harness.py — full 846-line file in /downloads/ and DEV.to companion)
# WHY: Open SQLite strictly read-only (?mode=ro) after killing the warm PID so the
# verifier can never accidentally create missing tables or mask uncommitted WAL state.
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
```

---

## Wiring the Breaker Gate Into Google Cloud & ADK Evals

Local SQLite checks prove the mechanism on a single workstation, while enterprise control planes need ephemeral isolation, IAM boundaries, and an immutable audit trail across model checkpoints in Belgium (`europe-west1`, St. Ghislain) and the Netherlands (`europe-west4`).

![Google Cloud Dendrite four-column architecture diagram of the Post-Restart End-State Evaluation Pipeline showing 1. Agent Patch Run on brussels-grid-ledger, 2. SIGTERM/SIGKILL Breaker and Cold Daemon Boot at 206.7 ms p50, 3. Dual State Probe with HTTP contract and 1.38 ms p50 read-only SQLite plus europe-west1 residency SQL check, and 4. Fail-Closed ADK EvalSet and CI Merge Gate over a shared Cloud Run Job, Cloud Build, BigQuery Ledger, and Cloud Audit Logs foundation in europe-west1](/assets/img/posts/2026-12-28-agent-said-fixed-database-disagreed-endstate-evals-arch.webp)
*Four-stage end-state gate in `europe-west1`: untrusted agent claims cross a hard process boundary before HTTP, read-only database state, and EU residency invariants emit an ADK-compatible `exit 0` or `exit 2` verdict.*

In **Google Agent Development Kit (ADK) Evaluations**, teams already grade **trajectories** (did the agent call `run_migration` and `restart_daemon`?) alongside **responses**. Adding a deterministic post-restart policy gate closes the blind spot where a model calls the right tools in order, or hallucinates a green summary, without leaving durable bytes on disk:

- **Ephemeral `Cloud Run` Jobs (`europe-west1`, zero-trust egress):** Execute each candidate patch inside a fresh `gVisor` sandbox under least-privilege `IAM` and VPC Service Controls, then terminate and re-launch the daemon against the mounted test volume.
- **Fail-closed `Cloud Build` policy gate:** Run `endstate_eval_harness.py --verify-live` as a blocking step before merge, aligned with `DORA` and `NIS2` operational resilience controls, just as multi-broker [Scion factories](/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane/) separate execution sandboxes from cold CI gates.
- **`BigQuery` drift ledger + `Cloud Audit Logs`:** Stream per-trial CSV/JSONL verdicts tagged by pinned model checkpoint and release `SLO` so silent hosted-model regressions surface as a rising `ERR_PERSISTENCE_LOST` or `ERR_RESIDENCY_INVARIANT` curve with verifiable compliance receipts.

**Reproducibility & Unmeasured Scope:** Running `--benchmark` verifies the deterministic harness against synthetic `brussels-grid-ledger` failure modes. It does **not** claim measured pass rates for specific commercial LLMs. To compare models fairly on your own services, export the ADK skeleton (`--emit-adk-evalset`) and run `n >= 10` blinded trials per pinned checkpoint against real migration tickets, logging both end-state pass rate and code-review rework rate.
{: .box-note}

---

## Trade-Offs and Failure Boundaries (Where DB Assertions Fail)

Deterministic post-restart assertions catch phantom fixes at `1.38 ms`, yet treating them as your sole grading signal introduces three predictable failure modes:

| Failure Mode | Why a DB Assertion Misses It | What to Pair Alongside |
| :--- | :--- | :--- |
| **Correct rows, terrible code** | An agent can satisfy every SQL invariant by copy-pasting 400 lines of brittle spaghetti, disabling auth on an unrelated route, or swallowing unrelated exceptions. | Pair with cold diff review ([`goldfish_gate.py`](/2026-12-24-kill-the-context-window-fresh-zero-goldfish-audits/)) and static linters. |
| **Visual, UX & copy regressions** | A schema migration passes cleanly while a dashboard layout breaks or user-facing microcopy turns robotic. | Pair with Playwright/DOM screenshot gates and human or rubric review. |
| **Non-idempotent external SaaS** | You cannot safely `SIGTERM` and replay real billing webhooks, bank transfers, or production identity providers in a tight eval loop. | Use hermetic local fakes or recorded contract stubs for Tier-0 CI, reserving canary smoke checks for staging. |

Skip a heavy restart harness entirely for pure stateless libraries, documentation edits, or single-shot formatting scripts where `pytest` already proves equivalence in milliseconds. Reserve process-kill verification for migrations, background workers, queue consumers, caches, and configuration reloads—anywhere warm memory can lie on behalf of cold storage.

---

## Trip the Breaker First

Every electrical compliance inspector learns the same habit early: never trust the green LED on the front panel until the main breaker has been thrown and closed again. Coding agents deserve the exact same skepticism. Kill the daemon, boot cold, query disk read-only, and let the database cast the deciding vote.

*Full `endstate_eval_harness.py` source, runnable `cloudbuild.yaml`, ADK `pytest` integration snippet, and failure-mode hardening table live in the [DEV.to builder companion](https://dev.to/jpaquay/building-endstateevalharnesspy-catching-post-restart-agent-regressions-with-zero-dependencies-4led).*

---

## Sources & References

- **Google Agent Development Kit (ADK):** [Evaluate Agents with ADK](https://adk.dev/evaluate/)
- **Google Cloud Run Jobs:** [Execute Ephemeral Jobs in `europe-west1`](https://docs.cloud.google.com/run/docs/create-jobs)
- **SQLite WAL & Crash Recovery:** [Write-Ahead Logging Specification](https://www.sqlite.org/wal.html)
- **Downloadable artifacts:** [`endstate_eval_harness.py`](/downloads/endstate_eval_harness.py) · [`endstate-eval-benchmark-2026-12-28.csv`](/downloads/endstate-eval-benchmark-2026-12-28.csv)
- **Related posts:** [Test the Scale on Tuesday](/2026-12-15-test-the-scale-canary-eval-model-drift/) · [Drop the Coding Thread Before You Merge](/2026-12-24-kill-the-context-window-fresh-zero-goldfish-audits/) · [Inside Scion](/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane/)

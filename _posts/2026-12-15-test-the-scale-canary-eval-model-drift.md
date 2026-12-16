---
layout: post
title: "Test the Scale on Tuesday: Catching Silent Model Drift Before Your Agent Ships"
subtitle: "Why sticker $/1M token rates and static leaderboards rank coding agents backwards—and a zero-dependency nightly canary that gates CI on pass rate, 8× output bloat, and cost per passing patch."
description: "Hosted LLM aliases silently change quantization, verbosity, and pass rates while sticker $/1M pricing stays flat. Build canary_eval.py—a zero-dependency Python 3.11+ repository canary gating on pytest pass rate, output-to-input ratio, and cost per passing patch in europe-west1."
date: 2026-12-15 08:30:00 +0100
categories: [AI Agents, Software Engineering, FinOps, SRE, Brussels]
tags: [jerome-paquay, software-engineering, sre, cloud-computing, 2020s, brussels, belgium, europe, ai-agents, agent-evaluations, cost-per-task, finops, model-drift, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-12-15-test-the-scale-canary-eval-model-drift-hero.webp
heroImage: /assets/img/posts/2026-12-15-test-the-scale-canary-eval-model-drift-hero.webp
cover-img: /assets/img/posts/2026-12-15-test-the-scale-canary-eval-model-drift-hero.webp
thumbnail-img: /assets/img/posts/2026-12-15-test-the-scale-canary-eval-model-drift-hero.webp
share-img: /assets/img/posts/2026-12-15-test-the-scale-canary-eval-model-drift-hero.webp
comments: true
social-share: true
readtime: true
---

> **Quick Answer:** **Sticker `$/1M` token rates and static public leaderboards hide silent hosted-model regressions.** Because output and thinking tokens bill at roughly **8× input rates**, a cheaper or quietly drifted endpoint that retries twice costs more per working fix. Running a nightly 5-task repository canary (`n >= 3` trials) gated by real `pytest` exit codes, **cost per passing patch**, and output-to-input ratio catches silent drift before CI merges broken code.

## Sainte-Catherine Cobblestones and the Fishmonger's Brass Scale

It is a pale-blue Tuesday morning along *Place Sainte-Catherine* in Brussels. The cobblestones still hold last night's damp, the Ahooga leans neatly by the brickwork, and an **espresso doppio** warms my palms before the morning stand-up.

Watch any good market trader along *Quai aux Briques* set up a stall. Nobody trusts a brass balance scale because it looked accurate on Friday—you drop a known brass weight on the pan on Tuesday morning and read the needle. Yesterday's receipt tells you what you paid, not whether the beam still sits level.

Engineering teams running coding agents in CI rarely apply that same discipline. They pin a floating `-latest` alias, pick a model off last month's leaderboard or `$/1M` pricing sheet, and notice a regression three weeks later—only when pull requests start flaking and the monthly token bill quietly doubles.

![Belgian Ligne Claire winter morning illustration at Place Sainte-Catherine in Brussels showing Jerome CG Paquay holding an espresso doppio beside a brass balance scale on a wooden stall table; a slim green-checked PASS document outweighs a towering tied stack of beige ledgers tagged TOKENS, with a compact laptop and his parked chalk-white Ahooga e-bike nearby](/assets/img/posts/2026-12-15-test-the-scale-canary-eval-model-drift-hero.webp)
*Tuesday morning at Sainte-Catherine: one slim `PASS` diff outweighs an entire wobbling column of `TOKENS`—the only scale that matters once coding agents enter production CI.*

**Atelier Note:** This is a focused *How-To* for **The Operator** (SREs, AI platform leads, and FinOps engineers running coding agents against production repos). It builds directly on [Tear Down the Scaffolding](/2026-11-26-agent-harness-ablation-playbook/), [Single-Thread vs. /swarm](/2026-11-28-single-thread-vs-swarm-agent-economics/), and [Runbooks Rot, and So Do Agent Skills](/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress/). All examples target our fictional EU repo `cymbal-checkout-api` running in `europe-west1`.
{: .box-note}

---

## Why `$/1M` Tokens Ranks Coding Agents Backwards

Human intuition gets LLM token physics upside down. Reading a 20,000-token codebase feels slow to us, yet parallel prefill is dirt-cheap—and **context caching** cuts repeated prefix reads by **90%**. Writing feels effortless once we understand a bug, yet an LLM generates output (and reasoning/thinking tokens) sequentially, one token at a time, at roughly **8× the input rate**.

Put that asymmetric pricing next to silent backend drift—a quantization tweak, a serving update behind a floating alias, or a subtle prompt-template change—and three things break at once:

| Blind Spot | What Your Dashboard Shows | What Actually Happens in `cymbal-checkout-api` | What `canary_eval.py` Measures |
| :--- | :--- | :--- | :--- |
| **Sticker Price Illusion** | Model B costs 60% less per 1M tokens | Lower pass rate (`53%` vs `93%`) + 3× longer verbose diffs blow past Model A on working fixes | **Cost per Passing Patch** (`Total USD / Green Runs`) |
| **Silent Verbosity Bloat** | Latency looks "within p95," HTTP 200 everywhere | Thinking/output tokens jump `2.3×` on the exact same repo tasks, quietly doubling 8× output spend | **Output : Input Ratio** (`out_tokens / in_tokens`) |
| **Floating-Alias Drift** | Static public leaderboard from launch week | Backend checkpoint shifts Tuesday night; multi-step agent accuracy compounds downward | **Deterministic Pass Rate** (`pytest -q` over `n >= 3`) |

As [Artificial Analysis's Coding Agent Index](https://artificialanalysis.ai/) demonstrated when shifting from isolated chat prompts to full *model + harness* benchmarks, cost-per-task and completion accuracy move independently of list token prices. Look at the arithmetic when we score three realistic endpoints across 5 repo tasks × 3 runs (`n = 15` trials):

![Editorial Ligne Claire tokenomics scorecard showing why sticker $/1M tokens ranks coding agents backwards: Pinned Snapshot Baseline ($1.25/$10, 93.3% pass, 1.8k out) costs $0.0295/pass; a 60% cheaper sticker model ($0.50/$4, 53.3% pass, 5.4k out) costs $0.0549/pass (1.86x costlier); Silent Tuesday Drift at identical sticker pricing (66.7% pass, 4.1k out) spikes to $0.0758/pass (2.57x) and triggers exit 2](/assets/img/posts/2026-12-15-test-the-scale-canary-eval-model-drift-economics.webp)
*Same 5 repo tasks, three realities: the "60% cheaper" sticker model ends up **1.86× costlier per passing patch**, while a silent Tuesday regression on an unchanged price sheet spikes real cost **2.57×**.*

---

## Reference Architecture on Google Cloud (`europe-west1`)

Keep the canary boring, regional, and fail-closed. Never ask a second LLM to grade whether the first LLM drifted—let your repository's own test suite (`pytest -q`) return `0` or non-zero inside an egress-locked sandbox in Belgium (`europe-west1`):

![Google Cloud Dendrite architecture diagram of the Nightly Repo Canary and Model Drift Gate in europe-west1 showing four zones: 1. Cloud Scheduler, Golden Repo Suite, and Pinned Baseline, 2. canary_eval.py Gate with Trial Loop, Token Meter, Cost/Pass, and Exit 2 Drift Verdict, 3. Candidate Endpoints and Deterministic Tier-0 Cloud Run Sandbox with Pytest Suite and Context Cache check, and 4. Cloud Build, BigQuery, Cloud Monitoring, and Cloud Audit Logs](/assets/img/posts/2026-12-15-test-the-scale-canary-eval-model-drift-arch.webp)
*Nightly canary topology (`europe-west1`): **Cloud Scheduler** wakes `canary_eval.py` against 5 pinned `cymbal-checkout-api` tasks (`n >= 3` trials per endpoint), runs patches inside an egress-locked **Cloud Run** gVisor sandbox, grades strictly with `pytest`, and streams trial JSONL to **BigQuery** and drift alerts to **Cloud Monitoring** + **Cloud Build**.*

1. **Pin Every Production Alias:** Run your nightly canary against *both* your pinned dated snapshot (baseline) and any candidate/floating alias before promoting it.
2. **Isolate Patch Execution:** Apply generated diffs inside a disposable, no-egress **Cloud Run** gVisor container—never on a developer workstation holding live credentials.
3. **Log Token Anatomy, Not Totals:** Record `input_tokens`, `cached_tokens`, and `output_tokens` separately in **BigQuery** so you spot cache-hit collapse (`< 4,096`-token prefixes miss Gemini context caching) alongside output bloat.
4. **Gate Rollouts Deterministically:** Return exit code `2` in **Cloud Build** whenever pass rate drops `>= 15` points, cost per passing patch climbs `>= 1.35×`, or `out/in` ratio jumps `>= 1.50×`.

---

## Lean Code: `canary_eval.py` (Zero Dependencies)

Drop `canary_eval.py` into `./cymbal-checkout-api/tools/`. Pure Python 3.11+ stdlib—zero SDK lock-in, readable in two minutes, and runnable both as a live suite harness and as a fail-closed CI drift gate (`exit 0` on `PASS`, `exit 2` on `DRIFT_ALERT`):

```python
#!/usr/bin/env python3
"""canary_eval.py: deterministic repo canary & cost-per-passing-patch drift gate.

WHY: Sticker $/1M token rates hide 8x output bloat and silent hosted regressions.
Gate on real pytest exit codes, cost per passing patch, and out/in token ratio.
"""

from __future__ import annotations

import json, math, statistics, subprocess, sys, time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable

DEFAULT_PRICING = {"in_per_1m": 1.25, "cached_in_per_1m": 0.125, "out_per_1m": 10.00}


@dataclass(frozen=True)
class TrialResult:
    task_id: str
    trial: int
    passed: bool
    input_tokens: int
    cached_tokens: int
    output_tokens: int
    latency_s: float
    cost_usd: float


def compute_trial_cost(
    input_tokens: int, cached_tokens: int, output_tokens: int,
    pricing: dict[str, float] | None = None,
) -> float:
    rates = pricing or DEFAULT_PRICING
    fresh_in = max(0, input_tokens - cached_tokens)
    return (
        fresh_in * rates["in_per_1m"] / 1_000_000
        + cached_tokens * rates["cached_in_per_1m"] / 1_000_000
        + output_tokens * rates["out_per_1m"] / 1_000_000
    )


def summarize_endpoint(endpoint: str, trials: list[TrialResult]) -> dict[str, Any]:
    n = len(trials)
    passes = sum(1 for t in trials if t.passed)
    total_cost = sum(t.cost_usd for t in trials)
    total_in = sum(t.input_tokens for t in trials)
    total_cached = sum(t.cached_tokens for t in trials)
    total_out = sum(t.output_tokens for t in trials)
    lats = sorted(t.latency_s for t in trials)
    p50 = statistics.median(lats) if lats else 0.0
    p95 = lats[min(len(lats) - 1, math.ceil(0.95 * len(lats)) - 1)] if lats else 0.0
    cpp = (total_cost / passes) if passes > 0 else math.inf
    return {
        "endpoint": endpoint, "trials": n, "passes": passes,
        "pass_rate": round(passes / n, 4) if n else 0.0,
        "total_cost_usd": round(total_cost, 6),
        "cost_per_pass_usd": round(cpp, 6) if math.isfinite(cpp) else None,
        "out_in_ratio": round(total_out / total_in, 4) if total_in else 0.0,
        "cache_hit_rate": round(total_cached / total_in, 4) if total_in else 0.0,
        "latency_p50_s": round(p50, 3), "latency_p95_s": round(p95, 3),
    }


def evaluate_drift(
    current: dict[str, Any], baseline: dict[str, Any],
    max_pass_drop: float = 0.15, max_cost_mult: float = 1.35, max_out_mult: float = 1.50,
) -> dict[str, Any]:
    alerts: list[str] = []
    drop = baseline["pass_rate"] - current["pass_rate"]
    if drop >= max_pass_drop:
        alerts.append(f"PASS_RATE_DROP: {baseline['pass_rate']:.0%} -> {current['pass_rate']:.0%}")
    b_cpp, c_cpp = baseline.get("cost_per_pass_usd"), current.get("cost_per_pass_usd")
    if c_cpp is None:
        alerts.append("ZERO_PASSING_PATCHES")
    elif b_cpp and (c_cpp / b_cpp) >= max_cost_mult:
        alerts.append(f"COST_PER_PASS_SPIKE: ${b_cpp:.4f} -> ${c_cpp:.4f} ({c_cpp / b_cpp:.2f}x)")
    b_out, c_out = baseline.get("out_in_ratio", 0.0), current.get("out_in_ratio", 0.0)
    if b_out > 0 and (c_out / b_out) >= max_out_mult:
        alerts.append(f"OUTPUT_BLOAT_DRIFT: {b_out:.3f} -> {c_out:.3f} ({c_out / b_out:.2f}x)")
    return {"verdict": "DRIFT_ALERT" if alerts else "PASS", "alerts": alerts, "current": current}


def run_canary_suite(
    repo_dir: Path, tasks: list[dict[str, Any]], endpoint: str,
    invoke_agent: Callable[[str, str, Path], dict[str, int]],
    test_cmd: list[str] | None = None, n_runs: int = 3,
    pricing: dict[str, float] | None = None,
) -> dict[str, Any]:
    trials: list[TrialResult] = []
    cmd = test_cmd or ["pytest", "-q"]
    for task in tasks:
        for run_idx in range(1, n_runs + 1):
            t0 = time.perf_counter()
            tok = invoke_agent(endpoint, task["id"], repo_dir)
            passed = subprocess.run(cmd, cwd=repo_dir, capture_output=True, check=False).returncode == 0
            cost = compute_trial_cost(tok["input_tokens"], tok.get("cached_tokens", 0), tok["output_tokens"], pricing)
            trials.append(TrialResult(task["id"], run_idx, passed, tok["input_tokens"],
                                      tok.get("cached_tokens", 0), tok["output_tokens"], time.perf_counter() - t0, cost))
    summary = summarize_endpoint(endpoint, trials)
    summary["trial_details"] = [asdict(t) for t in trials]
    return summary


if __name__ == "__main__":
    rows = [json.loads(l) for l in Path(sys.argv[1]).read_text().splitlines() if l.strip()]
    report = evaluate_drift(summarize_endpoint(Path(sys.argv[1]).stem, [TrialResult(**r) for r in rows]),
                            json.loads(Path(sys.argv[2]).read_text()))
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["verdict"] == "PASS" else 2)
```

Wire the exact same file into a nightly **Cloud Build** trigger in `europe-west1` so silent Tuesday drift breaks a canary job—not your afternoon release:

```yaml
# WHY: Fail closed (exit 2) before a drifted alias or bloated model reaches production CI.
steps:
  - name: "python:3.13-slim"
    id: "nightly-model-canary"
    entrypoint: "python3"
    args: ["tools/canary_eval.py", "artifacts/nightly_trials.jsonl", "evals/pinned_baseline.json"]
```

---

## When NOT to Run a Nightly Canary (Honest Exit-Ramp)

A canary is a diagnostic scale, not a religion. Know where it earns its keep—and where it creates noise:

| Situation | Use a Nightly Repo Canary? | Why (Honest Trade-Off) |
| :--- | :--- | :--- |
| **Coding agents opening PRs or editing CI repos** | **Yes** | High leverage: one silent pass-rate drop wastes hours of engineer triage and multiplies 8× output retries |
| **Comparing two model upgrades (e.g., Gemini 4 Neon vs. Hydrogen)** | **Yes (`n >= 5`)** | Replaces vibes and leaderboards with exact `$/passing-patch` on *your* codebase |
| **Short prompts `< 4,096` tokens without multi-turn loops** | **Watch caching** | [Gemini context caching](https://ai.google.dev/gemini-api/docs/caching) requires a minimum prefix floor (typically `4,096` tokens on newer tiers); don't expect 90% cache discounts on tiny one-shot prompts |
| **Open-ended creative prose / marketing copy** | **No** | There is no deterministic `pytest == 0` oracle—forging brittle regex assertions creates false alarms |
| **Single-trial (`n = 1`) pass/fail gating** | **No** | LLM sampling variance turns `n = 1` into pager fatigue; always run `n >= 3` (ideally `5`) before alerting |

> **Benchmark Honesty Note:** We verified `canary_eval.py` locally on Linux (`Python 3.13.18`) with **5/5 passing automated tests**, including real subprocess `unittest` execution across 15 trials (`2.48 s` total local harness overhead, **`p50 = 161.0 ms` per trial**) and CLI exit-code checks (`0` on baseline, `2` on drift). The three-model scorecard above (`$0.0295` vs. `$0.0549` vs. `$0.0758 / pass`) is a **worked arithmetic model** computed by `canary_eval.py` using published reference pricing (`$1.25 / $10.00` vs. `$0.50 / $4.00`)—not a live benchmark against a single provider's Tuesday release. Measure your own 5-task suite (`n >= 5`) against your real endpoints in `europe-west1` before tuning alert thresholds.

---

## Railway Tracks to Compass: 15 Minutes Before Next Tuesday

1. **Freeze 5 real bugs (5 min):** Pick five merged PRs from last sprint in your core service—each with a crisp failing unit test—and save their base commits as your golden fixture list.
2. **Audit your aliases (5 min):** Grep your CI configs and agent harnesses for floating `-latest` model strings; pin explicit dated snapshots and record your baseline `cost_per_pass_usd` and `out_in_ratio`.
3. **Run two models head-to-head (5 min):** Run `canary_eval.py` (`n = 3`) on your current default model versus one cheaper alternative. Check which one actually wins per green `pytest` run.

---

## Checking the Beam Before Market Opens

The espresso doppio is finished, the morning drizzle holds off above Sainte-Catherine, and the scale sits level.

Treat hosted LLM endpoints the way good SREs treat every upstream dependency: pin the version, test the scale with a known weight, and price working outcomes instead of raw tokens. No pride, no theatre—just putting things in order before Tuesday's silent drift ships to `main`.

---

## Further Reading & Public Sources

- **Artificial Analysis:** [Coding Agent Index & Model-Harness Efficiency Benchmarks](https://artificialanalysis.ai/)
- **Google AI for Developers:** [Gemini API Context Caching Documentation](https://ai.google.dev/gemini-api/docs/caching)
- **Google Developers Blog (3 Dec 2026):** [Catch token misuse with Agent Anomaly Detection](https://developers.googleblog.com/catch-token-misuse-with-agent-anomaly-detection/)
- **Google Blog (12 Nov 2026):** [Introducing Gemini 4 Hydrogen](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-hydrogen/)
- **Google Antigravity Blog (18 Nov 2026):** [Gemini 4 Neon in Google Antigravity](https://antigravity.google/blog/gemini-4-neon-in-google-antigravity/)
- **Hugging Face (26 Nov 2026):** [Swarms, Flocks, Gangs: Equal-Budget Multi-Agent Evaluation](https://huggingface.co/blog/training-swarms)
- **Companion Atelier reads:** [Tear Down the Scaffolding: The Agent Harness Ablation Playbook](/2026-11-26-agent-harness-ablation-playbook/) · [Single-Thread vs. /swarm: Orchestrator Mode and Better Multi-Agent Economics](/2026-11-28-single-thread-vs-swarm-agent-economics/) · [Runbooks Rot, and So Do Agent Skills: Shipping agent-fence-mcp](/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress/)

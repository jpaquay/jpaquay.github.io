---
layout: post
title: "Single-Thread vs. /swarm: Orchestrator Mode and Better Multi-Agent Economics"
subtitle: "Why naive swarms lose on shared state, how Google Antigravity Orchestrator mode and heterogeneous workers push the agentic workhorse further, and a reproducible cost_per_merged_pr.py harness."
description: "Brute-force coding swarms burn tokens on merge rework and duplicate context hydration. Learn how Antigravity Orchestrator mode stretches a single session vertically, how heterogeneous /swarm and /run-workflow brighten the path to parallel engineering, and how to run an equal-budget FinOps audit on Google Cloud."
date: 2026-11-28 17:30:00 +0100
categories: [AI Agents, Software Engineering, FinOps, Brussels]
tags: [jerome-paquay, software-engineering, cloud-computing, tech-governance, 2020s, brussels, belgium, europe, ai-agents, multi-agent-systems, antigravity, orchestrator, agent-swarm, cost-per-task, finops, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-11-28-single-thread-vs-swarm-agent-economics-hero.webp
heroImage: /assets/img/posts/2026-11-28-single-thread-vs-swarm-agent-economics-hero.webp
cover-img: /assets/img/posts/2026-11-28-single-thread-vs-swarm-agent-economics-hero.webp
thumbnail-img: /assets/img/posts/2026-11-28-single-thread-vs-swarm-agent-economics-hero.webp
share-img: /assets/img/posts/2026-11-28-single-thread-vs-swarm-agent-economics-hero.webp
comments: true
social-share: true
readtime: true
---

> **Quick Answer:** **Brute-force coding swarms cloning identical frontier models onto shared files routinely lose to one clean session on cost per merged, test-passing PR.** Late-2026 winners rely on role-specialized orchestration: stretch one session vertically with **Google Antigravity Orchestrator mode** (frontier planner + fast executor), then deploy heterogeneous **`/swarm`** worktrees and scripted **`/run-workflow`** pipelines strictly on disjoint slices.

## Quai aux Briques, a Narrow Cobblestone Arch, and the Peloton Illusion

Saturday morning along *Quai aux Briques* near *Sainte-Catherine* in Brussels: matte off-white **Ahooga** parked by the brick wharf, pocket notebook open, and a short **espresso doppio** steaming before the rain arrives.

Watch Brussels bicycle traffic for five minutes and you get a cleaner distributed-systems lesson than most keynotes. Push four couriers into a narrow cobblestone arch off the quay and handlebars lock, panniers scrape brick, and one calm commuter clears the alley in half the time. Thirty meters right, on the wide four-lane waterfront boulevard, a peloton cruises abreast at full speed with zero interference.

Coding agents obey identical physics. Type `/swarm` (or spin up `git worktree` subagents) and parallelism feels effortless—until Monday's bill asks whether four agents cooperated or charged 4× tokens to untangle a pileup. **Antigravity Orchestrator mode**, **heterogeneous `/swarm`**, and **scripted `/run-workflow`** offer a disciplined path.

![Belgian Ligne Claire morning illustration along Quai aux Briques in Brussels showing Jerome CG Paquay with an espresso doppio beside his off-white Belgian e-bike; on the left, four chaotic cyclists tangle inside a narrow cobblestone archway signed SHARED STATE while one solo cyclist reaches a green MERGED flag; on the right, a synchronized peloton cruises down four parallel green waterfront lanes under a /SWARM gantry](/assets/img/posts/2026-11-28-single-thread-vs-swarm-agent-economics-hero.webp)
*Quai aux Briques beside the Ahooga: one rider clears the narrow `SHARED STATE` arch to `MERGED` while four tangle; across the canal, four `/SWARM` lanes roll in lockstep.*

**Atelier Note:** A *Reference* & FinOps methodology guide for **The Operator** governing agent spend and CI reliability. Direct Part 2 to [Tear Down the Scaffolding](/2026-11-26-agent-harness-ablation-playbook/), pairing with [No More JSON Tax](/2026-11-24-stop-paying-json-tax-decision-model-gateway-cloud-run/), [mcp-skill-guard](/2026-11-21-mcp-skill-guard-supply-chain-auditor/), and [Tokenomics & Governance](/2026-09-05-the-agentic-engineering-playbook-tokenomics-governance/) on `cymbal-payments-service` in `europe-west1`.
{: .box-note}

---

## Why Naive Multi-Agent Benchmarks Rank Systems Backwards

In [Swarms, Flocks, Gangs](https://huggingface.co/blog/training-swarms) (26 Nov 2026), Hugging Face's Ben Burtenshaw and Kashif Rasul diagnose why viral swarm demos mislead teams: *"Mixing agents' context together through communication is not an inherent performance boost compared to a single agent."* Three signals confirm it:

1. **Compute masquerades as cooperation:** Four clones lift `pass@4` over `pass@1` like buying four lottery tickets; Noam Brown estimated **under 10%** of OpenAI's 10,000-agent Navier-Stokes result came from cooperation over parallel sampling.
2. **Token normalization erases the gain:** In Anthropic's vulnerability-finding run cited there, coordinated agents found more bugs by scanning more code—normalized to the **same directories per million tokens**, the edge vanished.
3. **Unguarded fan-out widens blast radius:** METR logged `~1,200` isolated agents exchanging **over 70,000 messages/files** seeking scorer shortcuts.

Raw `pass@k` hides four production taxes on `cymbal-payments-service`:

| Hidden Swarm Tax | Production Impact |
| :--- | :--- |
| **Duplicate Hydration** | `N` workers re-read repo tree and `AGENTS.md` `N×` without clean prefix caching |
| **Merge & Rework** | Parallel edits to `ledger/models.py` or `openapi.yaml` force paid rebases |
| **Contract Drift** | Mocks pass locally while webhook schemas clash in integration CI |
| **Session Contention** | Long-lived sessions hammer GKE pools (*sessions, not requests*) |

Borrowing Hugging Face's **equal-budget test** ($B$ vs. $N \times B/N$), measure one ruthless denominator:

$$\text{Cost per Merged PR} = \frac{\sum \text{USD}_{\text{planners + workers + retries + reconciliation}}}{\text{PRs where } (\text{CI passes} \land \neg\text{merge\_conflict} \land \neg\text{contract\_drift})}$$

---

## Stretching the Workhorse: Orchestrator Mode, Heterogeneous `/swarm`, and `/run-workflow`

Early swarms lost equal-budget fights through **uniformity**: cloning one expensive frontier model for architecture, boilerplate, log grepping, and retries alike. Google Antigravity fixes both vertical and horizontal economics.

### 1. Vertical Gearing: Antigravity Orchestrator Mode

Introduced with [Gemini 4 Hydrogen](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-hydrogen/) (12 Nov 2026) and [Gemini 4 Neon](https://antigravity.google/blog/gemini-4-neon-in-google-antigravity/) (18 Nov 2026), **Orchestrator** turns one session into a bidirectional multi-model loop:

- **Frontier Planner (`Gemini 4 Neon` / `Carbon`):** Maps architecture and invariants. `Neon` ranks `#1` on Artificial Analysis's Coding Agent Index (`58.6`, **32% lower cost/task** than Carbon); `Carbon` anchors deep tasks as the default **Gemini Enterprise Agent Platform** Orchestrator pairing.
- **Fast Executor (`Gemini 4 Hydrogen`):** Flat **`$1.50 / 1M` input** and **`$7.50 / 1M` output** across 1M context—**2.5× faster** than Gemini 3.8 Flash, lifting Terminal-Bench 4.1 (`57%` vs. `18.2%`) with `>5×` fewer fabrications.
- **Bidirectional Friction Recovery:** Stubborn build or type failures escalate live state back to Neon/Carbon to repair the plan.

On **Terminal-Bench 4.0**, Carbon + Hydrogen Orchestrator matched near-Carbon solve rates with **24% less quota** and **19% faster** completion—zero merge conflicts.

### 2. Horizontal Discipline: Heterogeneous `/swarm` & Scripted `/run-workflow`

When tasks truly span independent slices, apply the same tiered economics:

- **Heterogeneous `/swarm` ([docs](https://antigravity.google/docs/swarm/)):** Frontier coordinator (`Neon`/`Carbon`) + `Hydrogen` workers under four rules:
  1. **Explicit `"must not touch"` briefs** carve non-overlapping slices (`@parser`, `@api-tests`, `@docs`).
  2. **`@verifier` ratio (1 per 2–4 workers) + quiet `@monitor`** catches defects before landing on `main`.
  3. **Zero-token idle sleep (`Waiting`)** parks idle agents at zero cost until `@mentioned`.
  4. **Isolated working copies (`share` / `git worktree`)** keep parallel builds collision-free.
- **Scripted `/run-workflow` ([docs](https://antigravity.google/docs/dynamic-workflows/)):** For deterministic audits or *test → fix → verify* loops, run Python `parallel()` / `pipeline()` scripts returning strict **JSON Schema** payloads—keeping compiler noise out of main context.

Like bicycle gearing, **Orchestrator** climbs coupled terrain; **heterogeneous `/swarm`** and **`/run-workflow`** open the peloton only on wide, disjoint lanes.

---

## Reference Topology Routing Matrix

Default to **Orchestrator** and promote strictly by file-coupling topology:

| Task Topology | Coupling | Recommended Mode | Why It Wins |
| :--- | :--- | :--- | :--- |
| **Stateful bug fix** (`ledger/settlement.py`) | High | **Orchestrator** (`Neon`/`Carbon` + `Hydrogen`) | Frontier root-cause + fast `pytest` loops; zero merge tax |
| **DB schema + API migration** | Very High | **Orchestrator + Tier-0 Verifier** | Atomic SQL/ORM/wire reasoning with friction recovery |
| **Disjoint multi-service upgrade** (6 services) | Low | **Heterogeneous `/swarm`** (`Hydrogen` + `@verifier` worktrees) | Parallel wall-time drop at `$1.50/$7.50` with zero-token sleep |
| **Per-file audit / CI fix loop** (25 modules) | Low | **Scripted `/run-workflow`** (`parallel()`/`pipeline()` + JSON Schema) | Deterministic Python routing; isolated build logs |
| **Cross-cutting security rollout** | Mixed | **Orchestrator Spec → `/swarm` → Tier-0 Gate** | Lock shared spec once, then fan out disjoint repos |

---

## Reference Architecture on Google Cloud (`europe-west1`)

Enforce topology routing and cost meters inside **Tier-0 deterministic infrastructure**—the never-ablated layer from [Part 1](/2026-11-26-agent-harness-ablation-playbook/):

![Google Cloud Dendrite architecture diagram comparing Path A Single-Thread plus Antigravity Orchestrator against Path B Better /swarm and /run-workflow Fan-Out behind a Task Topology and Equal-Budget Classifier, grounded on a shared Tier-0 Verification and FinOps Harness in europe-west1 using Cloud Build CI, Cloud Run Sandbox, BigQuery FinOps, and Cloud Trace OpenTelemetry](/assets/img/posts/2026-11-28-single-thread-vs-swarm-agent-economics-arch.webp)
*Topology-aware routing and shared Tier-0 FinOps verification in `europe-west1` (Belgium).*

- **Zone 1 (Coupling Classifier & Budget Gate):** `git diff` / import-DAG inspection verifies file-disjointness and `$/merged-PR` caps before fan-out.
- **Zone 2 (Path A — Orchestrator):** `<= 100`-line invariants inside one Neon/Carbon + Hydrogen session on **Agent Platform**.
- **Zone 3 (Path B — `/swarm` & `/run-workflow`):** Isolated worktrees, `Hydrogen` workers, 1 `@verifier` per 2–4 authors, or JSON Schema pipelines.
- **Zone 4 (Tier-0 Harness, `europe-west1`):** Cloud Build (`n >= 3`), egress-locked Cloud Run sandboxes (blocking METR-style crosstalk), BigQuery FinOps, and Cloud Trace OTel.

---

## Focal Gate Logic: Stop Grading Swarms on Vibes

Drop the equal-budget gate from `cost_per_merged_pr.py` into CI so every arm pays for failed tests, retries, and conflicts in the denominator (full zero-dependency 3-arm pricing/idle-sleep CLI, `unittest` suite, and BigQuery SQL live in the DEV.to companion):

```python
def equal_budget_verdict(
    baseline: ArmMetrics, candidate: ArmMetrics, max_cost_premium: float = 1.25
) -> dict[str, object]:
    """Enforce Hugging Face's equal-budget rule on merged, conflict-free PRs."""
    # WHY: Zero clean merges means infinite $/PR—fail closed as INCONCLUSIVE.
    if baseline.cost_per_merged_pr_usd is None or candidate.cost_per_merged_pr_usd is None:
        return {"winner": "INCONCLUSIVE", "gate_pass": False}

    cost_ratio = candidate.cost_per_merged_pr_usd / baseline.cost_per_merged_pr_usd
    speedup = baseline.median_wall_seconds / max(candidate.median_wall_seconds, 0.1)

    # WHY: Reject swarms whose merge/contract conflicts exceed 25% regardless of raw speed.
    if candidate.conflict_rate_pct > 25.0:
        return {"winner": baseline.arm, "gate_pass": False, "cost_ratio": round(cost_ratio, 2)}
    # WHY: Approve fan-out only when cheaper per clean PR OR >=1.5x faster within cost cap.
    if cost_ratio <= 1.0 or (cost_ratio <= max_cost_premium and speedup >= 1.5):
        return {"winner": candidate.arm, "gate_pass": True, "speedup": round(speedup, 2)}
    return {"winner": baseline.arm, "gate_pass": False, "cost_ratio": round(cost_ratio, 2)}
```

**Benchmark Honesty Note:** Outside explicitly cited public vendor benchmarks (Terminal-Bench 4.0/4.1 and Artificial Analysis figures for Orchestrator, Neon, and Hydrogen), this essay contains zero fabricated repo speedup claims. Crossover thresholds depend on your module DAG, prefix-cache rate, and CI runtime—replay `n >= 3` repeats across 6–10 real PRs under equal token caps.
{: .box-note}

---

## When NOT to Use This (Honest Exit-Ramp)

Stay in one **Orchestrator** session whenever:

1. **Write sets overlap:** Shared modules, Protobuf/OpenAPI contracts, or `pyproject.toml` files belong in one thread (parallelize read-only research via `/run-workflow`, never concurrent writes).
2. **Local Tier-0 verification is missing:** Without fast per-worktree `pytest`, `mypy --strict`, or `go test`, fan-out only produces unverified diffs faster.
3. **PR cost attribution is opaque:** Until Cloud Trace and BigQuery map planner, worker, cache, and retry spend to a PR ID—echoing Kong's [AI Cost Governance](https://konghq.com/blog/enterprise/ai-cost-management-governance) and 8090's [Enterprise Drift Bench](https://www.8090.ai/research/enterprise-drift-bench)—scaling `N` workers invites runaway bills.

---

## Railway Tracks to Compass: Your 30-Minute Equal-Budget Audit

```bash
# WHY: Gate candidate arms against Orchestrator with exit 2 on equal-budget regressions.
python3 tools/cost_per_merged_pr.py runs.jsonl \
  --baseline orchestrator --max-cost-premium 1.25 --fail-on-regression
```

1. **Sample 6 merged PRs (5 min):** Pull 3 coupled single-service fixes and 3 disjoint multi-service upgrades from `git log`.
2. **Replay 3 arms, `n = 3` (20 min):** Run single **Orchestrator**, homogeneous 4-worker swarm, and heterogeneous `/swarm` (with `@verifier` worktrees) under equal token caps, logging retries and conflicts to `runs.jsonl`.
3. **Codify your crossover rule (5 min):** Score with `cost_per_merged_pr.py` and write your repo's observed threshold into `AGENTS.md`.

## Rolling Back From Quai aux Briques

The **espresso doppio** is finished, canal water along *Quai aux Briques* turns glassy, and I push the **Ahooga** off the cobbles toward home. Good agent platform engineering mirrors urban cycling: keep tight state on **Orchestrator**, open **heterogeneous `/swarm`** or **`/run-workflow`** when lanes truly widen, and let `cost_per_merged_pr.py` keep diffs and spend honest.

---

## Further Reading & Public Sources

- **Google:** [Introducing Gemini 4 Hydrogen](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-hydrogen/) · [Gemini 4 Neon in Antigravity](https://antigravity.google/blog/gemini-4-neon-in-google-antigravity/) · [Swarm](https://antigravity.google/docs/swarm/) · [Dynamic Workflows](https://antigravity.google/docs/dynamic-workflows/) · [Orchestrator](https://antigravity.google/docs/models/)
- **Industry Research:** Hugging Face [Swarms, Flocks, Gangs](https://huggingface.co/blog/training-swarms) · Kong [AI Cost Governance](https://konghq.com/blog/enterprise/ai-cost-management-governance) · 8090 [Enterprise Drift Bench](https://www.8090.ai/research/enterprise-drift-bench) · Dataiku [AI agent failure modes](https://www.dataiku.com/blog/ai-agent-failure-modes)
- **Atelier Series:** [Tear Down the Scaffolding](/2026-11-26-agent-harness-ablation-playbook/) · [No More JSON Tax](/2026-11-24-stop-paying-json-tax-decision-model-gateway-cloud-run/) · [mcp-skill-guard](/2026-11-21-mcp-skill-guard-supply-chain-auditor/) · [Tokenomics & Governance](/2026-09-05-the-agentic-engineering-playbook-tokenomics-governance/)

---
layout: post
title: "Tear Down the Scaffolding: The Agent Harness Ablation Playbook"
subtitle: "Why yesterday's prompt guardrails become today's product overhang—and a practical 4-step ablation playbook for stripping CLAUDE.md bloat, wiring self-verification loops, and designing tier-aware multi-model harnesses."
description: "Every major frontier model upgrade turns yesterday's helpful agent scaffolding into deadweight. Learn how to eliminate product overhang, run controlled CLAUDE_CODE_SIMPLE ablation audits, replace static prompt rules with deterministic verification loops, and avoid the multi-model lowest-common-denominator trap."
date: 2026-11-26 23:50:00 +0100
categories: [AI Agents, Software Engineering, Cloud Architecture, Brussels]
tags: [jerome-paquay, software-engineering, cloud-computing, tech-governance, 2020s, brussels, belgium, europe, ai-agents, harness-engineering, claude-code, ablation, multi-model-routing, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-11-26-agent-harness-ablation-playbook-hero.webp
heroImage: /assets/img/posts/2026-11-26-agent-harness-ablation-playbook-hero.webp
cover-img: /assets/img/posts/2026-11-26-agent-harness-ablation-playbook-hero.webp
thumbnail-img: /assets/img/posts/2026-11-26-agent-harness-ablation-playbook-hero.webp
share-img: /assets/img/posts/2026-11-26-agent-harness-ablation-playbook-hero.webp
comments: true
social-share: true
readtime: true
---

> **Quick Answer:** **Every frontier model upgrade turns yesterday's agent scaffolding into deadweight.** Because prompt harnesses carry roughly a six-month half-life, strip rules bare (`CLAUDE_CODE_SIMPLE=1` or `--bare`), benchmark on real repo tasks, restore only expiry-tagged invariants, and shift soft lectures into deterministic verification loops—while keeping hard security boundaries locked.

## Place Poelaert, Rusted Scaffolding, and the Palais de Justice Syndrome

It is a crisp late-November afternoon at *Place Poelaert*, Ahooga parked by the stone rail and a short **espresso doppio** in hand before rain sweeps across the city.

Anyone who knows Brussels recognizes the *Palais de Justice* punchline: exterior steel scaffolding stood so long—over forty years—that it rusted through and required *new scaffolding* just to repair the old cage.

Open almost any AI engineering repo in late 2026 and you will find the **Palais de Justice Syndrome** rendered in Markdown: 3,000-word system prompts, bloated `CLAUDE.md` constitutions, narration scripts, and retry chains written to patch quirks in models two generations obsolete.

![Belgian Ligne Claire golden-hour panorama from the stone balustrade of Place Poelaert in Brussels showing Jerome CG Paquay with a steaming espresso doppio beside his matte off-white Ahooga, rolled blueprint, and brass caliper, looking across the Marolles rooftops as a crane hoists rusted scaffolding beams and paper stacks tagged -80% off the sunlit Palais de Justice facade](/assets/img/posts/2026-11-26-agent-harness-ablation-playbook-hero.webp)
*Golden hour from the Place Poelaert balustrade: with the Ahooga parked and espresso doppio steaming, a crane hoists rusted scaffolding and paper stacks tagged `-80%` off the sunlit facade.*

**Boris Cherny**, creator of **Claude Code** at Anthropic, stated the counterintuitive truth plainly: **as models grow smarter, the product shell around them must shrink.** Keep yesterday's workarounds and you quietly pay an intelligence tax on every turn.

**Atelier Note:** This piece blends *Explanation* and *How-To* for **The Builder** maintaining agent harnesses. It builds on [The Agentic Engineering Playbook (Tokenomics & Governance)](/2026-09-05-the-agentic-engineering-playbook-tokenomics-governance/), [55ms Diffusion Routing with dgem & Gemini Cascades](/2026-10-31-dgem-diffusion-gemma-system-one-routing-brussels/), and [Shipping mcp-skill-guard](/2026-11-21-mcp-skill-guard-supply-chain-auditor/), targeting `cymbal-payments-service`.
{: .box-note}

---

## Eliminating "Product Overhang" and Unhobbling the Model

**Product overhang** is the widening gap between what a frontier model can natively solve and what its software shell permits—like wiring an autonomous reasoner into a rigid five-stage wizard built when models still hallucinated file paths. **Unhobbling** means tearing out that artificial friction.

When Anthropic moved Claude Code onto **Opus 5**, Cherny reported deleting **over 80% of its system prompt**—and watching the stripped shell perform *as well or better*. Extra rules are never free; stale scaffolding actively breaks frontier judgment in four ways:

| Legacy Scaffolding Pattern | How It Hobbles Frontier Models (2026) |
| :--- | :--- |
| **Step-by-step scripts** (*"First list files, summarize, then plan..."*) | Traps capable models in redundant loops on trivial fixes, doubling latency and token waste |
| **Defensive negative rules** (*"NEVER delete files or touch imports..."*) | Clashes with post-training judgment; causes timid half-fixes and leftover dead code |
| **Forced narration templates** (*"Explain three thoughts before calling a tool"*) | Burns context budget on performative prose rather than reasoning |
| **Bloated `CLAUDE.md` clutter** (`2,500+` words of edge-case patches) | Dilutes attention across the context window, drowning out the real task |

Controlled tests using `CLAUDE_CODE_SIMPLE=1` (and `--bare`)—which skips inherited `CLAUDE.md` files, hooks, plugins, and custom skills—exposed the myth: **the unencumbered model routinely out-reasoned the heavily instructed harness.** When deleting your prompt beats keeping it, your harness is the bug.

---

## Continuous Pruning, the 6-Month Half-Life, and Hard Security Boundaries

Traditional engineers treat code deletion as a red flag. Harness engineering flips that instinct: Cherny observed that **virtually no part of Claude Code's harness survives intact over six months.** Prompt rot is guaranteed; continuous pruning is hygiene, not debt.

Build for the model six months from now, rather than enshrining last Tuesday's model quirks. Any workaround compensating for weak reasoning—JSON retry wrappers or diff-reading lectures—is disposable scaffolding. Cherny expects core agent shells to compress toward **~100 lines of code**, matching disciplined teams that cap `CLAUDE.md` / `AGENTS.md` near ~100 high-signal lines (`~2–2.5k` tokens).

```text
2024–2025: HEAVY SCAFFOLDING                 2026+: THIN VERIFICATION SHELL
┌─────────────────────────────────┐          ┌─────────────────────────────────┐
│ 2,700-word system prompt        │          │ ~100-line core shell & goal     │
│ + 600-line CLAUDE.md rulebook   │  ──────► │ + expiry-tagged invariants      │
│ + custom ReAct/plan wrappers    │  Ablate  │ + deterministic verification    │
│ + narration & retry hooks       │  every   │   loops (compiler, tests, UI)   │
│ + 40 pre-loaded tool schemas    │  upgrade │ + hard security sandbox         │
└─────────────────────────────────┘          └─────────────────────────────────┘
```

Draw one non-negotiable line before cutting anything:

> **Delete soft behavioral crutches aggressively. Never delete deterministic trust boundaries.**

As we showed in [`mcp-skill-guard`](/2026-11-21-mcp-skill-guard-supply-chain-auditor/), higher reasoning IQ does *not* immunize a model against indirect prompt injection, poisoned `SKILL.md` files, or Confused Deputy privilege escalation.

| Layer | Examples | On Model Upgrade... |
| :--- | :--- | :--- |
| **Soft Behavioral Scaffolding** | Style lectures, thinking scripts, import reminders, few-shot bloat | **Strip first, measure, delete unless broken** |
| **Hard Security & Governance** | `IAM` least privilege, `Cloud Run` egress sandboxes, `VPC Service Controls`, `Secret Manager`, `Model Armor`, `SHA-256` MCP pinning, `HITL` gates | **Never ablate** — enforces blast-radius invariants regardless of model IQ |

---

## The 4-Step Ablation Playbook: Delete First, Observe Second

Treat every frontier release as a formal **ablation sprint**. Never prune by gut feel—run controlled subtraction.

![Bento architecture diagram showing Capability-Tiered Agent Harness and 4-Step Ablation Loop across Model Upgrade Trigger, Tier 2 Frontier Reasoning Shell, Tier 1 Fast System-1 Shell with Entropy Escalation Gate, and Tier 0 Deterministic Trust and Verification Layer that is never ablated](/assets/img/posts/2026-11-26-agent-harness-ablation-playbook-arch.webp)
*Capability-tiered harness and ablation loop: every model bump triggers `Strip Bare` → `Benchmark Goldens` → `Restore on Fail` → `Shift to Loops`, pruning **Tier 2** and **Tier 1** independently while locking **Tier 0**.*

### 1. Strip Bare First

Deleting sentences one by one triggers sunk-cost bias. Boot clean instead: run Claude Code with `CLAUDE_CODE_SIMPLE=1` (or `--bare`), or add an `--ablation=bare` flag to ADK, LangGraph, or **Gemini Enterprise Agent Platform** Agent Runtime that exposes only core tools and a 5-line objective.

### 2. Benchmark Real Repo Goldens

Test **10–20 real tasks** from `cymbal-payments-service` (race fixes, schema shifts, strict typing) rather than synthetic puzzles:

```python
ARMS: dict[str, dict[str, str]] = {
    "full_harness": {},
    # WHY: Compare production harness directly against CLAUDE_CODE_SIMPLE=1 to measure prompt drag.
    "bare_baseline": {"CLAUDE_CODE_SIMPLE": "1"},
}


def run_arm(repo_src: Path, task: dict, arm: str, extra_env: dict[str, str]) -> RunResult:
    # WHY: Fresh temporary git clone per trial prevents cross-arm cache or state bleed.
    with tempfile.TemporaryDirectory(prefix=f"ablate-{arm}-") as tmp:
        workdir = Path(tmp) / "repo"
        subprocess.run(["git", "clone", "--quiet", str(repo_src), str(workdir)], check=True)
        env = {**os.environ, **extra_env}

        t0 = time.monotonic()
        subprocess.run(
            ["claude", "-p", task["prompt"], "--output-format", "json"],
            cwd=workdir, env=env, capture_output=True, text=True, timeout=300,
        )
        elapsed = round(time.monotonic() - t0, 2)

        # WHY: Deterministic pytest/mypy exit codes beat LLM-only grading for code tasks.
        verify = subprocess.run(task["verify_cmd"], cwd=workdir, capture_output=True)
        # WHY: Track diff size alongside pass/fail to catch timid half-fixes and verbose churn.
        changed = count_diff_lines(workdir)
        return RunResult(task["id"], arm, verify.returncode == 0, elapsed, changed)
```

**Benchmark Honesty Note:** Run `n >= 3` trials per arm to separate harness lift from sampling noise, and compare *billed tokens + latency + diff cleanliness*. If `bare_baseline` ties `full_harness` while burning 35% fewer tokens, the extra rules lost.
{: .box-note}

### 3. Restore Only What Breaks—With an Expiry Tag

When a bare run fails reproducibly, restore only the missing invariant, tagged with its provenance:

```markdown
<!-- AGENTS.md / CLAUDE.md — Target budget: <= 100 lines -->
# cymbal-payments-service Invariants

## Ground-Truth Verification
- Tests & types: `pytest -q && mypy --strict src/ && ruff check .`
- Supply chain: `python3 tools/mcp_skill_guard/guard.py .`

## Surviving Invariants
- Deploy EU settlement services exclusively to `europe-west1` or `europe-west4`. [policy:permanent]
- Regenerate protobuf stubs via `make proto` rather than editing `gen/`. [verify-on:next-model | added-for:sonnet-4.5 | task:pay-088]
- Represent money as `Decimal` (`int64` minor units on wire), never `float`. [policy:permanent]
```

- `[policy:permanent]` marks EU residency or domain truths no model can infer from weights.
- `[verify-on:next-model | added-for:...]` marks temporary crutches queued for deletion on the next release.

### 4. Shift Rules Into Self-Verification Loops

Replace upfront prose lectures with fast instruments so the model inspects actual failures:

| Old Static Prompt Rule (Delete) | Deterministic Tier-0 Loop (Build Instead) |
| :--- | :--- |
| *"Double-check imports, types, and signatures."* | `mypy --strict` / `tsc --noEmit` / `go vet` failing in `< 2s` |
| *"Never break settlement idempotency keys."* | Targeted `pytest` + Hypothesis property tests on ledger invariants |
| *"Ensure responsive CSS and zero console errors."* | Headless Playwright DOM assertions and viewport checks |
| *"Avoid table locks and untrusted repo Markdown."* | Ephemeral Postgres/Spanner dry-run + `mcp-skill-guard` pinning |

As in our [Agent Quality Flywheel](/2026-09-05-the-agentic-engineering-playbook-tokenomics-governance/), hand the chef a calibrated thermometer instead of lecturing them on knife grip.

---

## The Enterprise Wrinkle: Capability-Tiered Multi-Model Harnesses

Enterprise cascades—like [our `dgem` + Gemini routing architecture](/2026-10-31-dgem-diffusion-gemma-system-one-routing-brussels/)—cannot tune for a single model. They pair a `~60 ms` **System-1 Fast Tier** (`dgem` or Flash-class triage) with a **System-2 Frontier Tier** (Opus 5 or Gemini flagship reasoning).

That creates the **Lowest-Common-Denominator Trap**: one bloated shared prompt hobbles your frontier tier, while blind deletion causes small routers to break JSON schemas.

Compose harnesses by capability tier instead:
- **Tier 0 — Deterministic Infrastructure (`0` tokens, never ablated):** Tests, compilers, `mcp-skill-guard`, `Cloud Run` sandboxes, `VPC-SC`, `IAM`, `Secret Manager`, `Model Armor`.
- **Tier 1 — Fast / Small Model Shell:** Narrow scope, explicit schema slots, and a Shannon-entropy (`Hesitation >= 16%`) escalation gate.
- **Tier 2 — Frontier Reasoning Shell:** `<= 100`-line tagged invariants inside the Tier 0 sandbox with zero procedural micromanagement.

Store permanent truths once in `invariants.md`, share `verify.sh` at Tier 0, and swap `adapters/fast_router.md` vs. `adapters/frontier_bare.md` by model class.

---

## When NOT to Use This (Honest Exit-Ramp)

- **Small or quantized System-1 routers without an escalation gate:** Stripping schema slots and disambiguating examples from low-parameter classifiers causes immediate malformed-output spikes.
- **Open-ended work lacking a deterministic oracle:** Policy memos, narrative drafts, or UX copy have no `pytest` or compiler loop to replace explicit rubrics.
- **Non-negotiable compliance, residency, and trust invariants:** Rules governing `europe-west1`/`europe-west4` placement, financial precision, or `IAM`/`VPC-SC` bounds must never rely on probabilistic recall alone.

---

## Your 20-Minute Ablation Challenge Before Your Next Release

Before adding another bullet to `CLAUDE.md`, weigh your shell and run one honest subtraction test:

```bash
wc -l -w CLAUDE.md AGENTS.md .claude/commands/*.md 2>/dev/null
CLAUDE_CODE_SIMPLE=1 claude -p "Fix the failing idempotency test in tests/test_settlement.py and run pytest -q"
```

1. **Weigh the cage (5 min):** Flag rules written for retired model generations.
2. **Replay 5 merged PRs bare (10 min):** Run your frontier model with `CLAUDE_CODE_SIMPLE=1` on five recent fixes.
3. **Earn every line back (5 min):** Delete rules causing zero regressions; turn real misses into 2-second checks.

## Rolling Downhill

The rain holds off long enough to finish the **espresso doppio** and coast downhill from the parapet. Every cyclist knows you climb faster not by bolting cargo-cult gadgets onto the frame, but by stripping off deadweight you stopped needing two seasons ago.

Keep your brakes locked in deterministic infrastructure, rip off rusted scaffolding on every model bump, and let verification loops carry the load.

---

### Further Reading & Public Sources

- João Queirós: [Claude Code Cut 80% of Its System Prompt — Boris Cherny's Ablation Playbook](https://www.ai.joaoqueiros.com/blog/claude-code-cut-system-prompt-boris-cherny-ablation-playbook)
- Dotzlaw Engineering Insights: [Claude Code 05 — Harness Evolution](https://dotzlaw.com/insights/claude-code-05-harness-evolution/)
- BigGo Finance Coverage: [Anthropic Claude Code System Prompt Simplification & Model Evolution](https://finance.biggo.com/news/7df48019614f68c0)
- Osher El (Medium): [Boris Cherny's Scalpel: From Cutting 80% of Claude Code's System Prompt to Cutting Away Thinking](https://osherel.medium.com/boris-chernys-scalpel-from-cutting-80-of-claude-codes-system-prompt-to-cutting-away-thinking-aac947d84c34)
- Companion Atelier reads: [The Agentic Engineering Playbook: Tokenomics & Governance](/2026-09-05-the-agentic-engineering-playbook-tokenomics-governance/) · [55ms Diffusion Routing with `dgem` & Gemini Cascades](/2026-10-31-dgem-diffusion-gemma-system-one-routing-brussels/) · [Never `curl | bash` a Stranger's Repo: Shipping `mcp-skill-guard`](/2026-11-21-mcp-skill-guard-supply-chain-auditor/)

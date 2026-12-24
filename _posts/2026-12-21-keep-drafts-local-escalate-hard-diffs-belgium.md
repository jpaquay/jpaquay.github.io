---
layout: post
title: "Keep the Drafts on Your Laptop, Escalate Hard Diffs to Belgium: Hybrid Local + Cloud Routing"
subtitle: "Running a 35B MoE locally handles small single-module diffs offline—until a cross-module schema edit silently breaks auth. A ~50 ms Python AST post-draft gate (10/10 synthetic adversarial checks) for escalating hard diffs to EU cloud."
description: "Stop betting your coding review loop on all-local hallucinations or blind line counts. Build route_task.py—a zero-dependency Python 3.11+ AST and Git diff escalation gate routing bounded diffs to local LiteRT-LM (Qwen4-35B-A3B on port 9379) and escalating auth, SQL migrations, guard removals, and high-complexity diffs to gemini-4-neon on Gemini Enterprise Agent Platform (EU multi-region REP)."
date: 2026-12-21 14:00:00 +0100
categories: [AI Agents, Software Engineering, Cloud Architecture, Open Source, Brussels]
tags: [jerome-paquay, software-engineering, cloud-computing, ai-agents, local-ai, hybrid-routing, python, finops, 2020s, brussels, belgium, europe, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-12-21-keep-drafts-local-escalate-hard-diffs-belgium-hero.webp
heroImage: /assets/img/posts/2026-12-21-keep-drafts-local-escalate-hard-diffs-belgium-hero.webp
cover-img: /assets/img/posts/2026-12-21-keep-drafts-local-escalate-hard-diffs-belgium-hero.webp
thumbnail-img: /assets/img/posts/2026-12-21-keep-drafts-local-escalate-hard-diffs-belgium-hero.webp
share-img: /assets/img/posts/2026-12-21-keep-drafts-local-escalate-hard-diffs-belgium-hero.webp
comments: true
social-share: true
readtime: true
---

> **Quick Answer:** **Neither all-local nor all-cloud review loops fit every commit.** Running `Qwen4-35B-A3B` locally via **LiteRT-LM** (`127.0.0.1:9379`) keeps bounded single-module draft reviews working offline with zero egress, while a ~50 ms deterministic Python AST and Git diff gate escalates multi-file signature breaks, guard removals, and auth or SQL edits to `gemini-4-neon` on **Gemini Enterprise Agent Platform** (`locations/eu`).

## Fan Noise on the STIB 92: Notes From a Local Routing Experiment

Monday afternoon on the yellow **STIB 92** tram past *Place Royale*, my laptop fan spooled up right as cellular signal dropped. Inside unified RAM, a quantized `Qwen4-35B-A3B` build was jostling Chrome, Docker, and my editor while I cleaned up tests on `cymbal-checkout-api`—the Belgian storefront repo from Saturday's audit.

Local weights feel great offline when you want fast, private review of a formatting helper or unit test. Then a six-file currency refactor or JWT tweak lands—and a local model nods along while a cross-module invariant quietly breaks.

One honest framing point upfront: **`route_task.py` is a post-draft escalation, review, and CI-refinement gate—not a prompt-time generator router.** It requires an existing Git diff (staged, unstaged, or untracked worktree files) before scoring footprint or Python AST deltas. You write or draft first; the gate decides whether refinement stays on loopback or escalates to EU cloud before merge.

![Belgian Ligne Claire illustration inside a yellow STIB 92 tram passing Place Royale: Jerome CG Paquay sits beside his sticker-covered laptop sketching a local-vs-cloud routing split in a pocket notebook toward an ew1 beacon](/assets/img/posts/2026-12-21-keep-drafts-local-escalate-hard-diffs-belgium-hero.webp)
*Lab notes on the STIB 92 past Place Royale: bounded single-module reviews stay on loopback while auth, SQL, and cross-module diffs escalate to EU cloud.*

**Atelier Note:** Continues our work on `cymbal-checkout-api` after Saturday's [`webmcp-lint` audit](/2026-12-19-stop-letting-agents-scrape-buttons-webmcp-lint/), and pairs with [Sign the Key](/2026-12-13-sign-the-key-cryptographic-veto-pqc-eu-ai/) for cryptographic EKM/KAJ hardening on the EU target. Earlier routing foundations: [`dgem`](/2026-10-31-dgem-diffusion-gemma-system-one-routing-brussels/), [No More JSON Tax](/2026-11-24-stop-paying-json-tax-decision-model-gateway-cloud-run/), and [Close the Laptop, Keep the Momentum](/2026-12-18-gemini-universal-agent-daily-yearly-productivity/).
{: .box-note}

---

## Four Tiny Diffs That Break Naive Line-Count Routers

Home-rolled hybrid routers usually fail two ways: asking the local model *"is this hard?"* (slow and prone to under-escalation) or routing anything under 100 lines locally via `git diff --shortstat`.

In `cymbal-checkout-api`, the riskiest failures hide inside **2-to-15-line diffs**:

1. **A 5-line JWT audience edit** in `src/checkout/auth/jwt_guard.py` (`1` file, `5` LOC).
2. **A 3-line SQL migration** adding a unique index in `migrations/0042_add_idempotency_key.sql` (`1` file, `3` LOC).
3. **A 15-line EU VAT refactor** in `src/checkout/vat.py` adding **`+12` McCabe branches**.
4. **A 5-line `import jwt` helper** inside `src/checkout/webhooks.py`—or **deleting four `if` guard checks** in `payment.py`, stripping validation while shrinking complexity.

Real Git quirks break sloppy parsers too: `git diff --numstat` formats renames as `{old.py => new.py}` and octal-escapes accented Belgian filenames like `src/café_tva.py` unless you run `git -c core.quotePath=false diff --numstat -z --no-renames`. Both bypassed Python AST checks in my first prototype.

![Editorial Ligne Claire chart of the Deterministic Hybrid Routing Decision Matrix comparing Local Laptop MoE for <=3 files, <=120 LOC, and ΔCC <4/file (<6 total) against EU Cloud gemini-4-neon on Agent Platform](/assets/img/posts/2026-12-21-keep-drafts-local-escalate-hard-diffs-belgium-chart.webp)
*Routing boundary: bounded single-module edits stay local (`ΔCC < 4/file`, `< 6` total); multi-file contract edits, auth/IAM/SQL touches, guard removals, and branch spikes escalate to EU cloud.*

---

## Drawing the Border: Loopback vs. St. Ghislain & EU Multi-Region

Two boundaries keep the architecture honest:

- **Python-only AST scope:** `route_task.py`'s `ast` walker parses **Python (`.py`) files only**. SQL, Terraform, Go, and TypeScript rely on file count, LOC, raw patch size (`<= 16 KB`), binary checks, and path/DDL rules.
- **Exact EU residency:** `cymbal-checkout-api` compute runs in **`europe-west1` (St. Ghislain, Belgium)** on a low-carbon European grid, while `gemini-4-neon` on **Gemini Enterprise Agent Platform** routes via Google Cloud's **EU multi-region REP endpoint** (`aiplatform.eu.rep.googleapis.com`, `locations/eu`).

![Dendrite architecture diagram of the Hybrid Local + EU Cloud Diff Escalation Router showing Post-Draft Diff Gate, Local Laptop Lane (LiteRT-LM :9379 executing Qwen4-35B-A3B in-process), EU Cloud Lane (Agent Platform gemini-4-neon on locations/eu REP with optional Agent Gateway and Model Armor overlay), and Worktree pytest Verification with Exit 3 Offline Guard](/assets/img/posts/2026-12-21-keep-drafts-local-escalate-hard-diffs-belgium-arch.webp)
*Planar routing flow: `route_task.py` calls `LiteRT-LM` over loopback (`:9379`), which executes `Qwen4-35B-A3B` in-process; escalated diffs target `gemini-4-neon` on `aiplatform.eu.rep.googleapis.com` (`locations/eu`). Items marked `*` (**Agent Gateway**, **Model Armor**, **Cloud Logging**) are optional production overlays wired via CLI flags or log shipping.*

Four deterministic stages run on every invocation:

1. **Diff & AST Gate (`~51.8 ms` `p50`):** Reads NUL-delimited `--numstat -z --no-renames` plus untracked files (`git ls-files --others --exclude-standard -z`), checking branch growth (`ΔCC`), deleted guard branches (`<= -3`), full public function and `async`/class-method signatures, and sensitive imports (`from google.cloud import kms`, relative `from . import jwt`).
2. **Local Loopback Lane (`127.0.0.1:9379`):** Diffs within `<= 3` files, `<= 120` LOC, `<= 16 KB` patch size, `ΔCC < 4/file` (`< 6` total), zero guard drops, zero cross-module signature breaks, zero binaries, and zero sensitive hits hit local **LiteRT-LM** (`Qwen4-35B-A3B`).
3. **EU Cloud Escalation (`locations/eu`, `gemini-4-neon`):** Anything outside that envelope—or any `.py` `SyntaxError`—escalates over IAM-authenticated HTTPS, optionally attaching `--model-armor-template` (`modelArmorConfig`) or `--cloud-endpoint` (**Agent Gateway**).
4. **Worktree `pytest` Gate:** Passing `--verify-cmd "pytest -q"` tests the applied worktree diff. Dry-run failures emit `escalate_after_verify_fail: true` for your wrapper; with `--dispatch` and `--project`, `route_task.py` automatically re-dispatches the diff and traceback straight to EU cloud.

---

## The Policy Core (`route_task.py`)

Zero external packages—strictly Python 3.11+ stdlib (`ast`, `re`, `subprocess`, `urllib.request`). Excerpt from downloadable [`/downloads/route_task.py`](/downloads/route_task.py) (includes `--self-test` running all 10 adversarial tests):

```python
# WHY: Gate diffs on Git footprint, byte ceiling, binary blobs, sensitive paths/DDL/imports,
# Python AST branch growth (<4/file, <6 total), guard removals (<=-3), and cross-module signatures.
if len(files) > policy.max_local_files:                       # > 3 files
    reasons.append(f"files={len(files)} > {policy.max_local_files}")
if changed_loc > policy.max_local_loc:                        # > 120 LOC
    reasons.append(f"loc={changed_loc} > {policy.max_local_loc}")
if diff_bytes > policy.max_local_diff_bytes:                  # > 16 KB (catches minified bundles)
    reasons.append(f"diff_bytes={diff_bytes} > {policy.max_local_diff_bytes}")
if binary_files:                                              # fail-closed on binary diffs
    reasons.append(f"binary_diff({', '.join(binary_files[:3])})")
if sensitive_hits:                                            # auth/IAM/SQL/alembic/KMS/JWT imports
    reasons.append(f"sensitive_touch({', '.join(sensitive_hits[:4])})")
if total_cc_delta >= policy.max_local_cc_delta:               # ΔCC >= 6 total
    reasons.append(f"ast_cc_delta={total_cc_delta} >= {policy.max_local_cc_delta}")
elif max_file_cc_delta >= policy.max_file_cc_delta:           # ΔCC >= 4 in any single file
    reasons.append(f"max_file_cc_delta={max_file_cc_delta} >= {policy.max_file_cc_delta}")
if max_file_guard_drop >= policy.max_guard_drop:              # deleted >= 3 guard branches
    reasons.append(f"guard_removal_cc_drop=-{max_file_guard_drop}")
if public_sig_changes >= 1 and len(files) >= 2:               # cross-module API contract change
    reasons.append(f"cross_module_sig_changes={public_sig_changes}")
```

We also exclude `ast.With` from McCabe counting so `with self.assertRaises(...)` tests stay local. If `LiteRT-LM` isn't listening on `:9379`, the CLI exits `3` (`LOCAL_MOE_UNREACHABLE`) rather than leaking drafts silently unless `--allow-cloud-fallback` is set.

**Runnable Download & DEV.to Companion:** Download standalone [`/downloads/route_task.py`](/downloads/route_task.py) (Python 3.11+, 0 deps; run `python3 route_task.py --self-test` to execute all 10 adversarial Git/AST tests locally, exit `0`). Full `litert-lm import/serve` setup, verbatim CLI outputs, and failure-mode table live in the [DEV.to Builder Companion](https://dev.to/jpaquay/building-routetaskpy-deterministic-python-ast-git-diff-routing-between-local-moe-and-belgium-2jlf).
{: .box-note}

---

## Local Receipts & Honest EU FinOps Math

On Linux (`Python 3.13.18`), I benchmarked the gate over 20 synthetic `cymbal-checkout-api` commits (`n = 100` evaluations across 5 rounds) plus 10 self-contained adversarial tests (Git renames, `src/café_tva.py`, `from google.cloud import kms`, relative `from . import jwt`, untracked files, guard drops, `async` method signature breaks, 20 KB minified bundles, binaries, and verify-fail re-dispatch):

| Measured Metric (`Python 3.13.18`, Zero Deps) | Result | Verification |
| :--- | :---: | :--- |
| **Routing split (20 commits)** | **`60.0%` local (`12/20`) / `40.0%` EU (`8/20`)** | Bounded edits stay on loopback; risky diffs escalate |
| **Risk & policy catch rate** | **`8/8` (`100%`)** (`20/20` overall) | Catches all tiny `2–15` LOC auth, SQL, AST, import & syntax traps |
| **Gate latency (`n = 100`)** | **`p50 = 51.80 ms` / `p95 = 101.09 ms`** | Max `171.32 ms` on 5-file diff (`git` subprocesses dominate) |
| **Adversarial unit suite** | **`10/10` passing (`6.48 s`)** | Covers renames, Unicode, KMS/relative imports, guard drops, exit `3` |

Now check the FinOps math honestly. At EU regional pricing for `gemini-4-neon` (`$3.30/1M` input, `$0.165/1M` cache read, `$16.50/1M` output), reviewing a 120-LOC diff (~1.5k in / 500 out) costs **`~$0.013` (~1.2 EUR cents)**. Crossing `50 EUR/mo` takes **~4,000 locally routed diffs/month**—and developers on flat-rate seats save **`0 EUR/mo`** while spending battery on the tram.

That clarifies the real win: **offline continuity and a private zero-egress loopback scratchpad come first; metered API savings matter mainly at high CI or autonomous loop volume.**

> **Benchmark Honesty Note:** The numbers above measure `route_task.py` locally (`Python 3.13.18`, 20 synthetic commits, `n = 100`, plus 10 adversarial tests)—never fabricated live LLM pass rates, RAM usage, or cloud bills. To test end-to-end quality on your own repo, run a paired **`n >= 5` task trial** comparing *Local-Only*, *EU Cloud-Only (`locations/eu`)*, and *Hybrid (`route_task.py` + `pytest`)* while recording peak RAM, tokens/sec, first-pass `pytest` pass rate, wall-clock seconds, and billed EUR.

---

## When NOT to Use This (Honest Exit-Ramp)

Base `litert-community/Qwen4-35B-A3B` `.litertlm` weights sit around **`~29.4 GB`**, while LiteRT-LM mixed-precision Q2/Q3 builds drop to **`~10–14.1 GiB`** (viable on 16 GB VRAM or 32 GB unified-RAM laptops with capped context, helped by hybrid linear+sparse attention and native 1M context). Still, skip hybrid routing whenever simplicity wins:

| Team / Hardware Profile | Use Hybrid? | Honest Trade-Off |
| :--- | :---: | :--- |
| **Thin Chromebooks or 8–16 GB RAM laptops** | **No — Cloud-only** | Even Q2/Q3 (`~10–14.1 GiB`) plus OS, IDE, and Docker leaves no headroom; stay on EU cloud |
| **Strict zero-egress air-gapped environments** | **No — On-prem only** | Policy forbids external escalation; run sovereign local clusters end to end |
| **Flat-rate seats or `< 50 EUR/mo` metered spend** | **Only for offline/privacy** | Pure FinOps won't justify dual-runtime upkeep below ~4,000 metered diffs/mo |
| **Greenfield sprints or monorepo refactors** | **No — Straight to EU cloud** | When 85%+ of diffs touch `> 3` files, call **Gemini Enterprise Agent Platform** directly |
| **32–64 GB+ workstations on mature Python repos** | **Yes** | Private offline feedback on small diffs; deterministic escalation to `locations/eu` |

---

## Your 5-Minute Local Replay Audit

Before downloading 14 GB of weights, verify all 10 adversarial tests and replay your last 20 non-merge commits (guarding root commits without a parent):

```bash
curl -sSLO https://web3.netdev.be/downloads/route_task.py
python3 route_task.py --self-test   # 10/10 adversarial Git/AST checks pass (exit 0)

git log -n 20 --no-merges --format=%H | while read -r sha; do
  git rev-parse --verify "${sha}^" >/dev/null 2>&1 || continue
  python3 route_task.py --repo . --base "${sha}^" --head "${sha}" \
    | python3 -c "import json,sys; d=json.load(sys.stdin); print(f\"{d['route']:9s} f={d['changed_files']} loc={d['changed_loc']:3d} dCC={d['ast_cc_delta']:2d} {d['gate_ms']:5.1f}ms {d['reasons']}\")"
done
```

If under `35%` stay in `local_moe`, stay cloud-only on `locations/eu`. If `55%+` stay local, add your own high-risk folders absent from `SENSITIVE_PATH_RE` (like `secrets/`, `webhooks/`, or `payments/`), launch `litert-lm serve` on `:9379`, and wire `--verify-cmd "pytest -q"`.

---

## Getting Off at *Louise*

The STIB 92 rattles into *Place Louise* and the fan drops back to a whisper. Three unit tests sit green on disk without touching roaming data, and tomorrow's five-file currency refactor already carries a deterministic ticket to `locations/eu`.

Fifty milliseconds of boring Python standard library beats guessing—and keeps both your laptop battery and your auth middleware honest.

---

## Further Reading & Public Sources

- **LiteRT-LM CLI & OpenAI-Compatible Server (`:9379`):** [google-ai-edge/LiteRT-LM on GitHub](https://github.com/google-ai-edge/LiteRT-LM)
- **Local 35B MoE Weights:** [`litert-community/Qwen4-35B-A3B` on Hugging Face](https://huggingface.co/litert-community/Qwen4-35B-A3B)
- **EU Multi-Region Data Residency (`locations/eu`):** [Google Cloud Generative AI Data Residency](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/data-residency)
- **Model Armor & Regional Carbon Energy (`europe-west1`):** [Google Cloud Model Armor Overview](https://docs.cloud.google.com/model-armor/overview) · [Carbon-Free Energy for Google Cloud Regions](https://cloud.google.com/sustainability/region-carbon)
- **Python 3 Standard Library:** [`ast` — Abstract Syntax Trees](https://docs.python.org/3/library/ast.html)
- **Atelier Continuity & Routing Series:** [Sign the Key](/2026-12-13-sign-the-key-cryptographic-veto-pqc-eu-ai/) · [Shipping `webmcp-lint`](/2026-12-19-stop-letting-agents-scrape-buttons-webmcp-lint/) · [`dgem` 55ms Routing](/2026-10-31-dgem-diffusion-gemma-system-one-routing-brussels/) · [No More JSON Tax](/2026-11-24-stop-paying-json-tax-decision-model-gateway-cloud-run/) · [Close the Laptop, Keep the Momentum](/2026-12-18-gemini-universal-agent-daily-yearly-productivity/)

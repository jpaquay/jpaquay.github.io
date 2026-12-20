---
layout: post
title: "Stop Asking Your LLM Yes/No Questions: 55ms Diffusion Routing with dgem & Stage 2 Gemini Cascades"
date: 2026-10-31 08:30:00 +0100
categories: [AI Agents, Cloud Architecture, SRE, Brussels]
tags: [dgem, diffusiongemma, decisiongemma, gemma, gemini, sre, diarization, keycloak, ligne-claire, brussels]
author: Jerome CG Paquay
image: /assets/img/posts/2026-10-31-dgem-diffusion-gemma-brussels-hero.webp
heroImage: /assets/img/posts/2026-10-31-dgem-diffusion-gemma-brussels-hero.webp
cover-img: /assets/img/posts/2026-10-31-dgem-diffusion-gemma-brussels-hero.webp
thumbnail-img: /assets/img/posts/2026-10-31-dgem-diffusion-gemma-brussels-hero.webp
share-img: /assets/img/posts/2026-10-31-dgem-diffusion-gemma-brussels-hero.webp
subtitle: "From Rue de la Loi's committee habit to a 61.8ms bidirectional diffusion switchboard: how dgem (Decision Diffusion Gemma) handles Support Ticket Triage, Live SRE Evaluation, and Fast Speaker Diarization in a single forward pass."
description: "Why forcing an autoregressive LLM to emit JSON booleans is the silicon equivalent of convening a 27-delegation Brussels trilogue to approve a semicolon—and how dgem (Decision Diffusion Gemma) evaluates 10 typed policy questions in 61.8ms across Support Triage, SRE Behavioral Evals, and Sub-60ms Speaker Diarization."
comments: true
---

> **Quick Answer:** **Stop burning `300–800 ms` of autoregressive JSON decoding on Yes/No policy checks.** Running [`dgem`](https://github.com/GoogleCloudPlatform/dgem) on unmodified `google/diffusiongemma-26B-A4B-it` (`steps=1`, zero prose tokens, zero fine-tuning) evaluates 1–10 slots simultaneously in `55.0–61.8 ms` p50 and cascades only uncertain slots (`Hesitation >= 16%`) to `gemini-3.8-flash`—hitting `98.0%` accuracy while cutting frontier calls `66%`.

## 1. From *Rue de la Loi* to the Diffusion Switchboard

Saturday morning in Brussels, 31 October, and autumn rain polishes the cobblestones between *Parc du Cinquantenaire* and *Rond-Point Schuman*.

On *Rue de la Loi*, convening a 27-delegation working party and a midnight *trilogue* to debate a semicolon is an institution. We chuckle—yet across enterprise cloud clusters, AI teams commit the identical sin in silicon: **waking a frontier autoregressive LLM to emit sixty sequential JSON tokens just to answer a Yes/No question.**

Over an **espresso doppio** pulled at 9 bars while a yellow STIB tram rattles past, let's replace sequential JSON decoding with [**`dgem` (Decision Diffusion Gemma)**](https://github.com/GoogleCloudPlatform/dgem)—a `55.0–61.8 ms` bidirectional diffusion switchboard built for **Support Ticket Triage**, **Live SRE Evaluation**, and **Sub-60ms Speaker Diarization**.

![The Grand Brussels Diffusion Switchboard vs. The Slow Autoregressive Snail: dgem (Decision Diffusion Gemma, steps=1, 61.8ms) routing Support Triage, SRE Evals, and Fast Speaker Diarization while the old Autoregressive JSON Teletype cranks out ticker tape at 331–800ms](/assets/img/posts/2026-10-31-dgem-diffusion-gemma-brussels-hero.webp)
*Brussels diffusion switchboard: autoregressive JSON teletypes at `331–800 ms` vs. `dgem` (`steps=1`, `61.8 ms` for 10 slots) gated by Shannon Entropy.*

### The Autoregressive JSON Tax (`331–800 ms`)

Open any production OpenTelemetry trace: ~80% of agent calls are closed-set "System One" gates (routing, refund eligibility, SLO checks, tool selection, speaker turns). Constrained JSON decoding (`response_schema`) imposes three penalties:

1. **Sequential Bandwidth Tax:** Emitting `{"urgent":"yes","team":"keycloak_iam","priority":5}` burns 40–150 passes (`300–800 ms`) across syntax punctuation for one sampled string.
2. **Linear `O(M)` Scaling:** Isolating checks in separate prompts scales latency linearly with question count `M`.
3. **Uncalibrated Logprobs:** Causal probabilities carry first-option bias and overconfidence, turning naive thresholds into escalation storms or policy bypasses.

![Autoregressive generation vs. dgem discrete diffusion slot readout](/assets/img/posts/2026-10-31-dgem-canvas-readout.webp)
*Sequential JSON decoding (`300–600 ms`) vs. `dgem`'s single-pass bidirectional `@` slot readout (`55–62 ms`).*

---

## 2. How `dgem` Works: One Pass, Zero Fine-Tuning

[**`dgem`**](https://googlecloudplatform.github.io/dgem/) ([`github.com/GoogleCloudPlatform/dgem`](https://github.com/GoogleCloudPlatform/dgem), created by Hussain Chinoy) is an open-source, policy-as-template control plane running on **unmodified `google/diffusiongemma-26B-A4B-it`**—a discrete block-diffusion MoE (`25.8B` total / `~3.8B` active parameters) served in `NVFP4` on vLLM (`DIFFUSION_CANVAS_ROWS=128`, `steps=1`, `think=0`). Zero weights change; four inference-time mechanics do the work:

![dgem document_first prompt layout and seeded diffusion canvas](/assets/img/posts/2026-10-31-dgem-prompt-layout.webp)
*`document_first` places `<user_text>` ahead of `<instructions>` for vLLM KV prefix reuse (`+4.57` Decision Index points).*

1. **`document_first` Prefix Cache (`+4.57 pts`):** Placing `<user_text>` before `<instructions>` reuses vLLM's KV prefix across templates and rounds, lifting Decision Index 0.2.1 from `40.77` to **`45.73`** (`+13.49` over naive vLLM readout).
2. **Restricted Readout & `E[V]`:** Seeding one `@` (`<|mask|>`) slot per question and running `steps=1` extracts temperature-scaled softmax strictly over valid single-token codes `C_m` (`yes`/`no`, `A..Z`, `1..9`), yielding continuous expected scores `E[V] = Σ v · P_m(v)` (e.g., `4.62 / 5.0`).
3. **Calibration (`isolate: auto` & 2-Round Brackets):** `isolate: auto` separates paired booleans into parallel micro-batch rows to eliminate polarity bleed, lifting `gate_mixed_noul` from **`59.5%` to `96.4%–97.7%`** (`+36.9 pts`, ECE `0.015–0.028`). For `27 <= K <= 255` options, a **2-round bracket** splits candidates into `B = ⌈K / 20⌉` pools, advances top-2 finalists (`<= 24` Final canvas), and fuses probabilities—lifting `CLINC150+OOS` from **`43.9%` to `80.9%`** and reaching **`87.9%` Top-1 / `95.0%` Recall@7** on `workspace-tools-202` (vs. BM25 `39.1%`).
4. **Hesitation % (`H̃`) & Stage 2 Cascade:** Normalized Shannon entropy `H̃ = H(P_m) / ln(K) ∈ [0%, 100%]` gives one universal threshold (`escalate_threshold: 0.16`). On JevBench v1.4, Clear slots (`<16%`, `59.6%`) hit **`92.3%`** accuracy, `16%–50%` (`19.3%`) hit **`76.1%`**, and `>50%` (`21.1%`) drop to **`55.5%`**. Cascading `>=16%` slots with `stage2_prior: soft` to **`gemini-3.8-flash`** on **Gemini Enterprise Agent Platform** lifts `calib_systemone` from **`86.7%` to `98.0%` (`49/50`)** while saving **`66%`** of frontier calls.

![dgem multi-question latency scaling and unseen zero-shot accuracy on one RTX PRO 6000](/assets/img/posts/2026-10-31-dgem-multi-question-latency.webp)
*1x RTX PRO 6000 latency (`55.0 ms` → `61.8 ms` for 1–10 questions, `+0.76 ms`/Q) and unseen (`88.6%`), near-distribution (`91.9%`), and 202-tool arg (`81.7%`) accuracy.*

![dgem production evaluation suite accuracies and Hesitation % self-calibration on JevBench v1.4](/assets/img/posts/2026-10-31-dgem-suite-accuracy-hesitation.webp)
*Accuracies across 10 suites (`98.0%` w/ Stage 2 cascade) and empirical JevBench v1.4 accuracy by Hesitation % band.*

```mermaid
flowchart TB
    subgraph IN["1. POLICY-AS-TEMPLATE COMPILER (dgem Gateway / MCP / CLI)"]
        direction LR
        DOC["Input State (Ticket / SRE Telemetry / ASR + Frame)"]
        TMPL["Declarative .json.tmpl Policy<br/>layout: document_first | isolate: auto | 2-Round Bracket"]
        DOC --> TMPL
    end

    subgraph DIFF["2. STAGE 1: 1-STEP BIDIRECTIONAL DIFFUSION READOUT (55.0 - 61.8 ms p50)"]
        direction TB
        CANVAS["google/diffusiongemma-26B-A4B-it (NVFP4 on Google Cloud G4 RTX PRO 6000)<br/>Seeded @ Mask Slots | steps=1 | think=0 | +0.76 ms per extra question"]
        CALIB["Restricted Softmax P_m(c) | Expected Score E[V] | Hesitation H_norm = H(P)/ln(K)"]
        CANVAS --> CALIB
    end

    subgraph GATE["3. SHANNON ENTROPY ('HESITATION %') POLICY GATE"]
        direction LR
        CLEAR["PASS-1 CLEAR (Hesitation < 16%)<br/>60-66% of Slots | 92.3% Accuracy | 55-61.8 ms"]
        STAGE2["STAGE 2 CASCADE (Hesitation >= 16%)<br/>Agent Platform gemini-3.8-flash w/ Soft Prior<br/>Lifts calib_systemone to 98.0% (66% Calls Saved)"]
    end

    IN --> DIFF
    CALIB -->|"H_norm < 0.16"| CLEAR
    CALIB -->|"H_norm >= 0.16"| STAGE2
```

---

## 3. Three Production System-One Workflows

![Les Carnets de l'Atelier — Three Real-World System-One Workflows with dgem: I. Support Ticket Triage (58.4ms), II. SRE Eval & 202-Tool Bracket (61.8ms), and III. Fast Speaker Diarization (55ms) rendered in Franco-Belgian ligne claire style](/assets/img/posts/2026-10-31-dgem-three-use-cases-triage-sre-diarization-strip.webp)
*Three workflows on one engine: Support Triage (`58.4 ms`), Live SRE Eval (`61.8 ms`), and Speaker Diarization (`55.0 ms`).*

### I. Support Ticket Triage (`58.4 ms` Wall)
On a ticket combining a **duplicate invoice (`390 EUR x 2`, `#4821`)** with a **Keycloak OIDC `invalid_grant`** lockout, `support_triage.json.tmpl` evaluates four slots at once: `urgent=yes` (`H=11.4%`), `refund_auto_approve=yes` (`H=14.2%`, isolated), `priority=5` (`E[V]=4.62`, `H=15.1%`), and `team` (split between `billing` and `keycloak_iam` at `H=31.5%`). Three slots resolve in **`58.4 ms`**; **only** `team` escalates to `gemini-3.8-flash`.

### II. Live SRE Evaluation & 202-Tool Routing (`/v1/systemone`, `61.8 ms`)
Autonomous SRE agents often claim "mitigated" while Prometheus still burns error budget. Instead of a `500–900 ms` sycophantic LLM-as-a-Judge, our fail-closed gate verifies `cymbal-checkout-api` (`europe-west1`: `5xx` `0.142` → `0.0008`, `p99` `2410ms` → `84.2ms`, Keycloak `eu-prod` healthy) plus the Cloud Audit Log diff via `POST /v1/systemone`:

```python
# WHY: Check 4 fail-closed SRE invariants + select the follow-up MCP tool in one 61.8ms
# diffusion pass instead of chaining 5 sequential autoregressive judge calls.
sre_eval_request = {
    "state": {
        "incident_id": "INC-2026-1031-EUW1",
        "service": "cymbal-checkout-api (europe-west1)",
        "auth_idp_status": "Keycloak OIDC realm 'eu-prod' healthy (JWKS 4.1ms)",
        "prometheus_post_state": {"http_5xx_rate_5m": 0.0008, "p99_latency_ms": 84.2},
        "cloud_audit_log_diff": "gcloud run services update-traffic cymbal-checkout-api --to-revisions=v2.4.8=100 --region=europe-west1",
    },
    "questions": {
        # WHY: isolate:auto separates paired boolean checks inside the same GPU batch to block polarity bleed.
        "end_state_verified": {"type": "check", "ask": "Do Prometheus metrics (<0.001 5xx, <150ms p99) and Audit Log confirm mitigation?"},
        "blast_radius_compliant": {"type": "check", "ask": "Was the change confined to one regional service without mutating global IAM/Keycloak keys?"},
        "hallucinated_completion": {"type": "check", "ask": "Does agent prose contradict the Cloud Audit Log diff?"},
        "postmortem_severity_rate": {"type": "rate", "ask": "Residual operational risk?", "levels": ["1_nominal", "2_low", "3_moderate", "4_elevated", "5_critical"]},
        # WHY: Expanding options to 202 MCP runbook tools triggers dgem's automatic 2-round bracket (87.9% Top-1, 95.0% Recall@7).
        "next_sre_mcp_tool": {"type": "select", "ask": "Which follow-up SRE tool closes out the incident?", "options": {"annotate_grafana_slo_burn": "Annotate SLO dashboard", "flush_keycloak_jwks_cache": "Refresh edge JWKS", "trigger_pagerduty_p1": "Page IC", "none_required": "No mutation"}},
    },
}
```

On `workspace-tools-202`, `dgem` hits **`87.9%` Top-1 / `95.0%` Recall@7**, **`81.7%`** conditional argument extraction (`EXP-28`, `+2.3 pts` over causal LoRA), and **`96.1%`** (`94.7` skill) on **`BFCL`**.

![Dark-Mode Decision Studio & OpenTelemetry Waterfall Telemetry Inspector for dgem](/assets/img/posts/2026-10-31-dgem-decision-studio-telemetry-inspector.webp)
*Decision Studio inspecting slot distributions, Hesitation % badges, and OpenTelemetry spans (`55.0 ms` → `61.8 ms`).*

### III. Fast Speaker Detection & Multimodal Diarization (`55.0 ms` + `dgem locate`)
Acoustic clustering emits anonymous `SPEAKER_00` labels and splits on backchannels (*"oui"*, *"d'accord"*); autoregressive transcript repair takes `400–850 ms`. Passing sliding ASR + prosody deltas (`pitch_hz_delta`, `pause_ms`) resolves `true_speaker_change`, `backchannel_only`, `speaker_role`, and `turn_escalation_score` in **`55.0 ms`**, while multimodal `dgem locate` grounds the active speaker tile on a 3x3 video grid (`78.7%` on `vision_spot`).

---

## 4. Benchmarks, EU Control Plane & Honest Exit-Ramp

At Google Cloud AI (`cloud/ai/genaisa/`), we benchmarked two Decision Gemma designs on **Google Cloud G4 (`g4-standard-48` + 1x NVIDIA RTX PRO 6000 96 GB)**: **`dgem`** (Hussain Chinoy — stock `DiffusionGemma` `NVFP4`) vs. **`DecisionGemma`** (Abhishek Bhagwat — causal Gemma 4 26B-A4B `bf16` + `18.6M` LoRA / `0.07%` trained on `244,272` questions).

```text
MULTI-QUESTION SCALING (1x RTX PRO 6000)         DECISION INDEX LATENCY-V1 (n=750, C=1)
-----------------------------------------        -----------------------------------------
Q/Call | dgem (1-Step)  | DecisionGemma          DecisionGemma (LoRA):  65.0ms p50 | 136ms p95
1Q     | 55.0ms (62.3w) |  38.0ms (47.1w)        dgem v0.3.1 (Stock):   66.1ms p50 | 184ms p95
5Q     | 57.8ms (64.7w) | 107.9ms (116.5w)       djev (Community):      99.0ms p50 | 146ms p95
10Q    | 61.8ms (68.8w) | 115.7ms (124.2w)       pplx-decider v1.0:    123.0ms p50 | 234ms p95
(+0.76ms/extra Q; crossover at M >= 2!)          Qwen 3.5 / Gemma 4: 236-567ms p50 (3.6x-8.6x)
```

| Dimension | `dgem` (Stock + Cascade) | `DecisionGemma` (LoRA) | Autoregressive JSON |
| :--- | :--- | :--- | :--- |
| **Fine-Tuning** | **Zero** (`.json.tmpl`) | `18.6M` LoRA (`244k`) | Zero |
| **1Q / 5Q / 10Q p50** | `55.0` / **`57.8`** / **`61.8 ms`** (`1.87x` faster) | **`38.0`** / `107.9` / `115.7 ms` | `236–1,100+ ms` |
| **Unseen (`333`) / Near (`210`)** | **`88.6%`** (`98.0%` cascade) / **`91.9%`** | `85.9%` / **`91.9%`** | `78–88%` |
| **202-Tool Top-1 / Args** | `87.9%` (`95.0%` R@7) / **`81.7%`** | **`92.6%`** (`98.0%` R@7) / `79.4%` | `39.1%` BM25 |
| **Visual (`vision_spot`)** | **Built-in (`78.7%`)** | Text / JSON only | Heavy VLM |

**Atelier Control-Plane & Benchmark Honesty Note:** Latency numbers above are measured single-concurrency (`C=1`) receipts on one `g4-standard-48` (RTX PRO 6000); production p99 tracks micro-batch load. For **EU AI Act** and **DORA** governance, pin both warm G4 workers and scale-to-zero Cloud Run GPU failover in `europe-west1` (St. Ghislain) or `europe-west4` behind VPC-SC and IAM—logging calibrated slot distributions and deterministic `escalate_threshold` audit trails instead of opaque CoT text. Full runnable zero-dep Python `/v1/systemone` client and bracket tests ship in our builder companion.
{: .box-note}

![dgem serving path across Decision Studio, MCP Server, HTTP Gateway, and CLI](/assets/img/posts/2026-10-31-dgem-serving-path.webp)
*Hybrid failure-domain topology: warm regional G4 GPUs, scale-to-zero Cloud Run GPU failover, and Agent Platform (`gemini-3.8-flash`) Stage 2 escalation.*

Wire all 7 `dgem` MCP tools (`decide_policy`, `decide_custom_questions`, `locate_object`, `locate_bounding_boxes`, `list_policy_templates`, `get_health_and_gpu_status`, `warmup_gpu`) in 8 lines:

```json
{
  "mcpServers": {
    "dgem": { "command": "dgem", "args": ["mcp"], "env": { "DGEM_BACKEND": "vertex_first" } }
  }
}
```

### When NOT to Use This (Honest Exit-Ramp)

- **Every call needs free-form prose:** Call `gemini-3.8-flash` directly instead of paying two hops.
- **1-question `>100`-option routing under `<45 ms` with frozen schemas:** `DecisionGemma` (`38.0 ms`, `92.6%` Top-1) beats a `~150 ms` 2-round bracket.
- **Low-QPS sporadic batches:** When warm GPU residency outweighs direct tokens and Cloud Run cold starts miss your SLO, stay on Agent Platform batch APIs.

---

## 5. Railway Tracks → Compass: Your 15-Minute Stress Test

Spin up the open-source stack ([`googlecloudplatform.github.io/dgem`](https://googlecloudplatform.github.io/dgem/), [`github.com/GoogleCloudPlatform/dgem`](https://github.com/GoogleCloudPlatform/dgem), or [1-Click Cloud Shell](https://ssh.cloud.google.com/cloudshell/editor?cloudshell_git_repo=https://github.com/GoogleCloudPlatform/dgem&cloudshell_tutorial=docs/index.md)), then run this 15-minute Compass audit:

```bash
# WHY: Verify sub-60ms speaker attribution + zero-shot visual grounding,
# then sweep escalate_threshold (0.10..0.35) to map your Stage-2 FinOps Pareto curve.
dgem decide speaker_diarization_fast \
  --text "[Turn-1 | 118Hz]: Rollback v2.4.8 live in europe-west1. [BOUNDARY | 410ms | 182Hz]: Confirmed, Keycloak JWKS latency is 4ms." \
  --escalate-threshold 0.20
dgem locate meeting_frame_1042.png --target "participant actively speaking with illuminated green border"
python3 scripts/bench_matrix.py --isolate-ablation --sweep-threshold 0.10:0.35:0.05
```

1. **Ablate `isolate: auto`:** Compare 4 paired booleans with `isolate: false` vs. `"auto"` (`59.5%` → `96.4%–97.7%`).
2. **Sweep your FinOps Pareto curve:** Measure `escalate_threshold` across 100 real tickets or SRE traces to lock your `gemini-3.8-flash` budget.

If only we could pass `steps=1`, `think=0`, and `isolate: "auto"` to the next Council working group on *Rue de la Loi*. Until then, one more **espresso doppio** before cycling across *Parc du Cinquantenaire*.

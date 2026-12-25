---
layout: post
title: "One Control Plane, Three Runtimes: Inside Scion and the Road to a Spec-Driven Software Factory"
subtitle: "An operator's introduction to Google Cloud's open-source Scion foundation—its five composable building blocks, three-dimension shared state model, Project + Chat + FarmTable human view, multi-broker security spine, and where a design-driven PRD -> TDD -> Spec -> Code flywheel heads next."
description: "Meet Scion (Apache 2.0 by Google Cloud): an open foundation for multi-agent collaboration across Docker, Podman, Kubernetes agent-sandbox, and Cloud Run. Explore Scion Core's 5 building blocks (Define, Run, Spawn, Notify, Sync), 3-dimension shared state model, Project + Chat + FarmTable human cockpit, keyless zero-wildcard cloud burst guardrails, and the emerging PRD -> TDD -> Spec -> Code flywheel."
date: 2026-12-25 10:00:00 +0100
categories: [AI Agents, Kubernetes, Cloud Architecture, DevOps, Brussels]
tags: [scion, ai-agents, kubernetes, software-factory, cloud-architecture, brussels]
author: Jerome CG Paquay
image: /assets/img/posts/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane-hero.webp
heroImage: /assets/img/posts/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane-hero.webp
cover-img: /assets/img/posts/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane-hero.webp
thumbnail-img: /assets/img/posts/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane-hero.webp
share-img: /assets/img/posts/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane-hero.webp
comments: true
social-share: true
readtime: true
---

At `09:00 CET` on Christmas morning in Schaerbeek, it was `13.4 °C` under soft silver cloud cover. [`bg.netdev.be`](https://bg.netdev.be/) logged a high barometer at `1028.4 hPa` (gently easing `−1.1 hPa` over six hours), while [`fb.netdev.be`](https://fb.netdev.be/) scored cycling conditions at `97/100` (`Optimal`) for the white Ahooga parked in the room behind. Beside the table, my home `K3s` shelf—repurposed laptops running **Debian Linux** alongside **Raspberry Pi `arm64`** nodes, steered from a **Chromebook**—hummed quietly.

Quiet holiday mornings expose fragile glue code. Most coding-agent setups still treat AI as **one noisy terminal session**, not **a coordinated team with shared state and clear human sightlines**. Earlier this week, we profiled [how a single remote session stays alive in Kubernetes](/2026-12-23-agents-are-sessions-millisecond-budget-remote-runners/) and why [dropping the coding thread before CI grades a PR](/2026-12-24-kill-the-context-window-fresh-zero-goldfish-audits/) kills review sycophancy. Today zooms out to the orchestration layer tying it together: [**Scion**](https://googlecloudplatform.github.io/scion/landing/) (`v0.4.0`, Apache 2.0 by Google Cloud—unaffiliated with the SCION network protocol), its building blocks, shared state model, human GUI, and the **design-driven `PRD → TDD → Spec → Code` flywheel** it unlocks.

**Series Context & Observed-vs-Reference Honesty Note:** This is Part 3 of this week's agentic infrastructure series (after [Session Lifetime](/2026-12-23-agents-are-sessions-millisecond-budget-remote-runners/) and [Cold-Context Audits](/2026-12-24-kill-the-context-window-fresh-zero-goldfish-audits/)). Full `factory.yaml`, Terraform KMS BinAuthz HCL, and 7 failure modes live in the [**DEV.to Builder Companion**](https://dev.to/jpaquay/multi-broker-scion-v040-control-plane-on-gke-k3s-zero-wildcard-kms-binauthz-and-keyless-eu-7oa).

- **Locally verified & runnable today:** `scion v0.4.0` CLI flags verified against the binary; standalone zero-dependency [`gateway_chargeback_guard.py`](/downloads/gateway_chargeback_guard.py) (`15/15` adversarial self-tests PASS on `Python 3.13`, `exit 0`; `$0.353700` exact arithmetic on a synthetic `148.2k` prompt / `92k` cached / `10.5k` output+thoughts turn; `0` leaked prompt bytes).
- **Sanitized multi-broker smoke summary:** Across 3 consecutive bounded waves routed through a keyless `NO_CONTENT` EU gateway onto GKE Autopilot (`europe-west1`), observed `95–96%` prompt cache hit rate, `1:1:1` token/cost ledger parity across gateway, BigQuery, and Hub, `0` leaked prompt bytes, and `0` idle burst pods left running after merge reaping.
- **Upstream specs / reference thresholds (unbenchmarked here):** GKE Standard `1.37+` Agent Substrate `< 1s` memory-fidelity suspend/resume, Autopilot `agent-sandbox` pod lifecycle timings, and the `~20–50` idle-heavy concurrent-agent Substrate crossover are upstream documented capabilities / architectural guidelines rather than load benchmarks measured in this post.
{: .box-note}

![Belgian Ligne Claire mild 13 degrees Celsius Brussels Christmas workshop showing Jerome CG Paquay at an oak table with a sticker-bombed Chromebook and Debian Linux laptop orchestrating a local Debian and Raspberry Pi K3s shelf, a cobalt GKE ew1 burst rail, a brass ATTESTED wax seal, a 1028 hPa wall barometer, and his matte white Ahooga parked in the back room behind the open doorway overlooking wet slate Flemish rooftops](/assets/img/posts/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane-hero.webp)
*Mild 13 °C Christmas Day in Schaerbeek: `1028 hPa` on the wall barometer, slate roofs outside, and one control plane routing work cleanly between a local bench and an attested EU burst rail.*

---

## What Is Scion? Five Composable Building Blocks

*Scion* (`sci·on /ˈsīən/`) means a young shoot cut for grafting onto a rootstock. That captures why Google Cloud's open-source [**Scion**](https://googlecloudplatform.github.io/scion/landing/) project avoids vendor lock-in: bring your own harnesses (**Gemini CLI**, **Claude Code**, **Codex**, **OpenCode**, **Pi**, or custom bundles) and models, and graft them onto **five primitives**:

1. **`01 Define` (Templates, Skill Bank & MCP):** Combine a *System Instruction* (role), *Agent Instructions* (team rules), versioned *Agent Skills* from a **Skill Bank** or connected GitHub registries, and declarative **MCP** tool servers.
2. **`02 Run` (Five Portable Sandbox Backends → Three Runtime Tiers):** Run the same template across five upstream sandbox backends (**Docker**, **Podman**, **Apple Container**, **Kubernetes**, or **Cloud Run**), mapped below onto three operational tiers—starting on Debian, Chromebook Crostini (`amd64`), or Raspberry Pi (`arm64`) in four commands:
   ```bash
   # Linux amd64 / arm64 (Debian, Chromebook Crostini, Raspberry Pi); macOS: brew install homebrew-scion/scion/scion
   ARCH="$(uname -m | sed 's/x86_64/amd64/; s/aarch64/arm64/')"
   curl -fsSL "https://github.com/GoogleCloudPlatform/scion/releases/download/v0.4.0/scion-linux-${ARCH}.tar.gz" | tar -xz -C ~/.local/bin scion
   scion server start                              # Guided Workstation Hub + web UI
   scion start debug "Fix the bug"                 # Launch an isolated worker named "debug" (default template)
   scion attach debug                              # Join the live interactive session
   ```
3. **`03 Spawn` (Adaptive Teams):** Authorized coordinators use the `scion` CLI to spin up specialists as sub-problems emerge instead of hardcoding brittle static graphs.
4. **`04 Notify` (Reactive Wakeups):** Agents emit async progress signals; a coordinator sleeps at zero token burn and wakes when a child finishes, stalls, or asks for help.
5. **`05 Sync` (Shared Filesystem & Context by Reference):** Pick your isolation boundary—shared directory, **Git worktrees** (`git >= 2.48.0` for container-safe relative paths; keep `.scion/agents/` gitignored), or isolated clones—passing artifact paths instead of pasting megabytes of chat history across prompts.

![Scion Open Foundation visual map showing the 5 Scion Core building blocks (Define, Run, Spawn, Notify, Sync), the 3-Dimension Shared State Model (Infrastructure Phase, Cognitive Activity, Detail Stream), the 3 Human GUI surfaces (Project View, Shared Chat, FarmTable Task DAG), and the 5-stage Design to PRD to TDD to Spec to Code to Cold Audit flywheel](/assets/img/posts/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane-chart.webp)
*Scion at a glance: five composable runtime primitives, a three-dimension state model feeding three human views, and the spec-driven flywheel ahead.*

---

## The Shared State Model & Human-in-the-Loop GUI

Multi-agent demos fail daily engineering when humans lose situational awareness. Tailing six container logs turns an engineer into a babysitter. Scion fixes this by tracking shared state across **three orthogonal dimensions**:

- **Infrastructure Phase:** `provisioning` → `running` → `stopping` → `stopped` (is the container healthy?).
- **Cognitive Activity:** `offline` → `working` → `thinking` → `waiting_for_input` → `blocked` (is the *agent* making progress or stuck on a decision?).
- **Detail Stream & Live Attach:** Structured lifecycle logs plus browser-native **Conduit Web PTY** whenever you want to drop directly into a running terminal.

On top of that shared state, a practical factory gives humans **three focused views**:

| Human Surface | Question Answered | How Developers Use It |
| :--- | :--- | :--- |
| **1. Project / Grove View** | *"What is running, where, and under what bounds?"* | Live fleet posture across brokers: active agents, templates, Skill Bank versions, workspace boundaries, and `waiting_for_input` / `blocked` triage. |
| **2. Shared Chat & Channels** | *"What did the team find, and what needs my call?"* | Native web threads with `@mentions` and artifacts—bridged to **Google Chat, Slack, Discord, Telegram, or Microsoft Teams**. |
| **3. Task-DAG Board (`FarmTable`)** | *"Which slices are ready, active, or gated?"* | Dependency-ordered backlog with target file paths, CI gates, and a **`human-gate`** lock stopping parallel waves from colliding. |

**FarmTable** owns *what* runs in order, **Project View** owns *where* sandboxes live and their state, and **Chat** owns *why*—the decisions and course corrections between humans and agents.

---

## One Control Plane, Three Runtimes — and a Clean Security Spine

Separating **coordination** from **untrusted execution** keeps privacy and cloud spend predictable by mapping Scion's five backends onto **three operational runtime tiers**:

![Google Cloud Dendrite diagram of the Multi-Broker Agentic Software Factory with Scion v0.4.0 showing Local K3s Control Plane, three runtime tiers across Local Podman/K3s, GKE Autopilot agent-sandbox, and opt-in GKE Standard 1.37+ Agent Substrate, Zero-Wildcard KMS BinAuthz supply chain, and Keyless EU Inference and BigQuery FinOps chargeback](/assets/img/posts/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane-arch.webp)
*Reference multi-broker topology: one Postgres-backed Scion Hub routing private work locally and burst waves onto attested, keyless Kubernetes sandboxes in `europe-west1`.*

1. **Tier 1 — Local Broker (`Docker` / rootless `Podman` / `Apple Container` / home `K3s`):** Non-overridable lane for private repos (`0` cloud egress). Move the Hub from SQLite to **PostgreSQL** (`postgres:16-alpine`, backed up via [Kopia + Garage S3](/2026-12-09-lean-cluster-storage-garage-s3-unified-kopia-k3s-backup/)) once concurrent dispatch grows.
2. **Tier 2 — Cloud Burst (`GKE Autopilot` + `kubernetes-sigs/agent-sandbox` or `Cloud Run`):** Elastic default. One dedicated `gVisor` pod per agent on demand, reaping to zero idle burst pods after merge (upstream `agent-sandbox` controller lifecycle).
3. **Tier 3 — Opt-In Substrate (`GKE Standard 1.37+` Agent Substrate):** Keep **off** by default (Autopilot does not support Substrate). Upstream `1.37+` Substrate docs cite `< 1s` memory-fidelity suspend/resume and SPIFFE mTLS (caveat: no raw WebSocket egress), paying back as a reference heuristic past **~20–50 idle-heavy concurrent agents**. **Never nest `AX` (`ax.io/v1alpha1`) inside Scion:** nesting places two independent lifecycle reconcilers over the same burst pods—causing double-reaping races, split quota accounting, and orphaned workspaces when one controller suspends an agent the other believes it owns. Use Scion for human-steered teams and AX for headless GitOps batch fleets sharing one VPC and gateway.

### Three Guardrails Every Multi-Broker Team Needs

- **Keyless burst pods + sealed egress:** Launch agents with `--no-auth` behind an in-cluster **Workload Identity** gateway (regional **Model Armor**, `NO_CONTENT` usage logs, monthly budget caps) and default-deny Kubernetes egress so no harness silently calls external APIs directly.
- **Attested digests & clean metadata boundaries:** Build images in regional **Cloud Build** (`SLSA Build L3`), enforce zero-wildcard **Binary Authorization** (`@sha256` digests), block cloud-metadata passthrough on untrusted burst pods, and isolate Git checkouts (`clone-per-agent` or `git >= 2.48.0` relative worktrees).
- **Fail-closed CI & human gates:** Require real lint, unit test, and build checks before any wave merges, and mark sensitive tasks `human-gate`.

```bash
# 1. Verify the standalone keyless EU gateway guard & budget breaker locally (Python 3.11+, 0 deps)
curl -fsSLO https://web3.netdev.be/downloads/gateway_chargeback_guard.py
python3 gateway_chargeback_guard.py --self-test   # Expected: ALL 15/15 SELF-TESTS PASSED (exit 0)
python3 gateway_chargeback_guard.py --demo        # Emits one metadata-only NO_CONTENT JSON log

# 2. Dispatch a keyless Scion v0.4.0 burst worker (zero static API keys in agent pods)
scion start wave2-runtime \
  --type gcp-platform-engineer \
  --broker gke-autopilot-ew1 \
  --message-mode tree \
  --no-auth \
  --label wave=2 --label tier=burst \
  --config - <<'EOF'
{
  "env": {
    "LLM_GATEWAY_URL": "http://llm-gateway.scion-control.svc.cluster.local:8080",
    "GOOGLE_GEMINI_BASE_URL": "http://llm-gateway.scion-control.svc.cluster.local:8080"
  }
}
EOF
```

*Builder companion note:* Complete `factory.yaml`, Terraform KMS Binary Authorization HCL, seven universal failure modes, and the full [`gateway_chargeback_guard.py`](/downloads/gateway_chargeback_guard.py) source (`15/15` verified tests) live in the [**DEV.to Builder Companion**](https://dev.to/jpaquay/multi-broker-scion-v040-control-plane-on-gke-k3s-zero-wildcard-kms-binauthz-and-keyless-eu-7oa).

---

## Looking Ahead: The Input-Driven `PRD → TDD → Spec → Code` Flywheel

Driving coding agents ticket-by-ticket leaves the hardest bottleneck untouched: **ambiguous human intent**. Once Scion's primitives, shared 3-dimension state, and **Project + Chat + FarmTable** cockpit are in place, human leverage moves upstream into a **design-driven flywheel**:

1. **Design Input → PRD (Shared Chat):** Engineers, designers, and research agents collaborate in one thread to turn goals, sketches, and constraints into a crisp **PRD** before writing code.
2. **PRD → TDD & Executable Spec (`human-gate`):** Specialists draft the **Technical Design Doc (TDD)**, interface contracts, and failing acceptance tests; a human approves at the `human-gate`.
3. **Spec → FarmTable DAG:** The signed spec compiles into disjoint **FarmTable** tasks with explicit target paths, dependency edges, and CI requirements.
4. **DAG → Isolated Scion Execution & Cold Audit:** Scion runs each slice on the right runtime tier, verifies CI tests, and sends the diff to a [Fresh-Zero cold reviewer](/2026-12-24-kill-the-context-window-fresh-zero-goldfish-audits/) with zero author-thread history before human merge.
5. **Merge → Skill Bank Feedback:** Proven patterns fold back into versioned **Skills** and **Templates** so every cycle starts sharper than the last.

---

## When NOT to Build a Multi-Broker Factory

| Team / Workload Profile | Better Default | Why a Multi-Broker Factory Is Premature |
| :--- | :--- | :--- |
| **Solo repo or `< 5` agent runs / week** | **Local `scion` Workstation Hub (Docker/Podman)** | Four commands to start; zero cluster or bridge toil |
| **Bounded batch CI (`<= 60m` Services, `<= 168h` Jobs)** | **Cloud Run (`europe-west1`)** | Scale-to-zero covers periodic tasks cleanly |
| **`1–20` concurrent burst coding agents** | **Scion + GKE Autopilot `agent-sandbox` (Tier 2)** | Per-pod `gVisor` isolation without Standard node floors |
| **Headless GitOps batch & eval sweeps** | **`AX` + Agent Substrate (without Scion)** | Avoid double control planes without interactive PTY/chat |
| **`> 20–50` idle-heavy concurrent agents** | **Multi-broker Scion + Agent Substrate (Tier 3)** | `< 1s` GCS RAM/workspace resume pays back Standard nodes |

---

## Closing the Workshop Door

Outside the tall steel windows, that `09:00 CET` Christmas morning snapshot—wet Schaerbeek slate roofs under `13.4 °C` overcast sky, barometer at `1028 hPa`, and `97/100` for the white Ahooga—set an unhurried standard for the day. Good agent infrastructure should feel like that: four commands to start on a laptop, calm shared state and human views as a team grows, and a clean path toward a design-driven `PRD → Code` flywheel.

---

## Further Reading & Public Sources

- **Scion Open-Source Foundation:** [Scion Landing Page & Interactive Simulators](https://googlecloudplatform.github.io/scion/landing/) · [GoogleCloudPlatform/scion (Apache 2.0)](https://github.com/GoogleCloudPlatform/scion)
- **Kubernetes Agent Sandbox:** [kubernetes-sigs/agent-sandbox](https://github.com/kubernetes-sigs/agent-sandbox)
- **Google Cloud Guardrails:** [Binary Authorization & KMS Attestors](https://cloud.google.com/binary-authorization/docs/overview) · [Model Armor Overview](https://cloud.google.com/model-armor/overview) · [Cloud Build SLSA Level 3 Provenance](https://cloud.google.com/build/docs/securing-builds/view-build-provenance)
- **Git Worktree Reference:** [git-worktree (`git >= 2.48.0`)](https://git-scm.com/docs/git-worktree)
- **Companion Atelier Reads:** [Agents Are Sessions, Not Requests](/2026-12-23-agents-are-sessions-millisecond-budget-remote-runners/) · [Drop the Coding Thread Before You Merge](/2026-12-24-kill-the-context-window-fresh-zero-goldfish-audits/) · [78 MiB for RF=3 S3: Garage + Kopia on K3s](/2026-12-09-lean-cluster-storage-garage-s3-unified-kopia-k3s-backup/) · [Barogroove: Barometric Pressure Meets Scrobbles](/2026-09-14-barogroove-barometer-daylist-ai-lastfm/) · [Single-Thread vs. /swarm Agent Economics](/2026-11-28-single-thread-vs-swarm-agent-economics/)

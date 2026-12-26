---
layout: post
title: "Two Open-Source Agent Control Planes Walk Into a Brussels Attic"
subtitle: "Alma + Herdr vs. pre-1.0 Scion v0.4.0: six patterns worth stealing, four post-MIT traps, a zero-dependency Node.js verifier, and why regulated EU production belongs on managed Gemini Enterprise Agent Platform."
description: "Comparing Google Cloud's pre-1.0 Apache-2.0 Scion v0.4.0 lab against yetone's MIT-licensed Alma workbench paired with Apache-2.0 Herdr: six state, SSH, contract-test, and E2E patterns worth stealing, post-MIT license and auth traps, a zero-dependency Node.js 22+ verifier (13/13 checks), and the managed Google Cloud Gemini Enterprise Agent Platform stack for regulated EU production."
date: 2026-12-26 12:30:00 +0100
categories: [AI Agents, Software Engineering, Security, Cloud Architecture, Open Source, Brussels]
tags: [scion, alma, herdr, ai-agents, gemini-platform, security, webcrypto, europe-west1, open-source, brussels]
author: Jerome CG Paquay
image: /assets/img/posts/2026-12-26-two-poles-agent-control-planes-scion-vs-alma-herdr-hero.webp
heroImage: /assets/img/posts/2026-12-26-two-poles-agent-control-planes-scion-vs-alma-herdr-hero.webp
cover-img: /assets/img/posts/2026-12-26-two-poles-agent-control-planes-scion-vs-alma-herdr-hero.webp
thumbnail-img: /assets/img/posts/2026-12-26-two-poles-agent-control-planes-scion-vs-alma-herdr-hero.webp
share-img: /assets/img/posts/2026-12-26-two-poles-agent-control-planes-scion-vs-alma-herdr-hero.webp
comments: true
social-share: true
readtime: true
---

> **Quick Answer:** **Neither `Alma + Herdr` nor `Scion v0.4.0` fits EU prod.** `yetone/alma` (`MIT`) + `herdr` (`Apache-2.0`) is a local workbench; `Scion v0.4.0` (`Apache-2.0`) is pre-1.0, unsupported. Run regulated EU agents on managed **Gemini Enterprise Agent Platform** (`Agent Runtime`, `Sessions`, `Memory Bank`, `Agent Gateway`, `Model Armor` in `europe-west4` with `Assured Workloads`, `VPC-SC`, `PSC`, `IAP`).

Walk downstairs in Brussels with agents running on `cralex-mbp`: which pane stalled on `y/N`?

Brussels on December 26 (`10.8 °C`, overcast; 6h forecast `1025.3 -> 1016.5 hPa`, `-8.8 hPa/6h`, `42 km/h` gusts): our [Part 3](/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane/) `Scion v0.4.0` testbed (`penguin`, `cralex-mbp`, `sweetsixty6`, `rpi`/`rpj`/`rpi3`, `synack`, `Tailscale`) met newly open-sourced [**`yetone/alma`**](https://github.com/yetone/alma) (`MIT`, Dec 25), [**`yetone/alma-relay`**](https://github.com/yetone/alma-relay) (`MIT`, `v1.9.0`), and [**`herdr`**](https://github.com/herdrdev/herdr)/`herdr-core` (`Apache-2.0`) via [SaltScope](https://saltscope.com/items/mfatyorjttclx7vzcezikpr1e) and [Antheia](https://antheia.win/en/posts/yetone-alma-full-open-source/).

![Isometric Belgian Ligne Claire attic studio cutaway in Brussels with NO PEOPLE: wooden desk with penguin mini-PC and cralex-mbp laptop labeled ALMA + HERDR beaming an emerald dotted arc through an E2E glass prism to a propped smartphone beside an espresso cup, Tailscale line connecting to a metal rack with sweetsixty6, rpi rpj rpi3, switch, and synack tagged SCION v0.4 LAB, and through the arched Brussels window a sunlit sanctuary pavilion labeled EU AGENT PLATFORM](/assets/img/posts/2026-12-26-two-poles-agent-control-planes-scion-vs-alma-herdr-hero.webp)
*Brussels (`10.8 °C`; 6h forecast `1025.3 -> 1016.5 hPa`): `Alma + Herdr` desk, `Scion v0.4` rack, `EU Agent Platform`.*

**Atelier Note (Part 4):** Follows [Part 1](/2026-12-23-agents-are-sessions-millisecond-budget-remote-runners/), [Part 2](/2026-12-24-kill-the-context-window-fresh-zero-goldfish-audits/), and [Part 3](/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane/). OSS repos verified `2026-12-26`; GCP docs stamped `2026-12-23–25 UTC`; [`alma_control_plane_verify.mjs`](/downloads/alma_control_plane_verify.mjs) passes `13/13` checks.
{: .box-note}

---

## Three Tiers, Not a Coin Toss

`Scion` ships `10` declarative harnesses (Gemini CLI, Claude Code, Antigravity, Codex, OpenCode, `pi`); `Alma` pairs `herdr` (Claude Code, Codex, `pi`) with an Electron/SSH `ACP` (`agy`) client:

| Layer | Tier 1: `Alma + Herdr` | Tier 2: `Scion v0.4.0` | Tier 3: `Gemini Enterprise Agent Platform` |
| :--- | :--- | :--- | :--- |
| **Backing** | `MIT`, `Apache-2.0` (`herdr`) + `AGPL-3.0`/`EPL-2.0` | `Apache-2.0`, pre-1.0, unsupported, no VRP | Managed GCP (`ew4`, `ew1`, `eu`—service/Preview limits) |
| **Runtime** | `ghostty-vt`, `portable-pty`, `server-go`, SQLite | `PostgreSQL`, `FarmTable`, Docker/Podman/GKE/Cloud Run | **`Agent Runtime`**, **`Sessions`**, **`Memory Bank`**, **`Code Execution`**, **`Evaluation`** |
| **Surfaces** | `Go+Mygo`, WASM (`GOOS=js`), Swift 6, Kotlin, `Protocol 3` | Web Hub, Conduit PTY, Chat/Slack/Discord/Teams | **`IAP`**, **`Agent Studio`**, **`Agent Gateway`**, **`PSC`** |
| **Security** | Static `256`-bit code + `P-256`, local keys, `gb1RequireKey` | GCP/AWS WIF + OpenTelemetry | **`IAM agent identity`** (`v1beta1`), **`IAM Conditions`**, **`CMEK`**, **`Model Armor`**, **`Assured Workloads`**, **`VPC-SC`**, **`Access Transparency`** |
| **Fit** | Solo desk, Tailscale, mobile approvals | Multi-broker R&D (**no** prod SLAs) | Regulated EU public sector & finance |

![Three-tier Dendrite architecture diagram showing Tier 1 Alma plus Herdr local PTY and E2E phone path, Tier 2 Scion v0.4.0 pre-1.0 experimental multi-broker stack with warning badge, and Tier 3 Google Cloud Gemini platform managed production in europe-west1 and europe-west4 with IAP, Agent Gateway, Agent Runtime, Sessions, Memory Bank, Model Armor, Assured Workloads, VPC Service Controls, Private Service Connect, and IAM Agent Identity](/assets/img/posts/2026-12-26-two-poles-agent-control-planes-scion-vs-alma-herdr-arch.webp)
*Tier 1 resilience, Tier 2 `Scion` lab, Tier 3 EU prod.*

`yetone/alma` holds **`16,339`** paths—**`875`** `.swift`, **`814`** `.kt`, **`625`** `postmortem/`, **`453`** `*_test.go` (`server-go/contract/`)—plus [`yetone/alma-relay`](https://github.com/yetone/alma-relay) (`PROTOCOL 3`, `shared.mjs` `v1.9.0`).

---

## Six Patterns Worth Stealing from `yetone/alma`

### 1. Proof-Gated Snapshots (`ThreadStateLedger`, `postmortem/011`)

Late HTTP/SQLite polls clobber live WS turns (`PM-011`, `PM-120`). [`shared/lib/threadStateLedger.ts`](https://github.com/yetone/alma/blob/main/shared/lib/threadStateLedger.ts) drops messages from snapshots only via `tombstones` or `requestedAt >= liveTime` (plus claimed `optimistic-` placeholders). `decideSnapshotApplication` (`'reconcile' | 'block' | 'cache-metadata'`) blocks stale caches on empty mounts unless `isNewChatHandshake` lets `applyCacheMetadata` adopt `!prev || prev.id !== cached.id` (`isGenerating` keeps `prev.messages`). **VanishGuard** (`10`-min window, `MAX_ENTRIES = 1000`) restores drops via `thread_messages_vanish_guard_triggered`.

### 2. The 56-ms Ghost STOP Button (`postmortem/012`)

[`postmortem/012-ambiguous-broadcast-semantics.md`](https://github.com/yetone/alma/blob/main/postmortem/012-ambiguous-broadcast-semantics.md) ties `VanishGuard` (`2fac17f0`), `scrollerRef` (`77a8151e`), and overloaded broadcasts: defensive retry triggered `stopGeneration`, emitting `thread_generating: false` ~`50`–`56 ms` later and clearing `retryingMessageId`. Fix (`b5deebfe`): gate stops on `isLoading`, stamp resets `reason: 'reset'`, check `isTurnTransition = reason !== 'reset'`.

### 3. `fd-3` SSH `stdout` Isolation (`electron/acp-remote-launch.ts`)

Login `.profile` noise corrupts `ssh` JSON-RPC. [`electron/acp-remote-launch.ts`](https://github.com/yetone/alma/blob/main/electron/acp-remote-launch.ts) sends profile output to `stderr` (`1>&2`) and `stdout` to FD `3` under `sh -lc`; `pinAgentSpawnCwd` avoids Windows/WSL spawn crashes:

```typescript
// Real stdout rides fd 3 past the login shell; profile output goes to stderr (fd 2).
const run = `exec ${[command, ...args].map(shq).join(' ')} 1>&3 3>&-`;
return `${exports.length ? `export ${exports.join(' ')}; ` : ''}${remoteCdExpr(cwd)} || ${missing}; exec sh -lc ${shq(run)} 3>&1 1>&2`;
```

### 4. Subagent Folding (`electron/acp-agy-subagents.ts`)

`agy acp` child calls (`<conversation-uuid>:<n>`) shred parent streams and trip idle timers. [`electron/acp-agy-subagents.ts`](https://github.com/yetone/alma/blob/main/electron/acp-agy-subagents.ts) (`AgySubagentFolder`, cleared when `this.sessions.size > 200`) resets groups in `newTurn()`, lazily opens one `Task` card in `fold()`, and keeps it open until turn end.

### 5. Wire-Level Strangler-Fig (`server-go/contract` + `mockllm`)

`server-go/cmd/alma-server` spawns `node bin/server.mjs` for unported routes; **`453`** `*_test.go` files (`server-go/contract/`, `//go:build contract`, `ct_helpers_test.go`) verify HTTP/WS via `ALMA_CT_URL` against [`server-go/internal/mockllm`](https://github.com/yetone/alma/tree/main/server-go/internal/mockllm) on Node, Go, and `ALMA_GO_ROUTES=off`.

### 6. Isomorphic WebCrypto E2E Relay (`alma-relay-e2e/v1`)

[`shared/lib/relayE2E/crypto.ts`](https://github.com/yetone/alma/blob/main/shared/lib/relayE2E/crypto.ts) runs identical `crypto.subtle` (`alma-relay-e2e/v1`) on Node and `WKWebView` over relay `PROTOCOL 3`: `HKDF-SHA256(code, salt="alma-relay-e2e/v1/routing")` derives `/c/<token>/...`; `HMAC-SHA256(code, "alma-pairing-replaced" || initiatorNonce)` derives `pairingReplacedProof`; ephemeral `P-256` ECDH + `16`-byte nonces + code HKDF salt + SHA-256 transcript + constant-time `confirm-r`/`confirm-i` abort MITMs; `AES-256-GCM` (`64`-bit counters) uses a `1024`-slot `ReplayWindow`. Edges (`PROTOCOL.md`, `index.mjs`, `worker.mjs`, `LanDirect.kt`): static `256`-bit code (`E2E off` in URLs; pre-`0.4.329` plaintext); `/agent` stays open without `RELAY_REGISTRATION_KEY`/`RELAY_TOKEN_SECRET`; `authorize()` skips `/c/<token>/...`; `LanDirect.kt` sends plaintext HTTP `GET /__alma_e2e__` `knock()` + `ws://` (`alma-relay-e2e/v1`) across LAN, `tailnet`, `publicHosts`.

---

## Try the Ledger & E2E Handshake Locally (Zero Dependencies)

Run [`alma_control_plane_verify.mjs`](/downloads/alma_control_plane_verify.mjs) (`Node.js >= 22.12.0`, WebCrypto `crypto.subtle` only):

```bash
curl -fsSLO https://web3.netdev.be/downloads/alma_control_plane_verify.mjs
node alma_control_plane_verify.mjs --self-test          # 13/13 PASS (exit 0)
node alma_control_plane_verify.mjs --demo               # Prints routingToken + CONFIRM_RESPONDER_MISMATCH
node alma_control_plane_verify.mjs --benchmark --trials 25
```

`Linux x86_64` (`24`-vCPU Xeon `@ 2.20 GHz`, `~94.3 GiB` RAM, `Node v25.9.0`) runs measure **in-memory `crypto.subtle` CPU only** (`2` `P-256` keypairs, `8` HKDFs in `runE2EHandshake`; excludes WSS RTT, framing, `WKWebView`/Android):

| Benchmark (`n = 25`, `Node v25.9.0`) | Run #1 | Run #2 | Scope |
| :--- | :--- | :--- | :--- |
| **`--self-test`** | `13/13 PASS` | `—` *(1 run)* | Proof fence, `VanishGuard`, `'reset'`, MITM, duplicate-`f0` replay, GCM tag (clean-room JS) |
| **`P-256` + `8×` HKDF CPU** | `p50 2.64 ms` (`p95 3.68`, `max 14.44`) | `p50 2.60 ms` (`p95 3.55`, `max 10.54`) | Local handshake CPU |
| **`AES-256-GCM` + replay** | `p50 0.282 ms` (`p95 0.359`, `max 1.15`) | `p50 0.277 ms` (`p95 0.462`, `max 1.08`) | `~52`-B JSON AEAD + `1024`-slot bitmap |

![Atelier scorecard comparing yetone/alma verified repository path counts (16,339 paths, 875 Swift, 814 Kotlin, 625 postmortems, 453 Go contract tests), clean-room Node v25.9.0 n=25 WebCrypto latencies across Run 1 and Run 2 (~2.6 ms handshake p50, ~0.28 ms AEAD p50), and the three-tier maturity strip contrasting Alma+Herdr local, Scion v0.4.0 pre-1.0 lab, and managed Gemini Enterprise Agent Platform EU prod](/assets/img/posts/2026-12-26-two-poles-agent-control-planes-scion-vs-alma-herdr-chart.webp)
*Repo footprint and `Node v25.9.0` timings (SHA-256 tracked on [`/downloads/`](/downloads/)).*

---

## Four Post-MIT Traps Nobody Puts in the Release Post

1. **`AGPL-3.0` in desktop & `alma.wasm`:** [`desktop-native/THIRD_PARTY_NOTICES.md`](https://github.com/yetone/alma/blob/main/desktop-native/THIRD_PARTY_NOTICES.md) bundles `@strudel/web` `1.3.0` (`AGPL-3.0-or-later`), `elkjs` `0.11.1` (`EPL-2.0`, `m2_bm.js.gz`), `CC-BY 4.0` Twemoji; `gwlive_engine.go` embeds `gwlive_strudel` in `alma.wasm` and native Go (`electron/` ships both). Under `AGPL-3.0` §§4–6/§13 and `EPL-2.0`, strip `gwlive_engine.go` + `gwlive_strudel/` together and audit `m2_bm.js.gz`.
2. **Toolchains & relay ops:** Builds require **Go `1.27.3` + `mygo`**, **Node `22+`**, **pnpm `10`** (**Swift 6** `875` `.swift`, **Kotlin** `814` `.kt` for mobile). `almapack/main.go` rejects `darwin/universal`, ad-hoc-signs macOS without `ALMA_MAC_SIGN_IDENTITY`/`CSC_NAME`, and fails desktop builds without PostHog (`gb1RequireKey`, `gb1PostHogEnv`). Hosted `relay.alma.now` is default; self-hosted relays lack `APNs` for official iOS apps (FCM needs your key); proxies need `access_log off`. Per-socket `PARK_QUEUE_MAX` (`1 MiB`, distinct from `FLOW_STREAM_WINDOW_KB` `1024` KiB default), `RESUME_GRACE_S` (`30 s`), and DO eviction can lose frames—`ReplayWindow` allows AEAD gaps, so E2E message numbering drops bridged sockets. Antheia flags missing weak-network mobile benchmarks, relay TCO, and `Alma ↔ Herdr` compatibility matrices.
3. **Static `256`-bit code != IAM:** Connect codes (`P-256` ECDH) lack SSO, OIDC logs, posture, per-session IAM revocation (only code/`RELAY_TOKEN_SECRET` rotation), and `ML-KEM`. Front relays with **Tailscale**, **`IAP`**, or **SPIFFE mTLS**; keep LLM keys off laptops.
4. **Never nest controllers:** Per [Part 3](/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane/) (`AX` vs `Scion` double-reaping, split quotas, orphaned workspaces), never nest `Scion` inside `Herdr` or vice versa.

---

## Why `Scion v0.4.0` Stays in the Lab—and Regulated EU Prod Belongs on Managed `Gemini Enterprise Agent Platform`

[`GoogleCloudPlatform/scion`](https://github.com/GoogleCloudPlatform/scion)'s `README.md` is blunt:

> *"Scion is an actively developed, pre-1.0 project... This is not an officially supported Google product... not eligible for the Google Open Source Software Vulnerability Rewards Program."*

Keep `Scion v0.4.0` in homelabs and R&D (`FarmTable` DAGs, evals)—never EU prod (neither `Scion` nor self-hosted `Alma` offers SLAs/attestations). Deploy EU prod on **managed Gemini Enterprise Agent Platform** in **`europe-west4`** or supported EU regions (block `global` via org policy; **`europe-west1`** guarantees at-rest DRZ only—Google-model ML processing omits Belgium—and **`eu`** bars deployed `Agent Runtime` CMEK, `Agent Gateway`, and PGA, requiring **`PSC`**):

- **Execution & Security Matrix:** Run ADK/LangGraph/A2A on **`Agent Runtime`**, **`Sessions`**, **`Memory Bank`**, **`Sandboxes`** (`Code Execution`, `Gemini platform Computer Use`—Preview), **`Evaluation Service`**, **`Agent Studio`**, and **`Model Garden`**. `Agent Runtime`/`Sessions`/`Memory Bank` support **`VPC-SC`**, **`CMEK`** (single-region on deployed `Agent Runtime`; regional/`eu` + `europe` key on standalone `Sessions`/`Memory Bank`), **`DRZ` at rest**, **`Access Transparency`**, and **`Access Approval`** (`Memory Bank` inference follows model region). `Code Execution`/`Evaluation` omit AT/AA; **`Example Store`** is `HIPAA`-only (`No` `VPC-SC`/`CMEK`/`DRZ`/AT/AA); `Computer Use`/`Agent Studio`/`Model Garden` omit Enterprise matrix rows.
- **Sovereign EU Perimeter:** Enforce **`IAM agent identity`** (`v1beta1` Preview, `CAA` mTLS; omitting `identity_type` falls back to service accounts; `reasoningEngines.update` allows impersonation), **`IAP`** (GFE firewalls + signed headers on GCE/GKE; disable `*.run.app` behind LB; no CDN caching), **`Agent Gateway`** (regional, matching runtime; allowlist APIs to avoid `498`; `AgentConnectivityTemplate` over runtime `PSC`), **`Model Armor`** (same-region `PSC` under PGA/`VPC-SC`; 9 tested languages excluding Dutch; Basic SDP has no templates; stateless; `<3`-word/encoding bypasses; `256` URLs; no A/V; DRZ blocks unsupported CSAM; platform logging stores interactions if enabled), **`VPC-SC`**, and **`Assured Workloads`** (Enhanced/Premium Support for Assured Support; verify boundary).

**Placement:** Solo/Tailscale -> **Tier 1 (`Alma + Herdr`)**; R&D -> **Tier 2 (`Scion v0.4.0`)**; EU prod -> **Tier 3 (Gemini Enterprise Agent Platform)**; hybrids use a Git/CI seam, never nested.

Clock sessions (`Part 1`), drop coding threads before cold audits (`Part 2`), isolate pre-1.0 tools (`Part 3`), run EU prod on **Gemini Enterprise Agent Platform** (`Part 4`).

---

## Further Reading & Series Links

- **OSS:** [scion](https://github.com/GoogleCloudPlatform/scion) · [alma](https://github.com/yetone/alma) · [alma-relay](https://github.com/yetone/alma-relay) · [herdr](https://github.com/herdrdev/herdr) · [herdr-core](https://github.com/herdrdev/herdr-core)
- **GCP Docs:** [Name Changes](https://docs.cloud.google.com/gemini/platform/name-changes) · [Agent Runtime](https://docs.cloud.google.com/agent-builder/agent-engine/overview) · [Locations](https://docs.cloud.google.com/gemini/platform/resources/agent-locations) · [Data Residency](https://docs.cloud.google.com/gemini/platform/resources/data-residency) · [Agent Identity](https://docs.cloud.google.com/gemini/platform/scale/runtime/agent-identity) · [Agent Gateway](https://docs.cloud.google.com/gemini/platform/scale/runtime/agent-gateway-runtime-deploy) · [IAP](https://docs.cloud.google.com/iap/docs/concepts-overview) · [Model Armor](https://docs.cloud.google.com/model-armor/overview) · [Armor Locations](https://docs.cloud.google.com/model-armor/locations) · [Assured Workloads](https://docs.cloud.google.com/assured-workloads/docs/overview)
- **Sources & Verifier:** [SaltScope](https://saltscope.com/items/mfatyorjttclx7vzcezikpr1e) · [Antheia](https://antheia.win/en/posts/yetone-alma-full-open-source/) · [`alma_control_plane_verify.mjs`](/downloads/alma_control_plane_verify.mjs) ([`/downloads/`](/downloads/))
- **Series:** 1. [Session Budgets](/2026-12-23-agents-are-sessions-millisecond-budget-remote-runners/) · 2. [Cold Audits](/2026-12-24-kill-the-context-window-fresh-zero-goldfish-audits/) · 3. [Scion Multi-Broker](/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane/)

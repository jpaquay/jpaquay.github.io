---
layout: post
title: "Split-Flap Boards, Not Spray Paint: Typed Agent UIs with A2UI 1.0"
subtitle: "Letting an LLM emit raw HTML invites XSS and layout drift, while hand-wiring every admin form stalls iteration. Build a zero-dependency A2UI 1.0 permit surface in Python (26/26 checks, 0.201 ms p50 validation, 29.5%–37.9% smaller steady-state updates vs. raw HTML) routing simple dossiers locally to LiteRT-LM and escalating complex joins to Cloud Run in europe-west1."
description: "Weekend hands-on tutorial for Google's open-source A2UI 1.0 declarative UI protocol: build a2ui_permit_server.py (Python 3.11+ stdlib, zero external deps, 26/26 XSS/ACL/path/type-guard checks, strict CSP preview server) for cymbal-public-treasury permit cards, pairing local LiteRT-LM edge models (Debian, Chromebook, Raspberry Pi arm64) with Cloud Run escalation in europe-west1."
date: 2026-12-30 09:00:00 +0100
categories: [AI Agents, Software Engineering, Open Source, Cloud Architecture, Brussels]
tags: [jerome-paquay, ai-agents, a2ui, local-ai, litert-lm, python, cloud-run, security, raspberry-pi, brussels, belgium, europe, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-12-30-typed-agent-uis-a2ui-local-edge-fallback-hero.webp
heroImage: /assets/img/posts/2026-12-30-typed-agent-uis-a2ui-local-edge-fallback-hero.webp
cover-img: /assets/img/posts/2026-12-30-typed-agent-uis-a2ui-local-edge-fallback-hero.webp
thumbnail-img: /assets/img/posts/2026-12-30-typed-agent-uis-a2ui-local-edge-fallback-hero.webp
share-img: /assets/img/posts/2026-12-30-typed-agent-uis-a2ui-local-edge-fallback-hero.webp
comments: true
social-share: true
readtime: true
---

Walk through the concourse of *Brussel-Centraal* on a Saturday afternoon when an **NMBS/SNCB** train shifts tracks and listen to the mechanical clatter overhead. The station dispatcher never hands a passing courier a can of spray paint to redraw the timetable wall. They send structured slot tokens (track number, destination, delay) into fixed mechanical flaps owned by the railway.

Yet when builders wire AI agents into web apps, we still hand models spray paint. Ask an agent for a municipal permit summary and half the tutorials dump raw LLM-generated `<div>`, inline `<style>`, and `<button onclick="...">` straight into `innerHTML`. One prompt-injected dossier note turns your dashboard into an XSS playground, while every model version quietly mutates your CSS grid.

![Belgian Ligne Claire late-afternoon illustration of a Brussels builder oak workbench beneath a charcoal NMBS mechanical split-flap board reading PERMIT, INSPECT, and HOLD, with a Raspberry Pi arm64 in a dark aluminum heatsink enclosure cabled to a sticker-bombed Chromebook displaying clean A2UI 1.0 APPROVE, INSPECT, and HOLD cards, and a matte chalk-white Ahooga bicycle parked outside an arched window in a sunlit red-brick courtyard](/assets/img/posts/2026-12-30-typed-agent-uis-a2ui-local-edge-fallback-hero.webp)
*Fixed slots, clean cards: an **A2UI 1.0** surface sends structured data tokens to host-owned components—never raw HTML or executable script.*

The Google-initiated, Apache 2.0 [**A2UI 1.0** (`a2ui.org`)](https://a2ui.org/) specification solves the reverse half of the browser problem we tackled in [`webmcp-lint`](/2026-12-19-stop-letting-agents-scrape-buttons-webmcp-lint/). Where WebMCP exposes typed host tools *to* an agent, **A2UI 1.0** lets an agent stream declarative JSON surfaces *back* to your React, Angular, Lit, Flutter, or SwiftUI renderer. It uses `@`-prefixed protocol keys (`@catalogId`, `@path`, `@call`, `@accessibility`), decoupled reactive data models, and caller-restricted host functions.

Back in my Schaerbeek atelier after a breezy ride home past *Place Royale* and the wet cobblestones near *Sainte-Catherine*, an **espresso doppio** cools beside a sticker-bombed Chromebook and a Raspberry Pi `arm64` node humming on Ethernet while the Ahooga rests against the courtyard brick. On that Saturday afternoon bench, I wired a weekend Hello-World for `cymbal-public-treasury` urban-planning permits: [`a2ui_permit_server.py`](/downloads/a2ui_permit_server.py) (zero pip dependencies, plus [`a2ui-permit-benchmark-2026-12-30.csv`](/downloads/a2ui-permit-benchmark-2026-12-30.csv)).

---

## Step 1: Lock the Component and Function Catalog

A2UI 1.0 splits an agent-driven UI into four incremental `agent_to_renderer` envelope messages: `createSurface`, `updateComponents`, `updateDataModel`, and `callRendererFunction` (plus `deleteSurface`).

Two v1.0 security mechanisms matter most before you let any local or cloud model touch a user's browser:

1. **Allowlisted component catalogs (`@catalogId`):** Your host renderer registers exactly six permit widgets (`SurfaceCard`, `StatusBadge`, `KeyValueList`, `StatuteCitation`, `MetricRow`, `ActionButton`). If a drifted or prompt-injected model emits an `Iframe`, `RawHtml`, or custom script widget, the boundary rejects the stream (`exit 2`, `ERR_UNKNOWN_COMPONENT`).
2. **Function-as-Data ACLs (`allowedCallers` + `requiresUserActivation`):** Version 1.0 adds bidirectional RPC (`callRendererFunction` / `callAgentFunction`), which would be dangerous if an agent could trigger navigation unilaterally. Locking `openUrl` to `allowedCallers: "rendererOnly"` and `requiresUserActivation: true` ensures a human click opens the parcel map, while a rogue agent RPC calling `openUrl` fails closed (`ERR_CALLER_ACL_VIOLATION`). Nested component `@call` bindings also enforce `FUNCTION_CATALOG` (blocking undeclared and `agentOnly` functions), and URL arguments resolve `{"@path": ...}` indirection across every write for that surface so a later benign write cannot mask an earlier unsafe URL.

```python
# CLASS: FRAGMENT (excerpt from a2ui_permit_server.py — full 1,272-line stdlib file in /downloads/ and DEV.to companion)
# WHY: Sensitive host actions like openUrl must stay rendererOnly + user-activated
# so an injected permit note can never force silent browser navigation.
FUNCTION_CATALOG = {
    "openUrl": {"allowedCallers": "rendererOnly", "requiresUserActivation": True},
    "submitInspectionSlot": {"allowedCallers": "rendererOnly", "requiresUserActivation": True},
    "fetchParcelZoning": {"allowedCallers": "rendererOrAgent", "requiresUserActivation": False},
    "recordAuditView": {"allowedCallers": "agentOnly", "requiresUserActivation": False},
}
```

Separating layout from state with `@path` pointers also prevents prototype pollution and arbitrary writes. `updateDataModel` writes must match the exact 7-key `/dossier/*` allowlist, and read-side paths iteratively percent-decode up to three rounds before blocking `__proto__`, `constructor`, `prototype`, `..`, and backslashes (`ERR_UNSAFE_DATA_PATH`). URL checks reject userinfo, backslashes, whitespace, and out-of-range ports, while an iterative walker caps nesting at 64 levels and `--validate` caps files at 4 MiB with exit 2 on malformed JSONL or bad UTF-8.

---

## Step 2: Validate, Render Under Strict CSP, and Test Locally in Under Five Minutes

Download the single stdlib file (Python 3.11+, zero `pip install` needed; a Pydantic v2 schema variant for FastAPI teams sits in the DEV.to companion) and verify every boundary locally:

```bash
# Prereqs: Python 3.11+ (stdlib only)
curl -fsSLO https://web3.netdev.be/downloads/a2ui_permit_server.py

# 1. Run all 26 functional + adversarial XSS/ACL/path/type checks (expected: 26/26 PASS, exit 0)
python3 a2ui_permit_server.py --self-test

# 2. Dump valid + adversarial A2UI 1.0 JSONL streams and a strict-CSP HTML preview
python3 a2ui_permit_server.py --dump-fixtures ./a2ui_fixtures

# 3. Verify fail-closed validation exit codes (valid=0, XSS=2, rogue openUrl RPC=2)
python3 a2ui_permit_server.py --validate ./a2ui_fixtures/valid_permit_stream.jsonl
python3 a2ui_permit_server.py --validate ./a2ui_fixtures/adversarial_xss_stream.jsonl
python3 a2ui_permit_server.py --validate ./a2ui_fixtures/adversarial_openurl_rpc.jsonl

# 4. Launch a local 127.0.0.1 preview (strict CSP: default-src 'none'; zero JavaScript)
python3 a2ui_permit_server.py --serve --port 8765
```

Clean-environment verification log (`Python 3.13.18` on Linux):

```text
$ python3 a2ui_permit_server.py --self-test                                    # -> 26/26 PASS  exit=0
$ python3 a2ui_permit_server.py --validate a2ui_fixtures/valid_permit_stream.jsonl   # -> valid=true  exit=0
$ python3 a2ui_permit_server.py --validate a2ui_fixtures/adversarial_xss_stream.jsonl # -> ERR_UNSAFE_PAYLOAD  exit=2
$ python3 a2ui_permit_server.py --validate a2ui_fixtures/adversarial_openurl_rpc.jsonl # -> ERR_CALLER_ACL_VIOLATION  exit=2
```

Notice the static preview server's response header: `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline';`. Because the renderer escapes every bound string with `html.escape()` and maps only allowlisted components, zero agent-authored JavaScript ever executes in the browser.

---

## Step 3: Route Simple Permit Cards Locally, Escalate Complex Joins to Belgium

Just like our AST diff router in [`route_task.py`](/2026-12-21-keep-drafts-local-escalate-hard-diffs-belgium/), typed UI generation splits naturally between a local edge bench and regional cloud capacity in Belgium (`europe-west1`).

![Google Cloud Dendrite hybrid architecture diagram showing 1A. Local Edge Bench running LiteRT-LM on port 9379 with Qwen4-35B-A3B and Gemma 4 for 1 to 2 statutes, 1B. EU Cloud Escalation via Cloud Run in europe-west1 with Model Armor and Gemini 4 Flash on Agent Platform, feeding 2. the Fail-Closed A2UI 1.0 Gate at 0.20 ms p50 enforcing a 6-component allowlist, @path XSS guard, and openUrl rendererOnly ACL, into 3. Host-Owned Native Renderers and Cloud Audit Logs](/assets/img/posts/2026-12-30-typed-agent-uis-a2ui-local-edge-fallback-arch.webp)
*Hybrid A2UI 1.0 lane split: single-catalog permit dossiers (`<= 2` statutes, `<= 6` components) stay offline on local **LiteRT-LM** (`127.0.0.1:9379`); multi-statute heritage cross-joins, mixed catalogs, or any local schema validation retry escalate to **Cloud Run (`europe-west1`)** + **Model Armor** + **Gemini 4 Flash** (`locations/eu`).*

Running a single `.litertlm` package (`Qwen4-35B-A3B` on a 16–24 GB Debian laptop or quantized `Gemma 4` E2B on a Raspberry Pi `arm64` node via YNNPACK CPU) keeps single-dossier citizen drafts offline with zero egress. The moment a heritage renovation crosses four CoBAT statutes, mixes a parcel-map catalog with a permit-decision catalog, or triggers a single invalid decision enum like `"probably-fine"`, the deterministic router escalates cleanly to `europe-west1` Cloud Run instead of looping retries on the edge CPU.

---

## Measured Local Receipts (And the Honest Turn-0 Tax)

Running `python3 a2ui_permit_server.py --benchmark --trials 100 --csv-out a2ui-permit-benchmark-2026-12-30.csv` across `500` local trials (`Python 3.13.18`, estimator `ceil(utf8_bytes / 3.8)`) surfaces an honest trade-off that marketing demos usually gloss over:

| Synthetic Surface Tier (`n = 100` Each) | Route Lane | Turn-0 A2UI Mount (`B` / est. tok) | Raw HTML+CSS+JS (`B` / est. tok) | A2UI `updateDataModel` Delta | Delta vs. Raw HTML | Validate `p50` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| Tier 1 (`1` statute, `BXL-2026-0419`) | `LOCAL_LITERT_LM` | `2,345 B` (`618`) | `928 B` (`245`) | **`654 B` (`173`)** | **`-29.5%`** | `0.196 ms` |
| Tier 2 (`2` statutes) | `LOCAL_LITERT_LM` | `2,390 B` (`629`) | `1,026 B` (`270`) | **`699 B` (`184`)** | **`-31.9%`** | `0.197 ms` |
| Tier 3 (`4` statutes, cross-join) | `CLOUD_RUN_EW1` | `2,482 B` (`654`) | `1,224 B` (`323`) | **`791 B` (`209`)** | **`-35.4%`** | `0.202 ms` |
| Tier 4 (`6` statutes, `2` catalogs) | `CLOUD_RUN_EW1` | `2,574 B` (`678`) | `1,422 B` (`375`) | **`883 B` (`233`)** | **`-37.9%`** | `0.205 ms` |
| Tier 5 (`<script>` XSS injection) | `LOCAL_LITERT_LM` | `2,318 B` (`610`) | `928 B` (`245`) | Blocked (`exit 2`) | `0` DOM escape | `0.194 ms` |

Overall validation latency across `500` runs was **`min 0.187 ms` · `p50 0.201 ms` · `p95 0.292 ms` · `max 0.454 ms`** (`mean 0.212 ms`), with safe static HTML rendering at `0.202–0.215 ms` `p50`.

![Chart showing A2UI 1.0 Turn-0 mount bytes versus raw HTML versus steady-state updateDataModel delta bytes across 4 permit surface tiers alongside 0.201 ms p50 validation latency and the 26 of 26 adversarial and hardening block checklist](/assets/img/posts/2026-12-30-typed-agent-uis-a2ui-local-edge-fallback-chart.webp)
*Honest wire math (`a2ui-permit-benchmark-2026-12-30.csv`): Turn-0 mount costs `1.8×–2.5×` more bytes than raw HTML, while Turn 2+ data-only `@path` updates shrink payload `29.5%–37.9%` and pass `26/26` checks in `0.201 ms` `p50`.*

Three honesty boundaries stay front and center:

- **Turn-0 is heavier, not lighter:** On a one-shot card that never updates, raw escaped templating uses fewer bytes than a full 4-message A2UI stream (`2,345 B` vs. `928 B`). A2UI pays off on **multi-turn interactive surfaces** where `updateDataModel` flips slot values (`654–883 B`) without resending layout chrome, and whenever security demands eliminating agent-authored DOM.
- **Validator and preview scope:** The content regex screens common patterns such as `<script>` and `onerror=`, not every HTML5 event vector (`<svg><animate onbegin=...>`, `<details open ontoggle=...>`). Runtime safety still rests on `html.escape()` and the strict CSP header, where those strings render inert. The preview renderer is a fixed 7-field template rather than a generic catalog walker, `parcelUrl` does not pin a domain allowlist, and per-component `@catalogId` and `envelope` fields remain unchecked in this demo.
- **Live edge TTFT & schema recall remain unmeasured here:** These `500` runs benchmark the deterministic validator, router, and synthetic byte budgets—not live token generation speed on a laptop or Raspberry Pi `arm64` running `Qwen4-35B-A3B` or `Gemma 4` versus `Gemini 4 Flash` (`locations/eu`) fronted by `europe-west1` Cloud Run. Run `n >= 5` live prompts against your own `.litertlm` quantization and Cloud Run revision before fixing your escalation threshold, especially on multi-statute joins where 35B MoE edge models can trail frontier cloud models on strict JSON adherence.

---

## When to Skip A2UI 1.0 (Limits of Declarative Surfaces)

Typed UI catalogs shine on operational forms, triage cards, and regulated public-sector portals, but forcing every surface through A2UI creates friction in three cases:

- **Static marketing or editorial pages:** Plain Astro or HTML builds ship zero client protocol overhead and full bespoke typography.
- **Interactive terminal sessions (`PTY`):** When an operator needs live shell inspection inside a sandbox, stream a proper Web PTY (like Conduit in [Scion](/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane/)) instead of wrapping stdout in JSON cards.
- **Freeform creative canvases & data exploration:** Exploratory SVG charts or spatial whiteboards outgrow a six-widget catalog quickly unless you register a dedicated chart component first.

Outside the workshop window, Sunday dusk settled over the Schaerbeek rooftops and the courtyard cobblestones while the Pi's green LED blinked steadily beside my pocket notebook and Chromebook. Like a good Belgian *ligne claire* atelier drawing or a split-flap board at *Brussel-Centraal*, clean boundaries do the heavy lifting: give agents fixed mechanical slots, verify every message in `0.20 ms`, and keep the paint cans locked in the cupboard.

*Full `a2ui_permit_server.py` source, Pydantic v2 FastAPI schema mirror, Cloud Run `europe-west1` deployment manifest, and 6 failure-mode mitigations live in the [DEV.to builder companion](https://dev.to/jpaquay/shipping-typed-a2ui-10-permit-surfaces-in-zero-dependency-python-litert-lm-edge-cloud-run-ew1-4ic4).*

---

## Sources & References

- **A2UI 1.0 Open Protocol (Apache 2.0):** [a2ui.org Specification & Renderers](https://a2ui.org/) · [a2ui-project/a2ui on GitHub](https://github.com/a2ui-project/a2ui)
- **LiteRT-LM Edge Runtime:** [Google AI Edge LiteRT-LM](https://github.com/google-ai-edge/LiteRT-LM)
- **Google Cloud Run (`europe-west1`):** [Cloud Run Documentation](https://docs.cloud.google.com/run/docs)
- **Downloadable artifacts:** [`a2ui_permit_server.py`](/downloads/a2ui_permit_server.py) · [`a2ui-permit-benchmark-2026-12-30.csv`](/downloads/a2ui-permit-benchmark-2026-12-30.csv)
- **Related posts:** [Stop Letting Agents Scrape Your Buttons (`webmcp-lint`)](/2026-12-19-stop-letting-agents-scrape-buttons-webmcp-lint/) · [Keep the Drafts on Your Laptop (`route_task.py`)](/2026-12-21-keep-drafts-local-escalate-hard-diffs-belgium/) · [Inside Scion](/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane/)

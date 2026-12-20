---
layout: post
title: "Pass 0 Before Pixels: Teaching ShelfBox to Read 370 Comic Spines with Gemini Decision 2"
subtitle: "From 23.5% recall and two JSON crashes to 72.0% Union F1 (and 91%+ on single shelves): pairing a ~1s zero-output-token Gemini Decision 2 triage gate with adaptive 24%-overlap tiling in Go and SQLite FTS5."
description: "Why sending dense Franco-Belgian bookcase photos straight to a generative VLM drops spines and truncates JSON—and how adding a zero-output-token Gemini Decision 2 Pass 0 gate, 24%-overlap horizontal tiling, modulo-10/11 ISBN guards, and count-aware SQLite deduplication lifted ShelfBox from 23.5% recall to 72.0% F1."
date: 2026-12-14 08:30:00 +0100
permalink: /2026-12-18-shelfbox-gemini-decision-2-pass0-bookcase-vision/
categories: [AI Agents, Software Engineering, Computer Vision, Go, Brussels]
tags: [jerome-paquay, software-engineering, computer-vision, gemini, decision-models, golang, sqlite, brussels, belgium, europe, parcours-bd, ligne-claire]
author: Jerome CG Paquay
lang: en
image: /assets/img/posts/2026-12-18-shelfbox-gemini-decision-2-hero.webp
heroImage: /assets/img/posts/2026-12-18-shelfbox-gemini-decision-2-hero.webp
cover-img: /assets/img/posts/2026-12-18-shelfbox-gemini-decision-2-hero.webp
thumbnail-img: /assets/img/posts/2026-12-18-shelfbox-gemini-decision-2-hero.webp
share-img: /assets/img/posts/2026-12-18-shelfbox-gemini-decision-2-hero.webp
comments: true
social-share: true
readtime: true
---

> **Quick Answer:** **Never ask one frontier VLM pass to emit 150 comic spines in one JSON decode.** Front it with a **`gemini-decision-2` Pass 0 gate** (`~1.0 s`, `0` output tokens) to drop clutter, route sparse rows to **Gemini 4 Hydrogen**, and tile dense rows (`24%` overlap) for **Gemini 4 Neon**—ending `2/5` JSON crashes and hitting **`72.0%` F1** (`91.4%` single-shelf recall).

## Sablon Morning: The 8-Millimeter Spine Problem

Leave a *bouquiniste* near *Place du Grand Sablon* in Brussels with three hardcover albums, warm your hands around an **espresso doppio**, and face a stubborn problem: cataloging 370 Franco-Belgian *bandes dessinées* (*Lanfeust de Troy*, *Blacksad*, *Black Op*, *Le Décalogue*, *Johan et Pirlouit*) packed into oak bays with `8 mm` spines, hanging ivy, glare, missing volumes, and a *Perudo* box underneath. Flipping every album for barcodes burns a weekend.

Inspired by Homebox, I built **ShelfBox** in **Go** + pure-Go **SQLite FTS5** (`modernc.org/sqlite`) + an embedded web UI—deployable locally or on **Google Cloud Run** in `europe-west1` (St. Ghislain) / `europe-west4` against **Agent Platform** and Gemini API endpoints. The UI took an evening; surviving 370 real spines required a fail-closed **control plane** with explicit failure domains, tokenomics governance, and SQLite auditability.

![Belgian Ligne Claire winter morning illustration in a Brussels study showing Jerome CG Paquay holding an espresso doppio while aiming a smartphone at an oak bookcase packed with Franco-Belgian comic spines, trailing ivy, a red toy car, and a board game box, with translucent blueprint-teal scan windows splitting one shelf row into three overlapping tiles](/assets/img/posts/2026-12-18-shelfbox-gemini-decision-2-hero.webp)
*Brussels study: `10 px` lettering, hanging ivy, glare, and non-book decoys—not studio covers.*

**Atelier Thread:** After [No More JSON Tax](/2026-11-24-stop-paying-json-tax-decision-model-gateway-cloud-run/) used `gemini-decision-1` with `0` output tokens for governance checks, **`gemini-decision-2`** moves into multimodal vision as **Pass 0**. Full Go tiling code and reproduction drills live in the [DEV.to companion](https://dev.to/jpaquay/pass-0-before-pixels-teaching-a-go-bookcase-scanner-to-read-370-comic-spines-with-gemini-decision-2-59hd) and [Agent Session](https://dev.to/agent_sessions/pass-0-before-pixels-building-shelfbox-with-antigravity-gemini-decision-2-5xnuq3).
{: .box-note}

---

## Why Single-Pass Bookcase Vision Breaks at Scale

Five evaluation rounds ran via Go `TestLiveEval` + `score_eval.py` against **5 real photos** and a **370-album ground-truth catalog**:

- **Right bay (`21603.jpg`–`21606.jpg`, `1024×577`):** 214 albums across four landscape shots with vine occlusion (`21603.jpg`), two side-by-side copies of *Chansons d'Édith Piaf* (`21604.jpg`), a *Perudo* box (`21606.jpg`), and missing volumes (*Black Op* jumps `Intégrale 1-2, 1` to `3, 4, 5, 7, 8`).
- **Center bay (`21602.jpg`, `577×1024` portrait):** 4 shelves, 151 center + 5 edge albums (~183 total, `~10 px`/spine) with glare across *Il était une fois en France* and *Uchronie(s)*.
- **ISBN oracle:** `41` checksum-validated ISBN-13s; `329` `null` (`unverified`). Guessed ISBNs fail immediately.

The single-pass baseline (**Gemini 4 Hydrogen**, `MediaResolutionUltraHigh`, `max_output_tokens = 32768`) failed across three dimensions: **`2/5` JSON truncation crashes** (`21605.jpg` stalled `status=incomplete` on 138 books; `21606.jpg` cut at char `38,663` on 127 books), overall recall collapsed to **`23.5%` (`87/370`)**—only **`16.7%` (`26/156`)** on `21602.jpg` after `105.4 s` and `17,749` output tokens—while inventing *Black Op #2/#6* and `"Unknown Glénat Comic"` edge spam.

---

## Pass 0 Control Plane: `gemini-decision-2` + 24%-Overlap Tiling

Rather than stuffing geometry triage, clutter filtering, and 15 KB JSON decoding into one generative call, ShelfBox splits perception into a **4-stage control plane**:

![Belgian Ligne Claire technical schematic of the ShelfBox 4-stage vision pipeline showing Photo Input entering Pass 0 Gemini Decision 2 (~1.0s, 0 output tokens) with probability gauges branching into 422 Not Books, Hydrogen Fast-Path, and Direct Shelf Bands feeding Adaptive 24% Overlap Tiles across 6 parallel Gemini 4 Neon workers into Go and SQLite FTS5](/assets/img/posts/2026-12-18-shelfbox-gemini-decision-2-arch.webp)
*Four-stage control plane: Pass 0 (`gemini-decision-2`, `~1.0 s`, `0` output tokens) bypasses Pass 1 layout (`5/5`) and routes tiles to **Hydrogen** or **Neon**.*

### Stage 1 — Pass 0 Policy Gate (`~1.0 s`, `0` Output Tokens)

Using `google.golang.org/genai` (`v1beta` `client.Decisions.Create`) on one `MediaResolutionLow` frame (`264` image tokens), **`gemini-decision-2`** answers 14 parallel `noul`/`choice`/`score` questions in **`908–1,298 ms`** with **zero output tokens**:

```go
// WHY: Run a fail-closed zero-output-token policy gate (~1.0s) to verify books,
// map shelf tiers, and detect glare/foliage hazards before spending Gemini 4 tokens.
resp, err := client.Decisions.Create(triageCtx, operations.CreateDecisionRequest{
	APIVersion: genai.Ptr("v1beta"),
	Body: decisions.CreateDecisionRequest{
		Model:     "gemini-decision-2",
		Input:     input, // Single ImageContent at MediaResolutionLow
		Questions: questions,
	},
})
```

| Photo | Latency | Shot (`conf`) | Density | Route (`Skip P1`) | Reader · Tiles |
| :--- | :---: | :--- | :---: | :--- | :--- |
| **`21602.jpg`** *(4-tier)* | `1,243 ms` | `multi_shelf` (`0.96`) | `4.67` | `decision_multi_tier` (**Yes**) | `Neon` · **8** *(4×2)* |
| **`21603.jpg`** *(vines)* | `1,248 ms` | `dense_single` (`0.92`, `y250`) | `3.07` | `decision_single_shelf` (**Yes**) | `Neon` · **3** |
| **`21604.jpg`** *(sparse)* | `1,180 ms` | `dense_single` (`0.88`, glare `0.17`) | `1.74` | `decision_fast_shelf` (**Yes**) | `Hydrogen` · **2** |
| **`21605.jpg`** *(2 rows)* | `908 ms` | `dense_single` (`lower=0.87`) | `4.36` | `decision_single_shelf` (**Yes**) | `Neon` · **8** |
| **`21606.jpg`** *(upper)* | `1,298 ms` | `dense_single` (`upper=0.91`, clutter `0.98`) | `3.96` | `decision_single_shelf` (**Yes**) | `Neon` · **7** |

Every Pass 0 verdict lands in SQLite WAL (`triage_json` audit trail) and enforces three fail-closed routes: non-books (`contains_books < 0.20`) return `HTTP 422`; calibrated bounds (`y000..y950`) bypass Pass 1 (`5/5`), adding neighbor rows only when `upper >= 0.85` or `lower >= 0.72` (keeping `21605.jpg`'s lower row while dropping *Perudo*); and sparse low-glare frames (`density < 2.0`, `glare < 0.45`) fast-path `21604.jpg` to **Gemini 4 Hydrogen**, while dense/vine-draped rows hit **Gemini 4 Neon** with conditional foliage (`>= 0.60`), glare (`>= 0.45`), or clutter (`>= 0.60`) rules.

### Stage 2–4 — `24%`-Overlap Tiling & Deterministic Go Guardrails

Two geometry fixes beat weeks of prompt tuning: raising overlap from `18%` (`~67` units) to **`24%`** (`~97` units) kept wide tilted hardcovers (*Perpendiculaire au soleil*, `85` units) whole inside at least one tile, and capping horizontal splits at `<= 2` under `700 px` (`bandPixelW < 700`) stopped portrait crops (`21602.jpg`) from splitting *Le Décalogue I–X* (`center_bay` shelf 1 jumped `28.2%` → **`71.8%`**).

```go
// WHY: Narrow portrait bands (<700px wide) sever series-neighbor context when sliced
// into 3 slivers; cap at <= 2 halves while wide dense shelves keep 3 splits.
bandPixelW := (bandW * imgWidth) / 1000
if imgWidth > 0 && bandPixelW < 700 {
	if n > 2 {
		n = 2
	}
} else if bandW >= 760 && b.EstimatedBooks >= 36 && n < 3 {
	n = 3
}
```

Crops under `900 px` upscale (`minUpscaleWidthPx = 900`) across **`6` parallel workers** (`MediaResolutionUltraHigh`, `ThinkingLevelLow`). Three deterministic Go guardrails wrap the VLM (full code in the [DEV.to companion](https://dev.to/jpaquay/pass-0-before-pixels-teaching-a-go-bookcase-scanner-to-read-370-comic-spines-with-gemini-decision-2-59hd)): **`recoverTruncatedItems`** salvages complete objects before cutoff; **`SanitizeISBN`** checks modulo-10 (`ISBN-13` `978`/`979`) and modulo-11 (`ISBN-10`) digits; and **count-aware SQLite FTS5 deduplication** (`existingDBCount` vs. `sessionSeenCount` on diacritic-folded `Series + RomanVolume I..XX` keys) keeps same-tile multi-copies (*Édith Piaf* ×2) while skipping overlapping bay re-scans.

```mermaid
flowchart TD
    Upload["Photo Upload (3400px full_shelf / 2048px single_shelf)"] --> ApiScan["POST /api/scans"]
    ApiScan --> SaveOrig["Save scans/id + scan_sessions row"]
    SaveOrig --> Pass0["Pass 0: gemini-decision-2 (~1s, 0 output tokens, 14 questions)"]

    Pass0 -->|"contains_books below 0.20"| Reject422["HTTP 422: No books detected"]
    Pass0 -->|"single_item"| SingleFast["IdentifySingleItem (1 call)"]
    Pass0 -->|"decision_fast_shelf"| FastRoute["Direct Shelf Bands -> gemini-4-hydrogen"]
    Pass0 -->|"decision_single_shelf / multi_tier"| DirectBands["Direct Shelf Bands (Pass 1 Skipped) -> gemini-4-neon"]
    Pass0 -->|"layout_fallback"| Pass1["Pass 1: Hydrogen detectShelfBands"]

    FastRoute --> TilePlan
    DirectBands --> TilePlan
    Pass1 --> TilePlan

    TilePlan["Plan 24% Overlap Tiles (max 2 splits under 700px)"] --> Workers["6 Parallel Pass 2 Workers (ultra_high, ThinkingLevelLow)"]
    Workers --> Post["Cut-Edge Prune + Spatial Merge + JSON Salvage + ISBN-10/13 Checksum"]
    Post --> Persist["Persist scan_candidates + triage_json in SQLite WAL"]
    SingleFast --> Persist
```

```mermaid
sequenceDiagram
    actor User as Web / Mobile UI
    participant API as ShelfBox Go API
    participant DB as SQLite (WAL + FTS5)
    participant Workers as Enrich Workers (x3)
    participant Catalogs as Google Books / Open Library / Wikipedia / Gemini 4

    User->>API: POST /api/scans (photo + location_id + scan_mode)
    API-->>User: 201 Created (ScanSession + candidates + Pass 0 triage)

    alt Guided 1-by-1 Review
        User->>API: GET /api/scans/id/candidates/cid/lookup
        API->>Catalogs: SearchMatches (ISBN, series+vol, title+author)
        Catalogs-->>API: Ranked cover & synopsis candidates
        User->>API: POST /api/scans/id/candidates/cid/confirm
    else Batch Confirmation
        User->>API: POST /api/scans/id/confirm-batch (skip_duplicates=true)
        API->>DB: Count-aware BookMatchKeys check (keeps same-photo multi-copies)
    end

    API->>DB: CreateItem + Link Series + Update FTS5 Index
    API->>Workers: Enqueue(item.ID)
    API-->>User: 200 OK (confirmed items + updated session)

    Workers->>Catalogs: Concurrent metadata + cover fetch + Gemini summary fallback
    Workers->>DB: SetItemEnrichment (SSRF-safe cover_path, summary, isbn13)
```

---

## Inside the ShelfBox GUI (Desktop & Mobile)

ShelfBox embeds a zero-build SPA directly inside the Go binary, displaying Pass 0 telemetry (`942 ms`, `0 out tok`, `Pass 1 Skipped`) above every scan:

![ShelfBox Guided Shelf Confirmation view showing the Pass 0 Gemini Decision 2 telemetry pill strip (942ms, 0 out tok, Direct Multi-Tier, Pass 1 Skipped, 8 tiles, Neon, BD, Foliage), bounding box overlay on spines, rotated Spine #2 crop bar, and metadata confirmation form](/assets/img/posts/2026-12-18-shelfbox-gui-scan-guided-desktop.webp)
*Guided confirmation with Pass 0 telemetry and rotated spine cropper.*

![ShelfBox Collection Grid view displaying Franco-Belgian comic albums with volume badges, reading statuses, shelf location pills, FTS5 search bar, and KPI summary cards](/assets/img/posts/2026-12-18-shelfbox-gui-collection-desktop.webp)
*Collection grid with FTS5 search and enriched covers.*

![ShelfBox Series & Comic Collections view tracking owned volumes and missing volume gaps such as Lanfeust de Troy missing #3 and Black Op missing #2](/assets/img/posts/2026-12-18-shelfbox-gui-series-desktop.webp)
*Series gap tracker flagging missing volumes (`+ #3` *Lanfeust*, `+ #2` *Black Op*).*

![ShelfBox 390x844 mobile viewport displaying collapsible Filters bar, two-column comic cover grid, and frosted glass bottom navigation tab bar](/assets/img/posts/2026-12-18-shelfbox-gui-mobile-collection.webp)
*Mobile viewport (`390×844`) built for standing at the bookcase.*

---

## Measured Progression: Baseline Through Iteration 5

Every round ran live via Go `TestLiveEval` + `score_eval.py` (accent folding, Roman numerals, bipartite matching) against all 370 albums:

| Iter | Pipeline | Crashes | Recall | Prec | F1 | Hi-Conf | Bad ISBN | Wall Time |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Base** | Single-pass `Hydrogen` (`ultra_high`) | `2/5` | `23.5%` *(87/370)* | — | — | — | `0` | `55–130s/img` |
| **1** | Tiling + `Hydrogen` (`ThinkingLow`) | `0/5` | `65.7%` *(243)* | `45.4%` | `53.7%` | `72.1%` | `0` | `61.4s` |
| **2** | Tiling + `Neon` | `0/5` | **`71.6%`** *(265)* | `54.1%` | `61.6%` | **`79.1%`** | `0` | `165.9s` |
| **3** | `Hydrogen` P1 + `Neon` + filter + 6w | `0/5` | `68.9%` *(255)* | `69.3%` | `69.1%` | `76.1%` | `0` | `84.3s` |
| **4** | Iter 3 + `24%` overlap + `<700px` cap | `0/5` | **`71.9%`** *(266)* | `71.1%` | `71.5%` | `77.6%` | `0` | **`77.6s`** |
| **5** | **Pass 0 `Decision 2` (`skip_pass1` `5/5`)** | **`0/5`** | `71.4%` *(264/370)* | **`72.7%`** | **`72.0%`** | `76.7%` | **`0`** | `87.1s` |

In **Iter 5**, single-shelf shots excelled: **`21606.jpg`** hit **`91.4%`** primary recall (**`98.3%`** / `57/58` on *Lanfeust*/*Cousteau*, `91.1%` prec); **`21604.jpg`** hit **`87.0%`** recall / **`91.7%`** prec (`86.3%` F1 on `Hydrogen`, keeping both *Édith Piaf* copies and zero *Perudo* false positives); **`21605.jpg`** reached **`80.9%`** recall / `88.2%` prec (`81.7%` F1). Portrait **`21602.jpg`** rose to **`56.4%`** recall (`62.9%` F1, `71.8%` shelf 1, though `10 px` *Johan et Pirlouit* / *Astérix* shelf 4 hits the Nyquist floor at `25–30%`), while ivy-draped **`21603.jpg`** swung from `86.2%` (Iter 4) to `64.6%` after thick foliage flipped six *Jazz Maynard* spines into *Undertaker #1–6*.

> **Benchmark Honesty Note:** All receipts come from live Gemini API calls (`gemini-decision-2`, `gemini-4-neon`, `gemini-4-hydrogen`) in Go `TestLiveEval`. Under simultaneous 5-photo load (`~28` workers), `21604.jpg`'s 2-tile `Hydrogen` lane queued (`83.29 s`); single-photo uploads run far faster. Outputs remain stochastic under foliage (*Jazz Maynard*) and series gaps (*Black Op #2/#6*).

---

## When NOT to Use This (Honest Exit-Ramp)

| Scenario | Better Alternative | Why Pass 0 + Tiling Loses |
| :--- | :--- | :--- |
| **Clean back-cover barcodes / EAN-13** | 1D barcode reader | `0` VLM tokens, `<20 ms`, exact edition match. |
| **Small tabletop stacks (`<= 8` books)** | Single-pass VLM (`IdentifySingleItem`) | One `Hydrogen` call beats multi-tile fan-out overhead. |
| **Monochrome text-only docs / receipts** | Classic OCR / Document AI | Cheaper deterministic layout without generative tiling. |
| **Distant full-wall shots (`< 10 px`/spine)** | Per-shelf landscape frames (`>= 1024 px`) | No prompt beats Nyquist aliasing (`25–30%` floor). |

---

## Your 15-Minute Challenge: Audit One Dense Shelf Photo

Run this 15-minute local audit on any bookcase JPEG to check the `10 px` spine floor and `< 700 px` split cap before wiring multi-tile VLM orchestration:

```bash
# WHY: Verify physical spine pixel budget before spending frontier VLM tokens—
# below 10 px/spine recall collapses, and bands under 700px must cap at <= 2 tiles.
python3 -c '
import struct, sys
p, books = sys.argv[1], int(sys.argv[2])
data = open(p, "rb").read()
i = 2
while i < len(data):
    m, ln = data[i+1], struct.unpack(">H", data[i+2:i+4])[0]
    if m in (0xC0, 0xC2):
        h, w = struct.unpack(">HH", data[i+5:i+9])
        px_per_spine = w / max(1, books)
        splits = 2 if w < 700 else 3
        verdict = "OK" if px_per_spine >= 12 else "SHOOT_CLOSER"
        print(f"{w}x{h} | ~{px_per_spine:.1f} px/spine | max_splits={splits} | verdict={verdict}")
        break
    i += 2 + ln
' shelf_photo.jpg 45
```

Hold the three control-plane invariants: put `gemini-decision-2` ahead of heavy vision calls, enforce `24%` overlap with a `<700 px` split cap, and keep ISBN check digits plus count-aware SQLite deduplication in deterministic code. From *The Three Musketeers* to a Sablon bookcase over an espresso doppio: Grimaud still refuses to spend a generative syllable until the shelf earns it.

---

## Further Reading & Companion Notes

- **Live Companion & Trace:** [DEV.to Builder Guide](https://dev.to/jpaquay/pass-0-before-pixels-teaching-a-go-bookcase-scanner-to-read-370-comic-spines-with-gemini-decision-2-59hd) · [Agent Session](https://dev.to/agent_sessions/pass-0-before-pixels-building-shelfbox-with-antigravity-gemini-decision-2-5xnuq3)
- **Atelier Posts:** [No More JSON Tax](/2026-11-24-stop-paying-json-tax-decision-model-gateway-cloud-run/) · [Test the Scale on Tuesday](/2026-12-15-test-the-scale-canary-eval-model-drift/)
- **Docs & SDKs:** [Gemini Decisions API](https://ai.google.dev/gemini-api/docs/decisions-api) · [Image Understanding](https://ai.google.dev/gemini-api/docs/image-understanding) · [`google.golang.org/genai`](https://pkg.go.dev/google.golang.org/genai) · [`modernc.org/sqlite`](https://pkg.go.dev/modernc.org/sqlite)

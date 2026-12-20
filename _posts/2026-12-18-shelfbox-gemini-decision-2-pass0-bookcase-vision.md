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

> **Quick Answer:** **Never send a raw multi-shelf bookcase photo straight to a frontier VLM and ask for 150 bounding boxes in one JSON dump.** Put a **zero-output-token `gemini-decision-2` Pass 0 gate** in front (`~1.0 s`, `0` output tokens, `low` image resolution) to verify the frame actually holds books, localize shelf tiers, detect foliage/glare/clutter hazards, and route clear sparse shelves to fast **Gemini 4 Hydrogen** while slicing dense rows into **24%-overlap tiles** for **Gemini 4 Neon**. On a 370-album Franco-Belgian *bande dessinée* benchmark, that architecture eliminated JSON truncation crashes (`2/5 → 0/5`) and lifted deduplicated **Union F1 from ~23% recall to `72.0%` F1** (`91.4%` primary recall on single-shelf shots).

## Sablon Morning: The 8-Millimeter Spine Problem

Walk out of a *bouquiniste* near *Place du Grand Sablon* in Brussels with three hardcover albums under your arm, warm your hands around an **espresso doppio**, and ask yourself a deceptively simple engineering question: *why is cataloging home bookshelves still miserable?*

Trade paperbacks have a barcode on the back cover. Standard inventory tools expect you to pull every single volume off the shelf one by one, flip it over, beep the EAN-13, and put it back. That is pleasant for twelve new novels; it is a weekend lost when you own hundreds of Franco-Belgian *bandes dessinées*—*Lanfeust de Troy*, *Blacksad*, *Black Op*, *Le Décalogue*, *Johan et Pirlouit*—packed upright into oak bays with `8 mm`-wide spines, hanging houseplants, ceiling glare, missing middle volumes, and the occasional *Perudo* box tucked underneath.

Inspired by Homebox's lean single-container ergonomics, I built **ShelfBox** in **Go** + pure-Go **SQLite FTS5** (`modernc.org/sqlite`) + an embedded zero-build web UI: snap a photo of a shelf or full bookcase, review every discovered spine in Bulk or 1-by-1 mode, verify matches, and enrich covers and summaries asynchronously in the background.

The UI came together in an evening. Getting the **vision scanner** to survive a real 370-album bookcase took five measured evaluation rounds—and a surprising assist from the exact same **zero-output-token Decision API** trick Grimaud taught us last month.

![Belgian Ligne Claire winter morning illustration in a Brussels study showing Jerome CG Paquay holding an espresso doppio while aiming a smartphone at an oak bookcase packed with Franco-Belgian comic spines, trailing ivy, a red toy car, and a board game box, with translucent blueprint-teal scan windows splitting one shelf row into three overlapping tiles](/assets/img/posts/2026-12-18-shelfbox-gemini-decision-2-hero.webp)
*Brussels winter study: pointing a phone at 370 tightly packed Franco-Belgian comic spines means handling `10 px`-wide lettering, trailing houseplants, toy cars, and non-book decoys—not studio book covers.*

**Atelier Thread:** In [No More JSON Tax: A Dual-Path Decision Gateway on Cloud Run](/2026-11-24-stop-paying-json-tax-decision-model-gateway-cloud-run/), we used `gemini-decision-1` to evaluate 216 procurement controls with `0` output tokens before waking a generative model. Here, **`gemini-decision-2`** moves into multimodal computer vision—acting as **Pass 0** before a single tile hits Gemini 4 Neon or Hydrogen.
{: .box-note}

---

## Why Single-Pass Bookcase Vision Breaks at Scale

Before tuning a single prompt word, we built a reproducible Go + Python scoring harness around **five real bookcase photos** and a **370-book ground-truth JSON catalog**:

- **Right bay (`21603.jpg`–`21606.jpg`, `1024×577` landscape)**: 214 albums across four single-shelf shots, including overlapping edges of adjacent shelves, heavy hanging vines (`21603.jpg`), two identical physical copies of *Chansons d'Édith Piaf en bandes dessinées* sitting side-by-side (`21604.jpg`), a *Perudo* board-game box below `21606.jpg`, and intentional gaps in series (*Black Op* jumps straight from *Intégrale 1-2* and *Tome 1* to *3, 4, 5, 7, 8*—no *Tome 2* or *6*).
- **Center bay (`21602.jpg`, `577×1024` portrait)**: 151 center-bay albums stacked across **four full horizontal shelves** plus 5 left-bay edge spines—roughly **183 total books** squeezed into a `577 px` width (`~10 px` per spine!) with ceiling glare across *Il était une fois en France* and *Uchronie(s)*.
- **Strict ISBN safety oracle**: 41 cataloged albums carry verified, checksum-validated ISBN-13s; the other **329 remain `null`** (`unverified`). Any vision model guessing ISBNs from memory fails immediately.

Running the naive single-pass baseline (**Gemini 4 Hydrogen**, `MediaResolutionUltraHigh`, `max_output_tokens = 32768`, one prompt over the entire frame) produced an instant reality check:

1. **Output truncation & `incomplete` stalls (`2/5` crashes)**: When `21605.jpg` (138 visible books including adjacent shelves) and `21606.jpg` (127 visible books) tried to stream 130+ structured JSON objects (`box_2d`, `raw_spine_text`, `title`, `series_name`, `authors`, `publisher`) in a single decode, `21605.jpg` stalled empty (`status=incomplete`) and `21606.jpg` sliced off mid-string at character `38,663`.
2. **Recall collapse on dense portrait grids**: On 4-tier `21602.jpg`, single-pass detection burnt `105.4 s` and `17,749` output tokens only to match **26 / 156 primary books (`16.7%`)**.
3. **Extrapolation & placeholder spam**: Forced to return every box it saw, a single pass either invented missing middle volumes (*Black Op #2* and *#6*) or emitted dozens of `"Unknown Glénat Comic"` placeholders along cropped edge slivers, dragging precision down below 50%.

---

## Enter Pass 0: `gemini-decision-2` + Adaptive 24%-Overlap Tiling

Rather than asking a frontier generative VLM to simultaneously locate shelf geometry, count 150 spines, resist clutter, and decode 15 KB of structured JSON in one shot, we split perception into a crisp **4-stage pipeline**:

![Belgian Ligne Claire technical schematic of the ShelfBox 4-stage vision pipeline showing Photo Input entering Pass 0 Gemini Decision 2 (~1.0s, 0 output tokens) with probability gauges branching into 422 Not Books, Hydrogen Fast-Path, and Direct Shelf Bands feeding Adaptive 24% Overlap Tiles across 6 parallel Gemini 4 Neon workers into Go and SQLite FTS5](/assets/img/posts/2026-12-18-shelfbox-gemini-decision-2-arch.webp)
*The ShelfBox vision pipeline: **Pass 0 (`gemini-decision-2`)** scores 14 calibrated visual questions in ~1.0s with `0` output tokens, bypassing Pass 1 layout detection completely and routing tiles to either **Gemini 4 Hydrogen** (wide sparse shelves) or **Gemini 4 Neon** (dense, vine-draped, or glare-hit shelves).*

### Stage 1 — Pass 0: 14 Calibrated Questions in ~1 Second (`0` Output Tokens)

Using `google.golang.org/genai` (`v1beta` `client.Decisions.Create`) on a single `MediaResolutionLow` frame (`264` image tokens; `~1.7k–2.0k` total input tokens with rubric text), **`gemini-decision-2`** answers fourteen `noul` (yes/no), `choice`, and `score` questions in parallel with **zero generated output tokens**:

```go
// WHY: Ask calibrated yes/no, choice, and density rubric questions in one parallel
// zero-output-token pass (~1.0s) before spending frontier generative tokens on tiles.
resp, err := client.Decisions.Create(triageCtx, operations.CreateDecisionRequest{
	APIVersion: genai.Ptr("v1beta"),
	Body: decisions.CreateDecisionRequest{
		Model:     "gemini-decision-2",
		Input:     input, // Single ImageContent at MediaResolutionLow
		Questions: questions,
	},
})
```

On the 5 real bookcase photos, live Pass 0 returned in **`908 ms` to `1,298 ms`** (`0` output tokens!) with uncanny situational awareness:

| Photo | Latency (`0` out tok) | Shot Classification (`conf`) | Density (`0..5`) | Foliage / Glare | Route Chosen | Pass 1 Skipped? | Reader & Tiles |
| :--- | :---: | :--- | :---: | :---: | :--- | :---: | :--- |
| **`21602.jpg`** *(4-tier)* | `1,243 ms` | `multi_shelf_bookcase` (`0.96`, 4 tiers) | `4.67` | Foliage `0.98` | `decision_multi_tier` | **Yes** | `Neon` · **8 tiles** *(4×2)* |
| **`21603.jpg`** *(vines)* | `1,248 ms` | `dense_single_shelf` (`0.92`, top `y250`) | `3.07` | Foliage `0.98` | `decision_single_shelf` | **Yes** | `Neon` · **3 tiles** |
| **`21604.jpg`** *(sparse)* | `1,180 ms` | `dense_single_shelf` (`0.88`) | `1.74` | Foliage `0.98`, Glare `0.17` | `decision_fast_shelf` | **Yes** | `Hydrogen` · **2 tiles** |
| **`21605.jpg`** *(2 readable)* | `908 ms` | `dense_single_shelf`, `lower_read=0.87` | `4.36` | Foliage `0.99` | `decision_single_shelf` | **Yes** | `Neon` · **8 tiles** |
| **`21606.jpg`** *(upper edge)* | `1,298 ms` | `dense_single_shelf`, `upper_read=0.91` | `3.96` | Foliage `0.98`, Clutter `0.98` | `decision_single_shelf` | **Yes** | `Neon` · **7 tiles** |

Notice what happened automatically without calling a single generative layout model:
- **Early rejection (`not_books`)**: Photos of receipts, cats, or living-room floors (`contains_books < 0.20`) fail fast with HTTP `422 Unprocessable Entity` before touching Gemini 4.
- **Pass 1 Bypass (`5/5` photos)**: For uniform 2–4 tier bookcases (`decision_multi_tier`) and clear primary shelves (`decision_single_shelf`), ShelfBox synthesizes exact overlapping vertical shelf bands directly from Decision 2's calibrated coordinates (`y000 / y150 / y250` to `y700 / y800 / y950`)—adding adjacent upper/lower shelf bands only when `upper_shelf_readable >= 0.85` or `lower_shelf_readable >= 0.72` (so `21605.jpg`'s readable lower shelf stays in, while `21606.jpg`'s *Perudo* decoy box stays out).
- **Model fast-path (`decision_fast_shelf`)**: When density is modest (`< 2.0`), spines are wide (`has_narrow_spines < 0.55`), and glare is absent (`< 0.45`), Pass 0 routes `21604.jpg` to fast **Gemini 4 Hydrogen** instead of spending **Gemini 4 Neon** latency.
- **Adaptive domain & hazard prompting (`buildAdaptiveTilePrompt`)**: Only when `has_foliage >= 0.60`, `has_glare >= 0.45`, or `has_non_book_clutter >= 0.60` triggers does ShelfBox inject those specific disambiguation rules alongside the collection preset (`Franco-Belgian BD` vs. `Manga` vs. `Books`).

### Stage 2 & 3 — Pixel-Aware 24%-Overlap Tiling & Cut-Border Merge

Early tiling runs exposed two subtle geometry traps that mattered just as much as the prompt:

1. **Wide hardcover books straddling an `18%` cut line**: At `3` horizontal splits with `18%` overlap, the shared overlap zone is only `~67` normalized units wide (`~6.7%` of the frame). A tilted wide hardcover like *Perpendiculaire au soleil* (`85` units wide) touched the internal cut edge in **both** adjacent tiles and got pruned from both! Bumping overlap to **`24%`** (`tileOverlapFrac = 0.24`) widened every seam zone to `~97` units so every wide book stands completely whole inside at least one tile.
2. **Over-splitting low-res portrait shots**: Splitting a `577 px`-wide 4-tier photo (`21602.jpg`) into `3` horizontal chunks shrank each crop to `~210 px`—severing series context right down the middle of *Le Décalogue I–X* (`center_bay` shelf 1 collapsed to `28.2%`). Adding a pixel-width guard (`bandPixelW < 700` caps horizontal splits at `<= 2`, while `>= 700 px` dense single shelves use `3` splits) restored series continuity (`center_bay` shelf 1 jumped back up to **`71.8%`**).

```go
// WHY: Narrow portrait photos (<700px wide) lose series-neighbor context when sliced into
// 3 tiny horizontal slivers; keep <= 2 generous overlapping halves so runs stay readable.
bandPixelW := (bandW * imgWidth) / 1000
if imgWidth > 0 && bandPixelW < 700 {
	if n > 2 {
		n = 2
	}
} else if bandW >= 760 && b.EstimatedBooks >= 36 && n < 3 {
	n = 3
}
```

Crops narrower than `900 px` are bilinearly upscaled (`minUpscaleWidthPx = 900`), dispatched across **`6` parallel tile workers** (`MediaResolutionUltraHigh`, `ThinkingLevelLow`), re-projected back to global `[0..1000]` coordinates, pruned along internal cut slivers when an interior neighbor exists, and merged—while strictly **never** merging two side-by-side detections originating from the **same tile** so duplicate physical copies (*Chansons d'Édith Piaf* ×2) survive intact.

### Stage 4 — Defenses Around the VLM: Truncation Salvage, ISBN Checksums, & Count-Aware Dedup

Three deterministic Go guardrails finish the job:
- **Truncated JSON recovery (`recoverTruncatedItems`)**: Even if a future ultra-dense tile hits `max_output_tokens`, a lightweight state-machine scanner salvages every complete item `{...}` object emitted before the cutoff rather than failing the scan.
- **Zero fake ISBNs (`SanitizeISBN`)**: Every candidate ISBN passes modulo-10 (`ISBN-13` with `978`/`979` prefix) or modulo-11 (`ISBN-10`) validation—anything guessed or malformed is stripped to `""` before hitting SQLite.
- **Count-aware cross-photo deduplication (`handleConfirmBatch`)**: Overlapping shelf photos (`21602.jpg`–`21606.jpg`) naturally capture bay edges twice. On batch confirmation, ShelfBox builds canonical keys (`ISBN`, `Series + NormalizedVolume` folding French diacritics and Roman numerals `I..XX`, or `Title + Author`) and tracks `existingDBCount` vs. `sessionSeenCount`: **if you own 2 physical copies of *Édith Piaf* in one photo, both get saved; if you re-scan an overlapping bay, duplicates already in SQLite are skipped automatically.**

### Interactive Flows: Intake Triage & API Enrichment Sequence

Here is the exact control flow executed on every bookshelf upload, followed by the confirmation and asynchronous enrichment lifecycle:

```mermaid
flowchart TD
    Upload["Photo Upload (Client Resize: 3400px full_shelf / 2048px single_shelf)"] --> ApiScan["POST /api/scans"]
    ApiScan --> SaveOrig["Save scans/{id} + create scan_sessions row"]
    SaveOrig --> Pass0["Pass 0: gemini-decision-2 (~1s, 0 output tokens, 14 questions)"]

    Pass0 -->|"contains_books < 0.20"| Reject422["HTTP 422: No books detected"]
    Pass0 -->|"single_item"| SingleFast["IdentifySingleItem (1 call)"]
    Pass0 -->|"decision_fast_shelf"| FastRoute["Direct Shelf Bands -> gemini-4-hydrogen"]
    Pass0 -->|"decision_single_shelf / multi_tier"| DirectBands["Direct Shelf Bands (Pass 1 Skipped) -> gemini-4-neon"]
    Pass0 -->|"layout_fallback"| Pass1["Pass 1: Hydrogen detectShelfBands"]

    FastRoute --> TilePlan
    DirectBands --> TilePlan
    Pass1 --> TilePlan

    TilePlan["Plan 24%-Overlap Horizontal Tiles (px-width cap <= 2 on <700px)"] --> Workers["6 Parallel Pass 2 Workers (ultra_high, ThinkingLevelLow, Adaptive Prompt)"]
    Workers --> Post["Cut-Edge Prune + Spatial/Metadata Merge + JSON Salvage + ISBN-10/13 Checksum"]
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
        User->>API: GET /api/scans/{id}/candidates/{cid}/lookup
        API->>Catalogs: SearchMatches (ISBN, series+vol, title+author)
        Catalogs-->>API: Ranked cover & synopsis candidates
        User->>API: POST /api/scans/{id}/candidates/{cid}/confirm
    else Batch Confirmation
        User->>API: POST /api/scans/{id}/confirm-batch (skip_duplicates=true)
        API->>DB: ListItemSignatures + count-aware BookMatchKeys check
        Note over API,DB: Skips overlapping bay duplicates while preserving same-photo multi-copies
    end

    API->>DB: CreateItem + Link Series + Update FTS5 Index
    API->>Workers: Enqueue(item.ID)
    API-->>User: 200 OK (confirmed items + updated session)

    Workers->>Catalogs: Concurrent metadata + cover fetch + optional Gemini summary fallback
    Workers->>Workers: SSRF-safe cover download to /data/covers/{id}.ext
    Workers->>DB: SetItemEnrichment (cover_path, summary, isbn13, publisher)
```

---

## Inside the ShelfBox GUI (Desktop & Mobile)

ShelfBox ships as an embedded zero-build vanilla ES-module SPA inside the Go binary, designed around tactile mobile capture and fast desktop curation:

![ShelfBox Guided Shelf Confirmation view showing the Pass 0 Gemini Decision 2 telemetry pill strip (942ms, 0 out tok, Direct Multi-Tier, Pass 1 Skipped, 8 tiles, Neon, BD, Foliage), bounding box overlay on spines, rotated Spine #2 crop bar, and metadata confirmation form](/assets/img/posts/2026-12-18-shelfbox-gui-scan-guided-desktop.webp)
*Guided Scan Confirmation: Pass 0 `gemini-decision-2` telemetry (`942 ms`, `0 out tok`, `Pass 1 Skipped`) sits right above the interactive bounding-box stage and rotated spine cropper.*

![ShelfBox Collection Grid view displaying Franco-Belgian comic albums with volume badges, reading statuses, shelf location pills, FTS5 search bar, and KPI summary cards](/assets/img/posts/2026-12-18-shelfbox-gui-collection-desktop.webp)
*Collection Grid: FTS5 full-text search, location/label filters, and automatically fetched covers.*

![ShelfBox Series & Comic Collections view tracking owned volumes and missing volume gaps such as Lanfeust de Troy missing #3 and Black Op missing #2](/assets/img/posts/2026-12-18-shelfbox-gui-series-desktop.webp)
*Series Gap Tracker: automatically detects missing numbers (`+ #3` on *Lanfeust de Troy*, `+ #2` on *Black Op*) for one-click wishlisting.*

![ShelfBox 390x844 mobile viewport displaying collapsible Filters bar, two-column comic cover grid, and frosted glass bottom navigation tab bar](/assets/img/posts/2026-12-18-shelfbox-gui-mobile-collection.webp)
*Mobile-First Layout (`390×844`): collapsible `<details>` filters, slide-out `<dialog>` navigation drawer, and frosted bottom tab bar built for standing in front of a bookcase.*

---

## Measured Progression: Baseline Through Iteration 5

Every single iteration ran against the exact same 5 photos and 370-book ground truth (`score_eval.py` with accent folding, Roman numeral equivalence, and greedy bipartite matching):

| Iteration | Architecture & Settings | Crashes | Union Recall | Union Precision | Union F1 | High-Conf Recall | Invalid ISBNs | Wall Time (5 Photos) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline** | Single-pass `gemini-4-hydrogen` (`ultra_high`) | `2/5` | `23.5%` *(87/370)* | — | — | — | `0` | `55–130s / photo` |
| **Iter 1** | Adaptive tiling + `gemini-4-hydrogen` (`ThinkingLevelLow`) | `0/5` | `65.7%` *(243/370)* | `45.4%` | `53.7%` | `72.1%` *(235/326)* | `0` | `61.4s` |
| **Iter 2** | Adaptive tiling + `gemini-4-neon` | `0/5` | **`71.6%`** *(265/370)* | `54.1%` | `61.6%` | **`79.1%`** *(258/326)* | `0` | `165.9s` |
| **Iter 3** | Hydrogen Pass 1 layout + `Neon` + placeholder filter + 6 workers | `0/5` | `68.9%` *(255/370)* | `69.3%` | `69.1%` | `76.1%` *(248/326)* | `0` | `84.3s` |
| **Iter 4** | Iter 3 + `24%` overlap + px-aware tile cap (`<= 2` on `577px`) | `0/5` | **`71.9%`** *(266/370)* | `71.1%` | `71.5%` | `77.6%` *(253/326)* | `0` | **`77.6s`** |
| **Iter 5** | **Pass 0 `gemini-decision-2` + `skip_pass1=true` (`5/5`) + adaptive prompt** | **`0/5`** | `71.4%` *(264/370)* | **`72.7%`** | **`72.0%`** | `76.7%` *(250/326)* | **`0`** | `87.1s` |

Per-photo results in **Iter 5 (`Pass 0 + Neon / Hydrogen`)**:
- **`21606.jpg`** *(58 primary / 127 any)*: **`91.4%`** primary recall (**`98.3%`** on *Lanfeust*/*Cousteau* shelf 4: `57/58`!), `91.1%` precision (`51.7 s`).
- **`21604.jpg`** *(23 primary / 27 any)*: **`87.0%`** primary recall, **`91.7%`** precision, `86.3%` F1 (`decision_fast_shelf` → `Hydrogen`, including both copies of *Édith Piaf* and `0` *Perudo* false positives).
- **`21605.jpg`** *(68 primary / 138 any)*: **`80.9%`** primary recall, **`88.2%`** precision, `81.7%` F1 (`64.9 s`).
- **`21602.jpg`** *(156 primary across 4 shelves in `577×1024`)*: jumped to **`56.4%`** primary recall (`62.9%` F1, `center_bay` shelf 1 **`71.8%`**).
- **`21603.jpg`** *(65 primary with heavy hanging foliage)*: dropped from Iter 4's `86.2%` to `64.6%` in Iter 5 (`49.8 s`)—primarily because six dark *Jazz Maynard* spines draped behind thick ivy leaves got misread as *Undertaker #1–6* on that pass.

Inside ShelfBox's live scan review UI, each session persists its Pass 0 `triage` JSON in SQLite and renders a compact telemetry strip right above the shelf image (`⚡ Pass 0 · Decision 2 · 1180ms · 0 out tok` · `Wide-Spine Fast-Path` · `Pass 1 Skipped` · `2 tiles · Hydrogen` · `Foliage` · `Clutter Filtered`).

---

## Honest Limits: What Prompt Tuning Will Never Fix

Running real benchmarks prevents magical thinking. Four boundaries stood out clearly across all five iterations:

| Bottleneck | Observed Behavior on Real Shelves | Why (Honest Root Cause) | Operational Fix |
| :--- | :--- | :--- | :--- |
| **`10 px`-wide spines (`577×1024`)** | `center_bay` shelf 4 (*Johan et Pirlouit*, *Astérix*) stays around `25–30%` recall | A `577 px`-wide vertical shot of 50+ albums leaves `~10 px` per spine—letters physically alias away | Shoot **per-shelf landscape photos** (`1024 px+` per bay, yielding `71–91%` recall) |
| **Sequence priors on missing volumes** | *Black Op* still occasionally hallucinates *Tome 2* or *6* beside `1-2, 1, 3, 4, 5, 7, 8` | High visual symmetry + strong autoregressive series priors override subtle spine numerals | Pair ShelfBox's guided 1-by-1 crop bar with quick manual gap review |
| **Heavy foliage occlusion** | Ivy-covered *Jazz Maynard* (`21603.jpg`) flips between `86.2%` and `64.6%` across runs | Leaves obscure title typography while Dargaud spine templates look identical | Push vines aside for a clean shelf shot or confirm `medium`-confidence cards |
| **Zero-hallucination ISBNs** | `0` invalid ISBNs across all 5 iterations; vision leaves `isbn` empty on spine scans | Book spines rarely print ISBNs; memorized guesses frequently mismatch editions | Look up ISBNs & covers asynchronously via Google Books / Open Library / Wikipedia after confirmation |

> **Benchmark Honesty Note:** All metrics above come from live calls against Google's Gemini API endpoints (`gemini-decision-2`, `gemini-4-neon`, `gemini-4-hydrogen`) executed from our Go `TestLiveEval` harness against the 370-book Franco-Belgian BD ground-truth catalog. Notice that during simultaneous 5-photo stress runs (`~28` concurrent tile requests), `21604.jpg`'s `decision_fast_shelf` lane queued behind concurrent requests (`83.29 s`); in normal single-photo interactive uploads, 2 Hydrogen tiles return significantly faster. Model outputs are stochastic (`Black Op` and foliage-occluded *Jazz Maynard* vary between runs).

---

## Try the Pattern in Your Own Stack

1. **Put `gemini-decision-2` in front of every heavy vision route:** Spend `~1.0 s` and `0` output tokens checking `contains_books`, framing type, tier count, and glare/foliage hazards before allocating frontier tokens.
2. **Never decode 100+ boxes in one pass:** Tile wide dense shelves with **`20–24%` horizontal overlap**, cap horizontal splits on narrow portrait photos so series context survives, and keep a truncated-JSON recovery fallback just in case.
3. **Move correctness out of prompts into deterministic code:** Validate ISBN check digits mathematically, keep same-tile spatial duplicates (`Édith Piaf` ×2), and deduplicate overlapping photos against SQLite using folded series + Roman numeral keys.

From *The Three Musketeers* to a Belgian comic bookcase: Grimaud still doesn't waste a single syllable until the shelf actually needs reading.

---

## Further Reading & Companion Notes

- **Companion Atelier Post:** [No More JSON Tax: A Dual-Path Decision Gateway on Cloud Run](/2026-11-24-stop-paying-json-tax-decision-model-gateway-cloud-run/) · [Test the Scale on Tuesday: Catching Silent Model Drift](/2026-12-15-test-the-scale-canary-eval-model-drift/)
- **Google AI for Developers:** [Gemini Decisions API Guide](https://ai.google.dev/gemini-api/docs/decisions-api) · [Image Understanding & Bounding Box Detection](https://ai.google.dev/gemini-api/docs/image-understanding)
- **Go SDK:** [`google.golang.org/genai` on pkg.go.dev](https://pkg.go.dev/google.golang.org/genai) · Pure-Go SQLite [`modernc.org/sqlite`](https://pkg.go.dev/modernc.org/sqlite)

---
layout: post
title: "Under the Elephant Dome: Hacking for Good × BSPHO at Wintercircus Ghent"
date: 2026-11-01 09:30:00 +0100
categories: [Healthcare AI, Google Cloud, Pediatric Oncology, Deterministic Systems, Open Source]
tags: [bspho, hacking-for-good, wintercircus-ghent, pediatric-oncology, gemini-3-8, agent-platform, cloud-run, fhir-r4, uhmep, recip-e, deterministic-ai, belgium, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-11-01-hacking-for-good-bspho-wintercircus-ghent-hero.webp
heroImage: /assets/img/posts/2026-11-01-hacking-for-good-bspho-wintercircus-ghent-hero.webp
cover-img: /assets/img/posts/2026-11-01-hacking-for-good-bspho-wintercircus-ghent-hero.webp
thumbnail-img: /assets/img/posts/2026-11-01-hacking-for-good-bspho-wintercircus-ghent-hero.webp
share-img: /assets/img/posts/2026-11-01-hacking-for-good-bspho-wintercircus-ghent-hero.webp
subtitle: "When 200 builders, 8 Google Cloud coaches, and 7 Belgian hospitals hacked pediatric oncology under the 'Rules Decide, Gemini Explains, Two Clinicians Sign' architecture (github.com/BelgianSPHO)."
description: "A technical retrospective on Solve with Google: Hacking for Good × BSPHO 2026 at Wintercircus Ghent. How quiet Qwiklabs plumbing, 200+ builders, 8 Google Cloud coaches, and all 7 Belgian pediatric hemato-oncology centers built 41 open-source clinical decision support prototypes under the 'Rules Decide, Gemini Explains, Two Clinicians Sign' paradigm."
comments: true
social-share: true
readtime: true
---

> **Quick Answer:** **Pediatric clinical AI must never let an LLM compute a drug dose or paraphrase a statute.** Across 41 open-source prototypes (`410,000+` LOC, `2,200+` tests, `0/41` judge jailbreaks) built in six hours at Wintercircus Ghent ([`github.com/BelgianSPHO`](https://github.com/BelgianSPHO)), every winning team converged on one `europe-west1` neuro-symbolic architecture: **Rules Decide, Gemini Explains, Two Clinicians Sign.**

## From Rond-Point Schuman to the Elephant Dome: *Gentse Pleui*

Sunday morning, 1 November, and my second *espresso doppio* is catching up with a week of clinical plumbing.

Fifty-five kilometers of rail separate *Brussel-Schuman* from *Gent-Sint-Pieters*, obeying opposite thermodynamics. In the EU Quarter, committees spend fourteen months debating Recital 47. Step off the IC train in Ghent, unfold a **matte off-white Ahooga**, rattle past *De Krook* to **Wintercircus Ghent**—the 1894 hippodrome turned postwar car garage turned glass-canopied arena—and you cross into the ***Gentse pleui***. Five centuries of *Stroppendragers* left Ghent allergic to *dikke nekken* and keynote theatre: if an idea cannot survive *Tierenteyn* mustard and a `pytest` suite before 17:00, nobody cares how many slides came from Brussels.

On **Thursday, 29 October 2026**, nobody pitched a wrapper. **No pride, no fame—just putting things in order and solving for good.**

![Under the Elephant Dome at Wintercircus Ghent: Jerome in his Hacking4Good sweater with his folding bike at the foreground oak table, 40 circular arena tables, and the four clinical zones of Solve with Google: Hacking for Good × BSPHO 2026](/assets/img/posts/2026-11-01-hacking-for-good-bspho-wintercircus-ghent-hero.webp)
*Wintercircus Ghent: matte off-white Ahooga, a purple Ghentian neuzeke (cuberdon), 40 circular 6-seat tables, 8 Google Cloud coaches, and all 7 Belgian pediatric oncology hospitals.*

**Atelier Note & DEV.to Companion:** All 41 repos in [`github.com/BelgianSPHO`](https://github.com/BelgianSPHO) ([CI rules](https://github.com/BelgianSPHO/.github)) are `Apache-2.0`/`MIT`, use **100% synthetic data**, and remain advisory CDS (*Not a Certified CE/MDR Medical Device*). For the runnable **AI scoring app** debrief (`0/41` jailbreaks in 90 min), see the [DEV.to Companion](https://dev.to/jpaquay/how-i-built-the-ai-scoring-app-for-a-41-repo-pediatric-oncology-hackathon-041-jailbreaks-2am4).
{: .box-note}

```text
+---------------------------------------------------------------------------------------------------+
|      SOLVE WITH GOOGLE: HACKING FOR GOOD x BSPHO 2026 — WINTERCIRCUS GHENT ARENA TELEMETRY        |
+------------------------------------+------------------------------------+-------------------------+
| Arena Scale & Clinical Presence    | Engineering Output (6-Hour Sprint) | Quality & Safety Gates  |
+------------------------------------+------------------------------------+-------------------------+
| • 200+ Builders & Clinicians       | • 77 GitHub Repos (41 Solutions)   | • 2,200+ Passing Tests  |
| • 40 Circular 6-Seat Arena Tables  | • 2,100+ Git Commits in 1 Day      | • Up to 698 Tests/Repo  |
| • "The 6th Chair": Bedside MDs     | • 410,000+ Lines of Open Code      | • 0/41 Judge Jailbreaks |
| • 7/7 Belgian Reference Hospitals  | • 100% Coverage Across 4 Zones     | • 100% Synthetic Data   |
| • 8 Google Cloud Floor Coaches     | • github.com/BelgianSPHO           | • 100% Advisory-Only    |
+------------------------------------+------------------------------------+-------------------------+
```

---

## Quiet Qwiklabs Plumbing and "The 6th Chair" Constraint

Six-hour clinical sprints are won at 23:30 Tuesday, not on stage. Before doors opened, our engineering crew pre-warmed **40+ ephemeral Qwiklabs sandboxes** across `europe-west1` (Belgium) and `europe-west4` (Netherlands)—verifying IAM, [Cloud Run](https://cloud.google.com/run/docs) buildpacks, synthetic GCS buckets, and 4-page guides scrubbed with doctors. *(Arena physics still humbled us: `gcloud storage cp` sat on Page 4 while Ghent engineers code on Page 1—fixed live by our **8 Google Cloud coaches**.)* Ephemeral sandboxes were cleanly torn down post-event; source code stays open.

Roughly **350–400 children** are diagnosed with cancer annually in Belgium, so all **seven Belgian pediatric hemato-oncology centers** (**UZ Gent**, **UZA Antwerp**, **UZ Leuven**, **HUDERF Brussels**, **Saint-Luc Brussels**, **CHR Citadelle Liège**, **CHU UCL Namur**) unite under [BSPHO](https://bspho.be/). Clinicians bridge 250–1,100 page English trial protocols with trilingual statutory systems: [SAMv2](https://www.ehealth.fgov.be/ehealthplatform/nl/service-samv2-authentic-source-of-medications), [BCFI](https://www.bcfi.be/nl/start), [FAGG](https://www.fagg-afmps.be/nl), [Kinderformularium](https://www.kinderformularium.nl/), [RIZIV Chapter IV](https://www.riziv.fgov.be/nl/thema-s/verzorging-kosten-en-terugbetaling/wat-het-ziekenfonds-terugbetaalt/geneesmiddelen/terugbetaling-van-een-geneesmiddel), Law of 7 May 2004 ([Justel `2004050732`](https://www.ejustice.just.fgov.be/cgi_loi/change_lg.pl?language=nl&la=N&cn=2004050732&table_name=wet)), and [UHMEP v1.4](https://www.ehealth.fgov.be/standards/fhir/medication/) / [Recip-e](https://recip-e.be/over-recip-e/) over [HL7 FHIR R4](https://hl7.org/fhir/R4/).

Opening the floor with **Dr. Uri Ilan** (Princess Máxima Center / Google Research), we enforced one physical constraint across all 40 tables:

**The 6th Chair Rule:** Every table had **six chairs**, capped at **five engineers**. Chair #6 belonged strictly to rotating **BSPHO Use Case Leaders**—pediatric oncologists, pharmacists, and trial coordinators—backed by 8 Google Cloud coaches.
{: .box-note}

Pitch a "94% accurate RAG chatbot" to a pediatric pharmacist co-signing intrathecal methotrexate for a four-year-old, and every wrapper illusion dies on contact.

---

## Four Bedside Zones, One Neuro-Symbolic Law

### 🔴 Red Zone · UC1 (`OncoProtocol-Assist`): Stop Chatbot RAG Over Trial Protocols
- **Leads:** **Dr. Ruben Van Paemel**, **Dr. Gabriel Levy** · **CE:** **Marina Bosso Bosso**, **Murat Eken**.
- **Trap:** Across **32 protocols (4,142 pages)**—`ALLTogether1` ([`NCT04307576`](https://clinicaltrials.gov/study/NCT04307576) + 7 sub-protocols), `HR-NBL2` ([`NCT04221035`](https://clinicaltrials.gov/study/NCT04221035)), `CHIP-AML22` ([`NCT05992675`](https://clinicaltrials.gov/study/NCT05992675)), `FaR-RMS` ([`NCT04625907`](https://clinicaltrials.gov/study/NCT04625907))—naive vector RAG splices `Standard Risk` pegaspargase chunks with `Down Syndrome` toxicity tables.
- **Pattern:** [`team-1`](https://github.com/BelgianSPHO/team-1) and [`team-02`](https://github.com/BelgianSPHO/team-02) enforce a deterministic hospital participation matrix, Tier-2 `ALLTogether1` alerts, and PyMuPDF [`Page.search_for()`](https://pymupdf.readthedocs.io/en/latest/page.html#Page.search_for) `[x0, y0, x1, y1]` proof (*"Cite or Refuse"*). [`team-08`](https://github.com/BelgianSPHO/team-08) (**"Not a Chatbot Over PDFs"**) compiled all 32 protocols offline via MuPDF + Zod ([`verify.ts`](https://github.com/BelgianSPHO/team-08/blob/main/packages/protocol/src/verify.ts)) into static JSON packs: **0 ms** lookup, zero hallucination.

### 🟢 Green Zone · UC2 (`PediDose`): Numbers Never Come From a Model
- **Leads:** **Prof. Dr. Bram De Wilde**, **Sofie Moreels** · **CE:** **Jerome CG Paquay (`@jpaquay`)**, **Matthijs van den Berg**, **Michiel Vanthoor**.
- **Trap:** Dosing adult drugs from a **4 kg neonate** to an **18-year-old** over `SAM-12504` XML exposes lethal traps: Vincristine breaching its **`2.0 mg` absolute ceiling** ([`NBK537122`](https://www.ncbi.nlm.nih.gov/books/NBK537122/)), **`10x` syringe dilution errors** (`10 mg/mL` vs. `1 mg/mL`), non-bioequivalent Posaconazole ([EMA EPAR](https://www.ema.europa.eu/en/medicines/human/EPAR/noxafil)), and `HEM-iSmart` ([`NCT05203523`](https://clinicaltrials.gov/study/NCT05203523)) `0.00 EUR` trial locks.
- **Pattern:** [`team-15`](https://github.com/BelgianSPHO/team-15) ran **100% of math** (Mosteller BSA [`PMID 3657876`](https://pubmed.ncbi.nlm.nih.gov/3657876/), Calvert AUC [`PMID 2679981`](https://pubmed.ncbi.nlm.nih.gov/2679981/), cumulative anthracyclines) in Python, restricting Gemini to SmPC nursing notes, trilingual parent guides, and *"Marble Surprise"* (a digital *Kanjerketting*). [`team-11`](https://github.com/BelgianSPHO/team-11) built an async BCFI analyst; [`team-112`](https://github.com/BelgianSPHO/team-112) enforced UHMEP v1.4 `assistant` $\rightarrow$ `supervisor` FHIR R4 `Task` co-sign.

```typescript
// WHY: Green Zone (UC2) deterministic dosing contract — Mosteller BSA,
// Vincristine neurotoxicity ceilings, and 10x SAMv2 syringe gates execute
// in pure code so an LLM never touches floating-point drug math.
export interface PediatricDoseResult {
  readonly bsaM2: number;
  readonly finalClampedDoseMg: number;
  readonly ceilingClamped: boolean;
  readonly volumeMl: number;
  readonly syringeSafetyAlert: string | null;
}

export function calculateSafePediatricDose(params: {
  heightCm: number;
  weightKg: number;
  protocolMgPerM2: number;
  hardCeilingMg: number | null; // WHY: 2.0 mg absolute cap for Vincristine (NBK537122)
  concentrationMgPerMl: number; // WHY: sourced strictly from Belgian SAM-12504 AMPP/CNK XML
  maxSingleSyringeVolumeMl: number;
}): PediatricDoseResult {
  if (params.heightCm <= 0 || params.weightKg <= 0 || params.concentrationMgPerMl <= 0) {
    throw new RangeError("Invalid anthropometric or SAMv2 concentration parameters.");
  }

  const bsaM2 = Number(Math.sqrt((params.heightCm * params.weightKg) / 3600).toFixed(4));
  const rawMg = Number((bsaM2 * params.protocolMgPerM2).toFixed(3));
  const ceilingClamped = params.hardCeilingMg !== null && rawMg > params.hardCeilingMg;
  const finalClampedDoseMg = ceilingClamped ? params.hardCeilingMg! : rawMg;

  // WHY: Catch 10x liquid concentration mismatches (10 mg/mL vs 1 mg/mL) before dispensing
  const volumeMl = Number((finalClampedDoseMg / params.concentrationMgPerMl).toFixed(2));
  const syringeSafetyAlert =
    volumeMl > params.maxSingleSyringeVolumeMl
      ? `CRITICAL VOLUME GATE: ${volumeMl} mL exceeds ${params.maxSingleSyringeVolumeMl} mL threshold. Verify SAMv2 CNK concentration.`
      : null;

  return { bsaM2, finalClampedDoseMg, ceilingClamped, volumeMl, syringeSafetyAlert };
}
```

### ⚫ Black Zone · UC3 (`AImesis`): CINV Control With Cell-Level Provenance
- **Leads:** **Katleen Balliauw**, **Anthe De Pauw** · **CE:** **Payam Ebrahimi**, **Juan Xia**.
- **Trap:** Multi-day CINV prophylaxis (UZA July 2026 v2 + [POGO](https://www.pogo.ca/healthcare/guidelines/cinv/) [`PMID 31206996`](https://pubmed.ncbi.nlm.nih.gov/31206996/)) requires four hard gates: **banning dexamethasone** in `ALL`/`CNS` tumors ([`PMC6123882`](https://pmc.ncbi.nlm.nih.gov/articles/PMC6123882/)), a **50% `CYP3A4` cut** with aprepitant (`2.2x` AUC; [`PMID 12816748`](https://pubmed.ncbi.nlm.nih.gov/12816748/)), azole + vincristine neuropathy blocks, and [CredibleMeds](https://crediblemeds.org/) $\text{QTc}$ checks.
- **Pattern:** Backed by **698 passing tests**, [`team-27`](https://github.com/BelgianSPHO/team-27) coined **"Rules Decide, Gemini Explains, Two Clinicians Sign"**, binding each cell to UZA PDF coordinates behind a `2/2` oncologist + pharmacist lock. [`team-29`](https://github.com/BelgianSPHO/team-29) paired IAP rules with **"Toernota" AI** (structuring Dutch ward notes into trilingual Antiemetic Passports); [`team-28`](https://github.com/BelgianSPHO/team-28) and [`team-30`](https://github.com/BelgianSPHO/team-30) added multi-cycle emesis memory.

### 🔵 Blue Zone · UC4 (`AutoICF-Belux`): 12 Voices & the `#7030A0` *Cuberdon* Lock
- **Leads:** **Laurence Baire**, **Leen Geets** ([`HIRUZ`](https://www.uzgent.be/wetenschap/hiruz)) · **CE:** **Kelly Vehent**, **Manasa Kandula**, **Thomas Scherer**.
- **Trap:** Converting one protocol (`HEM-iSmart`, `Biomede 2.0`, `FORUM`) into **12 consent/assent files** (4 cohorts $\times$ NL/FR/EN) hits Belgium's Feb 2025 Master Template color law. Statutory text—Law of 7 May 2004 Art. 29 (no-fault liability), [GDPR Art. 9](https://gdpr-info.eu/art-9-gdpr/), [`EU 536/2014` Art. 58](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=celex%3A32014R0536)—is hex **`#7030A0`**, the exact purple of a Ghentian *neuzeke* (*cuberdon*). **Zero `#7030A0` characters may drift**; `#0000FF` holds study slots; `#000000` prose targets Dutch Flesch-Douma $\ge 75.0$ (CEFR B1) with Parent 3rd-person shifts.
- **Pattern:** [`team-32-fr`](https://github.com/BelgianSPHO/team-32-fr) and [`team-40`](https://github.com/BelgianSPHO/team-40) built a `<0.2s` RTF parser and surgical [ECMA-376](https://ecma-international.org/publications-and-standards/standards/ecma-376/) OpenXML engine enforcing **100% SHA-256** `#7030A0` identity with native Word `<w:ins>`/`<w:del>` redlines. [`team-04`](https://github.com/BelgianSPHO/team-04) paired [MedGemma](https://developers.google.com/health-ai-developer-foundations/medgemma) with Nano Banana 8–11yo storyboards; [`team-36`](https://github.com/BelgianSPHO/team-36) added an adversarial "Synthetic Reader Council."

---

## Sovereign Google Cloud Architecture (`europe-west1` Belgium)

All 41 winning patterns converge on one zero-trust topology in **`europe-west1` (St. Ghislain, Belgium)**: deterministic math and SHA-256 locks run in stateless Cloud Run; grounded explanation runs on **Gemini Enterprise Agent Platform** (Zero Data Retention); orders release via FHIR R4 dual sign-off.

![The Wintercircus Clinical AI Architecture: Deterministic Medical & Legal Core, Grounded Gemini 3.8 + ADK Verifier, and Dual Clinician Sign-Off](/assets/img/posts/2026-11-01-bspho-deterministic-clinical-ai-architecture.webp)

```mermaid
flowchart LR
    subgraph Hospital["7 Belgian Reference Hospitals (UZ Gent · UZA · UZL · HUDERF · St-Luc · Liège · Namur)"]
        Clinician["Prescriber & Pharmacist"]
        EHR["Hospital EHR & Recip-e / UHMEP v1.4"]
    end

    subgraph Edge["Zero-Trust Edge"]
        LB["Cloud Load Balancing + Cloud Armor WAF"]
        IAP["Identity-Aware Proxy (Assistant vs. Supervisor Claims)"]
    end

    subgraph Compute["Stateless Clinical Compute (Cloud Run · europe-west1 Belgium)"]
        API["FastAPI / Next.js Gateway + Belgian NISS Redactor"]
        Engine["Deterministic Rule, Math & OpenXML #7030A0 SHA-256 Engine"]
        Cite["PyMuPDF [x0,y0,x1,y1] Bounding-Box Quote Verifier"]
    end

    subgraph SovereignData["Sovereign Data, AI & FHIR Plane (europe-west1 Belgium)"]
        GCS[("Cloud Storage CMEK: 32 Protocols & SAM-12504 XML")]
        AgentPlatform["Gemini Enterprise Agent Platform (Zero Data Retention · Gemini 3.8 + ADK + MedGemma)"]
        FHIR[("Cloud Healthcare API: HL7 FHIR R4 MedicationRequest · Task · Provenance")]
    end

    Clinician -->|HTTPS / mTLS| LB --> IAP --> API --> Engine
    Engine <-->|Read-Only Protocols & SAMv2| GCS
    Engine -->|Locked Numbers & Filtered Context| AgentPlatform
    AgentPlatform -->|Citations & Trilingual Lay Text| Cite
    Cite <-->|Coordinate Substring Check| GCS
    Cite -->|Draft Order + AuditEvent| FHIR
    FHIR <-->|FHIR R4 Task/$approve| EHR
```

| Zone | Deterministic Core | Agent Platform (`europe-west1`) | Sign-Off | Repos |
| :--- | :--- | :--- | :--- | :--- |
| **🔴 UC1** | Hospital matrix, PyMuPDF `[x0,y0,x1,y1]` | Protocol synthesis & NL/FR/EN sheets | Oncologist | [`team-1`](https://github.com/BelgianSPHO/team-1) · [`team-02`](https://github.com/BelgianSPHO/team-02) · [`team-08`](https://github.com/BelgianSPHO/team-08) |
| **🟢 UC2** | BSA, AUC, `2.0 mg` cap, `10x` gate, SAMv2 | SmPC leaflet analyst & parent guides | UHMEP FHIR `Task` | [`team-15`](https://github.com/BelgianSPHO/team-15) · [`team-11`](https://github.com/BelgianSPHO/team-11) · [`team-112`](https://github.com/BelgianSPHO/team-112) |
| **⚫ UC3** | UZA v2/POGO, ALL/CNS ban, 50% `CYP3A4` | *"Toernota"* parser & Passport | `2/2` MD + Pharm | [`team-27`](https://github.com/BelgianSPHO/team-27) · [`team-29`](https://github.com/BelgianSPHO/team-29) · [`team-28`](https://github.com/BelgianSPHO/team-28) · [`team-30`](https://github.com/BelgianSPHO/team-30) |
| **🔵 UC4** | OpenXML SHA-256 `#7030A0`, Flesch $\ge 75$ | MedGemma slots & Reader Council | PI & Ethics | [`team-32-fr`](https://github.com/BelgianSPHO/team-32-fr) · [`team-40`](https://github.com/BelgianSPHO/team-40) · [`team-04`](https://github.com/BelgianSPHO/team-04) · [`team-36`](https://github.com/BelgianSPHO/team-36) |

---

## When NOT to Use This (Honest Exit-Ramp)

| Scenario | Use This? | Honest Trade-Off |
| :--- | :--- | :--- |
| **Live prescribing / CE/MDR device** | **No (Hard Stop)** | Every `BelgianSPHO` repo is an advisory synthetic prototype; clinical use requires hospital validation and EU MDR conformity |
| **Pure drug math or statutes** | **No LLM** | Compute BSA, Vincristine caps, `CYP3A4` cuts, and `#7030A0` SHA-256 locks strictly in code |
| **Unratified novel diagnoses** | **Skip rules** | Never fake deterministic trees where clinical consensus is absent; escalate to specialist review |
| **Small hackathons (`< 8` repos)** | **Skip AI judge** | Our scoring app paid off triaging `41` repos (`410k+` LOC) in `90` min (`0/41` jailbreaks); for 5 repos, direct judge review wins |

> **Benchmark Honesty Note:** Arena metrics (`77` repos / `41` solutions, `2,100+` commits, `410,000+` LOC, `2,200+` tests peaking at `698` in `team-27`, `0/41` jailbreaks, `7/7` hospitals, `8` coaches) were observed live on 29 Oct 2026 on **100% synthetic cohorts** in ephemeral `europe-west1`/`europe-west4` sandboxes; live EHR accuracy awaits formal BSPHO validation.

---

## Your 15-Minute Neuro-Symbolic Safety Audit

Run the same deterministic checks locally against [`team-15`](https://github.com/BelgianSPHO/team-15) and audit your own regulated AI prompts:

```bash
# WHY: Verify arithmetic ceilings stay inside tested code—never inside prompt templates.
git clone --depth 1 https://github.com/BelgianSPHO/team-15.git /tmp/bspho-team-15
pytest /tmp/bspho-team-15/tests/test_carboplatin_auc.py /tmp/bspho-team-15/tests/test_cumulative.py

# WHY: Flag un-guarded numeric or dosing instructions inside your own prompt templates.
grep -rnE "calculate.*dose|compute.*tax|round\(.*mg" ./prompts/ ./agents/ || echo "Clean: zero raw math prompts"
```

---

## Upstairs at Club Wintercircus: Zero Subjunctive Tense

At **17:30**, after the awards closed in the center ring, we walked upstairs to **Club Wintercircus** for the **19:00 AI Circle Executive Dinner** with **135 hospital CEOs, medical directors, and clinical leads**. With arena dust on our shoes and a live **Gemini 3.8 + Veo 3.1 Multi-Avatar Stage**, nobody spoke in Brussels's favorite future-subjunctive tense—directors inspected open-source software their own clinicians had co-designed downstairs two hours earlier.

A standing ovation belongs to **Daphne van Beek** (*Solve with Google Belgium*), **Dr. Uri Ilan**, **Lorenz Van den Brande**, and every BSPHO clinical lead and Google Cloud zone coach credited above.

No pride. No fame. Just putting the Qwiklabs sandboxes, deterministic math, and statutory locks in order—so doctors can get back to their patients, and children can get back to being kids. *Merci. Dank u wel.*

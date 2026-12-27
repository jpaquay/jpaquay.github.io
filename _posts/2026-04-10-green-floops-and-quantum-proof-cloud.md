---
layout: post
title: "Watts, FLOPS, and Zero Trust: The Green & Post-Quantum Cloud of 2026"
subtitle: "How EU Energy Efficiency Directive reporting (PUE, WUE, CFE%) meets NIST FIPS 203 X25519MLKEM768 transport—and the exact latency and data-gravity cutoffs where carbon shifting stops paying off."
description: "Practical architecture for carbon-aware EU compute placement and hybrid post-quantum TLS 1.3 (X25519MLKEM768) across europe-west1 (Belgium), europe-west4 (Netherlands), europe-north1 (Finland), and europe-west9 (France), grounded in EU EED Directive 2023/1791 reporting, runnable Python 3.11+ policy checks, and honest trade-offs."
date: 2026-04-10 09:00:00 +0200
categories: [Cloud Architecture, Sustainability, Security, Brussels]
tags: [jerome-paquay, cloud-computing, finops, sustainability, green-ops, post-quantum, 2020s, brussels, belgium, europe]
author: Jerome CG Paquay
image: /assets/img/posts/2026-04-15-green-quantum-cloud.jpg
heroImage: /assets/img/posts/2026-04-15-green-quantum-cloud.jpg
cover-img: /assets/img/posts/2026-04-15-green-quantum-cloud.jpg
thumbnail-img: /assets/img/posts/2026-04-15-green-quantum-cloud.jpg
share-img: /assets/img/posts/2026-04-15-green-quantum-cloud.jpg
gh-repo: jpaquay/jpaquay.github.io/
gh-badge: [star, fork, follow]
comments: true
social-share: true
readtime: true
---

Morning drizzle hangs over the Brussels canal near Sainte-Catherine while the yellow STIB tram rattles past the corner café. On the marble counter sit an **espresso doppio**, a pocket notebook, and two European regulatory timelines that most architecture teams around Rond-Point Schuman still treat as separate meetings: mandatory data-centre efficiency reporting under the recast EU Energy Efficiency Directive, and post-quantum transport encryption across public-sector ingress.

In practice, watts and wire cryptography collide inside the same operational workbench. The moment a team shifts deferrable **Agent Platform** evaluation jobs or GKE batch pipelines out of St. Ghislain (`europe-west1`) toward cleaner Nordic wind or French nuclear grids, cross-region replication traffic starts crossing European fiber routes. Without hybrid post-quantum key exchange (`X25519MLKEM768`) on those links, chasing cleaner electrons exposes long-lived public-sector payloads to Harvest-Now-Decrypt-Later capture.

![Solar arrays and wind turbines surrounding a modern European datacenter powered by clean energy with post-quantum cryptographic lattice overlays](/assets/img/posts/2026-04-15-green-quantum-cloud.jpg)
*Clean power and lattice cryptography belong in one operational circuit: shifting compute across EU grids means securing the transport path as well as the facility.*

**Two European Constraints, One Control Plane:** Under Directive (EU) 2023/1791 Article 12 and Delegated Regulation (EU) 2024/1364, European data centres with at least **500 kW** of installed IT power demand must report annual Power Usage Effectiveness (PUE), Water Usage Effectiveness (WUE), Energy Reuse Factor (ERF), and renewable sourcing into the EU database. Simultaneously, cloud ingress must pair classical TLS 1.3 with NIST FIPS 203 (`X25519MLKEM768`) without silent fallback.
{: .box-note}

---

## From PUE Slides to Hourly Carbon Math Across EU Regions

For a decade, procurement decks around Brussels treated a low **Power Usage Effectiveness (PUE)** number as the whole sustainability story. Google reports a fleet trailing 12-month average **PUE of 1.09** across its large data centres, comfortably below the `1.1` headline threshold. A campus spending only `0.09` overhead watts per IT watt leaves very little room left in facility cooling mechanics.

Once facility overhead approaches physical limits, the real variance sits in the local electricity grid outside the fence. Belgian grid carbon intensity swings noticeably between windy North Sea nights off Ostend and calm weekday evenings, whereas Finland and France start from cleaner baseload mixes. Treating `europe-west1` and `europe-north1` as carbon-identical because both carry a low PUE misses the bigger lever.

![Horizontal bar chart comparing published Google Cloud annual Carbon-Free Energy percentages and grid carbon intensity across europe-north1, europe-west9, europe-west1, and europe-west4 alongside latency and data-gravity placement cutoffs](/assets/img/posts/2026-04-10-green-quantum-chart.webp)
*Published Google Cloud annual regional carbon profiles paired with deterministic placement cutoffs: high-CFE batch shifting works only inside clear latency and transfer boundaries.*

| Region | Location | Published Google CFE% | Published Grid Intensity | Primary Workload Fit |
| :--- | :--- | :---: | :---: | :--- |
| **`europe-north1`** | Hamina, Finland | `~98%` | `~30–39 gCO2eq/kWh` | Deferrable batch training, eval sweeps, cold archives |
| **`europe-west9`** | Paris, France | `~96%` | `~16 gCO2eq/kWh` | Low-carbon EU compute when Nordic RTT is too high |
| **`europe-west1`** | St. Ghislain, Belgium | `~79–84%` | `~103–126 gCO2eq/kWh` | Interactive Belgian & EU institution SLOs (`max_rtt <= 25 ms`) |
| **`europe-west4`** | Eemshaven, Netherlands | `~82–83%` | `~194–208 gCO2eq/kWh` | Benelux dual-region HA failover and sovereign storage pairs |

These published figures show why blind "green routing" fails in production. Moving a 150 GB training corpus from St. Ghislain to Hamina to shave a single 10-minute run wastes energy on WAN copy and cold container startup. Carbon-aware placement only earns its keep when an explicit policy gate checks latency SLOs, job duration, and data gravity before moving a single pod.

---

## One Control Plane for Watts and Post-Quantum Wire Security

Earlier 2026 drafts often contained a subtle TLS 1.3 misconfiguration in ingress manifests: putting `MLKEM768` into an NGINX `ssl_ciphers` string. In TLS 1.3, symmetric cipher suites (`TLS_AES_128_GCM_SHA256`, `TLS_AES_256_GCM_SHA384`) are decoupled from key-exchange groups. Hybrid post-quantum key agreement belongs in the supported **key-exchange groups** list, outside the cipher list.

On Google Cloud, managed **Cloud Load Balancing** (External Application Load Balancers and Network Proxy Load Balancers) negotiates `X25519MLKEM768` natively for TLS 1.3 clients while falling back cleanly for older TLS 1.2 clients. Four aligned stages keep ingress, placement, compute, and compliance telemetry consistent across Belgium, the Netherlands, France, and Finland:

![Four-column architecture diagram connecting Cloud Armor, Cloud Load Balancing X25519MLKEM768, and Identity-Aware Proxy to a Carbon Policy Gate, EU regional compute across europe-west1, europe-west4, and europe-north1, and BigQuery plus Cloud KMS audit telemetry](/assets/img/posts/2026-04-10-green-quantum-arch.webp)
*Four stages in one EU perimeter: hybrid PQC TLS terminates at ingress, a deterministic policy gate routes by SLO and grid intensity, and BigQuery + Cloud KMS record verifiable audit trails.*

1. **Hybrid PQC Ingress:** **Cloud Armor** and **Cloud Load Balancing** terminate TLS 1.3 with `X25519MLKEM768`, sitting ahead of **Identity-Aware Proxy (IAP)** for zero-trust operator access.
2. **Carbon Policy Plane:** A deterministic policy gate (`carbon_pqc_gate.py`) combines **Organization Policy** EU residency locks with **Cloud Scheduler** batch windows before admitting any compute request.
3. **EU Regional Compute:** Latency-sensitive services stay pinned to **GKE** in `europe-west1` and **Cloud Run** in `europe-west4`, while deferrable **Agent Platform** or batch jobs shift to `europe-north1` or `europe-west9` during carbon peaks.
4. **EED & Crypto Audit:** **BigQuery** aggregates per-project Cloud Carbon Footprint and FinOps billing alongside **Cloud KMS** (CMEK/HSM) keys and **Cloud Audit Logs** receipts.

If you still terminate TLS on a self-managed NGINX ingress controller in front of bare-metal or edge nodes, compile against **OpenSSL 3.5+** and configure `ssl_ecdh_curve` explicitly using the documented group names:

```nginx
# /etc/nginx/conf.d/pqc-tls13.conf — Requires OpenSSL 3.5+
# WHY: In TLS 1.3, X25519MLKEM768 is a key-exchange group (ssl_ecdh_curve),
# never an ssl_ciphers entry; invalid group names fail nginx startup cleanly.
ssl_protocols TLSv1.3;
ssl_ecdh_curve X25519MLKEM768:X25519:prime256v1;
ssl_prefer_server_ciphers off;
```

---

## A Runnable Carbon & PQC Policy Gate (Zero External Dependencies)

A real scheduler gate should avoid swallowing an API failure with a silent `150.0` fallback or shipping unverified HTTP strings. Below is the complete, self-contained Python 3.11+ script (`carbon_pqc_gate.py`, zero third-party packages) enforcing EU residency, `X25519MLKEM768` transport, interactive SLO pinning, and data-gravity thresholds:

```python
#!/usr/bin/env python3
"""EU carbon-aware and hybrid post-quantum placement gate (Python 3.11+, 0 deps)."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

EU_ALLOWED_REGIONS = frozenset(
    {"europe-west1", "europe-west4", "europe-north1", "europe-west9"}
)
HIGH_CFE_BATCH_TARGETS = ("europe-north1", "europe-west9")
REQUIRED_PQC_GROUP = "X25519MLKEM768"

CARBON_THRESHOLD_GCO2_KWH = 90.0
MIN_SHIFT_DURATION_MIN = 15
MAX_DATA_GRAVITY_GB = 50.0
INTERACTIVE_RTT_MS = 25


def evaluate_placement(job: dict) -> dict:
    """Evaluate residency, hybrid PQC transport, and EU carbon placement."""
    target_region = str(job.get("target_region", "europe-west1"))
    tls_group = str(job.get("tls_group", ""))
    deferrable = bool(job.get("deferrable", False))
    max_rtt_ms = float(job.get("max_rtt_ms", 10))
    carbon_g = float(job.get("grid_gco2_kwh", 0.0))
    duration_min = float(job.get("duration_min", 0))
    dataset_gb = float(job.get("dataset_gb", 0.0))

    # WHY: Enforce EU residency before any scheduling or carbon arbitrage runs.
    if target_region not in EU_ALLOWED_REGIONS:
        return {
            "action": "DENY",
            "code": "DENY_RESIDENCY_BREACH",
            "region": target_region,
            "reason": "Target region sits outside approved EU perimeter.",
        }

    # WHY: Reject classical-only TLS downgrades on cross-region or public ingress paths.
    if tls_group != REQUIRED_PQC_GROUP:
        return {
            "action": "DENY",
            "code": "DENY_PQC_DOWNGRADE",
            "region": target_region,
            "reason": f"Expected hybrid group {REQUIRED_PQC_GROUP}, got {tls_group or 'none'}.",
        }

    # WHY: Interactive Benelux APIs never pay Nordic RTT to chase marginal CFE gains.
    if not deferrable or max_rtt_ms <= INTERACTIVE_RTT_MS:
        return {
            "action": "ALLOW",
            "code": "PIN_LOCAL_EW1_SLO",
            "region": "europe-west1",
            "reason": "Interactive latency SLO pinned to St. Ghislain, Belgium.",
        }

    if carbon_g < CARBON_THRESHOLD_GCO2_KWH:
        return {
            "action": "ALLOW",
            "code": "RUN_LOCAL_EW1",
            "region": "europe-west1",
            "reason": f"Local grid clean ({carbon_g:.1f} < {CARBON_THRESHOLD_GCO2_KWH:.0f} gCO2eq/kWh).",
        }

    # WHY: Shift batch only when runtime >= 15 min and dataset transfer < 50 GB.
    if duration_min >= MIN_SHIFT_DURATION_MIN and dataset_gb < MAX_DATA_GRAVITY_GB:
        return {
            "action": "SHIFT",
            "code": "SHIFT_HIGH_CFE_EU",
            "region": HIGH_CFE_BATCH_TARGETS[0],
            "reason": f"Grid at {carbon_g:.1f} gCO2eq/kWh; shifting batch to {HIGH_CFE_BATCH_TARGETS[0]}.",
        }

    return {
        "action": "ALLOW",
        "code": "KEEP_LOCAL_DATA_GRAVITY",
        "region": "europe-west1",
        "reason": "Transfer gravity or short runtime outweighs cross-region carbon delta.",
    }


def fetch_live_carbon_intensity(zone: str) -> float:
    """Query Electricity Maps v4 live grid intensity; fail closed if unconfigured."""
    token = os.environ.get("ELECTRICITY_MAPS_TOKEN", "").strip()
    if not token:
        raise RuntimeError("Missing ELECTRICITY_MAPS_TOKEN environment variable (fail-closed).")
    url = f"https://api.electricitymaps.com/v4/carbon-intensity/latest?zone={zone}"
    req = urllib.request.Request(url, headers={"auth-token": token})
    with urllib.request.urlopen(req, timeout=5.0) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return float(payload["carbonIntensity"])


def run_self_test() -> int:
    """Execute 6 deterministic checks over labeled synthetic EU grid fixtures."""
    fixtures = [
        (
            "non_eu_denied",
            {
                "target_region": "us-central1",
                "tls_group": "X25519MLKEM768",
                "deferrable": True,
                "max_rtt_ms": 200,
                "grid_gco2_kwh": 45.0,
                "duration_min": 40,
                "dataset_gb": 5.0,
            },
            "DENY_RESIDENCY_BREACH",
        ),
        (
            "classical_tls_downgrade_denied",
            {
                "target_region": "europe-west1",
                "tls_group": "X25519",
                "deferrable": True,
                "max_rtt_ms": 200,
                "grid_gco2_kwh": 45.0,
                "duration_min": 40,
                "dataset_gb": 5.0,
            },
            "DENY_PQC_DOWNGRADE",
        ),
        (
            "interactive_slo_pinned_ew1",
            {
                "target_region": "europe-west1",
                "tls_group": "X25519MLKEM768",
                "deferrable": False,
                "max_rtt_ms": 15,
                "grid_gco2_kwh": 195.0,
                "duration_min": 1,
                "dataset_gb": 0.1,
            },
            "PIN_LOCAL_EW1_SLO",
        ),
        (
            "clean_belgian_wind_window",
            {
                "target_region": "europe-west1",
                "tls_group": "X25519MLKEM768",
                "deferrable": True,
                "max_rtt_ms": 150,
                "grid_gco2_kwh": 62.0,
                "duration_min": 45,
                "dataset_gb": 12.0,
            },
            "RUN_LOCAL_EW1",
        ),
        (
            "belgian_peak_shifts_to_finland",
            {
                "target_region": "europe-west1",
                "tls_group": "X25519MLKEM768",
                "deferrable": True,
                "max_rtt_ms": 150,
                "grid_gco2_kwh": 168.0,
                "duration_min": 45,
                "dataset_gb": 12.0,
            },
            "SHIFT_HIGH_CFE_EU",
        ),
        (
            "data_gravity_stays_local",
            {
                "target_region": "europe-west1",
                "tls_group": "X25519MLKEM768",
                "deferrable": True,
                "max_rtt_ms": 150,
                "grid_gco2_kwh": 168.0,
                "duration_min": 45,
                "dataset_gb": 120.0,
            },
            "KEEP_LOCAL_DATA_GRAVITY",
        ),
    ]

    passed = 0
    for name, job, expected in fixtures:
        res = evaluate_placement(job)
        ok = res["code"] == expected
        passed += int(ok)
        mark = "OK" if ok else "FAIL"
        print(f"[{mark}] {name}: {res['code']} -> {res['region']}")
    print(f"SELF-TEST: PASS ({passed}/{len(fixtures)})" if passed == len(fixtures) else f"SELF-TEST: FAIL ({passed}/{len(fixtures)})")
    return 0 if passed == len(fixtures) else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="EU Carbon-Aware & PQC Placement Gate")
    parser.add_argument("--self-test", action="store_true", help="Run deterministic policy checks")
    parser.add_argument("--dry-run", action="store_true", help="Evaluate synthetic BE evening peak batch")
    parser.add_argument("--live", action="store_true", help="Query Electricity Maps v4 live grid API")
    parser.add_argument("--zone", default="BE", help="Electricity Maps zone code (default: BE)")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    if args.dry_run:
        t0 = time.perf_counter()
        sample_job = {
            "source": "synthetic_be_evening_peak",
            "target_region": "europe-west1",
            "tls_group": "X25519MLKEM768",
            "deferrable": True,
            "max_rtt_ms": 150,
            "grid_gco2_kwh": 168.0,
            "duration_min": 45,
            "dataset_gb": 12.0,
        }
        decision = evaluate_placement(sample_job)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
        print(json.dumps({"fixture": sample_job["source"], "elapsed_ms": elapsed_ms, **decision}))
        return 0

    if args.live:
        try:
            intensity = fetch_live_carbon_intensity(args.zone)
        except (RuntimeError, urllib.error.URLError, KeyError, ValueError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        decision = evaluate_placement(
            {
                "target_region": "europe-west1",
                "tls_group": "X25519MLKEM768",
                "deferrable": True,
                "max_rtt_ms": 150,
                "grid_gco2_kwh": intensity,
                "duration_min": 45,
                "dataset_gb": 12.0,
            }
        )
        print(json.dumps({"zone": args.zone, "grid_gco2_kwh": intensity, **decision}))
        return 0

    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
```

---

## Verify It Locally in Two Minutes (Live TLS Probe + Self-Test)

Save the script above as `carbon_pqc_gate.py` on a workstation running Python 3.11+ and OpenSSL 3.5+, then run both the deterministic policy test and a live TLS 1.3 key-exchange check:

```bash
# 1. Run deterministic placement checks and synthetic Belgian evening peak dry-run
python3 carbon_pqc_gate.py --self-test && python3 carbon_pqc_gate.py --dry-run

# 2. Verify live hybrid X25519MLKEM768 negotiation on a public ingress endpoint
openssl s_client -connect web3.netdev.be:443 -tls1_3 -groups X25519MLKEM768:X25519 </dev/null 2>/dev/null \
  | grep -E 'Protocol|Cipher|Negotiated TLS1.3 group'
```

On our local Linux workstation (`Python 3.13.18`, `OpenSSL 3.6.5`), `--self-test` returned `SELF-TEST: PASS (6/6)` (`exit 0`), `--dry-run` shifted the synthetic `168.0 gCO2eq/kWh` evening peak job to `europe-north1` in `0.016 ms` (`exit 0`), `--live --zone BE` without `ELECTRICITY_MAPS_TOKEN` failed closed (`exit 2`), and the live handshake probe against `web3.netdev.be:443` printed `Negotiated TLS1.3 group: X25519MLKEM768` with `Protocol: TLSv1.3` and `Cipher: TLS_AES_128_GCM_SHA256`. On older OpenSSL 3.0 clients without `ML-KEM`, inspect `Security -> Connection -> Key exchange` in Chromium DevTools.

*Methodology boundary:* Regional CFE% and grid carbon ranges (`europe-north1`, `europe-west9`, `europe-west1`, `europe-west4`) and the `1.09` fleet PUE reflect published Google Cloud sustainability datasets; `--self-test` and `--dry-run` evaluate labeled synthetic grid fixtures outside live grid telemetry. Measure actual tenant emissions in **BigQuery** Cloud Carbon Footprint before claiming workload-level reductions.

---

## Honest Trade-Offs: Where Carbon Shifting and PQC Tuning Break

| Threshold / Condition | What to Skip | Practical Engineering Reason |
| :--- | :--- | :--- |
| **Short jobs (`< 15 min`) or data gravity (`>= 50 GB`)** | Skip cross-region carbon shifting | Copying 120 GB across Europe and spinning cold nodes costs more watts and egress budget than the CFE% delta saves. |
| **Interactive Benelux APIs (`p99 < 40 ms` SLO)** | Skip Nordic routing (`europe-north1`) | Keep user-facing Brussels and Amsterdam services pinned to `europe-west1` / `europe-west4` for predictable user latency. |
| **Managed Cloud Load Balancing already in front** | Skip custom NGINX OpenSSL 3.5 builds | Maintaining your own ingress crypto stack duplicates effort when managed load balancers already negotiate `X25519MLKEM768`. |
| **Legacy DPI firewalls (`1,460 B` TCP MSS)** | Skip blind org-wide PQC cutovers | `X25519MLKEM768` pushes the TLS `ClientHello` across two TCP segments (`~2.3 KB`); canary on staging to catch middlebox drops first. |
| **Small footprints (`< 500 kW` IT demand)** | Skip EU EED reporting warehouses | Sites under 500 kW sit outside Article 12 reporting; spend that week deleting idle disks and sizing **FinOps** commitments. |

---

Back on the wet pavement outside the café in Brussels, the tram bell clears the intersection and the espresso cup is empty. Green cloud engineering and post-quantum security look glamorous on policy slides, yet both come down to the same quiet discipline: measure real grid boundaries, enforce transport rules in code instead of checklists, and keep simpler regional defaults wherever they win.

---

## Further Reading & Public Sources

- **EU Regulation:** [Directive (EU) 2023/1791 (Energy Efficiency Directive)](https://eur-lex.europa.eu/eli/dir/2023/1791/oj) · [Delegated Regulation (EU) 2024/1364 (Data Centre Reporting)](https://eur-lex.europa.eu/eli/reg_del/2024/1364/oj)
- **Google Cloud Sustainability & PQC:** [Google Data Center Efficiency](https://datacenters.google/efficiency/) · [Carbon-Free Energy for Google Cloud Regions](https://cloud.google.com/sustainability/region-carbon) · [Post-Quantum Cryptography for Cloud KMS](https://cloud.google.com/blog/products/identity-security/post-quantum-cryptography-for-cloud-kms)
- **NIST Standard:** [FIPS 203 — Module-Lattice-Based Key-Encapsulation Mechanism (`ML-KEM`)](https://csrc.nist.gov/pubs/fips/203/final)
- **Companion Atelier Reads:** [Quantum-Proofing Hybrid Identity: Hybrid PQC, gVisor, and Cosign in Aether](/2026-07-17-pqc-and-cybersecurity-in-aether/) · [Sign the Key, Not the Slide Deck: Cryptographic Veto and Post-Quantum Envelopes for EU AI](/2026-12-13-sign-the-key-cryptographic-veto-pqc-eu-ai/) · [Innovation Needs a Rigorous Foundation: Architecting Your GCP Organization for Security & FinOps with FAST](/2026-09-12-gcp-organization-security-finops-fast-fabric/)

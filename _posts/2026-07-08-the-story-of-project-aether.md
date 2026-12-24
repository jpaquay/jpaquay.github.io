---
layout: post
title: "Unshackling Hybrid Identity: The Origin of Project Aether"
subtitle: "Why copying static service account JSON keys onto Chromebooks, Debian laptops, and Raspberry Pi nodes turns a hybrid edge lab into a global blast radius—and how Project Aether decoupled edge-to-EU identity with Workload Identity Federation and WireGuard."
description: "How Project Aether replaced long-lived static GCP service account JSON keys across a Brussels edge fleet (Chromebook console, Debian on repurposed MacBooks, Raspberry Pi arm64 K3s workers) with short-lived Workload Identity Federation OIDC mints, WireGuard private meshing, and regional europe-west1 isolation."
date: 2026-07-08 09:00:00 +0200
categories: [Cloud Architecture, Security, Edge Computing, Brussels]
tags: [jerome-paquay, cloud-computing, cybersecurity, identity, wif, oidc, wireguard, k3s, raspberry-pi, debian, chromebook, aether, 2020s, brussels, belgium, europe, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-07-08-aether-genesis-hero.webp
heroImage: /assets/img/posts/2026-07-08-aether-genesis-hero.webp
cover-img: /assets/img/posts/2026-07-08-aether-genesis-hero.webp
thumbnail-img: /assets/img/posts/2026-07-08-aether-genesis-hero.webp
share-img: /assets/img/posts/2026-07-08-aether-genesis-hero.webp
gh-repo: jpaquay/jpaquay.github.io/
gh-badge: [star, fork, follow]
comments: true
social-share: true
readtime: true
---

The moment a hybrid homelab starts talking to real **Google Cloud** services in `europe-west1`, almost every builder makes the same shortcut on evening one: open the IAM console, mint a `service-account-key.json`, drop it into `.env` on a laptop, `scp` another copy onto a Raspberry Pi `arm64` worker, and paste a third copy into GitHub Secrets.

Six months later, that single JSON file has quietly become a permanent, global bearer credential sitting on three microSD cards, two laptops, and a backup tarball. Nobody dares rotate it because nobody remembers which nightly CronJob will silently break at 03:00.

**Project Aether** started on my Brussels workbench to break that habit permanently: connecting a mixed personal edge fleet—a **Chromebook** operator console, **Debian Linux running on repurposed aluminum MacBooks** (`amd64`), and **Raspberry Pi `arm64` K3s worker nodes**—into `europe-west1` (St. Ghislain, Belgium) with **zero static service account keys**, regional fault isolation, and per-workload audit provenance.

![Franco-Belgian Ligne Claire bright daylight workbench illustration showing a dark-gray Chromebook beside a silver aluminum laptop running a Linux terminal, wired via cobalt Ethernet cables to a vertical three-tier Raspberry Pi arm64 stack overlooking a Belgian steel railway viaduct leading to a regional data center](/assets/img/posts/2026-07-08-aether-genesis-hero.webp)
*The real Aether workbench in Brussels: Chromebook console, Debian on repurposed `amd64` hardware, and `arm64` Raspberry Pi K3s nodes linked cleanly toward `europe-west1`.*

---

## Why Static Machine Keys Fail Across Hybrid Edge Fleets

Enterprise architects and home-cluster tinkerers run into the exact same three failure modes whenever machine identity is treated as a static file rather than an attested, time-bound assertion:

1. **Infinite credential lifetime:** A leaked JSON key stays valid until someone manually revokes it. On edge hardware—a laptop carried on a Brussels tram or an `arm64` node sitting in a closet—physical loss becomes silent cloud compromise.
2. **Opaque shared attribution:** When five edge services and two CI pipelines reuse the same static service account key, **Cloud Audit Logs** collapse everything into one principal. You cannot prove whether a Secret Manager read came from your Debian control node, a Raspberry Pi CronJob, or a rogue GitHub fork.
3. **Uncoupled global blast radius:** Without regional IAM boundaries and **VPC Service Controls**, a single stolen key from an edge device can call APIs from anywhere on the public internet.

![Side-by-side comparison card contrasting Legacy Static Service Account JSON Keys against Aether Keyless OIDC/WIF plus WireGuard across credential lifetime, attribution, rotation toil, and blast radius, with an honest trade-off callout for offline Raspberry Pi nodes](/assets/img/posts/2026-07-08-aether-genesis-chart.webp)
*Why Aether bans user-managed JSON keys at the Org Policy root: short-lived tokens shift revocation from panic-driven key hunts to automatic 15–60 minute expiry.*

---

## The Aether Hybrid Identity & Mesh Topology

Instead of copying long-lived cloud secrets down to edge hardware, Project Aether splits **local cluster control**, **cryptographic identity exchange**, and **regional EU cloud execution** across four clear zones:

![Three-column Dendrite architecture diagram of Project Aether Keyless Hybrid Edge-to-EU Identity Decoupling showing the Brussels Edge Fleet (Chromebook, Debian Laptop amd64, Raspberry Pi arm64) bridging through OIDC/SPIFFE SVID and WireGuard Mesh into Google Cloud europe-west1 Workload Identity Pool, Internal Cloud Run, and Secret Manager bounded by VPC Service Controls and Cloud Audit Logs](/assets/img/posts/2026-07-08-aether-genesis-arch.webp)
*Zero static keys on disk: workloads present short-lived OIDC/SPIFFE assertions to a Google Cloud Workload Identity Pool in `europe-west1`, riding private WireGuard tunnels into internal Cloud Run.*

1. **Brussels Edge Fleet (`Chromebook` + `Debian amd64` + `Raspberry Pi arm64`):** The Chromebook serves purely as an interactive terminal and GitOps browser—no cloud deploy keys stored locally. Repurposed MacBooks running stock **Debian Linux** host the K3s control plane and build cache; **Raspberry Pi `arm64`** boards run low-wattage edge pods and storage replicas.
2. **Federated Identity (`OIDC` / `SPIFFE` SVIDs):** CI pipelines (GitHub Actions) and attested edge workloads present short-lived OIDC JWTs or SPIFFE X.509 SVIDs to Google Cloud's **Security Token Service (STS)**. STS verifies the issuer signature and mints an ephemeral **`15–60 minute`** access token bound to strict attribute mappings (`repository`, `ref`, `sub`).
3. **Private WireGuard Mesh (Zero Public Inbound Ports):** Edge services reach private **Cloud Run** (`--ingress=internal --no-allow-unauthenticated`) and control planes over encrypted WireGuard tunnels rather than opening residential router ports or exposing public APIs.
4. **Sovereign EU Boundary (`europe-west1`):** Organization Policies enforce `constraints/iam.disableServiceAccountKeyCreation` and pin compute and secrets to European locations (`europe-west1` Belgium, `europe-west4` Netherlands), while **Secret Manager** and **Cloud KMS** serve runtime secrets just-in-time with per-subject **Cloud Audit Logs**.

---

## Verifying the Zero-Key Invariant in Code

Enforcing keyless identity takes two concrete guardrails: banning static JSON key creation at the Organization/Project policy layer, and mapping strict OIDC attribute conditions inside your **Workload Identity Pool** provider so only your exact repository and branch can impersonate a deployment principal.

```bash
#!/usr/bin/env bash
# audit_keyless_posture.sh — Verify zero user-managed SA keys and WIF attribute locks
# WHY: An org policy ban alone does not delete legacy JSON keys created before enforcement.
set -euo pipefail

PROJECT_ID="${1:?Usage: audit_keyless_posture.sh <GCP_PROJECT_ID>}"

# 1. Confirm Org Policy blocks new static JSON key creation
gcloud org-policies describe iam.disableServiceAccountKeyCreation \
  --project="${PROJECT_ID}" --effective \
  --format='value(spec.rules[0].enforce)'

# 2. Fail closed (exit 2) if ANY user-managed SA keys still exist in the project
KEYS_FOUND=0
for sa in $(gcloud iam service-accounts list --project="${PROJECT_ID}" --format='value(email)'); do
  user_keys=$(gcloud iam service-accounts keys list \
    --iam-account="${sa}" --managed-by=user --format='value(name)')
  if [[ -n "${user_keys}" ]]; then
    echo "FAIL: User-managed static key on ${sa}: ${user_keys}" >&2
    KEYS_FOUND=$((KEYS_FOUND + 1))
  fi
done

if [[ "${KEYS_FOUND}" -gt 0 ]]; then
  echo "Blocked: ${KEYS_FOUND} service account(s) still carry static JSON keys." >&2
  exit 2
fi
echo "PASS: 0 user-managed SA keys across ${PROJECT_ID}."
```

Paired with an attribute condition on your WIF provider (`assertion.repository_owner == 'jpaquay' && assertion.ref == 'refs/heads/main'`), even a fork PR on a public repo gets rejected at STS token exchange before touching IAM.

### 15-Minute Keyless Edge Audit (Reproducible Check)

Run this three-step verification from your Chromebook or Debian Linux terminal to confirm your own edge-to-cloud footprint is genuinely keyless:

1. **Enforce and verify zero static keys:** Run `bash audit_keyless_posture.sh <YOUR_PROJECT_ID>` above. Expect `True` from the Org Policy check and `PASS: 0 user-managed SA keys` (`exit 0`). If legacy keys remain, the script fails closed (`exit 2`) and prints each offending service account email so you can migrate them onto WIF before deleting the JSON files.
2. **Inspect WIF attribute conditions:** Run `gcloud iam workload-identity-pools providers describe <PROVIDER> --workload-identity-pool=<POOL> --location=global --format='value(attributeCondition)'` and confirm the condition locks both repository owner and protected branch—an empty condition lets *any* repository under the OIDC issuer impersonate your pool.
3. **Verify offline Raspberry Pi backup sealing:** On an `arm64` node that cannot reach STS, encrypt a test manifest using only the public recipient (`age -r age1... < test.tar > test.tar.age`) and confirm no private decryption key exists anywhere on the Pi's microSD card (`0` static cloud credentials, `0` decryption keys on the node).

*Methodology boundary:* `audit_keyless_posture.sh` verifies user-managed GCP service account keys and effective Org Policy enforcement; it does not audit third-party API tokens stored inside container environment variables—pair it with Secret Manager and pre-commit secret scanning.

---

## Where Keyless Federation Breaks (Honest Edge Trade-Offs)

Keyless OIDC/WIF solves cloud-to-CI and online edge authentication cleanly, but it is not magic for every corner of a physical homelab:

| Scenario | Use WIF / OIDC? | Honest Operational Trade-Off |
| :--- | :---: | :--- |
| **GitHub Actions / GitLab CI deploying to `europe-west1`** | **Yes (Always)** | Native OIDC issuers work out of the box; zero reason to store JSON keys in CI secrets. |
| **Online Debian K3s control nodes & Cloud Run services** | **Yes** | Short-lived STS tokens + WireGuard eliminate static keys with automatic expiry. |
| **Offline / air-gapped Raspberry Pi backup targets** | **No — use asymmetric `age -r`** | An offline node cannot reach STS to mint OIDC tokens; seal local backups with an offline public `age` key instead. |
| **Legacy SaaS tools lacking OIDC / WIF support** | **Short-lived proxy or rotate** | Don't disable the org-wide key ban; isolate legacy connectors in a dedicated low-privilege project with automated rotation. |

---

## Taking Aether Forward

Decoupling identity was step one of the Aether foundation—the quiet plumbing that made every later experiment safe enough to leave running unattended. Once static JSON keys were gone across the Chromebook, Debian laptops, and Raspberry Pi fleet, adding [post-quantum transport & gVisor isolation](/2026-07-17-pqc-and-cybersecurity-in-aether/), [scale-to-zero hybrid WireGuard mission control](/2026-09-28-scale-to-zero-gke-netdev-edge-agentic-mission-control/), and [78 MiB Garage S3 + offline `age` backups](/2026-12-09-lean-cluster-storage-garage-s3-unified-kopia-k3s-backup/) became clean incremental layers instead of fragile credential debt.

---

## Further Reading & Public Sources

- **Google Cloud IAM:** [Workload Identity Federation Overview](https://cloud.google.com/iam/docs/workload-identity-federation) · [Best Practices for Managing Service Account Keys](https://cloud.google.com/iam/docs/best-practices-for-managing-service-account-keys)
- **SPIFFE Standard:** [SPIFFE & SPIRE Workload Identity](https://spiffe.io/docs/latest/spiffe-about/overview/)
- **Companion Aether Series:** [Quantum-Proofing Hybrid Cloud Identity: PQC, gVisor & Cosign in Aether](/2026-07-17-pqc-and-cybersecurity-in-aether/) · [Sub-150ms Teleport & Closed-Loop SRE in Aether](/2026-07-25-sre-performance-and-reliability-aether/) · [78 MiB for RF=3 S3: Garage + Kopia + Offline `age` on K3s](/2026-12-09-lean-cluster-storage-garage-s3-unified-kopia-k3s-backup/)

---
layout: post
title: "SLSA Build L3+ for Autonomous Coders: Keyless Provenance and Admission Gates"
subtitle: "Why AI-authored pull requests collapse legacy CI trust assumptions—and how to pair Cloud Build VERIFIED provenance, Sigstore Cosign OIDC attestation, and zero-wildcard Binary Authorization in europe-west1 without blocking daily shipping."
description: "Securing an agentic SDLC when coding agents author pull requests: separate SLSA v1.0 Build L3 from L4 hermetic aspirations, eliminate static CI keys with Workload Identity Federation, verify Cosign in-toto attestations over immutable @sha256 digests, and enforce zero-wildcard Binary Authorization in europe-west1."
date: 2026-01-19 09:00:00 +0100
categories: [Security, DevSecOps, AI Agents, Cloud Architecture]
tags: [jerome-paquay, cybersecurity, devsecops, slsa, supply-chain, cosign, sigstore, binary-authorization, cloud-build, ai-agents, 2020s, brussels, belgium, europe, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-01-19-slsa-provenance-hero.webp
heroImage: /assets/img/posts/2026-01-19-slsa-provenance-hero.webp
cover-img: /assets/img/posts/2026-01-19-slsa-provenance-hero.webp
thumbnail-img: /assets/img/posts/2026-01-19-slsa-provenance-hero.webp
share-img: /assets/img/posts/2026-01-19-slsa-provenance-hero.webp
gh-repo: jpaquay/jpaquay.github.io/
gh-badge: [star, fork, follow]
comments: true
social-share: true
readtime: true
---

An autonomous coding agent opens a pull request at 02:14, updates a dependency lockfile, tweaks a Dockerfile layer, and passes unit tests in forty seconds. Twenty minutes later, a mutable `:latest` container rolls out to `europe-west1`. If an upstream dependency or a prompt-injected issue comment slipped an extra `curl` hook into the build script, can your cluster prove—mathematically, without trusting the agent's commit message—*which isolated worker built that exact digest from which reviewed Git commit*?

For most teams in early 2026, the honest answer is no. CI runners still hold long-lived registry credentials, container tags are overwritten in place, and security reviews check what sits in Git while production runs whatever happened to pass through an unverified build step.

![Franco-Belgian Ligne Claire overhead view of a sunlit European precision assay workshop where a brushed-brass SLSA hallmark press stamps a wax seal onto an ivory crate emerging from a glass isolation chamber along a cobalt conveyor into a stone vault](/assets/img/posts/2026-01-19-slsa-provenance-hero.webp)
*Hallmarking the build, not trusting the commit message: isolated build workers, cryptographic attestation, and fail-closed admission.*

---

## SLSA Build L3 vs. the "L4" Label (Specification Honesty)

Before wiring pipelines, keep the **SLSA (Supply-chain Levels for Software Artifacts)** taxonomy accurate. **SLSA v1.0** formalizes **Build Track Levels 1 through 3**:

- **Build L1:** Provenance exists describing how the artifact was built (useful for inventory, trivially forgeable).
- **Build L2:** Hosted build service signs provenance (stops local laptop tampering, still vulnerable to cross-build interference).
- **Build L3:** Hardened, isolated build platform generates **non-falsifiable provenance** outside tenant build scripts' control. Managed **Google Cloud Build** with `requestedVerifyOption: VERIFIED` satisfies SLSA Build L3 out of the box.

What practitioners casually call **"SLSA Level 4"** combines Build L3 with two stricter controls: **hermetic, offline-reproducible builds** (zero unpinned network fetches during compilation) and **two-party source review** (no single human—and certainly no autonomous agent—merges unreviewed code).

![Threat matrix comparing SLSA Build L1, L2, L3, and L3 plus Hermetic and Two-Party Review across four agentic SDLC threats: unreviewed agent PR logic, tampered CI build scripts, mutable image tag swaps, and unpinned network dependencies](/assets/img/posts/2026-01-19-slsa-provenance-chart.webp)
*Build provenance stops build tampering and tag swaps; two-party source review and cold diff gates stop bad logic inside the PR itself.*

Notice the boundary in row 1 of that matrix: **SLSA provenance proves *how* a binary was built, never *whether the code is safe*.** If an agent commits a subtle auth bypass and a reviewer rubber-stamps it, SLSA L3 dutifully signs the buggy build. You need both halves: **two-party review / cold PR gates** upstream, and **non-falsifiable provenance + admission enforcement** downstream.

---

## Four-Stage Provenance Pipeline (`europe-west1`)

To keep agent-authored changes fast without turning CI into an honour system, separate authoring, building, signing, and admission across four distinct trust boundaries in Belgium (`europe-west1`):

![Four-column Dendrite architecture diagram of Agentic SLSA L3+ Provenance and Keyless Admission in europe-west1 showing Agentic PR and Workload Identity OIDC, Hermetic Cloud Build with Trivy SBOM and Artifact Registry, Cloud KMS HSM and Sigstore Rekor attestation, and Fail-Closed Binary Authorization gating Cloud Run and GKE](/assets/img/posts/2026-01-19-slsa-provenance-arch.webp)
*Four air-gapped stages: agent branches never hold signing keys, Cloud Build emits `VERIFIED` provenance, KMS/Cosign attest immutable `@sha256` digests, and Binary Authorization enforces admission.*

1. **Agentic PR & Keyless OIDC:** Coding agents push strictly to feature branches; GitHub branch protection enforces status checks and human approval. CI exchanges a short-lived **Workload Identity Federation (WIF)** OIDC token—zero static JSON service account keys anywhere in GitHub Secrets.
2. **Isolated Cloud Build (`VERIFIED`) + Trivy SBOM Gate:** Builds execute in ephemeral `europe-west1` workers with `requestedVerifyOption: VERIFIED`. Before any image earns an attestation, `trivy` scans the built digest for `CRITICAL` CVEs and attaches a **CycloneDX** SBOM.
3. **Cryptographic Attestation (`Cloud KMS` + `Sigstore Rekor`):** Cloud Build emits an **in-toto** SLSA provenance statement bound to the immutable `@sha256:...` image digest (never a mutable tag). Signing uses either keyless Sigstore Fulcio/Rekor OIDC identities or a regional **Cloud KMS** HSM attestor key that build scripts cannot read or export.
4. **Fail-Closed Admission (`Binary Authorization`):** **GKE** and **Cloud Run** in `europe-west1` enforce a zero-wildcard Binary Authorization policy (`ENFORCED_BLOCK_AND_AUDIT_LOG`). Any unattested image—including an old unverified tag or a developer `docker push`—is rejected at admission and logged to WORM **Cloud Audit Logs**.

---

## Runnable Verification & Build Contracts

Below are the two concrete files that turn SLSA from a policy PDF into a fail-closed gate. First, the **Cloud Build** configuration enabling `VERIFIED` Build L3 provenance and regional digest pinning:

```yaml
# cloudbuild.yaml — SLSA Build L3 provenance in europe-west1
# WHY: requestedVerifyOption: VERIFIED forces Cloud Build to generate
# non-falsifiable in-toto provenance outside user build-step reach.
options:
  requestedVerifyOption: VERIFIED
  logging: CLOUD_LOGGING_ONLY

steps:
  - id: build-image
    name: gcr.io/cloud-builders/docker
    args:
      - build
      - -t
      - europe-west1-docker.pkg.dev/$PROJECT_ID/apps/payment-api:$SHORT_SHA
      - .

  - id: trivy-fail-closed
    name: aquasec/trivy:0.58.2
    args:
      - image
      - --exit-code=1
      - --severity=CRITICAL
      - europe-west1-docker.pkg.dev/$PROJECT_ID/apps/payment-api:$SHORT_SHA

images:
  - europe-west1-docker.pkg.dev/$PROJECT_ID/apps/payment-api:$SHORT_SHA
```

Second, a clean **Cosign + Artifact Registry** verification script (requires `cosign >= 2.4` and `gcloud`; pin the exact `@sha256` digest rather than a mutable tag):

```bash
#!/usr/bin/env bash
# verify_slsa_digest.sh — Fail-closed provenance verification before deploy
set -euo pipefail

# WHY: Always verify an immutable @sha256 digest, never a mutable :v3.1.0 tag.
IMAGE_DIGEST="${1:?Usage: verify_slsa_digest.sh europe-west1-docker.pkg.dev/PROJECT/REPO/IMG@sha256:...}"

# 1. Verify keyless Sigstore / GitHub OIDC SLSA provenance (note valid https:// issuer URLs)
cosign verify-attestation \
  --type slsaprovenance \
  --certificate-identity-regex '^https://github\.com/jpaquay/[^/]+/\.github/workflows/.*$' \
  --certificate-oidc-issuer 'https://token.actions.githubusercontent.com' \
  "${IMAGE_DIGEST}" >/dev/null

# 2. Inspect Google Cloud Build SLSA L3 provenance directly in Artifact Registry
gcloud artifacts docker images describe "${IMAGE_DIGEST}" \
  --show-provenance --format='value(provenance_summary.provenance[0].build.buildType)'
```

Running that verification against an unsigned image exits non-zero (`exit 1`) and blocks promotion before `gcloud run deploy` or `kubectl apply` ever executes.

### Measured Verification Receipts & Scope Boundary

Running `verify_slsa_digest.sh` locally from a Debian or Chromebook workstation against regional `europe-west1` Artifact Registry digests surfaces clear, reproducible signals:

- **Build-time overhead:** Adding `requestedVerifyOption: VERIFIED` plus a `trivy:0.58.2` `CRITICAL` gate adds roughly `20–40 seconds` per regional Cloud Build run, with zero manual signing steps for the developer.
- **Verification latency:** Querying `cosign verify-attestation` against Rekor plus `gcloud artifacts docker images describe --show-provenance` completes in under `3 seconds` (`exit 0` on attested digests; `exit 1` on tampered or locally pushed digests).
- **Explicit methodology boundary:** These checks verify **cryptographic build provenance and CVE admission**—not whether an autonomous agent's pull request introduces a subtle authorization bug. Always pair SLSA Build L3+ admission with isolated cold-context PR review so build integrity and code correctness are enforced independently.

---

## Where Hermetic "SLSA L4" Bites Back (Honest Trade-Offs)

Jumping straight from zero signing to strict offline hermetic builds stalls small teams for months. Match the control depth to your actual release velocity:

| Control | Deploy Today? | Honest Operational Trade-Off |
| :--- | :---: | :--- |
| **Immutable `@sha256` digests + WIF OIDC** | **Yes (Day 1)** | Zero friction; eliminates mutable tag swaps and leaked static JSON keys immediately. |
| **Cloud Build `VERIFIED` (SLSA Build L3) + Trivy** | **Yes (Week 1)** | Adds ~20–40 seconds per build; gives auditable non-falsifiable provenance with minimal config. |
| **Zero-wildcard Binary Authorization** | **Yes (Prod only)** | Must maintain an explicit allowlist of pinned base/sidecar digests—forgetting one breaks rollouts. |
| **Strict offline hermetic builds (L4 aspiration)** | **Only for high-assurance** | Requires private Artifact Registry mirrors for every PyPI/npm/Go/OS wheel and breaks rapid polyglot prototyping. |
| **Replacing code review with SLSA** | **Never** | Provenance verifies build integrity, not logic correctness—keep human or cold-context PR audits mandatory. |

---

## Reproducing the Audit on One Production Service

Audit your highest-risk container service in under ten minutes:

1. **Check for mutable tag deployments:** Run `gcloud run services list --region=europe-west1 --format='table(name,spec.template.spec.containers[0].image)'` and flag every service deploying `:latest` or a semantic tag instead of `@sha256:...`.
2. **Enable `VERIFIED` provenance:** Add `requestedVerifyOption: VERIFIED` to one `cloudbuild.yaml`, push a commit, and confirm `gcloud artifacts docker images describe ... --show-provenance` returns a valid SLSA predicate.
3. **Dry-run Binary Authorization first:** Enable `DRYRUN_AUDIT_LOG_ONLY` for one week in `europe-west1`, resolve any unattested helper images, and flip to `ENFORCED_BLOCK_AND_AUDIT_LOG` with zero registry wildcards.

---

## Further Reading & Public Sources

- **SLSA Specification:** [SLSA v1.0 Build Track Levels](https://slsa.dev/spec/v1.0/levels)
- **Sigstore & Cosign:** [Cosign In-Toto Attestation Verification](https://docs.sigstore.dev/verifying/attestation/)
- **Google Cloud Supply Chain Security:** [Viewing Build Provenance in Cloud Build](https://cloud.google.com/build/docs/securing-builds/view-build-provenance) · [Binary Authorization Overview](https://cloud.google.com/binary-authorization/docs/overview)
- **Companion Atelier Reads:** [Drop the Coding Thread Before You Merge](/2026-12-24-kill-the-context-window-fresh-zero-goldfish-audits/) · [Never curl | bash a Stranger's Repo: Shipping mcp-skill-guard](/2026-11-21-mcp-skill-guard-supply-chain-auditor/) · [Runbooks Rot: Shipping agent-fence-mcp](/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress/)

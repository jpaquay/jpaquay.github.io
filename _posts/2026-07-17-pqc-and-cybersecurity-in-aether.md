---
layout: post
title: "Quantum-Proofing Hybrid Identity: Hybrid PQC, gVisor, and Cosign in Aether"
subtitle: "Why Harvest-Now-Decrypt-Later makes X25519MLKEM768 urgent today while ML-DSA rolls out selectively—and why post-quantum math still fails without gVisor runsc sandboxing, eBPF egress rules, and Cosign admission."
description: "Practical post-quantum and runtime defense-in-depth for hybrid edge-to-Google Cloud workloads (europe-west1): NIST FIPS 203 ML-KEM-768 hybrid TLS 1.3, FIPS 204 ML-DSA-65 byte overhead trade-offs, SPIFFE/SVID mTLS, gVisor runsc syscall isolation, Dataplane V2 eBPF egress policy, and Cosign + CycloneDX admission."
date: 2026-07-17 09:00:00 +0200
categories: [Security, Cloud Architecture, Digital Sovereignty, Kubernetes]
tags: [jerome-paquay, cybersecurity, post-quantum, pqc, ml-kem, ml-dsa, gvisor, ebpf, cosign, zero-trust, aether, 2020s, brussels, belgium, europe, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-07-17-pqc-aether-hero.webp
heroImage: /assets/img/posts/2026-07-17-pqc-aether-hero.webp
cover-img: /assets/img/posts/2026-07-17-pqc-aether-hero.webp
thumbnail-img: /assets/img/posts/2026-07-17-pqc-aether-hero.webp
share-img: /assets/img/posts/2026-07-17-pqc-aether-hero.webp
gh-repo: jpaquay/jpaquay.github.io/
gh-badge: [star, fork, follow]
comments: true
social-share: true
readtime: true
---

Classical public-key cryptography—`RSA-2048`, `ECDSA`, and `X25519`—still anchors almost every TLS 1.3 session, mTLS service certificate, and container signature running between edge clusters and cloud backends. We do not have a cryptographically relevant quantum computer (CRQC) cracking 256-bit elliptic curves today. Yet regulated European data—healthcare cohorts, procurement archives, public-finance ledgers—carries a 10-to-25-year confidentiality horizon.

That asymmetry creates the one quantum threat that matters *right now*: **Harvest Now, Decrypt Later (HNDL)**. Recording encrypted wire traffic today costs pennies per terabyte; decrypting it once fault-tolerant quantum hardware arrives retroactively exposes decade-old secrets.

In [Project Aether](/2026-07-08-the-story-of-project-aether/), we eliminated static JSON keys first. The second layer pairs **hybrid NIST Post-Quantum Cryptography (FIPS 203 / FIPS 204)** with **gVisor `runsc` kernel isolation**, **eBPF default-deny networking**, and **Cosign supply-chain admission**—because lattice math protects the wire, not a compromised container sharing a host kernel.

![Franco-Belgian Ligne Claire technical cutaway illustration of a riveted brass-and-steel vault door housing a radiant sapphire geometric lattice crystal prism deflecting red threat beams while a single emerald key glides cleanly through the attested inner channel](/assets/img/posts/2026-07-17-pqc-aether-hero.webp)
*Layered defense on drafting paper: hybrid lattice cryptography protects the channel, while attested isolation guards what happens inside the vault.*

---

## Hybrid PQC Byte Math: Why Transport Moves Before Certificates

NIST finalized **FIPS 203 (`ML-KEM`, formerly Kyber)** for key encapsulation and **FIPS 204 (`ML-DSA`, formerly Dilithium)** for digital signatures. Rather than ripping out battle-tested classical curves overnight, production deployments wrap both in **hybrid schemes** (`X25519MLKEM768`): an attacker must break *both* classical elliptic curves and module-lattice hardness to recover session keys.

The catch is wire size. Look at the exact standardized NIST byte budgets side by side:

![Bar chart comparing exact NIST FIPS 203 ML-KEM and FIPS 204 ML-DSA public key, ciphertext, and signature byte sizes against classical X25519 and Ed25519, alongside middlebox fragmentation and rollout order callouts](/assets/img/posts/2026-07-17-pqc-aether-chart.webp)
*Standardized NIST FIPS 203/204 sizes: `X25519MLKEM768` adds ~`2.3 KB` to TLS 1.3 handshakes (urgent against HNDL), whereas `ML-DSA-65` adds `~5.3 KB` per signature+pubkey pair.*

| Security Layer | Classical Primitive | Post-Quantum Primitive | NIST Standard | Standardized Key / Artifact Size |
| :--- | :--- | :--- | :---: | :--- |
| **Key Exchange (KEM)** | `X25519` (`32 B`) | **`ML-KEM-768`** (hybrid `X25519MLKEM768`) | **FIPS 203** | `1,184 B` pubkey · `1,088 B` ciphertext (`1,216 B` / `1,120 B` hybrid) |
| **Digital Signatures** | `Ed25519` (`64 B` sig) | **`ML-DSA-65`** (Level 3 default) | **FIPS 204** | `1,952 B` pubkey · `3,309 B` signature |
| **Symmetric & Hash** | `AES-256-GCM` / `SHA-256` | `AES-256-GCM` / `SHA-3` / `SHAKE-256` | **FIPS 202** | Already Grover-resistant at 256-bit keys / digests |

Those byte counts dictate a pragmatic rollout sequence:
1. **Enable `X25519MLKEM768` on TLS 1.3 ingress first.** It immediately neutralizes Harvest-Now-Decrypt-Later with one extra TCP segment on the `ClientHello`—supported today on modern Chrome/Chromium, OpenSSL 3.5+, BoringSSL, and Google Cloud external load balancers.
2. **Adopt `ML-DSA-65` in offline artifact & KMS signing next** (long-lived firmware, SBOMs, container attestations via Cloud KMS) before stuffing 5 KB signatures into high-churn internal X.509 certificate chains.

---

## Four-Zone Defense-in-Depth (`europe-west1` + Edge K3s)

Post-quantum TLS stops passive wiretaps, not an exploited coding agent escaping a container or exfiltrating secrets over `TCP 443`. Aether locks four concentric layers together:

![Four-column Dendrite architecture diagram of Aether Hybrid PQC and Sandbox Defense-in-Depth showing Edge and Client Entry via Cloud Armor and IAP, Hybrid PQC Transport with Cloud Load Balancer X25519MLKEM768, Cloud KMS FIPS 203 and SPIFFE mTLS, Kernel-Isolated Runtime using gVisor runsc, Dataplane V2 eBPF and VPC Service Controls, and Supply-Chain Admission via Cosign, Rekor, CycloneDX SBOM, and WORM Audit Logs](/assets/img/posts/2026-07-17-pqc-aether-arch.webp)
*Four layers that don't overlap needlessly: hybrid PQC on the wire, short-lived SPIFFE mTLS between services, `gVisor` + eBPF in the pod, and Cosign `@sha256` checks at admission.*

1. **Edge Entry (`Cloud Armor` + `IAP`):** Public routes cross Cloud Armor L7 WAF and **Identity-Aware Proxy (IAP)** before ever touching application containers; homelab nodes connect privately over WireGuard.
2. **Hybrid PQC & Presenter-Bound mTLS:** External TLS terminates with `X25519MLKEM768`; inside the mesh, workloads authenticate via short-lived **SPIFFE/SVID** X.509 certificates and **Workload Identity** tokens (15–60 minute lifetime, zero static JSON keys).
3. **Kernel Isolation (`gVisor runsc` + eBPF `Dataplane V2`):** Untrusted build runners and AI agent pods execute inside **`gVisor` (`runsc`)**, intercepting Linux syscalls in a user-space Go kernel rather than exposing the host kernel directly. **GKE Dataplane V2 (eBPF)** enforces default-deny `NetworkPolicy` egress while **VPC Service Controls** blocks cross-project exfiltration.
4. **Supply-Chain Admission (`Cosign` + `CycloneDX SBOM`):** Only images pinned by `@sha256` digest with verified **Cosign** SLSA-3 provenance and a `0-CRITICAL` Trivy CycloneDX scan pass admission onto GKE or edge K3s nodes.

---

## Verifying Hybrid PQC & Sandbox Runtime Live

Never assume a load balancer or sandbox actually negotiated what your architecture slide claims. Two fast, runnable checks prove both layers directly from a Debian or Chromebook Linux terminal:

```bash
# 1. Verify TLS 1.3 + hybrid X25519MLKEM768 negotiation (requires OpenSSL 3.5+ or BoringSSL bssl)
# WHY: Confirms the ingress actually advertises and selects hybrid PQC rather than silently falling back.
openssl s_client -connect web3.netdev.be:443 -tls1_3 -groups X25519MLKEM768:X25519 </dev/null 2>/dev/null \
  | grep -E 'Protocol|Cipher|Peer Temp Key|Negotiated TLS1.3 group'

# 2. Verify a GKE agent pod is truly running under gVisor (not default runc)
# WHY: Misconfigured runtimeClassName silently falls back to shared host kernel if not checked.
kubectl -n scion-burst get pods \
  -o custom-columns='POD:.metadata.name,RUNTIME:.spec.runtimeClassName,STATUS:.status.phase'
```

On an older OpenSSL 3.0 client that lacks `X25519MLKEM768`, check with `bssl client` or Chrome DevTools (`Security -> Connection -> Key exchange`) to verify hybrid negotiation without false negatives.

### 15-Minute Hybrid PQC & Sandbox Verification Drill

Run these three checks before declaring a workload "quantum-ready" or "sandboxed":

1. **Confirm real hybrid KEM negotiation (not silent downgrade):** From a modern Linux or Chromebook client (`OpenSSL 3.5+` or Chromium DevTools), check that `Negotiated TLS1.3 group` reports `X25519MLKEM768` rather than falling back to plain `X25519`. If a corporate proxy or DPI appliance stalls on the `~2.3 KB` `ClientHello` crossing a `1,460 B` TCP MSS, catch it in staging before flipping production ingress.
2. **Verify `gVisor` `runtimeClassName` on live pods:** Check `kubectl get pods -o custom-columns='POD:.metadata.name,RUNTIME:.spec.runtimeClassName'` on your untrusted GKE agent namespace. A missing field silently schedules pods on default `runc` sharing the host Linux kernel—and confirm inside one pod that `dmesg` or `/proc/version` reports the `gVisor` user-space kernel rather than raw host Linux.
3. **Audit Raspberry Pi `arm64` edge pods honestly:** On low-RAM `arm64` home nodes where `gVisor` adds too much I/O overhead, verify every pod still enforces `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `seccompProfile.type: RuntimeDefault`, and default-deny `NetworkPolicy` egress instead of running privileged containers.

*Methodology boundary:* All byte counts in the chart above come directly from standardized **NIST FIPS 203** and **FIPS 204** parameter sets; real handshake latency varies by network RTT and corporate middlebox MTU behavior, so always benchmark on your own ingress path before rolling out org-wide.

---

## Where PQC & Sandboxing Bite Back (Honest Exit-Ramp)

| Trap | Real Failure Mode | Practical Mitigation |
| :--- | :--- | :--- |
| **Legacy middleboxes & DPI firewalls** | `X25519MLKEM768` pushes `ClientHello` past one `1,460 B` TCP MSS; broken corporate firewalls silently drop fragmented handshakes. | Canary hybrid groups on staging endpoints first and monitor TLS handshake timeout spikes. |
| **Low-RAM Raspberry Pi `arm64` edge pods** | Full `gVisor` syscall interception adds noticeable memory/I/O overhead on `954 MiB`–`3.9 GiB` Pi boards running SQLite or Garage. | Keep `gVisor` for untrusted multi-tenant agent execution on `amd64`/GKE; isolate trusted home Pi workloads with seccomp `RuntimeDefault`, non-root UIDs, and eBPF/NetworkPolicies. |
| **Premature `ML-DSA-87` cert chains** | Stuffing `4.6 KB` Level-5 signatures across a 3-cert chain inflates every mTLS handshake by `> 20 KB`. | Start with `X25519MLKEM768` transport today; adopt `ML-DSA-65` selectively for long-lived artifacts and KMS keys. |
| **PQC theatre without key hygiene** | Quantum-safe TLS is meaningless if a leaked static SA JSON key or unpatched container grants plaintext access inside the perimeter. | Close [keyless WIF identity](/2026-07-08-the-story-of-project-aether/) and [SLSA admission](/2026-01-19-slsa-level-4-and-autonomous-supply-chains/) before tuning lattice parameters. |

---

## Further Reading & Public Sources

- **NIST Post-Quantum Standards:** [FIPS 203 (ML-KEM)](https://csrc.nist.gov/pubs/fips/203/final) · [FIPS 204 (ML-DSA)](https://csrc.nist.gov/pubs/fips/204/final)
- **Google Cloud Cryptography & Isolation:** [Post-Quantum Cryptography for Cloud KMS](https://cloud.google.com/blog/products/identity-security/post-quantum-cryptography-for-cloud-kms) · [GKE Sandbox (`gVisor`)](https://cloud.google.com/kubernetes-engine/docs/concepts/sandbox-pods)
- **Companion Atelier Reads:** [Sign the Key, Not the Slide Deck: EKM, KAJ & PQC Envelopes for EU AI](/2026-12-13-sign-the-key-cryptographic-veto-pqc-eu-ai/) · [Unshackling Hybrid Identity: The Origin of Project Aether](/2026-07-08-the-story-of-project-aether/) · [SLSA Build L3+ for Autonomous Coders](/2026-01-19-slsa-level-4-and-autonomous-supply-chains/)

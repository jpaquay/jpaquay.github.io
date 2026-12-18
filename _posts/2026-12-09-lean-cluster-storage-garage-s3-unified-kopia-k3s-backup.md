---
layout: post
title: "78 MiB for RF=3 S3: Lean K3s Storage with Garage, Unified Kopia, and k3s-state-backup"
subtitle: "How we eliminated microSD database wear, enforced Retain across 19 stateful PVs, deployed 3-zone Garage v2.6.0 S3 in 78 MiB total RAM, staggered 9 Kopia CronJobs to mirror onto a 243 MB 2012 NAS, and encrypted K3s control-plane backups with offline-key age."
description: "Practical lean storage allocation and disaster recovery on a hybrid amd64/arm64 K3s edge cluster: pinning Home Assistant off microSD onto USB SSD, Garage v2.6.0 RF=3 with the arm64 lmdb_map_size=16G fix, staggered SQLite-safe Kopia snapshots, a POSIX delta mirror to a 243 MB BusyBox NAS, and asymmetric age control-plane backups."
date: 2026-12-09 03:25:00 +0100
categories: [Cloud Architecture, SRE, Kubernetes, Edge Computing, Brussels]
tags: [jerome-paquay, sre, kubernetes, k3s, aether, storage, garage-s3, kopia, backups, disaster-recovery, gitops, argocd, raspberry-pi, brussels, belgium, europe, ligne-claire]
author: Jerome CG Paquay
lang: en
image: /assets/img/posts/2026-12-09-lean-cluster-storage-garage-kopia-hero.webp
heroImage: /assets/img/posts/2026-12-09-lean-cluster-storage-garage-kopia-hero.webp
cover-img: /assets/img/posts/2026-12-09-lean-cluster-storage-garage-kopia-hero.webp
thumbnail-img: /assets/img/posts/2026-12-09-lean-cluster-storage-garage-kopia-hero.webp
share-img: /assets/img/posts/2026-12-09-lean-cluster-storage-garage-kopia-hero.webp
comments: true
social-share: true
readtime: true
---

> **Quick Answer:** **You do not need 4 GiB of distributed-storage sidecars to run durable, 3-2-1-1 backed Kubernetes storage at the edge.** Across our 5-node hybrid `amd64`/`arm64` K3s cluster (`v1.35.4+k3s1`), combining **`Retain` local PVs** (19 stateful volumes, zero microSD database writes), a **3-zone Garage `v2.6.0` S3 ring (`78 MiB` total RAM across all 3 pods)**, **9 staggered Kopia `0.23.1` CronJobs** (`~1.05 GiB` raw state deduplicated to **`216.7 MiB`**), a **POSIX `tar | ssh` delta mirror** onto a `243 MB`-RAM 2012 Synology NAS, and an **out-of-band asymmetric `age` `k3s-state-backup`** delivers 3-copy intra-cluster S3 durability plus two cold vaults for a fraction of the RAM of Ceph or Longhorn.

## 03:15 in Brussels: Why Heavy Distributed Storage Kills Lean Edge Clusters

Every morning at **03:15 CET**—while Brussels roofs lie quiet beneath winter frost and the city sleeps behind shuttered rowhouses—a single `systemd` timer wakes up on our K3s control plane (`sweetsixty6`) to begin a two-hour nocturnal storage choreography.

By **05:15 CET**, our control-plane SQLite database, TLS certificates, `891.6 MiB` Home Assistant recorder, Matter fabric, EV charger state, Tekton Results PostgreSQL dump, Prometheus/Grafana state, Homebox, ShelfBox, AX event logs, and music catalog have all been snapshotted consistently, deduplicated, encrypted, replicated across three failure zones, and cold-mirrored onto a **2012 Synology DS212j with `243 MB` of RAM** running Linux `2.6.32` BusyBox.

Why build this instead of running a turnkey storage suite? Because on a real hybrid edge cluster—mixing a repurposed `15 GiB` MacBook Pro (`cralex`), a `7.7 GiB` mini-PC (`sweetsixty6`), two `3.9 GiB` Raspberry Pi 4s (`rpi`, `rpj`), and a **`954 MiB` Raspberry Pi 3B+ (`rpi3`)**—heavy hyperconverged storage engines (Rook-Ceph, OpenEBS MayaStor, or full-mesh Longhorn) silently tax the exact resources your workloads need:

1. **RAM consumption:** Running Ceph OSDs, monitors, and managers or Longhorn engine replicas on `3.9 GiB` ARM64 Pis burns `1.5–4.0 GiB` of cluster memory before a single application pod starts.
2. **SD card and USB-bus amplification:** Synchronous block-level replication across a `1 Gbps` home Ethernet + Tailscale mesh turns every tiny SQLite WAL commit in Home Assistant into three network writes, choking latency and chewing through microSD flash endurance.
3. **Default `Delete` traps:** K3s's built-in `local-path` `StorageClass` defaults to `reclaimPolicy: Delete`. One accidental PVC deletion wipes months of telemetry or home inventory.

![Belgian Ligne Claire nocturnal Brussels atelier illustration at 03:15 AM showing Jerome CG Paquay with an espresso doppio inspecting a miniature cutaway of the edge Kubernetes cluster, a glowing cobalt RF=3 hardware triangle of a laptop, mini-PC, and Raspberry Pi with an emerald-shield USB SSD, and brass pneumatic rails delivering crates and a sealed cipher capsule down a copper pipe into a 2012 cast-iron vault beneath the desk](/assets/img/posts/2026-12-09-lean-cluster-storage-garage-kopia-hero.webp)
*03:15 CET in the Brussels atelier: `RF=3` object durability across three storage zones upstairs, pneumatic backup streams through the night, and a 2012 cast-iron vault quietly holding the cold copy below.*

**Atelier Thread:** In [Sub-150ms Teleport & Closed-Loop Reliability](/2026-07-25-sre-performance-and-reliability-aether/) we covered Aether's compute and Tekton velocity, and in [Zero-Idle, Instant Wake](/2026-09-28-scale-to-zero-gke-netdev-edge-agentic-mission-control/) we wired our WireGuard hybrid mesh between Cloud Run and K3s. This monograph opens the storage and disaster-recovery ledger—verified directly against our ArgoCD-synced GitOps manifests and live cluster metrics.
{: .box-note}

---

## The 4-Layer Architecture: Local Speed, RF=3 Durability, Cold Vaults

Instead of forcing every database onto a slow distributed block layer, we decoupled **live I/O speed** from **multi-node durability** and **off-cluster recovery**:

![Belgian Ligne Claire technical architecture blueprint titled Aether K3s Lean Storage and Backup Topology showing three zones: 1. Lean Edge Storage with 19 Retain PVs across cralex, sweetsixty6, and rpj USB SSD (0 DB writes on SD) plus stateless rpi and rpi3; 2. Garage v2.6.0 S3 Ring with RF=3 across cralex 36 MiB, sweetsixty6 37 MiB, and rpj USB 5 MiB holding aether-backups at 216.7 MiB and lmdb_map_size=16G; 3. 3-2-1-1 Cold Vaults via 9 staggered Kopia jobs, 05:15 POSIX tar ssh delta to synack NAS, and 03:15 age k3s-state-backup to rpj USB and synack](/assets/img/posts/2026-12-09-lean-cluster-storage-garage-kopia-arch.webp)
*The 4-layer storage stack: fast node-pinned PVs with `Retain`, 3-zone Garage `v2.6.0` S3 (`78 MiB` total RAM), staggered Kopia snapshots, and out-of-band `age`-encrypted control-plane backups.*

| Layer | Mechanism & GitOps App | Primary Goal | Live Measured Footprint |
| :--- | :--- | :--- | :--- |
| **1. Allocation & Policy** | `core-storage` (`local-path-retain` + `rpj-usb-storage`) | Zero DB writes on SD; `Retain` on stateful PVs; hourly CI PVC reaping | `19` `Retain` PVs · `7` ephemeral `Delete` CI PVCs · `0 B` SD DB writes on `rpj` |
| **2. Intra-Cluster S3 (`RF=3`)** | `garage` (`dxflrs/garage:v2.6.0` on 3 zones) | S3-compatible 3-copy redundancy across independent hosts | **`78 MiB` RAM** & `4m` CPU total (`36 + 37 + 5 MiB`) · `37.3 GiB` usable × 3 |
| **3. Unified App Backups** | `kopia-backups` (`kopia:0.23.1` + `alpine:3.21` mirror) | App-consistent SQLite/Postgres snapshots + `synack` POSIX cold copy | `9` nightly jobs (`03:35–05:15`) · `~1.05 GiB` raw → **`216.7 MiB`** (`33` obj) |
| **4. Control-Plane DR** | `k3s-state-backup.timer` (`systemd` + `age` + `sqlite3`) | Recover entire K3s cluster even when K3s & Garage are gone | `15 MiB` `.tar.gz.age` dual-written to `rpj` USB & `synack` (`14d` retention) |

---

## Pillar 1 — Lean Storage Allocation, Retain Guardrails, and Rescuing the MicroSD

Every byte of stateful data in a hybrid edge cluster needs to sit on storage matched to its write pattern and node role. Use the interactive **Fleet Storage X-Ray** below to inspect where stateful PVs live—and which nodes intentionally hold zero persistent volumes:

<section class="aether-xray-plate" id="aether-xray-plate" aria-label="Interactive Aether Fleet Storage X-Ray and RAM Comparison">
<style>
.aether-xray-plate{margin:1.75rem 0;padding:1.25rem;border:1.5px solid var(--border-ink);border-radius:var(--radius-lg);background:var(--bg-surface);box-shadow:var(--shadow-flagship);color:var(--ink-1);}
.aether-xray-head{display:flex;flex-wrap:wrap;align-items:flex-start;justify-content:space-between;gap:0.85rem;margin-bottom:1rem;padding-bottom:0.85rem;border-bottom:1px solid var(--border-hairline);}
.aether-xray-kicker{font-family:var(--font-mono);font-size:0.72rem;font-weight:700;letter-spacing:0.07em;text-transform:uppercase;color:var(--accent);display:block;margin-bottom:0.2rem;}
.aether-xray-title{margin:0;font-family:var(--font-display);font-size:1.25rem;font-weight:600;color:var(--ink-1);}
.aether-xray-filters{display:flex;flex-wrap:wrap;gap:0.4rem;}
.aether-xray-btn{appearance:none;cursor:pointer;padding:0.32rem 0.72rem;border-radius:var(--radius-pill);border:1px solid var(--border-hairline);background:var(--bg-subtle);color:var(--ink-2);font-family:var(--font-mono);font-size:0.74rem;font-weight:600;transition:all 0.15s ease;}
.aether-xray-btn:hover{border-color:var(--accent);color:var(--accent);}
.aether-xray-btn[aria-pressed="true"]{background:var(--accent);color:var(--accent-ink);border-color:var(--accent);}
.aether-xray-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:0.85rem;margin-bottom:1.15rem;}
.aether-node-card{padding:0.85rem 0.95rem;border:1px solid var(--border-hairline);border-radius:var(--radius-md);background:var(--bg-subtle);display:flex;flex-direction:column;gap:0.45rem;transition:opacity 0.18s ease,border-color 0.18s ease,transform 0.18s ease;}
.aether-node-card[data-dimmed="true"]{opacity:0.32;}
.aether-node-card[data-highlight="true"]{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent);}
.aether-node-top{display:flex;align-items:center;justify-content:space-between;gap:0.4rem;}
.aether-node-name{font-family:var(--font-mono);font-size:0.9rem;font-weight:700;color:var(--ink-1);}
.aether-node-arch{font-family:var(--font-mono);font-size:0.68rem;padding:0.12rem 0.45rem;border-radius:var(--radius-sm);background:var(--bg-surface);border:1px solid var(--border-hairline);color:var(--ink-3);}
.aether-node-meta{font-size:0.8rem;color:var(--ink-2);line-height:1.35;}
.aether-bar-track{width:100%;height:8px;border-radius:999px;background:var(--bg-surface);border:1px solid var(--border-hairline);overflow:hidden;}
.aether-bar-fill{height:100%;border-radius:999px;background:var(--accent);}
.aether-bar-fill.is-emerald{background:var(--stamp-emerald);}
.aether-bar-fill.is-amber{background:var(--stamp-amber);}
.aether-node-stat{font-family:var(--font-mono);font-size:0.72rem;color:var(--ink-3);}
.aether-badge-row{display:flex;flex-wrap:wrap;gap:0.32rem;margin-top:auto;padding-top:0.25rem;}
.aether-badge{font-family:var(--font-mono);font-size:0.68rem;font-weight:600;padding:0.12rem 0.44rem;border-radius:var(--radius-sm);border:1px solid var(--border-hairline);background:var(--bg-surface);color:var(--ink-2);}
.aether-badge.is-good{color:var(--stamp-emerald);background:var(--stamp-emerald-soft);border-color:color-mix(in srgb,var(--stamp-emerald) 35%,transparent);}
.aether-badge.is-accent{color:var(--accent);background:var(--accent-soft);border-color:color-mix(in srgb,var(--accent) 35%,transparent);}
.aether-ram-box{padding:0.85rem 1rem;border:1px solid var(--border-hairline);border-radius:var(--radius-md);background:var(--bg-subtle);}
.aether-ram-title{font-family:var(--font-mono);font-size:0.76rem;font-weight:700;letter-spacing:0.04em;text-transform:uppercase;color:var(--ink-1);margin:0 0 0.45rem 0;}
.aether-ram-svg{display:block;width:100%;height:auto;}
.aether-ram-svg text{font-family:var(--font-mono);}
</style>
<div class="aether-xray-head">
<div>
<span class="aether-xray-kicker">INTERACTIVE TOPOLOGY · LIVE DISK &amp; PV MAP</span>
<h3 class="aether-xray-title">Aether 6-Host Storage X-Ray &amp; S3 Memory Budget</h3>
</div>
<div class="aether-xray-filters" role="group" aria-label="Filter storage nodes">
<button type="button" class="aether-xray-btn" data-filter="all" aria-pressed="true">All Nodes (6)</button>
<button type="button" class="aether-xray-btn" data-filter="garage" aria-pressed="false">Garage RF=3 Zones (3)</button>
<button type="button" class="aether-xray-btn" data-filter="retain" aria-pressed="false">Retain PVs (19)</button>
<button type="button" class="aether-xray-btn" data-filter="cold" aria-pressed="false">0-PVC &amp; Cold Vault (3)</button>
</div>
</div>
<div class="aether-xray-grid" id="aether-xray-grid">
<div class="aether-node-card" data-roles="garage retain">
<div class="aether-node-top"><span class="aether-node-name">cralex</span><span class="aether-node-arch">amd64 · 15 GiB RAM</span></div>
<div class="aether-node-meta">Builder &amp; Observability SSD (<code>216 GiB</code> LVM root)</div>
<div class="aether-bar-track" aria-label="cralex disk 40% used"><div class="aether-bar-fill" style="width:40%"></div></div>
<div class="aether-node-stat">82 GiB used / 124 GiB free (40%)</div>
<div class="aether-badge-row"><span class="aether-badge is-accent">Garage Z1 · 36 MiB</span><span class="aether-badge is-good">10 Retain PVs</span><span class="aether-badge">7 CI Delete</span></div>
</div>
<div class="aether-node-card" data-roles="garage retain">
<div class="aether-node-top"><span class="aether-node-name">sweetsixty6</span><span class="aether-node-arch">amd64 · 7.7 GiB RAM</span></div>
<div class="aether-node-meta">Control Plane + K3s <code>/home</code> SATA (<code>418 GiB</code>)</div>
<div class="aether-bar-track" aria-label="sweetsixty6 /home 51% used"><div class="aether-bar-fill" style="width:51%"></div></div>
<div class="aether-node-stat">201 GiB used / 196 GiB free (51%)</div>
<div class="aether-badge-row"><span class="aether-badge is-accent">Garage Z2 · 37 MiB</span><span class="aether-badge is-good">4 Retain PVs</span><span class="aether-badge">systemd DR</span></div>
</div>
<div class="aether-node-card" data-roles="garage retain">
<div class="aether-node-top"><span class="aether-node-name">rpj</span><span class="aether-node-arch">arm64 · 3.9 GiB RAM</span></div>
<div class="aether-node-meta">Pi 4 OS microSD (<code>29 GiB</code>) + Dedicated USB SSD (<code>146 GiB</code>)</div>
<div class="aether-bar-track" aria-label="rpj USB SSD 5% used"><div class="aether-bar-fill is-emerald" style="width:5%"></div></div>
<div class="aether-node-stat">USB: 7.2 GiB / 137 GiB free (5%) · SD: 70%</div>
<div class="aether-badge-row"><span class="aether-badge is-accent">Garage Z3 · 5 MiB</span><span class="aether-badge is-good">5 USB Retain PVs</span><span class="aether-badge is-good">0 SD DB writes</span></div>
</div>
<div class="aether-node-card" data-roles="cold">
<div class="aether-node-top"><span class="aether-node-name">rpi</span><span class="aether-node-arch">arm64 · 3.9 GiB RAM</span></div>
<div class="aether-node-meta">GitOps &amp; Exporters (<code>58 GiB</code> microSD)</div>
<div class="aether-bar-track" aria-label="rpi disk 42% used"><div class="aether-bar-fill is-amber" style="width:42%"></div></div>
<div class="aether-node-stat">24 GiB used / 33 GiB free (42%)</div>
<div class="aether-badge-row"><span class="aether-badge">0 PVCs</span><span class="aether-badge">ArgoCD · Tekton</span></div>
</div>
<div class="aether-node-card" data-roles="cold">
<div class="aether-node-top"><span class="aether-node-name">rpi3</span><span class="aether-node-arch">arm64 · 954 MiB RAM</span></div>
<div class="aether-node-meta">Lean Edge Worker + ZRAM (<code>15 GiB</code> microSD)</div>
<div class="aether-bar-track" aria-label="rpi3 disk 41% used"><div class="aether-bar-fill is-amber" style="width:41%"></div></div>
<div class="aether-node-stat">5.5 GiB used / 8.0 GiB free (41%)</div>
<div class="aether-badge-row"><span class="aether-badge">0 PVCs</span><span class="aether-badge">NoSchedule</span></div>
</div>
<div class="aether-node-card" data-roles="cold">
<div class="aether-node-top"><span class="aether-node-name">synack</span><span class="aether-node-arch">armv5tel · 243 MB RAM</span></div>
<div class="aether-node-meta">2012 Synology DS212j Vault (<code>1.8 TB</code> RAID)</div>
<div class="aether-bar-track" aria-label="synack RAID 49% used"><div class="aether-bar-fill is-emerald" style="width:49%"></div></div>
<div class="aether-node-stat">889 GiB used / 942 GiB free (49%)</div>
<div class="aether-badge-row"><span class="aether-badge is-good">217 MiB Kopia</span><span class="aether-badge is-good">15 MiB age DR</span><span class="aether-badge">POSIX sh</span></div>
</div>
</div>
<div class="aether-ram-box">
<h4 class="aether-ram-title">Proportional 3-Node Storage RAM Overhead (0 to 3,500 MiB)</h4>
<svg class="aether-ram-svg" viewBox="0 0 820 142" role="img" aria-label="Proportional comparison showing Rook-Ceph at around 3500 MiB and Longhorn at around 1500 MiB versus measured Garage v2.6.0 RF=3 at 78 MiB total across cralex 36 MiB, sweetsixty6 37 MiB, and rpj 5 MiB">
<text x="8" y="24" fill="var(--ink-2)" font-size="11.5" font-weight="600">Rook-Ceph (typical 3-node baseline)</text>
<rect x="265" y="10" width="440" height="20" rx="5" fill="var(--stamp-crimson-soft)" stroke="var(--stamp-crimson)" stroke-width="1.2" stroke-dasharray="4 3"/>
<text x="715" y="24" fill="var(--stamp-crimson)" font-size="11" font-weight="700">~3,500 MiB</text>
<text x="8" y="62" fill="var(--ink-2)" font-size="11.5" font-weight="600">Longhorn (typical 3-node baseline)</text>
<rect x="265" y="48" width="189" height="20" rx="5" fill="var(--stamp-amber-soft)" stroke="var(--stamp-amber)" stroke-width="1.2" stroke-dasharray="4 3"/>
<text x="464" y="62" fill="var(--stamp-amber)" font-size="11" font-weight="700">~1,500 MiB</text>
<text x="8" y="104" fill="var(--ink-1)" font-size="12" font-weight="700">Garage v2.6.0 RF=3 (measured)</text>
<rect x="265" y="90" width="4.6" height="22" rx="2" fill="var(--accent)"/>
<rect x="270" y="90" width="4.7" height="22" rx="1" fill="var(--stamp-emerald)"/>
<rect x="275" y="90" width="1.5" height="22" rx="1" fill="var(--stamp-amber)"/>
<line x1="278" y1="101" x2="314" y2="101" stroke="var(--accent)" stroke-width="1.5"/>
<rect x="316" y="86" width="492" height="30" rx="6" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.4"/>
<text x="328" y="105" fill="var(--accent)" font-size="11" font-weight="700">78 MiB total (36 cralex + 37 sweetsixty6 + 5 rpj) — 45x leaner</text>
<text x="265" y="135" fill="var(--ink-3)" font-size="10">Scale: 1 px ≈ 7.95 MiB · Measured via kubectl top pod -n storage</text>
</svg>
</div>
<script>(function(){var root=document.getElementById('aether-xray-plate');if(!root)return;var btns=root.querySelectorAll('.aether-xray-btn');var cards=root.querySelectorAll('.aether-node-card');btns.forEach(function(btn){btn.addEventListener('click',function(){var f=btn.getAttribute('data-filter');btns.forEach(function(b){b.setAttribute('aria-pressed',b===btn?'true':'false');});cards.forEach(function(c){if(f==='all'){c.removeAttribute('data-dimmed');c.removeAttribute('data-highlight');return;}var roles=(c.getAttribute('data-roles')||'').split(/\s+/);var hit=roles.indexOf(f)!==-1;c.setAttribute('data-dimmed',hit?'false':'true');c.setAttribute('data-highlight',hit?'true':'false');});});});})();</script>
</section>

### Separating `Delete` CI Workspaces from `Retain` Stateful Volumes

In commit `eae52c9`, we codified two explicit rules in ArgoCD application `core-storage` (`cluster-configs/core/storage/`):

1. **Keep K3s default `local-path` (`Delete`) strictly for disposable CI workspaces:** Only the ephemeral `2 GiB` Tekton `PipelineRun` scratch PVCs (`7` active during our snapshot) stay on `reclaimPolicy: Delete`.
2. **Introduce `local-path-retain` alongside `rpj-usb-storage`:** Both enforce `reclaimPolicy: Retain` and `volumeBindingMode: WaitForFirstConsumer`, while we patched all remaining pre-existing stateful PVs across `cralex` and `sweetsixty6` so **19 / 19 stateful PersistentVolumes** now enforce `Retain`:

```yaml
# cluster-configs/core/storage/storageclasses.yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: local-path-retain
provisioner: rancher.io/local-path
reclaimPolicy: Retain
volumeBindingMode: WaitForFirstConsumer
---
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: rpj-usb-storage
provisioner: kubernetes.io/no-provisioner
reclaimPolicy: Retain
volumeBindingMode: WaitForFirstConsumer
```

### Migrating Home Assistant & Matter Off `rpj`'s MicroSD

Previously, Home Assistant (`891.6 MiB` config + `home-assistant_v2.db` SQLite WAL) and `matter-server` (`1.7 MiB`) wrote straight onto `rpj`'s `29 GiB` OS microSD via raw `hostPath` mounts under `/var/lib/rancher/k3s/home-assistant/...`. Not only does continuous SQLite recorder telemetry wear out SD flash, a microSD failure would also take down the stateful history along with the boot partition.

We copied the directories onto `rpj`'s dedicated `146 GiB` USB SSD (`/mnt/k3s-usb-storage/home-assistant/`) and switched `home-assistant`, `matter-server`, and `evcc` onto statically bound `rpj-usb-storage` PVCs (`rpj-usb-ha-config-pv` `20Gi`, `rpj-usb-matter-pv` `1Gi`, `rpj-usb-evcc-pv` `1Gi`) keyed on `custom-hostname: rpj` node affinity:

```yaml
# Excerpt from cluster-configs/core/storage/rpj-usb-pv.yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: rpj-usb-ha-config-pv
spec:
  accessModes: [ReadWriteOnce]
  capacity:
    storage: 20Gi
  claimRef:
    apiVersion: v1
    kind: PersistentVolumeClaim
    name: home-assistant-config
    namespace: home-assistant
  local:
    path: /mnt/k3s-usb-storage/home-assistant/config
  nodeAffinity:
    required:
      nodeSelectorTerms:
        - matchExpressions:
            - key: custom-hostname
              operator: In
              values: [rpj]
  persistentVolumeReclaimPolicy: Retain
  storageClassName: rpj-usb-storage
  volumeMode: Filesystem
```

Today, `rpj`'s USB SSD sits at just **`7.2 GiB` (`5%`) used with `137.0 GiB` free**—even while hosting the Local OCI Registry (`4.0 GiB`, trimmed weekly by `local-registry-gc`), Home Assistant, Matter, EVCC, Garage Zone 3 (`220 MiB`), and 14 days of encrypted `k3s-backups` (`206 MiB`). Meanwhile, `rpj`, `rpi`, and `rpi3` microSD cards endure **zero stateful database PVC writes**.

### Closing the Tekton Failed-Run PVC Leak

One quiet disk leak on `cralex` came from `tekton-pruner`: it originally ran only every six hours (`15 */6 * * *`), lacked `cralex` builder `NoSchedule` tolerations, and only deleted `PipelineRun` objects annotated as archived by Tekton Results. Any failed build whose `PipelineRun` never got archived kept its `2 GiB` `local-path` PVC pinned forever.

Upgrading `tekton-pruner` to run **hourly (`15 * * * *`)** on `cralex` and pruning **both** archived runs **and failed runs older than 24 hours (`86400s`)** (while keeping the newest `5` completed runs) stopped CI scratch bloat completely:

```awk
# Excerpt from cluster-configs/apps/tekton-pipelines/k8s/tekton-pruner-cronjob.yaml
for(i=0; i<n-5; i++) {
  archived = (stored[i]=="true" || (res[i]!="" && logann[i]!=""))
  is_failed = (status[i]=="False")
  old_failed = 0
  if (is_failed && ctime[i] != "") {
    cmd = "date -u -d \"" ctime[i] "\" +%s 2>/dev/null || echo 0"
    cmd | getline ts
    close(cmd)
    if (ts > 0 && ts < cutoff) old_failed = 1
  }
  if (archived || old_failed) print name[i]
}
```

<div class="box-warning">
<strong>K3s Telemetry Gotcha (<code>statfs</code> vs. Actual PVC Bytes):</strong> When we queried Prometheus <code>kubelet_volume_stats_used_bytes</code> across our cluster, every PVC sharing the same host filesystem reported the <em>entire parent partition</em>—<code>205,641.7 MiB</code> on <code>sweetsixty6</code> <code>/home</code>, <code>83,286.5 MiB</code> on <code>cralex</code> LVM root, and <code>7,325.7 MiB</code> on <code>rpj</code> USB SSD. Never trigger alerts or capacity dashboards off raw <code>kubelet_volume_stats_used_bytes</code> on <code>local-path</code> PVs; track parent mount utilization (<code>node_filesystem_avail_bytes</code>) and measure application bytes directly inside pods or backup stages.
</div>

---

## Pillar 2 — 3-Zone Garage `v2.6.0` S3 in `78 MiB` Total RAM

For cross-node replication without heavyweight block storage, we turned to [Garage](https://garagehq.deuxfleurs.fr/) (`dxflrs/garage:v2.6.0`)—a self-contained Rust object store backed by LMDB (`heed`) designed specifically for heterogeneous, geo-distributed, resource-constrained clusters.

### Static-ClusterIP Mesh + Unified `garage-s3:3900` Endpoint

Instead of relying on dynamic Pod IPs or external Tailscale hops for intra-cluster replication, we deployed three `Recreate` Deployments in namespace `storage` pinned cleanly to three physically separate machines:
- **`garage-cralex`** (`10.43.250.11:3901` RPC, `40Gi` `local-path-retain` PVC on `cralex`)
- **`garage-sweetsixty6`** (`10.43.250.12:3901` RPC, `40Gi` `local-path-retain` PVC on `sweetsixty6`)
- **`garage-rpj`** (`10.43.250.13:3901` RPC, `40Gi` `rpj-usb-storage` PVC on `rpj` USB SSD)

All three sit behind one ClusterIP service—`garage-s3.storage.svc.cluster.local:3900`—so any Kopia job on any node streams S3 objects to the nearest healthy Garage pod, and Garage synchronously replicates blocks (`replication_factor = 3`, `consistency_mode = "consistent"`, `compression_level = 1`, `block_size = "1M"`, `block_ram_buffer_max = "64MiB"`) across all three failure domains.

### Day-One War Story #1: The ARM64 `lmdb_map_size` Crash (`96fd7c2`)

Five minutes after ArgoCD synced `garage` in commit `eae52c9`, `garage-cralex` and `garage-sweetsixty6` came up green—while **`garage-rpj` crashed on boot**.

Why? Garage's LMDB engine reserves a `1 TiB` virtual memory map by default. That sails straight through `amd64`'s vast virtual address space, but hits address-space mapping constraints on our `arm64` Raspberry Pi configuration (`rpj`). Adding one explicit setting—`lmdb_map_size = "16G"`—to all three node TOMLs in commit `96fd7c2` brought `garage-rpj` up immediately, keeping its live resident RAM at a laughable **`5 MiB`**:

```toml
# cluster-configs/apps/garage/k8s/configmap.yaml (garage-rpj.toml)
metadata_dir = "/var/lib/garage/meta"
data_dir = "/var/lib/garage/data"
metadata_snapshots_dir = "/var/lib/garage/snapshots"
db_engine = "lmdb"
lmdb_map_size = "16G"   # Critical for arm64 (rpj) memory map limits!
replication_factor = 3
consistency_mode = "consistent"
compression_level = 1
block_size = "1M"
block_ram_buffer_max = "64MiB"
metadata_auto_snapshot_interval = "6h"

rpc_bind_addr = "[::]:3901"
rpc_public_addr = "10.43.250.13:3901"
rpc_secret_file = "/etc/garage/secrets/rpc-secret"
allow_world_readable_secrets = true

[s3_api]
s3_region = "aether"
api_bind_addr = "[::]:3900"
root_domain = ".s3.garage.local"
```

Verify the live `garage status` and `kubectl top pod -n storage` receipts after initial backup seeding:

| Garage Zone / Pod | Node & Arch | Storage Backing | Usable Cap | DataAvail | Live CPU / RAM | Resync Queue |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **`garage-cralex`** | `cralex` (`amd64`) | `40Gi` `local-path-retain` | `37.3 GiB` | `123.2 GiB (57.2%)` | `1m` / **`36 MiB`** | `0` (`0` errors) |
| **`garage-sweetsixty6`** | `sweetsixty6` (`amd64`) | `40Gi` `local-path-retain` | `37.3 GiB` | `195.4 GiB (46.8%)` | `2m` / **`37 MiB`** | `0` (`0` errors) |
| **`garage-rpj`** | `rpj` (`arm64`) | `40Gi` `rpj-usb-storage` | `37.3 GiB` | `137.0 GiB (94.1%)` | `1m` / **`5 MiB`** | `0` (`0` errors) |
| **Cluster Total (`RF=3`)** | **3 Zones (`256` part.)** | **`Zone redundancy: maximum`** | **`37.3 GiB` S3** | `aether-backups`: `216.7 MiB` (`33` obj) | **`4m` / `78 MiB`** | **`0` / Healthy** |

---

## Pillar 3 — Unified Kopia Backups & Mirroring to a 243 MB 2012 NAS

Having an `RF=3` S3 bucket inside the cluster solves single-node drive failure—not `rm -rf`, SQLite corruption, or a cluster-wide power/lightning event. We needed **unified, encrypted, deduplicated snapshots** flowing into `s3://aether-backups/kopia/` and then **out of the cluster** onto our `1.8 TB` Synology DS212j (`synack`).

Instead of firing nine backups at midnight and starving I/O on our Pis, we choreographed every nocturnal job into an **isolated 10-to-15-minute Brussels slot (`Europe/Brussels`)** between `03:15` and `05:15 CET`:

<div class="aether-chrono-plate" role="region" aria-label="Brussels 03:15 to 05:15 Nocturnal Backup Choreography">
<style>
.aether-chrono-plate{margin:1.75rem 0;padding:1.15rem 1.2rem;border:1px solid var(--border-hairline);border-radius:var(--radius-lg);background:var(--bg-surface);box-shadow:var(--shadow-card);overflow-x:auto;}
.aether-chrono-header{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:0.5rem;margin-bottom:0.65rem;}
.aether-chrono-title{font-family:var(--font-display);font-size:1.12rem;font-weight:600;color:var(--ink-1);margin:0;}
.aether-chrono-sub{font-family:var(--font-mono);font-size:0.74rem;color:var(--ink-3);}
.aether-chrono-svg{display:block;width:100%;min-width:680px;height:auto;}
.aether-chrono-svg text{font-family:var(--font-mono);}
</style>
<div class="aether-chrono-header">
<h3 class="aether-chrono-title">Brussels Nocturnal Choreography (03:15 → 05:15 CET)</h3>
<span class="aether-chrono-sub">concurrencyPolicy: Forbid · zero overlapping heavy writes · Europe/Brussels</span>
</div>
<svg class="aether-chrono-svg" viewBox="0 0 920 390" role="img" aria-label="Swimlane timeline from 03:15 to 05:15 CET across sweetsixty6, rpj, cralex, and synack showing k3s-state-backup at 03:15, home-assistant-backup at 03:30, 9 staggered Kopia snapshots between 03:35 and 04:50, and kopia-maintenance-and-synack-mirror at 05:15">
<line x1="165" y1="36" x2="885" y2="36" stroke="var(--border-hairline)" stroke-width="1.2"/>
<line x1="165" y1="36" x2="165" y2="342" stroke="var(--border-hairline)" stroke-dasharray="3 4"/>
<text x="165" y="24" text-anchor="middle" fill="var(--ink-2)" font-size="10.5" font-weight="700">03:15</text>
<line x1="255" y1="36" x2="255" y2="342" stroke="var(--border-hairline)" stroke-dasharray="3 4"/>
<text x="255" y="24" text-anchor="middle" fill="var(--ink-3)" font-size="10">03:30</text>
<line x1="345" y1="36" x2="345" y2="342" stroke="var(--border-hairline)" stroke-dasharray="3 4"/>
<text x="345" y="24" text-anchor="middle" fill="var(--ink-3)" font-size="10">03:45</text>
<line x1="435" y1="36" x2="435" y2="342" stroke="var(--border-hairline)" stroke-dasharray="3 4"/>
<text x="435" y="24" text-anchor="middle" fill="var(--ink-3)" font-size="10">04:00</text>
<line x1="525" y1="36" x2="525" y2="342" stroke="var(--border-hairline)" stroke-dasharray="3 4"/>
<text x="525" y="24" text-anchor="middle" fill="var(--ink-3)" font-size="10">04:15</text>
<line x1="615" y1="36" x2="615" y2="342" stroke="var(--border-hairline)" stroke-dasharray="3 4"/>
<text x="615" y="24" text-anchor="middle" fill="var(--ink-3)" font-size="10">04:30</text>
<line x1="705" y1="36" x2="705" y2="342" stroke="var(--border-hairline)" stroke-dasharray="3 4"/>
<text x="705" y="24" text-anchor="middle" fill="var(--ink-3)" font-size="10">04:45</text>
<line x1="795" y1="36" x2="795" y2="342" stroke="var(--border-hairline)" stroke-dasharray="3 4"/>
<text x="795" y="24" text-anchor="middle" fill="var(--ink-3)" font-size="10">05:00</text>
<line x1="885" y1="36" x2="885" y2="342" stroke="var(--border-hairline)" stroke-dasharray="3 4"/>
<text x="885" y="24" text-anchor="middle" fill="var(--stamp-emerald)" font-size="10.5" font-weight="700">05:15+</text>
<rect x="10" y="48" width="900" height="60" rx="8" fill="var(--bg-subtle)" stroke="var(--border-hairline)"/>
<text x="22" y="74" fill="var(--ink-1)" font-size="11.5" font-weight="700">sweetsixty6</text>
<text x="22" y="90" fill="var(--ink-3)" font-size="9.5">Control Plane · SSD</text>
<rect x="165" y="61" width="106" height="32" rx="6" fill="var(--stamp-amber-soft)" stroke="var(--stamp-amber)" stroke-width="1.3"/>
<text x="218" y="75" text-anchor="middle" fill="var(--stamp-amber)" font-size="9.5" font-weight="700">03:15 k3s-state</text>
<text x="218" y="87" text-anchor="middle" fill="var(--ink-2)" font-size="8.5">systemd + age (15M)</text>
<rect x="366" y="61" width="88" height="32" rx="6" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.2"/>
<text x="410" y="75" text-anchor="middle" fill="var(--accent)" font-size="9.5" font-weight="700">03:50 energy</text>
<text x="410" y="87" text-anchor="middle" fill="var(--ink-2)" font-size="8.5">emhass+cockpit</text>
<rect x="460" y="61" width="86" height="32" rx="6" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.2"/>
<text x="503" y="75" text-anchor="middle" fill="var(--accent)" font-size="9.5" font-weight="700">04:00 ax-log</text>
<text x="503" y="87" text-anchor="middle" fill="var(--ink-2)" font-size="8.5">sqlite3.backup</text>
<rect x="10" y="118" width="900" height="62" rx="8" fill="var(--bg-subtle)" stroke="var(--border-hairline)"/>
<text x="22" y="145" fill="var(--ink-1)" font-size="11.5" font-weight="700">rpj (USB SSD)</text>
<text x="22" y="161" fill="var(--ink-3)" font-size="9.5">arm64 · 0 SD DB writes</text>
<rect x="255" y="128" width="84" height="22" rx="5" fill="var(--stamp-amber-soft)" stroke="var(--stamp-amber)" stroke-width="1.2"/>
<text x="297" y="143" text-anchor="middle" fill="var(--stamp-amber)" font-size="9" font-weight="700">03:30 ha-age</text>
<rect x="285" y="153" width="142" height="22" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.2"/>
<text x="356" y="168" text-anchor="middle" fill="var(--accent)" font-size="9" font-weight="700">03:35 kopia-ha (892M)</text>
<rect x="10" y="190" width="900" height="78" rx="8" fill="var(--bg-subtle)" stroke="var(--border-hairline)"/>
<text x="22" y="222" fill="var(--ink-1)" font-size="11.5" font-weight="700">cralex</text>
<text x="22" y="238" fill="var(--ink-3)" font-size="9.5">x64 Builder · LVM SSD</text>
<rect x="495" y="200" width="96" height="25" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.2"/>
<text x="543" y="216" text-anchor="middle" fill="var(--accent)" font-size="9" font-weight="700">04:10 homebox</text>
<rect x="605" y="200" width="102" height="25" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.2"/>
<text x="656" y="216" text-anchor="middle" fill="var(--accent)" font-size="9" font-weight="700">04:30 grafana</text>
<rect x="720" y="200" width="94" height="25" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.2"/>
<text x="767" y="216" text-anchor="middle" fill="var(--accent)" font-size="9" font-weight="700">04:50 music</text>
<rect x="545" y="233" width="98" height="25" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.2"/>
<text x="594" y="249" text-anchor="middle" fill="var(--accent)" font-size="9" font-weight="700">04:20 shelfbox</text>
<rect x="660" y="233" width="112" height="25" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.2"/>
<text x="716" y="249" text-anchor="middle" fill="var(--accent)" font-size="9" font-weight="700">04:40 pg_dump</text>
<rect x="820" y="205" width="84" height="48" rx="6" fill="var(--stamp-emerald-soft)" stroke="var(--stamp-emerald)" stroke-width="1.4"/>
<text x="862" y="225" text-anchor="middle" fill="var(--stamp-emerald)" font-size="9.5" font-weight="700">05:15 maint</text>
<text x="862" y="239" text-anchor="middle" fill="var(--ink-2)" font-size="8.5">GC + sync-to</text>
<rect x="10" y="278" width="900" height="60" rx="8" fill="var(--bg-subtle)" stroke="var(--border-hairline)"/>
<text x="22" y="304" fill="var(--ink-1)" font-size="11.5" font-weight="700">synack NAS</text>
<text x="22" y="320" fill="var(--ink-3)" font-size="9.5">243 MB · 1.8 TB Vault</text>
<rect x="165" y="291" width="92" height="32" rx="6" fill="var(--stamp-amber-soft)" stroke="var(--stamp-amber)" stroke-width="1.2"/>
<text x="211" y="305" text-anchor="middle" fill="var(--stamp-amber)" font-size="9" font-weight="700">03:15 DR rx</text>
<text x="211" y="317" text-anchor="middle" fill="var(--ink-2)" font-size="8.5">15 MiB .age</text>
<rect x="266" y="291" width="92" height="32" rx="6" fill="var(--stamp-amber-soft)" stroke="var(--stamp-amber)" stroke-width="1.2"/>
<text x="312" y="305" text-anchor="middle" fill="var(--stamp-amber)" font-size="9" font-weight="700">03:30 HA rx</text>
<text x="312" y="317" text-anchor="middle" fill="var(--ink-2)" font-size="8.5">belt+suspenders</text>
<rect x="780" y="291" width="124" height="32" rx="6" fill="var(--stamp-emerald-soft)" stroke="var(--stamp-emerald)" stroke-width="1.4"/>
<text x="842" y="305" text-anchor="middle" fill="var(--stamp-emerald)" font-size="9.5" font-weight="700">05:15 Cold Mirror</text>
<text x="842" y="317" text-anchor="middle" fill="var(--ink-2)" font-size="8.5">tar|ssh → 217 MiB</text>
<path d="M210,93 L210,291" stroke="var(--stamp-amber)" stroke-width="1.2" stroke-dasharray="3 3"/>
<path d="M297,150 L297,291" stroke="var(--stamp-amber)" stroke-width="1.2" stroke-dasharray="3 3"/>
<path d="M862,253 L862,291" stroke="var(--stamp-emerald)" stroke-width="1.5" stroke-dasharray="3 3"/>
<rect x="165" y="356" width="12" height="12" rx="3" fill="var(--stamp-amber-soft)" stroke="var(--stamp-amber)"/>
<text x="183" y="366" fill="var(--ink-2)" font-size="10">Out-of-band age SSH</text>
<rect x="345" y="356" width="12" height="12" rx="3" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="363" y="366" fill="var(--ink-2)" font-size="10">Kopia → Garage S3 (RF=3)</text>
<rect x="545" y="356" width="12" height="12" rx="3" fill="var(--stamp-emerald-soft)" stroke="var(--stamp-emerald)"/>
<text x="563" y="366" fill="var(--ink-2)" font-size="10">Full Maintenance + POSIX synack Mirror</text>
</svg>
</div>

### App-Consistent Snapshots Before Deduplication

Raw file copies of live SQLite databases in `WAL` mode or PostgreSQL data directories are a recipe for silent backup corruption. Every Kopia CronJob touching a database therefore runs a hardened **two-container pod** (`seccompProfile: RuntimeDefault`, `automountServiceAccountToken: false`, `allowPrivilegeEscalation: false`) that stages a verified hot snapshot into an `emptyDir` first:

| Time (CET) | CronJob (`Namespace` / `Node`) | Staging Method & Integrity Guard | Raw Target Data |
| :---: | :--- | :--- | :--- |
| `03:35` | `kopia-home-assistant` (`home-assistant` / `rpj`) | Excludes live `.db*` / `.log*`; runs `sqlite3.backup(pages=-1)` + `PRAGMA integrity_check` + `recorder_runs > 0` on `home-assistant_v2.db` & `evcc.db` + Matter config | `891.6 MiB` HA + `1.7 MiB` Matter + EVCC |
| `03:50` | `kopia-energy-hub` (`home-assistant` / `sweetsixty6`) | Read-only `tar` stage of `emhass-data` & `energy-cockpit-data` | `15 MiB` + `200 KiB` |
| `04:00` | `kopia-ax` (`ax` / `sweetsixty6`) | `sqlite3.backup(pages=-1)` + `PRAGMA integrity_check` on `log.sqlite` | Event log PVC |
| `04:10` | `kopia-homebox` (`homebox` / `cralex`) | `sqlite3.backup(pages=-1)` + `PRAGMA integrity_check` + `page_count > 0` on `homebox.db` | `724 KiB` (+ assets) |
| `04:20` | `kopia-fleet` (`fleet` / `cralex`) | `sqlite3.backup(pages=-1)` + `PRAGMA integrity_check` + `page_count > 0` on `shelfbox.db` + `aether-cast` | ShelfBox + Cast PVCs |
| `04:30` | `kopia-monitoring` (`monitoring` / `cralex`) | `fsGroup: 472` + `sqlite3.backup(pages=-1)` + `PRAGMA integrity_check` on `grafana.db` | Grafana PVC (`10Gi` cap) |
| `04:40` | `kopia-tekton-results` (`tekton-pipelines` / `cralex`) | `postgres:16-alpine` `pg_dump -Fc` custom-format archive over cluster Service | `64.9 MiB` Postgres DB |
| `04:50` | `kopia-music-studio` (`music-studio` / `cralex`) | Direct read-only snapshot of `/var/lib/synack-music-studio` | `46 MiB` catalog |
| `05:15` | `kopia-maintenance-and-synack-mirror` (`storage` / `cralex`) | `kopia maintenance run --full` + `sync-to filesystem` + POSIX `tar \| ssh` delta mirror | `216.7 MiB` → `217 MiB` NAS |

Here is the reusable SQLite hot-snapshot pattern shared across the initContainers—notice `sqlite3.connect("file:...?mode=ro", uri=True)` reading safely alongside live writers, followed by `PRAGMA integrity_check` and non-zero `page_count` verification before Kopia ever touches a byte:

```python
# Excerpt from cluster-configs/apps/kopia-backups/kopia-home-assistant.yaml
src = sqlite3.connect(f"file:{src_path}?mode=ro", uri=True, timeout=30.0)
dst = sqlite3.connect(dst_path)
dst.execute("PRAGMA journal_mode = OFF;")
dst.execute("PRAGMA synchronous = OFF;")
dst.execute("PRAGMA locking_mode = EXCLUSIVE;")
src.backup(dst, pages=-1)
src.close()
dst.execute("PRAGMA journal_mode = DELETE;")
integrity = dst.execute("PRAGMA integrity_check;").fetchone()[0]
pages = dst.execute("PRAGMA page_count;").fetchone()[0]
if integrity != "ok" or pages <= 0:
    sys.stderr.write(f"SQLite check failed for {src_path}: integrity={integrity}, pages={pages}\n")
    sys.exit(1)
```

### Day-One War Story #2: Pod Hostname Drift & The `admin@aether-k3s` Owner Lock (`661794d`)

Kubernetes CronJobs spawn ephemeral pods named `kopia-homebox-29959150-abcde`. If you run `kopia snapshot create` without identity flags, Kopia stores every snapshot under a random pod hostname, breaking retention chains and incremental parent lookups. Every CronJob therefore pins `--override-hostname=aether-k3s` paired with an application-specific `--override-username=<service>` (`home-assistant`, `energy-hub`, `ax-eventlog`, `homebox`, `fleet`, `grafana`, `tekton-results`, `music-studio`).

When our `05:15` maintenance job first ran as `--override-username=maintenance`, Kopia immediately refused to run `kopia maintenance run --full`: maintenance in a shared Kopia repository is strictly gated to the repository's **maintenance owner** (`admin@aether-k3s`). Switching that single flag to `--override-username=admin` in commit `661794d` unlocked full garbage collection and index compaction.

### Mirroring to a 243 MB 2012 Synology NAS Using Only POSIX `sh`

Our off-cluster vault `synack` is a fourteen-year-old ARMv5tel Synology DS212j with `~243 MB` of RAM and no Docker, no Go, no Python, and no Kopia binary. Rather than forcing heavy binaries or NFS mounts onto `synack`, `kopia-maintenance-and-synack-mirror` splits the work cleanly:

1. **`cralex` (`initContainer`)** runs `kopia maintenance run --full` and `kopia repository sync-to filesystem --path /work/mirror --delete` inside a fast `4Gi` `emptyDir`.
2. **`cralex` (`alpine:3.21` main container)** runs a single read-only POSIX command on `synack` (`find . -type f -exec ls -l {} +`) and diffs remote file sizes locally in Python:
   - Immutable Kopia pack blobs (`p*`) whose relative path and byte size already match are skipped.
   - Mutable metadata files (`kopia.repository.f`, `kopia.maintenance.f`, `kopia.blobcfg.f`, `xn*`, index blobs) or missing packs are streamed in **one single `tar | ssh` pipe** and deleted files are pruned via `xargs rm -f`.

```python
# Excerpt from cluster-configs/apps/kopia-backups/kopia-maintenance-and-synack-mirror.yaml
# Always re-upload mutable metadata files (kopia.repository, kopia.maintenance, xn*, etc.) or size mismatches
to_upload = []
for rel, sz in sorted(local.items()):
    base = os.path.basename(rel)
    if rel not in remote or remote[rel] != sz or base.startswith("kopia.") or not base.startswith("p"):
        to_upload.append(rel)

to_delete = sorted(set(remote.keys()) - set(local.keys()))
```

Across our live cluster, **more than `1.0 GiB` (`~1.05 GiB`) of raw stateful application data** deduplicated and compressed down to **`216.7 MiB` (`33` objects, `243` `1 MiB` blocks)** inside Garage S3 and **`217 MiB`** (`23` top-level files/directories) on `synack`—with zero heavy processes ever running on the DS212j.

```mermaid
flowchart LR
    Apps["Stateful K3s PVCs & DBs (~1.05 GiB raw)"] -->|"03:35-04:50 sqlite3.backup + pg_dump"| Kopia["9 Staggered Kopia 0.23.1 CronJobs"]
    Kopia -->|"Deduplicated & Encrypted S3 PUT"| GarageS3["garage-s3.storage:3900 (aether-backups: 216.7 MiB)"]
    GarageS3 -->|"Sync RF=3 (1M blocks, 78 MiB total RAM)"| Z1["cralex (36 MiB)"]
    GarageS3 -->|"Sync RF=3"| Z2["sweetsixty6 (37 MiB)"]
    GarageS3 -->|"Sync RF=3 (lmdb_map_size=16G)"| Z3["rpj USB SSD (5 MiB)"]
    GarageS3 -->|"05:15 Full Maintenance + sync-to"| Stage["cralex emptyDir (4Gi)"]
    Stage -->|"POSIX find diff + single tar ssh stream"| Synack["synack NAS (1.8 TB / 243 MB RAM -> 217 MiB)"]
```

---

## Pillar 4 — Out-of-Band `k3s-state-backup` with Asymmetric `age` Encryption

There is one glaring flaw with storing *only* Kubernetes backups inside a Kubernetes-hosted S3 cluster: **if `sweetsixty6`'s root drive dies and K3s fails to boot, Garage S3 and Kopia CronJobs cannot start either.**

Control-plane state must stay **out-of-band** (`systemd`) and **decryptable offline**. We hardened `/usr/local/bin/backup-k3s-state.sh` (`k3s-state-backup.timer` firing at `03:15 CET` with `Persistent=true`) in two ways:

1. **Asymmetric `age` replaces on-host `openssl`:** Previously, `backup-k3s-state.sh` encrypted archives using symmetric `openssl enc -aes-256-cbc` with a key file sitting right at `/root/.k3s-backup.key`. Anyone compromising the control plane could decrypt backups. Now the script embeds only an **asymmetric `age` public recipient (`age -r`)**: `sweetsixty6` can *seal* backups nightly, while the corresponding `age` private identity lives strictly offline.
2. **Consistent SQLite backup + atomic dual-target upload (`rpj` USB + `synack` NAS):** Instead of `cp`-ing a live `/var/lib/rancher/k3s/server/db/state.db` mid-write, Python's `sqlite3.backup()` takes an atomic point-in-time copy alongside `server/tls` and `server/token`, pipes `tar -czf - | age`, and writes `.tmp` → `chmod 0600` → `mv` atomically onto **both** `rpj` USB and `synack` with `14`-day pruning (`15 MiB` per `.tar.gz.age` bundle):

```bash
#!/usr/bin/env bash
# Sanitized pattern from cluster-configs/scripts/backup-k3s-state.sh
set -euo pipefail
umask 077

AGE_RECIPIENT="age1...<OFFLINE_PUBLIC_KEY>"
SSH_KEY="/etc/aether/certs/<CONTROL_TOWER_ED25519_KEY>"
RPJ_TARGET="rpj@<RPJ_TAILSCALE_IP>"
RPJ_DIR="/mnt/k3s-usb-storage/k3s-backups"
SYNACK_TARGET="admin@<SYNACK_LAN_IP>"
SYNACK_DIR="/volume1/homes/admin/k3s-backups"
RETENTION_DAYS=14
STAMP="$(date -u +%Y%m%d_%H%M%S)"
ARCHIVE_NAME="k3s-state-${STAMP}.tar.gz.age"

TMP_DIR="$(mktemp -d /tmp/k3s-backup.XXXXXX)"
chmod 0700 "$TMP_DIR"
trap 'rm -rf "$TMP_DIR"' EXIT
mkdir -p "$TMP_DIR/db" "$TMP_DIR/server"

python3 - "$TMP_DIR/db/state.db" <<'PY'
import sqlite3, sys
src = sqlite3.connect("/var/lib/rancher/k3s/server/db/state.db", timeout=30.0)
dst = sqlite3.connect(sys.argv[1])
src.backup(dst)
dst.close()
src.close()
PY

cp -a /var/lib/rancher/k3s/server/tls "$TMP_DIR/server/tls"
cp -a /var/lib/rancher/k3s/server/token "$TMP_DIR/server/token"

ARCHIVE_PATH="$TMP_DIR/$ARCHIVE_NAME"
tar -C "$TMP_DIR" -czf - db/state.db server/tls server/token \
  | age -r "$AGE_RECIPIENT" -o "$ARCHIVE_PATH"
chmod 0600 "$ARCHIVE_PATH"

# Atomic remote upload (.tmp -> chmod 600 -> mv) to both rpj USB and synack NAS
for TARGET_PAIR in "${RPJ_TARGET}|${RPJ_DIR}" "${SYNACK_TARGET}|${SYNACK_DIR}"; do
  HOST="${TARGET_PAIR%%|*}"; DIR="${TARGET_PAIR#*|}"
  ssh -i "$SSH_KEY" -o BatchMode=yes -o ConnectTimeout=10 "$HOST" \
    "mkdir -p '${DIR}' && chmod 700 '${DIR}' && cat > '${DIR}/${ARCHIVE_NAME}.tmp' && chmod 600 '${DIR}/${ARCHIVE_NAME}.tmp' && mv '${DIR}/${ARCHIVE_NAME}.tmp' '${DIR}/${ARCHIVE_NAME}' && find '${DIR}' -name 'k3s-state-*.tar.gz.age' -type f -mtime +${RETENTION_DAYS} -delete" \
    < "$ARCHIVE_PATH"
done
```

---

## Measured Receipts, Honest Trade-Offs, and Bare-Metal Recovery

Before tuning a single heuristic, let's put the complete before-and-after telemetry on one page:

![Editorial Ligne Claire data visualization dashboard comparing before and after cluster storage optimization across 5 dimensions: 3-Node S3 RAM down to 78 MiB in Garage v2.6.0 RF=3, RPJ microSD DB writes reduced to 0 B with USB SSD at 5% used, 19 of 19 stateful PVs on Retain while 7 CI PVCs stay Delete, ~1.05 GiB raw state deduplicated to 216.7 MiB across 33 Garage objects, and 15 MiB age dual-target K3s control-plane DR alongside KPI cards, 3 day-one fixes, and live kubectl top output](/assets/img/posts/2026-12-09-lean-cluster-storage-garage-kopia-metrics.webp)
*Measured cluster ledger: `78 MiB` total RAM for 3-zone S3 (`36 + 37 + 5 MiB`), `0 B` of DB writes on `rpj`'s microSD (`137 GiB` free USB SSD), `216.7 MiB` in `aether-backups` (`33` objects), and `15 MiB` offline-key `age` DR bundles.*

### Honest Limits & Engineering Trade-Offs

| Architectural Choice | What We Gained | Honest Limitation | Mitigation in Production |
| :--- | :--- | :--- | :--- |
| **Node-pinned `RWO` local PVs** | Native SSD speed; `0` network write amplification on SQLite | Pods cannot float across nodes automatically during a hardware outage | `nodeAffinity` pins apps to healthy SSDs; recovery pulls latest Kopia snapshot onto replacement host |
| **Plain HTTP `garage-s3` inside K3s (`--disable-tls`)** | Zero cert rotation churn across 9 CronJobs | Internal S3 traffic relies on K3s overlay network isolation (`Tailscale`/cluster CIDR) | Keep S3 strictly `ClusterIP`-only (`10.43.x`); never expose `:3900` via Traefik Ingress |
| **Once-daily `05:15` NAS mirror** | `synack` sleeps quietly `23.9h/day` with zero Kopia CPU load | Off-cluster cold vault RPO is up to `24h` (vs synchronous `RF=3` inside cluster) | Critical Home Assistant (`03:30`) + K3s control plane (`03:15`) also stream straight to `synack` |
| **Shared-mount `local-path` PVs** | Zero LVM/thin-pool complexity across heterogeneous Debian boxes | Kubelet `statfs` reports full parent disk bytes, not per-PVC usage | Alert on node disk free space + inspect real DB footprint inside backup staging logs |

### Bare-Metal Recovery Drill: If `sweetsixty6` Loses Its SSD

How do all four layers click together at 07:00 AM if `sweetsixty6`'s SATA SSD fails completely? Because `k3s-state` sits encrypted in **two** places outside `sweetsixty6` (`rpj` USB and `synack`), and Garage already holds `2/3` replicas (`cralex` + `rpj`)—or `synack` holds the entire `217 MiB` cold Kopia mirror:

```mermaid
sequenceDiagram
    autonumber
    actor Operator as SRE (Workstation + Offline age Key)
    participant Vault as Cold Vault (rpj USB or synack NAS)
    participant CP as Replacement sweetsixty6 (Debian 13)
    participant Ring as Garage S3 / Kopia Mirror

    Operator->>Vault: Fetch latest k3s-state-*.tar.gz.age (15 MiB)
    Operator->>Operator: Decrypt locally with offline age secret key
    Operator->>CP: Restore db/state.db, server/tls, server/token and install K3s v1.35.4
    CP-->>Operator: Control plane and Tailscale overlay back online
    Operator->>Ring: Replace sweetsixty6 Garage zone OR read synack /kopia-repo
    Operator->>CP: Rehydrate sweetsixty6 Retain PVCs (ax, emhass, energy-cockpit) via kopia snapshot restore
```

---

## Reusable Lean Edge Storage Checklist & Further Reading

If you run a small multi-node K3s or home-lab edge cluster mixing `amd64` boxes and ARM SBCs, five habits pay back immediately:

1. **Ban `Delete` from stateful volumes and keep databases off microSD:** Reserve default `local-path` (`Delete`) solely for ephemeral CI scratch, give stateful apps `local-path-retain` (`Retain`), and move chatty SQLite WALs (`home-assistant_v2.db`, OCI registry) onto USB or SATA SSDs.
2. **Use `Garage v2.6.0` (`RF=3`) instead of heavy block storage when you only need durable backup/object storage:** Set `lmdb_map_size = "16G"` up front if any node in the ring is `arm64`, and enjoy `~78 MiB` total RAM for 3-zone redundancy.
3. **Never copy a live SQLite or Postgres directory:** Always run `sqlite3.backup(pages=-1)` + `PRAGMA integrity_check` or `pg_dump -Fc` inside an `alpine` / `postgres` initContainer before Kopia touches the stage directory.
4. **Stage off-cluster diffs on your beefiest node when backing up to an ancient NAS:** One `find . -type f -exec ls -l {} +` probe plus a single `tar | ssh` delta pipe keeps a `243 MB` 2012 NAS safe from OOMs.
5. **Encrypt control-plane DR with an offline-key `age` recipient via `systemd`:** Your control-plane node should hold only the *encryption* key (`age -r`) and ship atomic `.tmp -> mv` archives to at least two independent machines.

---

## Further Reading & Companion Notes

- **Aether Atelier Series:** [Sub-150ms Teleport & Closed-Loop Reliability](/2026-07-25-sre-performance-and-reliability-aether/) · [Zero-Idle, Instant Wake: GKE Scale-to-Zero & Hybrid Mission Control](/2026-09-28-scale-to-zero-gke-netdev-edge-agentic-mission-control/) · [Unshackling Cloud Identity: Project Aether Genesis](/2026-07-08-the-story-of-project-aether/)
- **Upstream Storage & Backup Tools:** [Garage HQ Distributed Object Store](https://garagehq.deuxfleurs.fr/) · [Kopia Snapshot & Sync Documentation](https://kopia.io/docs/) · [`age` Simple, Modern File Encryption](https://github.com/FiloSottile/age) · [K3s Backup and Restore](https://docs.k3s.io/datastore/backup-restore)

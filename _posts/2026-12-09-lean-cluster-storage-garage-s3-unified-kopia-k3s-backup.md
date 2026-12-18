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

> **Quick Answer:** **You do not need 4 GiB of distributed-storage sidecars to run durable, 3-2-1-1 backed Kubernetes storage at the edge.** Across our 5-node hybrid `amd64`/`arm64` K3s cluster (`v1.35.4+k3s1`), combining **`Retain` local PVs** (19 stateful volumes, zero microSD database writes), a **3-zone Garage `v2.6.0` S3 ring (`78 MiB` total RAM across all 3 pods)**, **9 staggered Kopia `0.23.1` CronJobs** (`~1.05 GiB` raw state deduplicated to **`216.7 MiB`**), a **POSIX `tar | ssh` delta mirror** onto a `243 MB`-RAM 2012 Synology NAS, and an **out-of-band asymmetric `age` `k3s-state-backup`** delivers 3-copy intra-cluster S3 durability plus two cold vaults for **45× less RAM** than Rook-Ceph.

## 03:15 in Brussels: Why Heavy Distributed Storage Kills Lean Edge Clusters

Every morning at **03:15 CET**—while Brussels roofs lie quiet beneath winter frost and the city sleeps behind shuttered rowhouses—a single `systemd` timer wakes up on our K3s control plane (`sweetsixty6`) to begin a two-hour nocturnal storage choreography.

By **05:15 CET**, our control-plane SQLite database, TLS certificates, `891.6 MiB` Home Assistant recorder, Matter fabric, EV charger state, Tekton Results PostgreSQL dump, Grafana state, Homebox, ShelfBox, AX event logs, and music catalog have all been snapshotted consistently, deduplicated, encrypted, replicated across three failure zones, and cold-mirrored onto a **2012 Synology DS212j with `243 MB` of RAM** running Linux `2.6.32` BusyBox.

Why build this instead of installing a turnkey hyperconverged storage suite? Because on a real hybrid edge cluster—mixing a repurposed `15 GiB` MacBook Pro (`cralex`), a `7.7 GiB` mini-PC (`sweetsixty6`), two `3.9 GiB` Raspberry Pi 4s (`rpi`, `rpj`), and a **`954 MiB` Raspberry Pi 3B+ (`rpi3`)**—heavy engines like Rook-Ceph, OpenEBS MayaStor, or full-mesh Longhorn silently tax the exact resources your workloads need:

1. **RAM consumption:** Running Ceph OSDs, monitors, and managers (`~3,500 MiB` baseline) or Longhorn replicas (`~1,500 MiB`) across `3.9 GiB` ARM64 Pis burns gigabytes of memory before a single application pod starts.
2. **SD card and USB-bus amplification:** Synchronous block-level replication across a `1 Gbps` LAN + Tailscale mesh turns every tiny SQLite WAL commit in Home Assistant into three network writes, spiking latency and chewing through microSD flash endurance.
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

| Layer | Mechanism (`GitOps`) | Primary Goal | Measured Footprint |
| :--- | :--- | :--- | :--- |
| **1. Allocation** | `core-storage` (`local-path-retain` + `rpj-usb-storage`) | Zero SD DB writes; `Retain` guardrails; hourly CI reaping | `19` `Retain` PVs · `7` CI `Delete` PVCs · `0 B` SD DB writes |
| **2. S3 (`RF=3`)** | `garage` (`dxflrs/garage:v2.6.0` × 3 zones) | 3-copy S3 redundancy across independent hosts | **`78 MiB` RAM** & `4m` CPU (`36 + 37 + 5 MiB`) · `37.3 GiB` × 3 |
| **3. App Backups** | `kopia-backups` (`kopia:0.23.1` + `alpine:3.21`) | App-consistent SQLite/Postgres snapshots + NAS mirror | `9` nightly jobs · `~1.05 GiB` raw → **`216.7 MiB`** (`33` obj) |
| **4. Control-Plane DR** | `k3s-state-backup.timer` (`systemd` + `age`) | Recover K3s even when cluster & Garage are gone | `15 MiB` `.tar.gz.age` dual-written (`rpj` USB + `synack`, `14d`) |

---

## Pillar 1 — Lean Storage Allocation, Retain Guardrails, and Rescuing the MicroSD

Every byte of stateful data in a hybrid edge cluster belongs on storage matched to its write pattern and node role. Here is how storage, PVCs, and Garage zones distribute across our six machines:

| Host | Arch & RAM | Backing Storage (Live Usage) | Storage Role & Guardrails |
| :--- | :--- | :--- | :--- |
| **`cralex`** | `amd64` · `15 GiB` | `216 GiB` LVM SSD (`40%` · `124 GiB` free) | Garage Z1 (`36 MiB`) · `10` `Retain` PVs · `7` CI `Delete` PVCs |
| **`sweetsixty6`** | `amd64` · `7.7 GiB` | `418 GiB` `/home` SATA (`51%` · `196 GiB` free) | Control Plane · Garage Z2 (`37 MiB`) · `4` `Retain` PVs · `systemd` DR |
| **`rpj`** | `arm64` · `3.9 GiB` | `146 GiB` USB SSD (`5%` · `137 GiB` free) + `29 GiB` OS SD | Garage Z3 (`5 MiB`) · `5` USB `Retain` PVs · **`0 B` SD DB writes** |
| **`rpi`** | `arm64` · `3.9 GiB` | `58 GiB` microSD (`42%` · `33 GiB` free) | `0` PVCs · Stateless GitOps (ArgoCD, Tekton controllers) |
| **`rpi3`** | `arm64` · `954 MiB` | `15 GiB` microSD (`41%` · `8.0 GiB` free) | `0` PVCs · `NoSchedule` lean edge worker + ZRAM |
| **`synack`** | `armv5tel` · `243 MB` | `1.8 TB` RAID (`49%` · `942 GiB` free) | Cold Vault (`217 MiB` Kopia mirror + `15 MiB` `age` DR) · POSIX `sh` only |

Three concrete changes in `core-storage` (commit `eae52c9`) locked down data safety without adding a single megabyte of storage-engine overhead:

1. **Banned `Delete` from stateful volumes:** Default `local-path` (`reclaimPolicy: Delete`) stays strictly for disposable `2 GiB` Tekton `PipelineRun` scratch workspaces, while `local-path-retain` and `rpj-usb-storage` enforce `Retain` + `WaitForFirstConsumer` across all **19/19 stateful PersistentVolumes**.
2. **Moved Home Assistant, Matter, and EVCC off microSD:** Previously, `home-assistant_v2.db` (`891.6 MiB` SQLite WAL) pounded `rpj`'s `29 GiB` boot SD via `hostPath`. Switching to statically bound `rpj-usb-storage` PVCs keyed on `custom-hostname: rpj` dropped SD database writes to **zero**, while `rpj`'s `146 GiB` USB SSD sits at just `5%` (`7.2 GiB`) used—even while also hosting the Local OCI Registry (`4.0 GiB`), Garage Zone 3 (`220 MiB`), and 14 days of `k3s-backups`.
3. **Closed the Tekton failed-run PVC leak:** Upgrading `tekton-pruner` to run hourly (`15 * * * *`) on `cralex` and reap both archived runs *and* failed runs older than 24 hours (keeping the newest `5`) stopped unarchived failed builds from pinning `2 GiB` scratch PVCs indefinitely.

<div class="box-warning">
<strong>K3s Telemetry Gotcha (<code>statfs</code> vs. Actual PVC Bytes):</strong> On <code>local-path</code> PVs, Prometheus <code>kubelet_volume_stats_used_bytes</code> reports the <em>entire parent partition</em>—<code>205.6 GiB</code> on <code>sweetsixty6</code> <code>/home</code>, <code>83.3 GiB</code> on <code>cralex</code> LVM root, and <code>7.3 GiB</code> on <code>rpj</code> USB SSD. Never alert on raw per-PVC <code>kubelet_volume_stats_used_bytes</code>; monitor parent mount free space (<code>node_filesystem_avail_bytes</code>) and inspect true database sizes in backup staging logs.
</div>

---

## Pillar 2 — 3-Zone Garage `v2.6.0` S3 in `78 MiB` Total RAM

For cross-node replication without heavyweight block storage, we deployed [Garage](https://garagehq.deuxfleurs.fr/) (`dxflrs/garage:v2.6.0`)—a self-contained Rust object store backed by LMDB (`heed`) engineered for heterogeneous, resource-constrained clusters.

Three `Recreate` Deployments in namespace `storage` sit on three physically separate machines (`garage-cralex`, `garage-sweetsixty6`, and `garage-rpj`) behind one ClusterIP endpoint (`garage-s3.storage.svc.cluster.local:3900`). Any Kopia job streams S3 objects to the nearest healthy pod, and Garage synchronously replicates `1 MiB` blocks (`replication_factor = 3`, `consistency_mode = "consistent"`, `compression_level = 1`) across all three failure domains.

### Day-One War Story #1: The ARM64 `lmdb_map_size` Crash (`96fd7c2`)

Five minutes after ArgoCD synced `garage`, both `amd64` pods came up green while **`garage-rpj` crashed on boot**. Garage's LMDB engine reserves a `1 TiB` virtual memory map by default—harmless on `amd64`, fatal under our `arm64` Raspberry Pi virtual address-space limits. Adding a single line—`lmdb_map_size = "16G"`—brought `garage-rpj` online immediately at **`5 MiB` resident RAM**, bringing the entire 3-zone S3 ring to **`78 MiB` total** (`36 + 37 + 5 MiB`, `4m` CPU, `0` resync errors)—**45× leaner than Rook-Ceph (`~3,500 MiB`) and 19× leaner than Longhorn (`~1,500 MiB`)**.

Here is the core configuration contract uniting Garage `RF=3` and our SQLite-safe Kopia staging pattern:

```toml
# WHY: Cap LMDB virtual map for arm64 SBCs + enforce 3-zone synchronous S3 durability in 78 MiB total RAM
db_engine = "lmdb"
lmdb_map_size = "16G"        # Mandatory for arm64 (rpj); prevents 1 TiB default mmap crash
replication_factor = 3
consistency_mode = "consistent"
compression_level = 1
block_size = "1M"
block_ram_buffer_max = "64MiB"
```

```python
# WHY: Never copy live SQLite WAL files—stage an atomic hot backup and verify before Kopia deduplicates
src = sqlite3.connect(f"file:{src_path}?mode=ro", uri=True, timeout=30.0)
dst = sqlite3.connect(dst_path)
src.backup(dst, pages=-1)
assert dst.execute("PRAGMA integrity_check;").fetchone()[0] == "ok"
assert dst.execute("PRAGMA page_count;").fetchone()[0] > 0
```

**DEV.to Builder Companion:** To keep this Atelier essay focused on architecture and trade-offs, the complete K3s manifests (`StorageClass`, USB `PersistentVolume`, 3-zone Garage `v2.6.0` YAML/TOML, hardened Kopia `CronJob`, POSIX `tar | ssh` mirror, and `age` `k3s-state-backup.sh`), Garage bootstrap commands, restore drill, and failure-modes matrix live in the dedicated **DEV.to Builder Companion** (linked in the post header once published).
{: .box-note}

---

## Pillar 3 — Unified Kopia Backups & Mirroring to a `243 MB` 2012 NAS

An `RF=3` S3 bucket inside the cluster survives single-node drive failure—not `rm -rf`, SQLite corruption, or a cluster-wide power surge. We therefore layered **9 staggered Kopia `0.23.1` CronJobs** (`Europe/Brussels`, `concurrencyPolicy: Forbid`) across isolated 10-to-15-minute slots from **`03:35` to `05:15 CET`**:

- **App-consistent staging first:** Every database job runs a hardened two-container pod (`seccompProfile: RuntimeDefault`, `automountServiceAccountToken: false`, `allowPrivilegeEscalation: false`) that executes `sqlite3.backup(pages=-1)` + `PRAGMA integrity_check` (for Home Assistant `891.6 MiB`, EVCC, AX, Homebox, ShelfBox, and Grafana) or `pg_dump -Fc` (for `64.9 MiB` Tekton Results PostgreSQL) into an `emptyDir` before Kopia snapshots to `s3://aether-backups/kopia/`.
- **Day-One War Story #2 (`661794d`) — Pod Hostname Drift & Owner Lock:** Ephemeral Kubernetes CronJob pod names break Kopia retention chains unless every job pins `--override-hostname=aether-k3s` and `--override-username=<service>`. And when our `05:15` maintenance job ran as `maintenance`, Kopia refused `maintenance run --full`—full garbage collection is strictly gated to the repository owner (`--override-username=admin`).
- **Zero-daemon cold mirror onto a `243 MB` 2012 NAS:** Our Synology DS212j (`synack`) has no Docker, Go, Python, or Kopia binary. At `05:15 CET`, `cralex` runs `kopia maintenance run --full` and `sync-to filesystem` locally into an `emptyDir`, probes `synack` with a single POSIX `find . -type f -exec ls -l {} +`, skips unchanged immutable `p*` pack blobs, and streams only mutable metadata and new packs in **one `tar | ssh` pipe**.

The result: **`~1.05 GiB` of raw stateful application data** deduplicates and compresses down to **`216.7 MiB` (`33` objects)** inside Garage S3 and **`217 MiB`** on `synack`—with zero resident processes ever running on the 14-year-old NAS.

---

## Pillar 4 — Out-of-Band `k3s-state-backup` with Asymmetric `age` Encryption

There is one fatal trap in storing Kubernetes backups *only* inside a Kubernetes-hosted S3 ring: **if `sweetsixty6`'s boot drive dies and K3s fails to start, Garage and Kopia CronJobs cannot start either.**

Control-plane DR must stay **out-of-band (`systemd`, `03:15 CET`, `Persistent=true`)** and **decryptable offline**. Hardening `/usr/local/bin/backup-k3s-state.sh` solved two weaknesses at once:

1. **Asymmetric `age` replaces on-host `openssl`:** Instead of a symmetric key file sitting right on the control plane, the script embeds only an **asymmetric `age` public recipient (`age -r`)**. `sweetsixty6` can *seal* nightly bundles, while the private decryption key stays strictly offline.
2. **Consistent SQLite backup + atomic dual-target upload:** Python's `sqlite3.backup()` captures `/var/lib/rancher/k3s/server/db/state.db` cleanly alongside `server/tls` and `server/token`, pipes `tar -czf - | age`, and writes `.tmp -> chmod 0600 -> mv` atomically to **both** `rpj` USB SSD and `synack` NAS (`15 MiB` per `.tar.gz.age` archive, `14`-day retention).

---

## Measured Receipts, Honest Trade-Offs, and Bare-Metal Recovery

Before tuning a single heuristic, here is the complete before-and-after cluster ledger on one page:

![Editorial Ligne Claire data visualization dashboard comparing before and after cluster storage optimization across 5 dimensions: 3-Node S3 RAM down to 78 MiB in Garage v2.6.0 RF=3, RPJ microSD DB writes reduced to 0 B with USB SSD at 5% used, 19 of 19 stateful PVs on Retain while 7 CI PVCs stay Delete, ~1.05 GiB raw state deduplicated to 216.7 MiB across 33 Garage objects, and 15 MiB age dual-target K3s control-plane DR alongside KPI cards, 3 day-one fixes, and live kubectl top output](/assets/img/posts/2026-12-09-lean-cluster-storage-garage-kopia-metrics.webp)
*Measured cluster ledger: `78 MiB` total RAM for 3-zone S3 (`36 + 37 + 5 MiB`), `0 B` of DB writes on `rpj`'s microSD (`137 GiB` free USB SSD), `216.7 MiB` in `aether-backups` (`33` objects), and `15 MiB` offline-key `age` DR bundles.*

### Honest Limits & Engineering Trade-Offs

| Architectural Choice | What We Gained | Honest Limitation | Mitigation in Production |
| :--- | :--- | :--- | :--- |
| **Node-pinned `RWO` local PVs** | Native SSD speed; `0` network write amplification on SQLite | Pods cannot float across nodes automatically during a hardware outage | `nodeAffinity` pins apps to healthy SSDs; recovery restores latest Kopia snapshot onto replacement host |
| **Plain HTTP `garage-s3` inside K3s (`--disable-tls`)** | Zero cert rotation churn across 9 CronJobs | Internal S3 traffic relies on K3s overlay isolation (`Tailscale`/cluster CIDR) | Keep S3 strictly `ClusterIP`-only; never expose `:3900` via Traefik Ingress |
| **Once-daily `05:15` NAS mirror** | `synack` sleeps `23.9h/day` with zero Kopia CPU load | Off-cluster cold vault RPO is up to `24h` (vs synchronous `RF=3` in-cluster) | Critical Home Assistant (`03:30`) + K3s control plane (`03:15`) also stream straight to `synack` |
| **Shared-mount `local-path` PVs** | Zero LVM/thin-pool complexity across heterogeneous Debian boxes | Kubelet `statfs` reports full parent disk bytes, not per-PVC usage | Alert on node disk free space + inspect real DB footprint inside backup staging logs |

### Bare-Metal Recovery Drill: If `sweetsixty6` Loses Its SSD

If `sweetsixty6`'s SATA SSD fails at 07:00 AM, recovery is a 4-step drill: pull the latest `15 MiB` `k3s-state-*.tar.gz.age` from `rpj` USB or `synack`, decrypt it locally with the offline `age` key, restore `state.db`, `server/tls`, and `server/token` onto the replacement control plane before reinstalling K3s `v1.35.4`, then rejoin Garage (`2/3` replicas already survive on `cralex` + `rpj`) and rehydrate `sweetsixty6`'s `Retain` PVCs (`ax`, `emhass`, `energy-cockpit`) via `kopia snapshot restore` (or directly from `synack`'s `217 MiB` cold mirror).

---

## Reusable Lean Edge Storage Checklist

If you operate a small multi-node K3s or home-lab cluster mixing `amd64` boxes and ARM SBCs, five disciplined habits pay back immediately:

1. **Ban `Delete` from stateful volumes and keep databases off microSD:** Reserve default `local-path` (`Delete`) strictly for ephemeral CI scratch, put stateful apps on `local-path-retain` (`Retain`), and move chatty SQLite WALs (`home-assistant_v2.db`, OCI registry) onto USB or SATA SSDs.
2. **Choose `Garage v2.6.0` (`RF=3`) over heavyweight block storage when you only need durable object/backup replication:** Set `lmdb_map_size = "16G"` up front if any node is `arm64`, and reclaim gigabytes of edge RAM.
3. **Never copy a live SQLite or PostgreSQL directory:** Always run `sqlite3.backup(pages=-1)` + `PRAGMA integrity_check` or `pg_dump -Fc` inside an initContainer before Kopia touches the stage directory.
4. **Compute off-cluster diffs on your beefiest node when backing up to an older NAS:** One POSIX `find ... -exec ls -l` probe plus a single `tar | ssh` pipe keeps a `243 MB` 2012 NAS safe from OOMs.
5. **Encrypt control-plane DR with an offline-key `age` recipient via `systemd`:** Your control plane should hold only the *encryption* key (`age -r`) and ship atomic `.tmp -> mv` archives to at least two independent machines.

Before the sun rises over Brussels, the last `tar | ssh` byte settles onto the old DS212j and the cluster returns to quiet idle—`78 MiB` of RAM guarding three copies of every backup, zero microSD wear, and a recovery path that works even when Kubernetes itself is gone. Audit your own cluster's `reclaimPolicy` and storage RAM tax this week: how many gigabytes are you paying for durability you could get in under `100 MiB`?

---

## Further Reading & Companion Notes

- **Aether Atelier Series:** [Sub-150ms Teleport & Closed-Loop Reliability](/2026-07-25-sre-performance-and-reliability-aether/) · [Zero-Idle, Instant Wake: GKE Scale-to-Zero & Hybrid Mission Control](/2026-09-28-scale-to-zero-gke-netdev-edge-agentic-mission-control/) · [Unshackling Cloud Identity: Project Aether Genesis](/2026-07-08-the-story-of-project-aether/)
- **Upstream Storage & Backup Tools:** [Garage HQ Distributed Object Store](https://garagehq.deuxfleurs.fr/) · [Kopia Snapshot & Sync Documentation](https://kopia.io/docs/) · [`age` Simple, Modern File Encryption](https://github.com/FiloSottile/age) · [K3s Backup and Restore](https://docs.k3s.io/datastore/backup-restore)

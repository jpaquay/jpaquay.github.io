---
layout: post
title: "78 MiB for RF=3 S3: Lean K3s Storage with Garage, Unified Kopia, and k3s-state-backup"
subtitle: "How we eliminated microSD database wear, enforced Retain across 19 stateful PVs, deployed 3-zone Garage v2.6.0 S3 in 78 MiB total RAM, staggered 9 Kopia CronJobs to mirror onto a 243 MB 2012 NAS, and encrypted K3s control-plane backups with offline-key age."
description: "Practical lean storage allocation and disaster recovery on a hybrid amd64/arm64 K3s edge cluster: pinning Home Assistant off microSD onto USB SSD, Garage v2.6.0 RF=3 with the arm64 lmdb_map_size=16G fix, staggered SQLite-safe Kopia snapshots, a POSIX delta mirror to a 243 MB BusyBox NAS, and asymmetric age control-plane backups."
date: 2026-12-09 03:25:00 +0100
permalink: /2026-12-09-lean-cluster-storage-garage-s3-unified-kopia-k3s-backup/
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

> **Quick Answer:** **You do not need gigabytes of distributed-storage sidecars for durable 3-2-1-1 Kubernetes backups at the edge.** On our 5-node `amd64`/`arm64` K3s cluster (`v1.35.4+k3s1`), `Retain` SSD PVs (`0 B` microSD DB writes), 3-zone Garage `v2.6.0` S3 (**`78 MiB` RAM**), 9 Kopia jobs (**`216.7 MiB`**), a `243 MB` NAS mirror, and offline `age` DR use **45× less RAM** than Rook-Ceph.

## 03:15 in Brussels: Why Heavy Storage Breaks Edge Clusters

At **03:15 CET**, while winter frost coats shuttered Brussels rowhouses, one `systemd` timer wakes on our K3s control plane (`sweetsixty6`). By **05:15 CET**, control-plane state, TLS keys, our `891.6 MiB` Home Assistant recorder, Matter, EVCC, Tekton Results PostgreSQL, Grafana, Homebox, ShelfBox, AX logs, and music catalog are snapshotted, encrypted, replicated across three zones, and cold-mirrored onto a **2012 Synology DS212j (`synack`, `243 MB` RAM, Linux `2.6.32` BusyBox)**.

Hyperconverged block suites crack fast on a hybrid fleet (`15 GiB` MacBook Pro `cralex`, `7.7 GiB` mini-PC `sweetsixty6`, two `3.9 GiB` Pi 4s `rpi`/`rpj`, and a `954 MiB` Pi 3B+ `rpi3`):

1. **RAM tax:** Rook-Ceph (`~3,500 MiB`) or Longhorn (`~1,500 MiB`) burns gigabytes on `3.9 GiB` Pis before one workload starts.
2. **Write amplification:** Synchronous block replication turns every SQLite WAL commit into three network writes, grinding down microSD flash.
3. **Default `Delete` traps:** K3s `local-path` defaults to `reclaimPolicy: Delete`, making one stray PVC deletion permanent.

![Ligne Claire 03:15 Brussels atelier: Jerome CG Paquay with espresso doppio inspecting a K3s hardware triangle streaming backups into a 2012 NAS vault](/assets/img/posts/2026-12-09-lean-cluster-storage-garage-kopia-hero.webp)
*03:15 CET in the Brussels atelier: `RF=3` durability across three zones upstairs, nocturnal backups in flight, and a 2012 cast-iron vault below.*

**Atelier Thread:** Following Aether's compute velocity ([Sub-150ms Teleport](/2026-07-25-sre-performance-and-reliability-aether/)) and hybrid WireGuard mesh ([Zero-Idle, Instant Wake](/2026-09-28-scale-to-zero-gke-netdev-edge-agentic-mission-control/)), this monograph opens our ArgoCD-verified storage and DR ledger.
{: .box-note}

---

## Four Decoupled Layers: Local Speed, `RF=3` Durability, Cold Vaults

Instead of forcing databases onto a slow distributed block layer, we separated **local SSD I/O**, **3-zone object durability**, and **off-cluster recovery**:

![Ligne Claire blueprint of Aether K3s lean storage: 19 Retain PVs on SSDs, 3-zone Garage v2.6.0 S3 in 78 MiB RAM, 9 Kopia jobs, and age DR](/assets/img/posts/2026-12-09-lean-cluster-storage-garage-kopia-arch.webp)
*Four decoupled layers: node-pinned `Retain` PVs, 3-zone Garage `v2.6.0` S3 (`78 MiB` RAM), staggered Kopia snapshots, and host-level `age` DR.*

1. **Local SSD PVs (`Retain`):** **`19/19`** stateful PVs (`local-path-retain` + `rpj-usb-storage`) sit on `cralex` (`216 GiB` LVM SSD, `10` PVs), `sweetsixty6` (`418 GiB` SATA, `4` PVs), and `rpj` (`146 GiB` USB SSD, `5` PVs, **`0 B` microSD DB writes**). `rpi`/`rpi3` (`NoSchedule` + ZRAM) stay stateless; `7` CI `Delete` PVCs remain disposable.
2. **3-Zone S3 (`RF=3`):** Three `Recreate` pods of [Garage](https://garagehq.deuxfleurs.fr/) (`dxflrs/garage:v2.6.0`, `37.3 GiB × 3`) span `cralex` (`36 MiB`), `sweetsixty6` (`37 MiB`), and `rpj` (`5 MiB`) behind one `ClusterIP` (`garage-s3:3900`).
3. **Staggered Kopia + Cold NAS:** **9 Kopia `0.23.1` CronJobs** deduplicate `~1.05 GiB` raw state into **`216.7 MiB` (`33` Garage objects)** and mirror `217 MiB` onto `synack` (`1.8 TB` RAID, `942 GiB` free).
4. **Out-of-Band Control-Plane DR:** Host `systemd` writes **`15 MiB`** offline-key `.tar.gz.age` bundles to both `rpj` USB and `synack`.

---

## Three Day-One Fixes That Made the Stack Hold

Real hardware punishes clean diagrams. Three GitOps fixes turned this design into unattended nightly plumbing:

### 1. Ban `Delete`, Rescue MicroSD, Plug CI Leaks (`eae52c9`)

Moving `home-assistant_v2.db` (`891.6 MiB` SQLite WAL), Matter, and EVCC off `rpj`'s `29 GiB` boot SD onto static `rpj-usb-storage` PVCs (`custom-hostname: rpj`, `WaitForFirstConsumer`) dropped SD database writes to **zero**. Alongside our Local OCI Registry (`4.0 GiB`), Garage Z3 (`220 MiB`), and `14d` of `k3s-backups`, `rpj`'s `146 GiB` USB SSD sits at **`5%` (`7.2 GiB` used, `137 GiB` free)**. On `cralex`, hourly `tekton-pruner` (`15 * * * *`) reaps archived runs *and* failed runs older than `24h` (keeping newest `5`), stopping leaked `2 GiB` scratch PVCs.

<div class="box-warning">
<strong>K3s <code>statfs</code> Gotcha:</strong> <code>kubelet_volume_stats_used_bytes</code> reports the <em>entire parent partition</em> on <code>local-path</code> PVs (<code>205.6 GiB</code> on <code>sweetsixty6</code>). Alert on <code>node_filesystem_avail_bytes</code> and read true DB sizes from staging logs.
</div>

### 2. The ARM64 LMDB Crash in Garage `v2.6.0` (`96fd7c2`)

Five minutes after sync, both `amd64` Garage pods turned green while `garage-rpj` crashed on boot. LMDB reserves a `1 TiB` virtual mmap by default—fine on `amd64`, fatal on our `arm64` Pi kernel. Setting `lmdb_map_size = "16G"` brought `garage-rpj` online at **`5 MiB` RAM**, putting the `RF=3` ring at **`78 MiB` total RAM**, `4m` CPU, and `0` resync errors (**45× leaner than Rook-Ceph, 19× leaner than Longhorn**).

### 3. Kopia Hostname Drift, Owner Lock, and the 2012 NAS (`661794d`)

Nine hardened CronJobs (`03:35–05:15 CET`, `Europe/Brussels`, `concurrencyPolicy: Forbid`, `RuntimeDefault`, `automountServiceAccountToken: false`) stage via `sqlite3.backup(pages=-1)` + `PRAGMA integrity_check` or `pg_dump -Fc` (`64.9 MiB` Tekton Results) before snapshotting to `s3://aether-backups/kopia/`. Pinning `--override-hostname=aether-k3s` and `--override-username=<service>` stopped ephemeral pod names from splitting retention chains, and running `05:15` maintenance as owner (`--override-username=admin`) unblocked `maintenance run --full`.

At `05:15 CET`, `cralex` runs `kopia repository sync-to filesystem`, probes `synack` (no Docker, Go, or Python) via POSIX `find . -type f -exec ls -l {} +`, skips unchanged `p*` packs, and streams only deltas over **one `tar | ssh` pipe**—zero NAS daemons.

Two short contracts anchor the stack:

```toml
# WHY: Cap LMDB virtual map for arm64 SBCs + enforce 3-zone synchronous S3 in 78 MiB RAM
db_engine = "lmdb"
lmdb_map_size = "16G"        # Mandatory for arm64 (rpj); prevents 1 TiB default mmap crash
replication_factor = 3
consistency_mode = "consistent"
compression_level = 1
block_size = "1M"
block_ram_buffer_max = "64MiB"
```

```python
# WHY: Never copy live SQLite WAL files—stage an atomic hot backup, verify, and close cleanly
import sqlite3
from contextlib import closing

def stage_sqlite_backup(src_path: str, dst_path: str) -> None:
    with closing(sqlite3.connect(f"file:{src_path}?mode=ro", uri=True, timeout=30.0)) as src, \
         closing(sqlite3.connect(dst_path)) as dst:
        src.backup(dst, pages=-1)
        assert dst.execute("PRAGMA integrity_check;").fetchone()[0] == "ok"
        assert dst.execute("PRAGMA page_count;").fetchone()[0] > 0
```

**DEV.to Builder Companion:** Full K3s manifests (`StorageClass`, USB PV, 3-zone Garage YAML/TOML, Kopia `CronJob`, POSIX mirror, `age` DR script), bootstrap commands, restore drills, and the failure-modes matrix live in the [DEV.to Builder Companion](https://dev.to/jpaquay/78-mib-rf3-s3-on-k3s-complete-garage-v260-kopia-age-backup-build-guide-3m2o).
{: .box-note}

---

## Out-of-Band Control-Plane DR (`systemd` + Offline `age`)

Keeping backups *only* inside Kubernetes S3 hides a deadlock: if `sweetsixty6`'s boot drive dies and K3s won't start, neither can Garage or Kopia.

Host `systemd` (`k3s-state-backup.timer`, `03:15 CET`, `Persistent=true`) stays outside Kubernetes. Replacing on-host `openssl` with an **asymmetric `age -r` public recipient** lets `sweetsixty6` seal backups while the private key stays strictly offline. Python's `sqlite3.backup()` captures `state.db` plus `server/tls` and `server/token`, pipes `tar -czf - | age`, and writes atomically (`.tmp -> chmod 0600 -> mv`) to `rpj` USB and `synack` (`15 MiB` `.tar.gz.age`, `14d` retention).

---

## Measured Receipts & When NOT to Use This

![Ligne Claire metrics dashboard: 78 MiB Garage v2.6.0 RF=3 RAM, 0 B microSD DB writes, 19 Retain PVs, 216.7 MiB across 33 objects, 15 MiB age DR](/assets/img/posts/2026-12-09-lean-cluster-storage-garage-kopia-metrics.webp)
*Measured ledger: `78 MiB` RAM for 3-zone S3 (`36 + 37 + 5 MiB`), `0 B` microSD DB writes (`137 GiB` free USB SSD), `216.7 MiB` across `33` objects, and `15 MiB` offline `age` DR.*

### When NOT to Use This Architecture

| Need | Skip? | Honest Trade-Off |
| :--- | :--- | :--- |
| **Live pod failover on node loss** | **Yes** | Node-pinned `RWO` PVs don't float; pay for Longhorn/Rook-Ceph or managed storage if pods must reschedule live. |
| **Sub-hour off-cluster RPO** | **Yes** | Daily `05:15` mirroring lets `synack` sleep `23.9h/day`, giving `24h` cold RPO (in-cluster `RF=3` stays synchronous). |
| **Untrusted multi-tenant cluster** | **Add TLS** | `--disable-tls` on `ClusterIP`-only `garage-s3` trusts K3s/Tailscale isolation; enable mTLS for untrusted tenants. |
| **Hard per-PVC disk quotas** | **Yes** | Shared-mount `local-path` shares parent `statfs`; use LVM thin pools or ZFS for hard quotas. |

**Bare-Metal Recovery Drill:** If `sweetsixty6`'s SSD dies at 07:00, pull the `15 MiB` `k3s-state-*.tar.gz.age` from `rpj` or `synack`, decrypt offline with `age -d`, restore `state.db` + `tls`/`token` before reinstalling K3s `v1.35.4`, rejoin Garage (`2/3` replicas survive on `cralex` + `rpj`), and rehydrate `Retain` PVCs via `kopia snapshot restore`.

---

## Railway Tracks to Compass: Your 15-Minute Storage Audit

1. **Audit `Delete` traps and RAM tax (5 min):** Run `kubectl get pv -o custom-columns='NAME:.metadata.name,CLASS:.spec.storageClassName,RECLAIM:.spec.persistentVolumeReclaimPolicy'` and `kubectl top pod -A --sort-by=memory`.
2. **Rescue microSD and stage DBs safely (5 min):** Patch stateful PVs to `Retain`, move SQLite WALs to SSDs, and stage backups with `sqlite3.backup(pages=-1)` or `pg_dump -Fc`.
3. **Break the control-plane deadlock (5 min):** Move `state.db` snapshots into host `systemd`, seal with offline `age -r`, and ship atomically to two off-node vaults.

---

## Dawn Over Brussels

Pale light edges across frosted slate roofs as I pour the morning's first **espresso doppio**. Downstairs, the last `tar | ssh` byte settles onto the 2012 DS212j and the cluster returns to quiet idle—**`78 MiB`** guarding three backup copies, zero microSD wear, and an offline recovery path when Kubernetes itself is gone. How many gigabytes are you paying for durability you could hold under `100 MiB`?

---

## Further Reading & Companion Notes

- **Aether Atelier Series:** [Sub-150ms Teleport & Closed-Loop Reliability](/2026-07-25-sre-performance-and-reliability-aether/) · [Zero-Idle, Instant Wake: GKE Scale-to-Zero & Hybrid Mission Control](/2026-09-28-scale-to-zero-gke-netdev-edge-agentic-mission-control/) · [Unshackling Cloud Identity: Project Aether Genesis](/2026-07-08-the-story-of-project-aether/)
- **Upstream Storage & Backup Tools:** [Garage HQ](https://garagehq.deuxfleurs.fr/) · [Kopia Docs](https://kopia.io/docs/) · [`age` Encryption](https://github.com/FiloSottile/age) · [K3s Backup & Restore](https://docs.k3s.io/datastore/backup-restore)

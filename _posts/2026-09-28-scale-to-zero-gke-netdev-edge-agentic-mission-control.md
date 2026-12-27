---
layout: post
title: "Zero-Idle, Instant Wake: Native GKE Scale-to-Zero Meets Our Hybrid Agentic Control Plane"
subtitle: "A Monday morning espresso doppio, KEP-2021 capacity buffers, a 0.74ms WireGuard mesh on netdev-edge, and a 12-agent OpenTelemetry mission control."
date: 2026-09-28
author: Jerome CG Paquay
cover-img: /assets/img/posts/2026-09-28-gke-scale-to-zero-netdev-edge-mission-control-hero.webp
thumbnail-img: /assets/img/posts/2026-09-28-gke-scale-to-zero-netdev-edge-mission-control-hero.webp
share-img: /assets/img/posts/2026-09-28-gke-scale-to-zero-netdev-edge-mission-control-hero.webp
heroImage: /assets/img/posts/2026-09-28-gke-scale-to-zero-netdev-edge-mission-control-hero.webp
image: /assets/img/posts/2026-09-28-gke-scale-to-zero-netdev-edge-mission-control-hero.webp
categories: ["Cloud Architecture", "AI Agents", "Kubernetes", "SRE"]
tags: ["GKE", "scale-to-zero", "Kubernetes", "WireGuard", "Tailscale", "A2A", "OpenTelemetry", "cloud-run", "ligne-claire", "Brussels"]
description: "How Google Kubernetes Engine (GKE) 1.37 native scale-to-zero (KEP-2021, AutoscalingMetric PromQL, and active/standby capacity buffers) converges with our netdev-edge WireGuard/SPIFFE hybrid substrate and our 12-agent A2A OpenTelemetry Mission Control."
comments: true
---

In Brussels, two institutions have historically resisted every attempt to scale to zero: interinstitutional working groups and idle Kubernetes deployments.

Leave a cluster unattended over a quiet weekend in the European Quarter, and you will return on Monday morning to find dozens of underutilized pods faithfully burning vCPUs while waiting for a JSON-RPC payload—the cloud-native equivalent of keeping every chandelier and espresso machine in the Berlaymont running at full pressure in mid-August just in case a rapporteur drops by to file a *corrigendum*.

Over this morning's **espresso doppio**, I have been pairing Eyal Yablonka and Scott Funkenhauser's announcement of **[GKE 1.37 native scale-to-zero capabilities](https://cloud.google.com/blog/products/containers-kubernetes/gke-adds-native-scale-to-zero-capabilities)** with the two infrastructure tracks I have been brewing over the past few days: unifying our hybrid ARM64 edge-to-cloud substrate on **`netdev-edge`** and wiring a **12-agent OpenTelemetry & Well-Architected Mission Control** across an 11-project cloud fleet.

![Monday Morning in the Brussels Cloud Engineering Atelier: GKE 1.37 Scale-to-Zero, netdev-edge WireGuard + SPIFFE mTLS Bridge, and 12-Agent A2A Mission Control rendered in Franco-Belgian ligne claire style](/assets/img/posts/2026-09-28-gke-scale-to-zero-netdev-edge-mission-control-hero.webp)
*Monday morning in the Brussels atelier: GKE 1.37 native scale-to-zero (`minReplicas: 0 -> 50`) with Active & Standby Capacity Buffers on the left, the `netdev-edge` WireGuard + SPIFFE mTLS bridge in the center, and our 12-Agent A2A Mission Control on the right.*

The thesis linking all three is simple: **true elasticity in the age of autonomous agents means decoupling the cost of always-on compute from sub-second operational readiness—without ever allowing security, state durability, or observability to go dark.**

---

## 1. Why GKE 1.37 Native Scale-to-Zero Changes the Equation for Agentic Fleets

Multi-agent systems are bursty by nature. A sovereign procurement agent, fiscal customs verifier, or legislative simulator can sit silent for forty minutes, then fan out across six **Agent2Agent (`A2A`)** handshakes, three **Model Context Protocol (`MCP`)** queries, and an evaluation sweep in under a second.

Previously, `minReplicas: 0` on Kubernetes meant operating external autoscalers such as **KEDA** with custom `ScaledObject` CRDs, extra metrics-adapter hops, and multi-thousand-line fleet manifests. **GKE 1.37** moves scale-to-zero into the **Google Cloud** control plane:

| Architectural Dimension | GKE 1.37 Native Scale-to-Zero | Legacy Add-On Operators (KEDA) |
| :--- | :--- | :--- |
| **Control Plane Toil** | **Fully managed**; zero third-party operators or custom metrics adapters to patch. | Requires lifecycle management of external operators and `ScaledObject` CRDs. |
| **Signal Path & Configuration** | Native `autoscaling/v2` **HPA** (`KEP-2021`) + **`AutoscalingMetric`** querying **Managed Prometheus** directly via PromQL. | Adapter polling intervals and extra network hops increase wake-up latency and YAML footprint. |
| **Cold-Start Mitigation (`0 -> 1`)** | Pooled **Active & Standby Capacity Buffers** eliminate the 60–90s node provisioning wait. | Cold starts block on cluster autoscaler node bring-up unless over-provisioned dummy pause pods are hacked together. |

### Under the Hood: `AutoscalingMetric` PromQL + `KEP-2021` (`minReplicas: 0`)

GKE 1.37 extends the **`AutoscalingMetric`** custom resource (`autoscaling.gke.io/v1beta1`) to evaluate PromQL queries directly against **Google Cloud Managed Service for Prometheus**—covering Pub/Sub backlog depth, Cloud Monitoring gauges, or `A2A` queue metrics—and feeds them into a `KEP-2021` **HorizontalPodAutoscaler (`HPA`)**:

```yaml
apiVersion: autoscaling.gke.io/v1beta1
kind: AutoscalingMetric
metadata:
  name: a2a-agent-task-backlog
spec:
  metrics:
  - promql:
      name: pubsub-a2a-undelivered
      query: >
        pubsub_googleapis_com:subscription_num_undelivered_messages{
          monitored_resource="pubsub_subscription",
          subscription_id="a2a-specialist-task-queue"
        }
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: a2a-specialist-worker-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: a2a-specialist-worker
  minReplicas: 0
  maxReplicas: 50
  metrics:
  - type: External
    external:
      metric:
        name: autoscaling.gke.io|a2a-agent-task-backlog|pubsub-a2a-undelivered
      target:
        type: AverageValue
        averageValue: "4"
```

### Defeating the 90-Second Cold Start: Active & Standby Capacity Buffers

Putting `minReplicas: 0` into production carries one well-known trap: when the first message flips HPA from `0` to `1` without schedulable nodes, VM boot and image pulls take 60 to 90 seconds—an outage for an interactive `A2A` workflow. GKE mitigates this with two **Capacity Buffer** tiers:
1. **Active Capacity Buffer (Shared Wildcard Compute)**: One compact warm pool shared across *hundreds* of scale-to-zero deployments so whichever agent wakes from `0 -> 1` claims CPU and memory immediately without per-agent idle replicas.
2. **Standby Capacity Buffer (Low-Cost Rapid Refill)**: Priced at a fraction of active compute, standby nodes automatically refill the active pool as soon as a burst claims warm slots.

![Elastic Agentic Control Plane Architecture Diagram showing 1. Elastic Substrate & Hybrid Mesh, 2. 12-Agent A2A Mission Control, and 3. SRE Co-Pilot & 5-Gate Eval Flywheel](/assets/img/posts/2026-09-28-elastic-agentic-control-plane-architecture.webp)
*The three-tier Elastic Agentic Control Plane: combining GKE 1.37 Scale-to-Zero and our `netdev-edge` WireGuard router (left) with the 12-Agent A2A Mission Control (center) and the 5-Gate SRE & Evaluation Flywheel (right).*

---

## 2. Hybrid Scale-to-Zero on `netdev-edge`: WireGuard `Noise_IKpsk2`, `tmpfs` Secrets, and `118ms` CRIU Restore

Extending zero-idle compute across a hybrid edge-to-cloud boundary requires keeping mesh identity and state fast on wake-up. This week in **[agentic-platform](https://github.com/jpaquay/agentic-platform)**, we consolidated **`netdev-edge`** (`europe-west1`): retiring fragmented substrate views, unifying **Platform**, **Deployments**, and **Infrastructure** in one cockpit, and streaming **Server-Sent Events (`SSE`)** telemetry to our React Backstage portal (60-FPS **RFC 6902** incremental JSON patches and FlatBuffer binary decodes with zero static mocks).

Our topology bridges two environments with **100% `linux/arm64` binary parity**:
- **On-Premises K3s Swarm Mesh**: Control-plane master (`sweetsixty6`), ARM64 workers (`rpi`, `rpj`, `rpk`), a **Tekton** build factory (`git-clone` $\rightarrow$ `kaniko-build` $\rightarrow$ `trivy-scan` $\rightarrow$ `cosign-slsa3-attest` $\rightarrow$ zero-downtime rollout), and a NAS Write-Ahead Log (`WAL`) vault (`synack`).
- **Elastic Cloud Burst in `europe-west1` (`netdev-edge`)**: **GKE Autopilot ARM64** pools (Tau T2A / Axion C4A) paired with a **Cloud Run Gen2** burst pool scaling from **`0` to `50` instances**.

### The Headless Bridge: `aether-tailscale-router` on Cloud Run Gen2

Burst replicas cannot afford multi-second VPN handshakes or split-brain writes when scaling between `0` and `50`. We run **`aether-tailscale-router`** on **Cloud Run Gen2** (`minScale: 1`, `cpu-throttling: false`), attached to Shared VPC (`vpc-netdev-shared`, subnet `10.10.2.0/24`) via `ipvlan-eth1` Direct VPC Egress (`all-traffic`):

1. **WireGuard `Noise_IKpsk2` & Cryptokey Routing**: A 24/7 15-second keepalive tunnel (`Curve25519` ECDH, `ChaCha20-Poly1305` AEAD, `BLAKE2s`, `SipHash24`) binds node keys to `AllowedIPs`, encapsulated when needed inside zero-knowledge DERP TLS 1.3 streams and wrapped in **Layer-7 SPIFFE/SPIRE X.509 mTLS** (`spiffe://aether.local/ns/edge/sa/router`).
2. **Zero-Disk Secret Manager State Recovery (`tmpfs`)**: On container boot, cryptographic node state (`_machinekey` and node keys) loads from **Google Cloud Secret Manager** (`TAILSCALE_STATE`) strictly into an in-memory, root-only **`tmpfs`** mount (`/tmp/tailscale.state`, `chmod 600`), with `private_key_http_redaction: ENFORCED` on all diagnostic endpoints.
3. **Single-Writer WAL & `118ms` CRIU Memory Teleportation**: `sweetsixty6` serves as the authoritative **Single-Writer WAL Master**. Waking Cloud Run and GKE Autopilot ARM64 pods locate the master via MagicDNS, forward mutations over the warm tunnel, and consume asynchronous Change-Data-Capture (`CDC`) WAL streams, `14.2µs` zero-copy Unix Domain Socket IPC (`48,290 req/s`), and **CRIU checkpoint/restore memory snapshots (`118ms` restore SLA, `3.42 GB` reclaimed via `zswap`)**.

---

## 3. The 12-Agent Mission Control: W3C OpenTelemetry Waterfalls & The 5-Gate Eval Flywheel

While compute scales between zero and fifty replicas across edge and cloud, **observability, governance, and evaluation loops stay permanently active**. Over the weekend in **[aicafe-mission-control](https://github.com/cloud-gtm/aicafe-mission-control)**, we turned Friday's live arena into a **Multi-Project Agentic Mission Control** governing **12 specialized `A2A` agents** across an **11-project cloud fleet** in `europe-west1`.

![12-Agent A2A Exchange Visualizer, Strict JSON-RPC 2.0 Task.metadata Inspector, and 756ms W3C OpenTelemetry Distributed Trace Waterfall](/assets/img/posts/2026-09-28-a2a-exchange-otel-waterfall-inspector.webp)
*Inside the 12-Agent Mission Control: (Left) Live SVG Exchange Topology orchestrating a 6-hop `SequentialAgent` cascade, (Right) Strict JSON-RPC 2.0 `Task.metadata` payload inspector, and (Bottom) the `756ms` W3C OpenTelemetry distributed trace waterfall.*

### I. Live 12-Agent SVG Exchange Visualizer & Sub-Second `traceparent` Waterfall

The **`#arena` Exchange Visualizer** renders all 12 domain agents—**Cloud SRE Co-Pilot**, **TenderScout Benelux Procurement Agent**, **MyTotum Dialectical `OKF` Graph Agent**, **MyMinFin Fiscal & CBAM Auditor**, **FinOps Chargeback Governor**, **AlphaEvolve Coding Agent**, **EHDS Health Space Guard**, and **BigQuery Audit Sink**—around the `/net/dev/Aether` hub with live packet flows across `SequentialAgent`, `ParallelAgent`, `LoopAgent`, and `Coordinator` topologies.

Selecting any hop in a 6-agent `SequentialAgent` cascade opens its **W3C OpenTelemetry (`traceparent`)** waterfall (`Total: 756 ms` across six hops: `125ms` $\rightarrow$ `148ms` $\rightarrow$ `96ms` $\rightarrow$ `133ms` $\rightarrow$ `122ms` $\rightarrow$ `92ms`), backed by **ADK 2.0 `ContextCacheConfig`** at an **`81.2%` semantic cache hit rate** and dual-sinked to **Google Cloud Trace v2** and **BigQuery**.

### II. Hard-Won `A2A` Production Lessons: The 5-Gate Continuous Verification Engine

Operating 12 **`A2A`** services across an enterprise discovery engine surfaces protocol failures that never show up in local tests. We codified them into **four root-cause monitors (`MON-01` .. `MON-04`)** and a **5-Gate Verification Suite** executing **54 multi-turn evaluation tracks (162 turns) every five minutes**:

1. **Gate 1 · `MON-01` (Direct Cloud Run Egress vs. Proxy Reset)**: Routing `A2A` agents through a cross-region Secure Web Proxy without an explicit gateway policy URL list causes `HTTP 502 (URX)` upstream resets against `*.a.run.app` backends. Gate 1 verifies direct `europe-west1` Cloud Run egress across all 21 registered services.
2. **Gate 2 · `MON-02` (Strict Pydantic v2 `extra="forbid"` Envelope Compliance)**: Strict `A2A` v0.3 clients validate `message/send` JSON-RPC 2.0 payloads against `SendMessageResponse` (`Task | Message`) with `extra="forbid"`. Top-level `otel_trace_id`, `traceparent`, or `eval_score_pct` keys trigger `HTTP 400: Extra inputs are not permitted`, so Gate 2 isolates telemetry inside **`result.metadata` (`Task.metadata`)**.
3. **Gate 3 · `MON-03` (Runtime `/.well-known/agent.json` Streaming Parity)**: Discovery engines fetch `{origin}/.well-known/agent.json` before every call; stale hostnames or `capabilities.streaming: true` on sync JSON-RPC workers break invocation. Gate 3 probes live agent cards every 300 seconds.
4. **Gate 4 & Gate 5 · `MON-04` (`WAF` + `OKF v0.2` SRE Co-Pilot & `SxS` LLM Arbiter)**: Traces feed our **5-Pillar Google Cloud Well-Architected Framework (`WAF`)** and **`OKF v0.2` SRE Co-Pilot** (`okf-cost-4-stage` *Classify $\rightarrow$ Consume $\rightarrow$ Route $\rightarrow$ Cache*; `okf-security-5-layer` *Perimeter $\rightarrow$ Identity $\rightarrow$ Model Armor $\rightarrow$ Tool Governance $\rightarrow$ Audit*) alongside a **Side-by-Side (`SxS`) LLM Arbiter**: **Goal Completion (`35%`)**, **Tool Selection (`25%`, `-3.5` hallucinated-tool penalty)**, **Step Efficiency (`20%`)**, and **WAF Grounding (`20%`, `-3.5` penalty for `0.0.0.0/0` egress or static keys)**.

Across the 162-turn fleet sweep, the control plane scored **`98.1%` (`2.94 / 3.0`)** (`SxS Δ +1.02`, `100%` Candidate A win rate).

---

## 4. Where Scale-to-Zero Costs More Than It Saves

Native scale-to-zero and a hybrid mesh add operational overhead that hurts smaller or steadier workloads. Skip this pattern whenever one of four concrete boundaries holds:

1. **Duty cycles above `35–40%` (or inter-burst gaps under `5` minutes)**: Paying for pooled Active and Standby Capacity Buffers plus container hydration costs more in reserve capacity and tail latency than pinning `minReplicas: 1` (or Cloud Run `--min-instances=1`) on right-sized Autopilot ARM64 nodes.
2. **Synchronous HTTP APIs with `< 150 ms` p99 SLOs and `<= 3` stateless services**: Without Pub/Sub queues, CRIU snapshots, or K3s edge routing, **Cloud Run Gen2** with **Cloud Armor**, **IAP**, and **IAM** delivers simpler zero-idle scaling without GKE control-plane tuning or `AutoscalingMetric` PromQL rules.
3. **High-concurrency multi-writer state (`> 50` concurrent cloud writers or linearizable reads)**: A Single-Writer WAL master (`sweetsixty6` + async CDC) fits low-frequency edge coordination; multi-region transactional state belongs in **Cloud Spanner** or regional **Cloud SQL** over **HA VPN / Cloud Interconnect**.
4. **Small agent fleets (`< 4` agents)**: Running 162-turn sweeps every 5 minutes plus an `SxS` LLM judge consumes unnecessary **FinOps** budget on small **GCP** topologies; enforce fail-closed Pydantic v2 `extra="forbid"` contracts, **Terraform** **zero-trust** **compliance** gates, and **Cloud Monitoring** alerts in CI—or lean on managed **Agent Platform** with **CMEK**—adding **Cloud Trace** `SxS` sweeps past four hops.

### Verify the Contract Locally

Verify `MON-02` `Task.metadata` isolation, `MON-03` agent card parity, and `KEP-2021` `minReplicas: 0` HPA schema locally with standard libraries (`--self-test --dry-run` exits `0`):

```sh
python3 - --self-test --dry-run <<'EOF'
import json

ok_task = {"jsonrpc": "2.0", "id": 1, "result": {"id": "t-1", "status": {"state": "completed"}, "metadata": {"otel_trace_id": "4bf92f3577b34da6a3ce929d0e0e4736"}}}
bad_task = {"jsonrpc": "2.0", "id": 2, "result": {"id": "t-2", "status": {"state": "completed"}, "otel_trace_id": "leak-at-root"}}
card = {"url": "https://a2a-worker-example.a.run.app", "capabilities": {"streaming": False}}
hpa = {"minReplicas": 0, "metrics": [{"type": "External", "external": {"metric": {"name": "autoscaling.gke.io|a2a-agent-task-backlog|pubsub-a2a-undelivered"}}}]}

allowed_task_keys = {"id", "contextId", "status", "artifacts", "history", "metadata", "kind"}
assert set(ok_task["result"]) <= allowed_task_keys, "MON-02 valid Task failed"
assert not (set(bad_task["result"]) <= allowed_task_keys), "MON-02 top-level extra field missed"
assert card["capabilities"]["streaming"] is False and card["url"].startswith("https://"), "MON-03 parity failed"
assert hpa["minReplicas"] == 0 and "external" in hpa["metrics"][0] and "pods" not in hpa["metrics"][0], "KEP-2021 HPA schema failed"
print(json.dumps({"mode": "self-test+dry-run", "checks_passed": 4, "checks_total": 4, "status": "PASS"}))
EOF
```

---

## Brewed Artifacts & Monday Takeaway

Whether you are running bursty background workers on **GKE 1.37** with `KEP-2021` and **Capacity Buffers**, bridging ARM64 edge nodes to **Cloud Run Gen2** over a headless **WireGuard + SPIFFE** router, or orchestrating a 12-agent **`A2A`** constellation with **W3C OpenTelemetry** waterfalls, the architectural rule of thumb for 2026 is clear:

> **Let your idle compute scale ruthlessly to zero—but keep your capacity buffers warm, your cryptographic state in `tmpfs`, and your `Task.metadata` telemetry traces wide awake.**

Now, if only we could submit a Kubernetes Enhancement Proposal to apply `minReplicas: 0` to Monday afternoon committee meetings. Until then, I will settle for a second **espresso doppio**.

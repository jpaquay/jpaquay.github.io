---
layout: post
title: "Stop Drowning Your Agent in Tool Schemas: Shipping tool-diet-mcp"
subtitle: "Loading 60+ static MCP schemas on turn zero wastes context tokens and triggers tool-selection errors. A zero-dependency Python 2-tool proxy for progressive disclosure—and the 5-tool rule for skipping it."
description: "Frontloading 50-100+ static MCP JSON tool schemas on turn zero triggers context rot before your agent reads the ticket. Build tool-diet-mcp—a zero-dependency Python 3.11+ progressive-disclosure proxy exposing discover_tools and call_scoped_tool—cutting 60-tool turn-0 payloads by 98.2% on Google Cloud (europe-west1)."
date: 2026-12-16 19:30:00 +0100
permalink: /2026-12-17-tool-diet-mcp-progressive-context-disclosure/
categories: [AI Agents, Software Engineering, Cloud Architecture, Open Source, Brussels]
tags: [jerome-paquay, software-engineering, cloud-computing, cybersecurity, 2020s, brussels, belgium, europe, ai-agents, mcp, context-engineering, cloud-run, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-12-17-tool-diet-mcp-progressive-context-disclosure-hero.webp
heroImage: /assets/img/posts/2026-12-17-tool-diet-mcp-progressive-context-disclosure-hero.webp
cover-img: /assets/img/posts/2026-12-17-tool-diet-mcp-progressive-context-disclosure-hero.webp
thumbnail-img: /assets/img/posts/2026-12-17-tool-diet-mcp-progressive-context-disclosure-hero.webp
share-img: /assets/img/posts/2026-12-17-tool-diet-mcp-progressive-context-disclosure-hero.webp
comments: true
social-share: true
readtime: true
---

> **Quick Answer:** **Loading 60+ static MCP tool schemas on turn zero wastes context tokens and degrades tool selection ("context rot").** `tool-diet-mcp` is a zero-dependency Python 3.11+ MCP proxy exposing just **two meta-tools** (`discover_tools` and `call_scoped_tool`), injecting full JSON schemas on demand only for the 2–4 tools a task actually needs—cutting a 60-tool turn-0 payload by **98.2%** (`12,170` → `217` tokens).

## The Cabinetmaker's Bench and the 60-Wrench Mistake

Wednesday evening in Brussels settles into deep cobalt outside the tall workshop window. A warm brass lamp pools over a clean oak bench, an **espresso doppio** steams beside a folded blueprint, and fifty gleaming brass wrenches stay locked behind glass in the wall cabinet.

Watch a skilled Brussels cabinetmaker cut a single tenon joint. You will never see sixty wrenches, sockets, and calipers dumped onto the workbench before the first pencil mark—any more than a good engineer wants a three-inch *Rue de la Loi* regulatory binder dropped on their desk before reading the ticket. Only two tools sit on the wood: the marking gauge and the chisel needed right now. The rest stay indexed, behind glass, ready when called.

Yet wire four or five enterprise **Model Context Protocol (MCP)** servers into a coding agent—payments, Cloud Run, GitHub, BigQuery, observability—and the default client dumps **60 to 150 full JSON tool schemas** straight into turn zero before your agent has read a single sentence of the task.

![Belgian Ligne Claire early-evening interior illustration of a warm Brussels woodworker atelier overlooking twilight stepped gables; Jerome CG Paquay stands calmly at a clean oak workbench where only two precision brass tools sit beside a blue architectural blueprint and steaming espresso doppio, while dozens of brass wrenches and gears stay neatly locked behind a padlocked glass wall cabinet](/assets/img/posts/2026-12-17-tool-diet-mcp-progressive-context-disclosure-hero.webp)
*Wednesday evening in the atelier: sixty brass wrenches stay indexed behind locked glass while only the two tools required for this joint sit on the bench.*

**Atelier Note:** This *How-To* for **The Builder** (AI engineers and tooling maintainers wiring local and Cloud Run MCP servers) completes our **MCP Hygiene Trilogy**: 1) [mcp-skill-guard](/2026-11-21-mcp-skill-guard-supply-chain-auditor/) (day-one SHA-256 supply-chain pinning), 2) [agent-fence-mcp](/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress/) (Git freshness & runtime egress confinement), and now 3) **tool-diet-mcp** (progressive context disclosure). All examples target `cymbal-payments-service` in `europe-west1`.
{: .box-note}

---

## Why Flat Tool Dumps Trigger Context Rot

As MCP matures from novelty into daily plumbing, teams keep hitting the same quiet wall: **large context windows do not forgive noisy prefixes.** Frontloading 60+ overlapping tool definitions hurts twice:

1. **You pay the schema tax on every turn:** Across our realistic 60-tool enterprise catalog (payments, Cloud Run, GitHub, BigQuery, observability, security), a flat `tools/list` response serializes to **`46,245 bytes` (`12,170` estimated tokens)** before the user prompt even starts—compounding to **`121,700` tokens** across 10 uncached agent turns.
2. **Near-duplicate tools corrupt tool selection:** Put `get_cloudrun_revision`, `diff_cloudrun_env_bindings`, `tail_cloudrun_errors`, and `rollback_cloudrun_traffic` next to 56 cousins, and models hallucinate optional flags or pick adjacent read/write verbs. As Anthropic documented in [Code Execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp), the real payoff of progressive disclosure is **accuracy**, not just pennies shaved off input prefill.

Look at the real curve measured by `tool_diet_mcp.py` across catalogs from 3 to 60 tools:

![Editorial Ligne Claire data visualization showing Flat MCP Tool Dump vs. 2-Tool Progressive Disclosure across 3 to 60 tools: turn-0 payload drops from 12,170 to 217 tokens (-98.2%) at 60 tools, 10-turn uncached burden drops 93.3%, warm stdio median latency is 0.58 ms with 10/10 Top-1 intent recall, and a highlighted honest crossover callout advising to skip the proxy at 5 or fewer tools](/assets/img/posts/2026-12-17-tool-diet-mcp-progressive-context-disclosure-schema-tax.webp)
*Measured local schema-tax curve (`Python 3.13.18`): turn-0 overhead drops **`98.2%`** at 60 tools (`46.2 KB → 823 B`), while the shaded top rows show honestly why **`<= 5` tools** should skip the proxy.*

---

## Reference Architecture on Google Cloud (`europe-west1`)

Keep the discovery router local and deterministic (`stdio`), and enforce identity and prompt defense at your regional Google Cloud perimeter in Belgium (`europe-west1`), following Google Cloud's [internal Cloud Run MCP to Gemini Enterprise pattern](https://developers.googleblog.com/how-to-securely-connect-internal-cloud-run-mcp-servers-to-gemini-enterprise/):

![Google Cloud Dendrite architecture diagram of Progressive MCP Tool Disclosure showing four zones: 1. Coding Agent Turn-0 Context with 217 tokens instead of 12,170, 2. tool-diet-mcp Proxy exposing discover_tools and call_scoped_tool backed by a TF-IDF Index and Arg Validator, 3. Scoped Remote MCP Servers in europe-west1 behind Agent Gateway, Model Armor, VPC-SC, and internal Cloud Run backends, and 4. the Complete MCP Trilogy combining mcp-skill-guard, agent-fence-mcp, tool-diet-mcp, and Cloud Audit Logs](/assets/img/posts/2026-12-17-tool-diet-mcp-progressive-context-disclosure-arch.webp)
*Completing the MCP Trilogy (`europe-west1`): `tool-diet-mcp` collapses turn-0 `tools/list` to 2 meta-tools, unlocks only the top 2–3 schemas per intent, validates required args locally, and forwards scoped calls through **Agent Gateway**, **Model Armor**, and **VPC-SC** to internal **Cloud Run** MCP backends.*

1. **Turn 0 (`217` tokens):** `tools/list` returns strictly `[discover_tools, call_scoped_tool]`.
2. **Turn 1 (On-Demand Schema Fetch):** The agent calls `discover_tools(intent="replay failed payment webhook", limit=3)`. The proxy scores the local catalog via zero-dependency TF-IDF, returns only those 3 full schemas, and adds them to the session's active scope set.
3. **Turn 2 (Fail-Closed Dispatch):** `call_scoped_tool(name, arguments)` rejects any tool not previously unlocked (`TOOL_NOT_DISCOVERED`) and catches missing required arguments *before* a single network byte leaves the workstation.
4. **Perimeter in `europe-west1`:** Upstream MCP servers stay `--ingress=internal --no-allow-unauthenticated` on **Cloud Run**, verifying both Google Cloud IAM and user OAuth 2.0 tokens behind **Agent Gateway** and **Model Armor**.

---

## The 2-Tool Contract: How `tool-diet-mcp` Works

Instead of shipping 60 static definitions on turn zero, `tool_diet_mcp.py` (zero dependencies, Python 3.11+ stdlib over [MCP JSON-RPC 2.0 `2025-03-26`](https://modelcontextprotocol.io/specification/2025-03-26)) exposes only a tiny **two-tool contract** and enforces fail-closed dispatch locally:

```python
# WHY: Collapse turn-0 tools/list to 2 meta-tools (~217 tokens) and unlock
# only the top-k matching schemas per intent via local TF-IDF before dispatch.
META_TOOLS = ["discover_tools", "call_scoped_tool"]

class ToolDietProxy:
    def discover_tools(self, intent: str, limit: int = 3) -> dict:
        """Score local catalog (name 3x, tags 2x, description 1x) via TF-IDF,
        unlock top-k (max 5) schemas into self.scoped, and return them."""
        ...

    def call_scoped_tool(self, name: str, arguments: dict) -> dict:
        """Fail closed before any network hop to europe-west1 Cloud Run."""
        if name not in self.scoped:
            return {"ok": False, "error": "TOOL_NOT_DISCOVERED"}
        missing = [k for k in self.required_args(name) if k not in arguments]
        if missing:
            return {"ok": False, "error": "MISSING_REQUIRED_ARGS", "missing": missing}
        return self.dispatcher(name, arguments)
```

Notice the separation of duties: `tool-diet-mcp` shrinks active context and catches unscoped or malformed calls locally, while real authorization and network isolation stay enforced at the regional **Cloud Run** perimeter in Belgium (`--region=europe-west1 --ingress=internal --no-allow-unauthenticated`).

**DEV.to Builder Companion:** To keep this Atelier essay focused on architecture and trade-offs, the complete runnable zero-dependency `tool_diet_mcp.py` server, live JSON-RPC 2.0 `stdio` wire trace, `gcloud run deploy` perimeter manifest, MCP client wiring, and automated benchmark/reproduction harness live in the dedicated **DEV.to Builder Companion** (linked in the post header once published).
{: .box-note}

---

## When NOT to Put a Proxy in Front of MCP (Honest Exit-Ramp)

Progressive disclosure adds **one extra model turn** (`discover_tools`) before the first tool invocation. Be disciplined about where that trade wins—and where it loses:

| Catalog Profile | Put `tool-diet-mcp` in Front? | Why (Honest Trade-Off) |
| :--- | :--- | :--- |
| **`<= 5` tightly focused tools** (e.g., single-purpose Git or linter MCP) | **No — load directly** | At 3 tools, 10-turn cumulative tokens are actually **`+22.4%` heavier** behind the proxy *plus* you pay 1 extra discovery turn |
| **`6–10` tools with heavy context caching** | **Optional** | Measure first: if static prefix caching (`>= 4,096` tokens) stays warm and tool-selection error rate is `< 2%`, simplicity wins |
| **`15–100+` multi-server tools** (payments + Cloud Run + GitHub + BigQuery + SRE) | **Yes** | Cuts turn-0 schemas **`96%–98.2%`**, keeps only 2–4 relevant schemas in active attention, and blocks unscoped calls deterministically |
| **Hard security authorization boundary** | **No (pair with Trilogy)** | A local scope set prevents accidental mis-calls, not malicious code—pair with `mcp-skill-guard`, `agent-fence-mcp`, and Cloud Run IAM / `VPC-SC` |

> **Benchmark Honesty Note:** Measured locally on Linux (`Python 3.13.18`) against a realistic 60-tool `cymbal-payments-service` + Google Cloud + GitHub catalog with **6/6 passing automated tests** (verifying `TOOL_NOT_DISCOVERED` fail-closed denial, `MISSING_REQUIRED_ARGS` validation, JSON-RPC 2.0 `stdio` handshake, and schema-tax audit). Observed results: turn-0 payload shrank from **`46,245 B` (`12,170` est. tokens) → `823 B` (`217` est. tokens, `-98.2%`)**; 10-turn uncached schema burden dropped **`121,700` → `8,191` tokens (`-93.3%`)**; warm `stdio` JSON-RPC 2.0 discovery latency over **`n = 25`** calls was **`p50 = 0.58 ms` / `p95 = 0.91 ms`** (cold CLI audit `n = 10`: `p50 = 95.1 ms` / `p95 = 110.9 ms`); lexical TF-IDF scored **`10/10` Top-1 and Top-3 recall** across 10 multi-domain intents. Note that real-world LLM end-to-end tool-selection accuracy depends on your model and query phrasing—if engineers write vague intents, pair TF-IDF with hybrid embeddings or curated tool tags.

---

## Railway Tracks to Compass: Your 15-Minute Context Diet

1. **Measure your current turn-0 bill (3 min):** Export the JSON output of your agent's connected `tools/list` responses and run `python3 tool_diet_mcp.py --catalog catalog.json`. Most teams are surprised to find `10k–30k` schema tokens sitting silently before turn one.
2. **Apply the 5-tool split (7 min):** Keep tiny core servers (`<= 5` tools) wired directly, and wrap sprawling SaaS/cloud catalogs (`15+` tools) behind `tool-diet-mcp` with crisp verb-led descriptions and domain tags.
3. **Close the MCP Trilogy (5 min):** Pin manifests at clone time (`mcp-skill-guard`), enforce freshness and egress at runtime (`agent-fence-mcp`), and slim active context (`tool-diet-mcp`)—backed by internal `europe-west1` **Cloud Run** servers.

---

## Closing the Glass Cabinet

The espresso cup is empty, the twilight sky over Brussels has turned deep ink blue, and the bench holds just the two tools that earned their place on the oak.

Good agent engineering rarely comes from piling more capabilities into turn zero. Lock the rest behind clean glass, hand the model the exact two tools the task calls for, and measure whether the extra turn pays for itself. No pride, no theatre—just a clean bench.

---

## Further Reading & Public Sources

- **Model Context Protocol Specification:** [MCP Protocol 2025-03-26](https://modelcontextprotocol.io/specification/2025-03-26)
- **Anthropic Engineering:** [Code Execution with MCP: Building More Efficient Agents](https://www.anthropic.com/engineering/code-execution-with-mcp)
- **Google Developers Blog (20 Nov 2026):** [How to securely connect internal Cloud Run MCP servers to Gemini Enterprise](https://developers.googleblog.com/how-to-securely-connect-internal-cloud-run-mcp-servers-to-gemini-enterprise/)
- **Companion MCP Trilogy & Atelier reads:** [Never curl | bash a Stranger's Repo: Shipping mcp-skill-guard](/2026-11-21-mcp-skill-guard-supply-chain-auditor/) · [Runbooks Rot, and So Do Agent Skills: Shipping agent-fence-mcp](/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress/) · [Test the Scale on Tuesday: Catching Silent Model Drift Before Your Agent Ships](/2026-12-15-test-the-scale-canary-eval-model-drift/) · [Tear Down the Scaffolding: The Agent Harness Ablation Playbook](/2026-11-26-agent-harness-ablation-playbook/)

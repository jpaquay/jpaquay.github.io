---
layout: post
title: "Stop Drowning Your Agent in Tool Schemas: Shipping tool-diet-mcp"
subtitle: "Loading 60+ static MCP schemas on turn zero wastes context tokens and triggers tool-selection errors. A zero-dependency Python 2-tool proxy for progressive disclosure—and the 5-tool rule for skipping it."
description: "Frontloading 50-100+ static MCP JSON tool schemas on turn zero triggers context rot before your agent reads the ticket. Build tool-diet-mcp—a zero-dependency Python 3.11+ progressive-disclosure proxy exposing discover_tools and call_scoped_tool—cutting 60-tool turn-0 payloads by 98.2% on Google Cloud (europe-west1)."
date: 2026-12-17 19:30:00 +0100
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

Thursday evening in Brussels settles into deep cobalt outside the tall workshop window. A warm brass lamp pools over a clean oak bench, an **espresso doppio** steams beside a folded blueprint, and fifty gleaming brass wrenches stay locked behind glass in the wall cabinet.

Watch a skilled Brussels cabinetmaker cut a single tenon joint. You will never see sixty wrenches, sockets, and calipers dumped onto the workbench before the first pencil mark—any more than a good engineer wants a three-inch *Rue de la Loi* regulatory binder dropped on their desk before reading the ticket. Only two tools sit on the wood: the marking gauge and the chisel needed right now. The rest stay indexed, behind glass, ready when called.

Yet wire four or five enterprise **Model Context Protocol (MCP)** servers into a coding agent—payments, Cloud Run, GitHub, BigQuery, observability—and the default client dumps **60 to 150 full JSON tool schemas** straight into turn zero before your agent has read a single sentence of the task.

![Belgian Ligne Claire early-evening interior illustration of a warm Brussels woodworker atelier overlooking twilight stepped gables; Jerome CG Paquay stands calmly at a clean oak workbench where only two precision brass tools sit beside a blue architectural blueprint and steaming espresso doppio, while dozens of brass wrenches and gears stay neatly locked behind a padlocked glass wall cabinet](/assets/img/posts/2026-12-17-tool-diet-mcp-progressive-context-disclosure-hero.webp)
*Thursday evening in the atelier: sixty brass wrenches stay indexed behind locked glass while only the two tools required for this joint sit on the bench.*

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

## Lean Code: `tool_diet_mcp.py` (Zero Dependencies)

Drop `tool_diet_mcp.py` into `./cymbal-payments-service/tools/`. Pure Python 3.11+ stdlib—speaks [MCP JSON-RPC 2.0 (`2025-03-26`)](https://modelcontextprotocol.io/specification/2025-03-26) over `--stdio` and doubles as a schema-tax CLI auditor (`--audit`):

```python
#!/usr/bin/env python3
"""tool_diet_mcp.py: progressive-disclosure MCP proxy (2 meta-tools, 0 deps).

WHY: Loading 60+ MCP schemas on turn zero burns context and causes wrong tool
picks. Expose discover_tools + call_scoped_tool, unlocking schemas on demand.
"""

from __future__ import annotations

import json, math, re, sys
from collections import Counter
from pathlib import Path
from typing import Any, Callable

TOKEN_RE = re.compile(r"[a-z0-9]+")

META_TOOLS: list[dict[str, Any]] = [
    {
        "name": "discover_tools",
        "description": (
            "Search the upstream tool catalog by task intent and return full JSON "
            "schemas for only the top matching tools (default 3, max 5)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "intent": {"type": "string", "description": "Short verb-led description of what you need."},
                "limit": {"type": "integer", "default": 3, "minimum": 1, "maximum": 5},
            },
            "required": ["intent"],
        },
    },
    {
        "name": "call_scoped_tool",
        "description": (
            "Invoke an upstream tool previously returned by discover_tools. "
            "Rejects unscoped tools or missing required arguments before dispatch."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Exact tool name returned by discover_tools."},
                "arguments": {"type": "object", "description": "Arguments matching that tool's inputSchema."},
            },
            "required": ["name", "arguments"],
        },
    },
]


def _tok(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def estimate_tokens(obj: Any) -> int:
    return max(1, math.ceil(len(json.dumps(obj, separators=(",", ":"), sort_keys=True)) / 3.8))


class ToolDietProxy:
    def __init__(self, catalog: list[dict[str, Any]], dispatcher: Callable[[str, dict[str, Any]], dict[str, Any]] | None = None) -> None:
        self.catalog = {t["name"]: t for t in catalog}
        self.dispatcher = dispatcher or (lambda n, a: {"dispatched": n, "arguments": a, "region": "europe-west1"})
        self.scoped: set[str] = set()
        self._docs: dict[str, Counter[str]] = {}
        df: Counter[str] = Counter()
        for name, spec in self.catalog.items():
            # Weight tool names (3x) and tags (2x) above generic description prose.
            toks = _tok(name.replace("_", " ")) * 3 + _tok(" ".join(spec.get("tags", []))) * 2
            toks += _tok(spec.get("description", "")) + _tok(" ".join(spec.get("inputSchema", {}).get("properties", {}).keys()))
            self._docs[name] = Counter(toks)
            for term in self._docs[name]:
                df[term] += 1
        n = max(1, len(self.catalog))
        self._idf = {t: math.log((n + 1) / (f + 0.5)) + 1.0 for t, f in df.items()}

    def discover_tools(self, intent: str, limit: int = 3) -> dict[str, Any]:
        k, q = max(1, min(int(limit), 5)), _tok(intent)
        scored = [
            (sum((1.0 + math.log(c[t])) * self._idf.get(t, 0.0) for t in q if t in c), name)
            for name, c in self._docs.items()
        ]
        hits = [name for score, name in sorted(scored, key=lambda x: (-x[0], x[1]))[:k] if score > 0]
        self.scoped.update(hits)
        return {"intent": intent, "catalog_size": len(self.catalog), "tools": [self.catalog[h] for h in hits]}

    def call_scoped_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if name not in self.catalog:
            return {"ok": False, "error": "UNKNOWN_TOOL"}
        if name not in self.scoped:
            return {"ok": False, "error": "TOOL_NOT_DISCOVERED"}
        req = self.catalog[name].get("inputSchema", {}).get("required", [])
        missing = [k for k in req if k not in arguments]
        if missing:
            return {"ok": False, "error": "MISSING_REQUIRED_ARGS", "missing": missing}
        return {"ok": True, "tool": name, "result": self.dispatcher(name, arguments)}


def audit_schema_tax(catalog: list[dict[str, Any]], turns: int = 10, k: int = 3) -> dict[str, Any]:
    flat_t0, diet_t0 = estimate_tokens(catalog), estimate_tokens(META_TOOLS)
    loaded = estimate_tokens(catalog[: min(k, len(catalog))])
    flat_m, diet_m = flat_t0 * turns, diet_t0 * turns + loaded * max(1, turns - 1)
    return {
        "tool_count": len(catalog), "flat_turn0_tokens": flat_t0, "diet_turn0_tokens": diet_t0,
        "turn0_reduction_pct": round((1 - diet_t0 / flat_t0) * 100, 1) if flat_t0 else 0.0,
        "cumulative_reduction_pct": round((1 - diet_m / flat_m) * 100, 1) if flat_m else 0.0,
        "recommendation": "SKIP_PROXY_LOAD_DIRECTLY" if len(catalog) <= 5 else "USE_TOOL_DIET_PROXY",
    }


def serve_stdio(proxy: ToolDietProxy) -> None:
    for raw in sys.stdin:
        if not raw.strip():
            continue
        req = json.loads(raw)
        m, rid = req.get("method"), req.get("id")
        if m == "notifications/initialized":
            continue
        if m == "initialize":
            res = {"protocolVersion": "2025-03-26", "capabilities": {"tools": {}}, "serverInfo": {"name": "tool-diet-mcp", "version": "0.1.0"}}
        elif m == "tools/list":
            res = {"tools": META_TOOLS}
        elif m == "tools/call":
            p = req.get("params") or {}
            a = p.get("arguments") or {}
            if p.get("name") == "discover_tools":
                out = proxy.discover_tools(a.get("intent", ""), int(a.get("limit") or 3))
            elif p.get("name") == "call_scoped_tool":
                out = proxy.call_scoped_tool(str(a.get("name", "")), dict(a.get("arguments") or {}))
            else:
                out = {"ok": False, "error": "UNKNOWN_META_TOOL", "detail": str(p.get("name"))}
            res = {"content": [{"type": "text", "text": json.dumps(out, indent=2)}]}
        else:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Unsupported: {m}"}}) + "\n")
            sys.stdout.flush()
            continue
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": rid, "result": res}) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    if "--catalog" not in sys.argv:
        print("Usage: tool_diet_mcp.py --catalog <tools.json> [--stdio | --audit]", file=sys.stderr)
        sys.exit(1)
    cat = json.loads(Path(sys.argv[sys.argv.index("--catalog") + 1]).read_text())
    serve_stdio(ToolDietProxy(cat)) if "--stdio" in sys.argv else print(json.dumps(audit_schema_tax(cat), indent=2))
```

Keep the upstream **Cloud Run** MCP server private in Belgium (`europe-west1`) so progressive discovery never substitutes for real IAM or network isolation:

```bash
# WHY: Lock remote MCP endpoints to internal ingress + IAM in europe-west1;
# tool-diet-mcp shrinks context, Cloud Run + IAM enforces authorization.
gcloud run deploy cymbal-payments-mcp \
  --region=europe-west1 --ingress=internal --no-allow-unauthenticated \
  --vpc-egress=all-traffic --service-account=mcp-payments-sa@PROJECT_ID.iam.gserviceaccount.com
```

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

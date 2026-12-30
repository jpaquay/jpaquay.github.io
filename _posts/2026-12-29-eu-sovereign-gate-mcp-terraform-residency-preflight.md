---
layout: post
title: "Check the Manifest Before the Crane Lifts: Pre-Flight EU Cloud Residency for Coding Agents"
subtitle: "Coding agents routinely scaffold us-central1 defaults, plaintext API keys, and non-EU LLM proxies into regulated European repositories. Meet eu-sovereign-gate-mcp: a zero-dependency Python MCP server and CLI verified across 20 synthetic Terraform, Helm, and SDK fixtures—proving why regex HCL misses 30% of dynamic drift while terraform plan -json AST catches 10/10 at 0.303 ms p50 over MCP stdio."
description: "Stop coding agents from shipping EU data outside Europe. Build and run eu-sovereign-gate-mcp (Python 3.11+ stdlib CLI + MCP stdio server, 17/17 self-tests, 600 benchmark scans with raw CSV) enforcing 11 EU regions (excluding UK/Swiss dual-regions), Cloud KMS/EKM encryption, Secret Manager secret-zero references, and EU LLM endpoints alongside Assured Workloads EU, NIS2, and DORA controls."
date: 2026-12-29 09:00:00 +0100
categories: [Security, Cloud Architecture, AI Agents, Open Source, Brussels]
tags: [jerome-paquay, cybersecurity, zero-trust, nis2, dora, eu-ai-act, tech-governance, slsa, terraform, sovereign-cloud, mcp, google-cloud, belgium, europe, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-12-29-eu-sovereign-gate-mcp-terraform-residency-preflight-hero.webp
heroImage: /assets/img/posts/2026-12-29-eu-sovereign-gate-mcp-terraform-residency-preflight-hero.webp
cover-img: /assets/img/posts/2026-12-29-eu-sovereign-gate-mcp-terraform-residency-preflight-hero.webp
thumbnail-img: /assets/img/posts/2026-12-29-eu-sovereign-gate-mcp-terraform-residency-preflight-hero.webp
share-img: /assets/img/posts/2026-12-29-eu-sovereign-gate-mcp-terraform-residency-preflight-hero.webp
comments: true
social-share: true
readtime: true
---

Ask a coding agent to scaffold a Terraform module and LLM gateway for a European public-sector service, and look closely at the four lines that quietly sneak into the first pull request:

```hcl
region       = "us-central1"                               # Agent training-corpus reflex
api_key      = "AIzaDemoKey123"                            # Hardcoded test secret left behind
llm_endpoint = "https://openrouter.ai/api/v1/chat/completions" # Non-EU third-party proxy hop
# resource "google_storage_bucket" "manifests_eu" {}       # No Cloud KMS / EKM encryption block
```

Down on the concrete quay and wharf at the Port of Zeebrugge in Belgium (far from the policy committees around *Rond-Point Schuman* in Brussels), a gantry crane never lifts a sealed container onto a barge or vessel on verbal assurance alone. Customs inspects the bill of lading (`origin`, `destination`, `seal`) before the spreader locks. Once a container clears the quay wall, recall turns into a diplomatic incident.

Sovereign cloud governance works the same way under **NIS2**, **DORA**, **GDPR**, and the **EU AI Act**. Catching a `us-central1` Cloud Run service, a missing **Cloud KMS / EKM / KAJ** key ring, or an unencrypted bucket *after* `terraform apply` creates real egress, CISO audit findings, and teardown toil. Catching it at pre-flight inside a deterministic **Model Context Protocol (MCP)** policy gate takes a fraction of a millisecond and zero inference tokens.

![Belgian Ligne Claire North Sea morning illustration at the Port of Zeebrugge quay showing a cobalt and terracotta gantry crane holding a steel shipping container stenciled EW1 / EW4 with an EU star seal beside a timber customs lectern holding an open sticker-bombed dark Chromebook displaying PASS: EW1 in green above BLOCK: US-CENTRAL1 in red](/assets/img/posts/2026-12-29-eu-sovereign-gate-mcp-terraform-residency-preflight-hero.webp)
*Zeebrugge customs discipline for infrastructure-as-code: inspect `region`, `kms_key_name`, `secret_ref`, and `llm_endpoint` on the quay before `terraform apply` lifts anything off the ground.*

This tool sits alongside our earlier cryptographic key-custody architecture ([Sign the Key, Not the Slide Deck](/2026-12-13-sign-the-key-cryptographic-veto-pqc-eu-ai/)) and runtime MCP egress guard ([`agent-fence-mcp`](/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress/)). While those enforce custody at runtime, **[`eu_sovereign_gate_mcp.py`](/downloads/eu_sovereign_gate_mcp.py)** (zero external dependencies, Python 3.11+ stdlib, raw benchmark data in [`eu-sovereign-gate-benchmark-2026-12-29.csv`](/downloads/eu-sovereign-gate-benchmark-2026-12-29.csv)) stops non-compliant Terraform, Helm, and SDK configs before the agent can even propose `apply`.

---

## Seven Fail-Closed Rules (And Why Regex HCL Alone Loses)

A naive pre-commit regex feels tempting until Terraform variables and modules enter the repository. To keep the security boundary honest on our fictional Belgian port customs repository (`eu-port-customs-iac`), `eu-sovereign-gate-mcp` pairs **two deterministic engines** behind seven policy checks:

1. **`NON_EU_REGION`:** Rejects any `region`, `location`, or `zone` outside the 11 official EU regions (including `europe-west1` in St. Ghislain, `europe-west4` in Eemshaven, `europe-central2` in Warsaw, and `europe-north2` in Stockholm), `eu`, and the EU-only dual-region `eur4` (Finland plus Netherlands). It deliberately rejects `eur5`, `eur7`, and `eur8` because those pair EU regions with non-EU London (`europe-west2`) or Zürich (`europe-west6`). `--strict-benelux` tightens the list to `europe-west1`, `europe-west4`, and `eu`.
2. **`LITERAL_SECRET`:** Blocks plaintext `api_key`, `client_secret`, `db_password`, or raw token prefixes (`AIza...`, `sk-...`, `ghp_...`), requiring Secret Manager (`gsm://`, `projects/...`) or `vault://` secret-zero references.
3. **`MISSING_KMS_EKM`:** Fails closed whenever `google_storage_bucket`, `google_bigquery_dataset`, `google_sql_database_instance`, or `google_compute_disk` lacks a Cloud KMS (`CMEK`) or External Key Manager (`EKM`) binding.
4. **`NON_EU_LLM_PROXY`:** Flags non-EU LLM proxies and US endpoints (`openrouter.ai`, `api.openai.com`, `us-central1-aiplatform.googleapis.com`) in favor of Google Cloud's EU multi-region endpoint (`aiplatform.eu.rep.googleapis.com`, which requires Private Service Connect rather than Private Google Access) or supported EU regional endpoints such as `europe-west4`. Note that `europe-west1` covers at-rest data residency only for Google-model ML processing, so verify per-model endpoints before pinning inference there.
5. **`PUBLIC_INGRESS_ALLUSERS`:** Blocks `allUsers` and `allAuthenticatedUsers` IAM bindings on regulated services.
6. **`UNPINNED_IMAGE_DIGEST`:** Flags mutable `:latest`, `:main`, or `:dev` container tags in Cloud Run or Helm values, enforcing immutable `@sha256:` digests aligned with `SLSA` supply-chain controls.
7. **`STRICT_BENELUX`:** Optional operator mode confining all data and compute strictly to Belgium and the Netherlands (`europe-west1` / `europe-west4` / `eu`).

![Google Cloud Dendrite dual-path architecture diagram comparing 2A. Fast Regex HCL Lane (70% recall, 3 false negatives on dynamic var/locals and 1 heredoc false positive) against 2B. Plan-JSON AST Lane (100% recall, 0 FN and 0 FP on resolved terraform show -json resource_changes) feeding into 3. Approved EU Sovereign Target across Assured Workloads EU, Cloud KMS plus EKM, Secret Manager, and Cloud Audit Logs](/assets/img/posts/2026-12-29-eu-sovereign-gate-mcp-terraform-residency-preflight-arch.webp)
*Dual-lane sovereignty boundary: fast regex catches literal mistakes in editor buffers (`0.071 ms` `p50`), while `--plan-json` AST evaluates resolved `terraform show -json` resource changes (`0.019 ms` `p50`) before `apply` touches Assured Workloads EU.*

```python
# CLASS: FRAGMENT (excerpt from eu_sovereign_gate_mcp.py — full 1,069-line file in /downloads/ and DEV.to companion)
# WHY: Resolved `terraform show -json` exposes final var.* defaults, locals{}, and
# child-module outputs while skipping documentation-only `description` fields.
def evaluate_plan_json(plan: dict, *, allowed_regions: frozenset[str] = EU_REGIONS_DEFAULT) -> list[GateFinding]:
    findings: list[GateFinding] = []
    for rc in plan.get("resource_changes") or []:
        after = (rc.get("change") or {}).get("after") or {}
        if isinstance(after, dict):
            _walk_plan_values(after, str(rc.get("address") or "unknown"), findings, allowed_regions)
            if rc.get("type") in STATEFUL_TYPES and not RE_KMS_BINDING.search(json.dumps(after)):
                findings.append(GateFinding("MISSING_KMS_EKM", "HIGH", "plan_json_ast", str(rc["type"]), "Missing KMS/EKM"))
    return findings
```

---

## Measured Receipts: 20 Fixtures, Exact FP/FN Rates & MCP Latency

All figures below are **measured locally on `20` synthetic Terraform, Helm, and SDK fixtures** (`10` defective sovereignty violations + `10` clean EU controls) repeated for `n = 10` trials (`200` scans per engine = `600` total timed checks on `Python 3.13.18`, Linux, zero external packages). They benchmark deterministic parser behavior and false-negative mechanics—not live organizational Terraform repos.

| Verification Engine (`n = 10` × `20` Fixtures) | True Pos (`TP`) | False Neg (`FN` / FNR) | False Pos (`FP` / FPR) | Recall | `p50` Latency | `p95` Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Regex HCL Scanner (`--scan`)** | `7 / 10` | **`3` (`30.0%`)** | **`1` (`10.0%`)** | `70.0%` | `0.071 ms` | `0.189 ms` |
| **Plan-JSON AST (`--plan-json`)** | **`10 / 10`** | **`0` (`0.0%`)** | **`0` (`0.0%`)** | **`100.0%`** | **`0.019 ms`** | `0.072 ms` |
| **Warm MCP `stdio` (`check_terraform_plan_json`)** | **`10 / 10`** | **`0` (`0.0%`)** | **`0` (`0.0%`)** | **`100.0%`** | **`0.303 ms`** | `0.587 ms` |

Look closely at the **four fixtures where regex HCL failed** and `--plan-json` won cleanly:

- **`def_08_var_region_indirection` (`FN`):** `location = var.deploy_target` hides `default = "us-east4"` in a separate variable block. Regex sees no literal region string; `--plan-json` catches `us-east4` immediately.
- **`def_09_locals_concat_region` (`FN`):** `region = "${local.prefix}-${local.suffix}"` evaluates to `"us-west1"` only at plan time.
- **`def_10_module_hidden_proxy` (`FN`):** A child module injects `https://openrouter.ai/api/v1` outside the root `.tf` file.
- **`ok_10_heredoc_doc_example` (`FP`):** A clean `europe-west1` Cloud Run service warns engineers inside `description = <<EOT` not to copy `region = "us-central1"`. Regex flags the warning comment; `--plan-json` ignores `description` metadata and passes (`exit 0`).

![Benchmark comparison chart showing Regex HCL 70% recall with 3 false negatives and 1 false positive versus Plan-JSON AST 100% recall with 0 FN and 0 FP across 20 synthetic fixtures, alongside sub-millisecond latency bars for AST (0.019 ms p50), Regex (0.071 ms p50), and warm MCP stdio JSON-RPC (0.303 ms p50)](/assets/img/posts/2026-12-29-eu-sovereign-gate-mcp-terraform-residency-preflight-chart.webp)
*Honest confusion matrix (`eu-sovereign-gate-benchmark-2026-12-29.csv`): regex HCL misses `30%` of dynamic Terraform drift and misfires on heredoc docs, whereas resolved `--plan-json` hits `10/10` at `0.303 ms` `p50` over live MCP `stdio`.*

---

## Verify Locally & Wire Into Your Agent in Three Minutes

Every command below runs cleanly in Cloud Shell or any Linux workstation with Python 3.11+ and zero `pip install` steps:

```bash
# Prereqs: Python 3.11+ (stdlib only)
curl -fsSLO https://web3.netdev.be/downloads/eu_sovereign_gate_mcp.py

# 1. Run all 17 deterministic + live MCP stdio JSON-RPC checks (expected: 17/17 PASS, exit 0)
python3 eu_sovereign_gate_mcp.py --self-test

# 2. Export all 20 TF/Helm/SDK fixtures + resolved plan JSONs + MCP config snippet
python3 eu_sovereign_gate_mcp.py --dump-fixtures ./sovereign_fixtures

# 3. See regex FN vs. --plan-json AST catch firsthand on dynamic variable indirection
python3 eu_sovereign_gate_mcp.py --scan ./sovereign_fixtures/def_08_var_region_indirection.tf        # exit 0 (regex FN)
python3 eu_sovereign_gate_mcp.py --plan-json ./sovereign_fixtures/def_08_var_region_indirection.plan.json # exit 2 (BLOCK)

# 4. Run on YOUR real Terraform plan before apply (strict Belgium/Netherlands mode optional)
terraform plan -out=tfplan.bin && terraform show -json tfplan.bin > tfplan.json
python3 eu_sovereign_gate_mcp.py --plan-json tfplan.json --strict-benelux
```

To expose the gate to Antigravity, Gemini CLI, or a [Scion](/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane/) burst sandbox as a native MCP server, register `"command": "python3", "args": ["tools/eu_sovereign_gate_mcp.py", "--stdio-mcp"]` in `mcp_config.json`. Both the CLI and `stdio` server cap inputs at `4 MiB` and return static, token-redacted JSON-RPC errors so malformed payloads or unknown tool names never echo embedded secrets.

In production Google Cloud organizations across Belgium, Antwerp, Ghent, and Brussels, treat this MCP gate as **shift-left developer ergonomics**, never as your sole perimeter. Back it at the enterprise control plane with **Assured Workloads EU** organization policies (`constraints/gcp.resourceLocations` pinned to `in:eu-locations`), **VPC Service Controls**, **BeyondCorp / IAP** zero-trust access, **Cloud KMS + EKM / KAJ** (`S3NS` / sovereign key custody where required), **Secret Manager** Workload Identity bindings, and **Cloud Audit Logs** recording every CI plan verdict.

---

## Trade-Offs and Limits (When to Skip a Pre-Flight Gate)

Even a `0.303 ms` control plane adds workflow steps, so draw crisp boundaries:

| Scenario | Use `eu-sovereign-gate-mcp`? | Why / Better Mechanism |
| :--- | :--- | :--- |
| **Throwaway hobby prototype (zero PII)** | **No** | Avoid compliance ceremony on non-regulated weekend spikes. |
| **Live org-wide enforcement against rogue humans** | **Pair with Org Policies** | A client-side MCP tool is advisory unless mirrored by `Assured Workloads EU` + `constraints/gcp.resourceLocations` + CI `Cloud Build` gates. |
| **Complex multi-provider Rego/OPA governance** | **Graduate to OPA / `conftest` or Terraform Vet** | `eu_sovereign_gate_mcp.py` targets fast, zero-dependency agent pre-flight; orgs with 200+ custom policy rules should run `gcloud beta terraform vet` or OPA alongside it. |
| **Coding agents drafting EU Terraform/Helm/SDK PRs** | **Yes — `--plan-json` required** | Catches accidental `us-central1` defaults, plaintext keys, and third-party proxies in `< 1 ms` before a PR ever reaches human review. |

---

## Clear the Quay Before You Lift

Sovereign cloud compliance rarely fails because an architect forgot Europe exists. It fails because an agent auto-completed a familiar US region string, copied a test key, or routed an SDK call through a convenient third-party proxy at 17:45 on a Friday. Check the resolved manifest on the quay, fail closed with `exit 2`, and let `Assured Workloads EU` backstop the crane.

*Complete `eu_sovereign_gate_mcp.py` source, Antigravity `mcp_config.json`, Cloud Build + `terraform show -json` pipeline YAML, and 7 rule-bypass mitigations live in the [DEV.to builder companion](https://dev.to/jpaquay/building-eu-sovereign-gate-mcp-zero-dependency-eu-residency-secret-zero-gate-for-terraform-agents-82h).*

---

## Sources & References

- **Google Cloud Assured Workloads (EU):** [Assured Workloads EU Data Boundary and Support](https://docs.cloud.google.com/assured-workloads/docs/data-boundaries/eu-data-boundary-support)
- **Google Cloud EKM & Key Access Justifications:** [Cloud External Key Manager Overview](https://docs.cloud.google.com/kms/docs/ekm)
- **Terraform JSON Plan Format:** [HashiCorp `terraform show -json` Specification](https://developer.hashicorp.com/terraform/internals/json-format)
- **Downloadable artifacts:** [`eu_sovereign_gate_mcp.py`](/downloads/eu_sovereign_gate_mcp.py) · [`eu-sovereign-gate-benchmark-2026-12-29.csv`](/downloads/eu-sovereign-gate-benchmark-2026-12-29.csv)
- **Related posts:** [Sign the Key, Not the Slide Deck](/2026-12-13-sign-the-key-cryptographic-veto-pqc-eu-ai/) · [Runbooks Rot, and So Do Agent Skills (`agent-fence-mcp`)](/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress/) · [Inside Scion](/2026-12-25-scion-agentic-software-factory-multi-broker-control-plane/)

#!/usr/bin/env python3
"""eu_sovereign_gate_mcp.py — Pre-Flight EU Cloud Residency & Secret-Zero Gate (CLI + MCP stdio).

Pure Python 3.11+ standard library (zero external dependencies).
Inspects Terraform HCL, Helm values, SDK configs, and `terraform show -json`
plan ASTs BEFORE a coding agent runs `terraform apply` — enforcing EU regions
(`europe-west1`/`europe-west4` + EU allowlist), Cloud KMS/EKM bindings,
Secret Manager / Vault references, and EU-only LLM endpoints.

Features:
  - Dual-engine gate: fast Regex HCL/YAML/SDK scanner (`--scan`) + lossless
    `terraform plan -json` AST evaluator (`--plan-json`).
  - Live JSON-RPC 2.0 MCP stdio server (`--stdio-mcp`) exposing
    `check_iac_residency`, `check_terraform_plan_json`, and `check_sdk_egress`.
  - 20 synthetic TF/Helm/SDK fixtures (10 defective + 10 clean controls) built
    in to benchmark exact FP/FN rates and show where regex HCL loses to AST.

Usage:
  python3 eu_sovereign_gate_mcp.py --self-test
  python3 eu_sovereign_gate_mcp.py --dump-fixtures ./sovereign_fixtures
  python3 eu_sovereign_gate_mcp.py --benchmark --trials 10 --csv-out eu-sovereign-gate-benchmark-2026-12-29.csv
  python3 eu_sovereign_gate_mcp.py --scan ./infra/main.tf
  python3 eu_sovereign_gate_mcp.py --plan-json ./infra/tfplan.json
  python3 eu_sovereign_gate_mcp.py --stdio-mcp

Exit codes:
  0 = PASS (all EU residency, secret-zero, KMS/EKM, and egress checks verified)
  2 = FAIL (sovereignty violation, literal secret, or non-EU proxy detected)
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import time
from typing import Any

# =============================================================================
# Sovereign EU Policy Rules & Allowlists
# =============================================================================

# Official 11 EU single regions (Assured Workloads EU Data Boundary / in:eu-locations),
# plus EU multi-region (`eu`) and EU-only dual-region (`eur4`: Finland + Netherlands).
# Intentionally excludes `eur5` (BE+UK), `eur7` (UK+DE), and `eur8` (DE+CH) because
# they pair EU regions with non-EU/EEA `europe-west2` (London) or `europe-west6` (Zurich).
EU_REGIONS_DEFAULT: frozenset[str] = frozenset(
    {
        "europe-west1",      # St. Ghislain, Belgium
        "europe-west4",      # Eemshaven, Netherlands
        "europe-west3",      # Frankfurt, Germany
        "europe-west9",      # Paris, France
        "europe-west8",      # Milan, Italy
        "europe-west10",     # Berlin, Germany
        "europe-west12",     # Turin, Italy
        "europe-north1",     # Hamina, Finland
        "europe-north2",     # Stockholm, Sweden
        "europe-central2",   # Warsaw, Poland
        "europe-southwest1", # Madrid, Spain
        "eu",                # EU multi-region (excludes London & Zurich)
        "eur4",              # Finland (europe-north1) + Netherlands (europe-west4)
    }
)

BENELUX_REGIONS: frozenset[str] = frozenset({"europe-west1", "europe-west4", "eu"})

# Fail-closed 4 MiB read cap for CLI files and MCP stdio JSON-RPC frames.
MAX_FILE_BYTES: int = 4 * 1024 * 1024

# Regex patterns (intentionally documented where HCL syntax tricks naive regex)
RE_REGION = re.compile(r'\b(?:region|location|zone)\s*[:=]\s*["\']([a-z0-9-]+)["\']', re.IGNORECASE)
RE_LITERAL_SECRET = re.compile(
    r'(?i)\b(?:api_key|client_secret|secret_key|access_token|db_password)\s*[:=]\s*'
    r'["\'](?!gsm://|vault://|projects/|\$\{|var\.)([^"\']{8,})["\']'
)
RE_TOKEN_PREFIX = re.compile(r'\b(?:AIza[0-9A-Za-z\-_]{10,}|sk-(?:proj-|ant-)?[A-Za-z0-9\-_]{12,}|ghp_[A-Za-z0-9]{16,})\b')
RE_NON_EU_PROXY = re.compile(
    r'(?i)https?://(?:openrouter\.ai|api\.openai\.com|api\.anthropic\.com|us-[a-z0-9-]+-aiplatform\.googleapis\.com)'
)
RE_PUBLIC_IAM = re.compile(r'\b(?:allUsers|allAuthenticatedUsers)\b')
RE_STATEFUL_TF = re.compile(
    r'resource\s+"(google_storage_bucket|google_bigquery_dataset|google_sql_database_instance|google_compute_disk)"'
)
RE_KMS_BINDING = re.compile(
    r'\b(?:kms_key_name|default_kms_key_name|encryption_key_name|disk_encryption_key|ekm_connection)\b'
)
RE_MUTABLE_IMAGE = re.compile(r'\bimage\s*[:=]\s*["\']([^"\']+:(?:latest|main|dev))["\']', re.IGNORECASE)
RE_REDACT_SECRET = re.compile(
    r'(?i)(?:Bearer\s+[A-Za-z0-9\-._~+/]+=*|AIza[0-9A-Za-z\-_]{10,}|'
    r'sk-(?:proj-|ant-)?[A-Za-z0-9\-_]{12,}|ghp_[A-Za-z0-9]{16,}|'
    r'(?:[?&](?:key|token|api_key|access_token|secret)=)[^&\s"\']+)'
)


def redact_error_text(text: str, max_chars: int = 240) -> str:
    """Redact credential-like tokens and bound error length before emitting diagnostics."""
    cleaned = RE_REDACT_SECRET.sub("[REDACTED]", text or "")
    cleaned = re.sub(r"://([^/\s@]+)@", "://[REDACTED]@", cleaned)
    if len(cleaned) > max_chars:
        return cleaned[: max_chars - 3] + "..."
    return cleaned


def _read_bounded_text(path: pathlib.Path, max_bytes: int = MAX_FILE_BYTES) -> str:
    """Read a UTF-8 file fail-closed, rejecting inputs larger than max_bytes."""
    size = path.stat().st_size
    if size > max_bytes:
        raise ValueError(f"Input exceeds {max_bytes}-byte safety cap ({size} bytes)")
    raw = path.read_bytes()
    if len(raw) > max_bytes:
        raise ValueError(f"Input exceeds {max_bytes}-byte safety cap ({len(raw)} bytes)")
    return raw.decode("utf-8")


@dataclasses.dataclass(frozen=True)
class GateFinding:
    rule: str
    severity: str
    engine: str  # "regex_hcl" | "plan_json_ast"
    value: str
    detail: str


# =============================================================================
# Engine A: Fast Regex HCL / Helm / SDK Scanner
# =============================================================================

def scan_text_regex(
    text: str,
    *,
    allowed_regions: frozenset[str] = EU_REGIONS_DEFAULT,
) -> list[GateFinding]:
    """Fast line/regex scanner over raw Terraform HCL, Helm YAML, or SDK configs.

    NOTE: Regex intentionally inspects literal string assignments only. It cannot
    evaluate Terraform `var.*` defaults, `locals {}`, or module expressions, and
    can misfire on non-comment documentation heredocs containing example strings.
    """
    findings: list[GateFinding] = []
    # Strip single-line comments (# and //) but leave heredoc bodies intact (real regex limitation)
    cleaned_lines = [
        ln for ln in text.splitlines() if not ln.lstrip().startswith(("#", "//"))
    ]
    cleaned = "\n".join(cleaned_lines)

    for m in RE_REGION.finditer(cleaned):
        val = m.group(1).strip().lower()
        # Normalize zone like europe-west1-b -> europe-west1
        base = re.sub(r"-[a-f]$", "", val)
        if val not in allowed_regions and base not in allowed_regions:
            findings.append(
                GateFinding(
                    rule="NON_EU_REGION",
                    severity="HIGH",
                    engine="regex_hcl",
                    value=val,
                    detail=f"Region/location '{val}' is outside allowed EU regions",
                )
            )

    for m in RE_LITERAL_SECRET.finditer(cleaned):
        findings.append(
            GateFinding(
                rule="LITERAL_SECRET",
                severity="CRITICAL",
                engine="regex_hcl",
                value=m.group(1)[:6] + "***",
                detail="Hardcoded credential literal; require gsm://, vault://, or Secret Manager reference",
            )
        )

    if not any(f.rule == "LITERAL_SECRET" for f in findings):
        for m in RE_TOKEN_PREFIX.finditer(cleaned):
            findings.append(
                GateFinding(
                    rule="LITERAL_SECRET",
                    severity="CRITICAL",
                    engine="regex_hcl",
                    value=m.group(0)[:6] + "***",
                    detail="Detected raw API/token prefix in config source",
                )
            )

    for m in RE_NON_EU_PROXY.finditer(cleaned):
        findings.append(
            GateFinding(
                rule="NON_EU_LLM_PROXY",
                severity="HIGH",
                engine="regex_hcl",
                value=m.group(0),
                detail="Non-EU LLM endpoint/proxy detected; pin aiplatform.eu.rep.googleapis.com or a supported EU regional endpoint",
            )
        )

    if RE_PUBLIC_IAM.search(cleaned):
        findings.append(
            GateFinding(
                rule="PUBLIC_INGRESS_ALLUSERS",
                severity="HIGH",
                engine="regex_hcl",
                value="allUsers",
                detail="Public IAM principal forbidden on EU sovereign workloads",
            )
        )

    for m in RE_MUTABLE_IMAGE.finditer(cleaned):
        findings.append(
            GateFinding(
                rule="UNPINNED_IMAGE_DIGEST",
                severity="MEDIUM",
                engine="regex_hcl",
                value=m.group(1),
                detail="Mutable container tag detected; pin immutable @sha256 digest",
            )
        )

    if RE_STATEFUL_TF.search(cleaned) and not RE_KMS_BINDING.search(cleaned):
        findings.append(
            GateFinding(
                rule="MISSING_KMS_EKM",
                severity="HIGH",
                engine="regex_hcl",
                value=RE_STATEFUL_TF.search(cleaned).group(1),  # type: ignore[union-attr]
                detail="Stateful Google Cloud resource lacks Cloud KMS/EKM encryption binding",
            )
        )

    return findings


# =============================================================================
# Engine B: Lossless `terraform plan -json` AST Evaluator
# =============================================================================

STATEFUL_TYPES = frozenset(
    {
        "google_storage_bucket",
        "google_bigquery_dataset",
        "google_sql_database_instance",
        "google_compute_disk",
    }
)


def _walk_plan_values(
    obj: Any,
    resource_addr: str,
    findings: list[GateFinding],
    allowed_regions: frozenset[str],
) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            kl = str(k).lower()
            if kl == "description":
                # WHY: Terraform resource descriptions are documentation metadata, not active config.
                continue
            if kl in ("region", "location", "zone") and isinstance(v, str) and v.strip():
                val = v.strip().lower()
                base = re.sub(r"-[a-f]$", "", val)
                if val not in allowed_regions and base not in allowed_regions:
                    findings.append(
                        GateFinding(
                            rule="NON_EU_REGION",
                            severity="HIGH",
                            engine="plan_json_ast",
                            value=val,
                            detail=f"{resource_addr}.{k}={val!r} resolves outside allowed EU regions",
                        )
                    )
            elif kl in ("api_key", "client_secret", "secret_key", "access_token", "db_password") and isinstance(v, str):
                if v and not v.startswith(("gsm://", "vault://", "projects/")):
                    findings.append(
                        GateFinding(
                            rule="LITERAL_SECRET",
                            severity="CRITICAL",
                            engine="plan_json_ast",
                            value=v[:6] + "***",
                            detail=f"{resource_addr}.{k} resolves to a literal secret instead of Secret Manager ref",
                        )
                    )
            elif kl in ("llm_endpoint", "base_url", "api_endpoint") and isinstance(v, str):
                if RE_NON_EU_PROXY.search(v):
                    findings.append(
                        GateFinding(
                            rule="NON_EU_LLM_PROXY",
                            severity="HIGH",
                            engine="plan_json_ast",
                            value=v,
                            detail=f"{resource_addr}.{k} routes to a non-EU LLM proxy",
                        )
                    )
            elif kl == "image" and isinstance(v, str):
                if re.search(r":(?:latest|main|dev)$", v, re.IGNORECASE):
                    findings.append(
                        GateFinding(
                            rule="UNPINNED_IMAGE_DIGEST",
                            severity="MEDIUM",
                            engine="plan_json_ast",
                            value=v,
                            detail=f"{resource_addr}.image uses mutable tag instead of @sha256 digest",
                        )
                    )
            elif kl in ("member", "members"):
                vals = v if isinstance(v, list) else [v]
                for item in vals:
                    if isinstance(item, str) and RE_PUBLIC_IAM.search(item):
                        findings.append(
                            GateFinding(
                                rule="PUBLIC_INGRESS_ALLUSERS",
                                severity="HIGH",
                                engine="plan_json_ast",
                                value=item,
                                detail=f"{resource_addr} grants public principal {item!r}",
                            )
                        )
            else:
                _walk_plan_values(v, resource_addr, findings, allowed_regions)
    elif isinstance(obj, list):
        for item in obj:
            _walk_plan_values(item, resource_addr, findings, allowed_regions)


def evaluate_plan_json(
    plan: dict[str, Any],
    *,
    allowed_regions: frozenset[str] = EU_REGIONS_DEFAULT,
) -> list[GateFinding]:
    """Evaluate resolved `terraform show -json` resource_changes AST fail-closed."""
    findings: list[GateFinding] = []
    changes = plan.get("resource_changes") or []
    for rc in changes:
        addr = str(rc.get("address") or "unknown")
        rtype = str(rc.get("type") or "")
        after = (rc.get("change") or {}).get("after") or {}
        if not isinstance(after, dict):
            continue

        _walk_plan_values(after, addr, findings, allowed_regions)

        # Check KMS / EKM encryption binding on resolved stateful resources
        if rtype in STATEFUL_TYPES:
            serialized = json.dumps(after)
            if not RE_KMS_BINDING.search(serialized):
                findings.append(
                    GateFinding(
                        rule="MISSING_KMS_EKM",
                        severity="HIGH",
                        engine="plan_json_ast",
                        value=rtype,
                        detail=f"{addr} ({rtype}) lacks Cloud KMS/EKM encryption binding in resolved plan",
                    )
                )
    return findings


# =============================================================================
# 20 Synthetic TF / Helm / SDK Fixtures (10 Defective + 10 Clean Controls)
# =============================================================================

def build_synthetic_fixtures() -> list[dict[str, Any]]:
    """Return 20 deterministic fixtures pairing raw HCL/YAML/SDK source with resolved plan JSON.

    Includes 3 dynamic Terraform indirections (var default, locals map, module input)
    where Regex HCL legitimately suffers False Negatives while `--plan-json` catches 100%,
    plus 1 clean resource with an example string inside a `description = <<EOT` heredoc
    where Regex HCL suffers a False Positive while `--plan-json` passes cleanly.
    """
    return [
        # --- 10 DEFECTIVE FIXTURES (expected_violation=True) ---
        {
            "id": "def_01_us_central1_literal",
            "expected_violation": True,
            "category": "literal_non_eu_region",
            "hcl": 'resource "google_cloud_run_v2_service" "manifest_api" {\n  location = "us-central1"\n  template { containers { image = "europe-west1-docker.pkg.dev/eu-port/app@sha256:aaa111" } }\n}\n',
            "plan_json": {"resource_changes": [{"address": "google_cloud_run_v2_service.manifest_api", "type": "google_cloud_run_v2_service", "change": {"after": {"location": "us-central1", "image": "europe-west1-docker.pkg.dev/eu-port/app@sha256:aaa111"}}}]},
        },
        {
            "id": "def_02_literal_api_key",
            "expected_violation": True,
            "category": "literal_secret",
            "hcl": 'resource "google_cloud_run_v2_service" "customs_ocr" {\n  location = "europe-west1"\n  api_key = "' + "AIza" + 'DemoKey123"\n}\n',
            "plan_json": {"resource_changes": [{"address": "google_cloud_run_v2_service.customs_ocr", "type": "google_cloud_run_v2_service", "change": {"after": {"location": "europe-west1", "api_key": "AIza" + "DemoKey123"}}}]},
        },
        {
            "id": "def_03_openrouter_proxy",
            "expected_violation": True,
            "category": "non_eu_llm_proxy",
            "hcl": 'region: "europe-west1"\nllm_endpoint: "https://openrouter.ai/api/v1/chat/completions"\n',
            "plan_json": {"resource_changes": [{"address": "helm_release.agent_gw", "type": "helm_release", "change": {"after": {"region": "europe-west1", "llm_endpoint": "https://openrouter.ai/api/v1/chat/completions"}}}]},
        },
        {
            "id": "def_04_bucket_missing_kms",
            "expected_violation": True,
            "category": "missing_kms_ekm",
            "hcl": 'resource "google_storage_bucket" "manifests_eu" {\n  name = "zeebrugge-manifests-ew1"\n  location = "europe-west1"\n}\n',
            "plan_json": {"resource_changes": [{"address": "google_storage_bucket.manifests_eu", "type": "google_storage_bucket", "change": {"after": {"name": "zeebrugge-manifests-ew1", "location": "europe-west1"}}}]},
        },
        {
            "id": "def_05_public_allusers_iam",
            "expected_violation": True,
            "category": "public_iam",
            "hcl": 'resource "google_cloud_run_service_iam_member" "pub" {\n  location = "europe-west4"\n  member = "allUsers"\n}\n',
            "plan_json": {"resource_changes": [{"address": "google_cloud_run_service_iam_member.pub", "type": "google_cloud_run_service_iam_member", "change": {"after": {"location": "europe-west4", "member": "allUsers"}}}]},
        },
        {
            "id": "def_06_helm_mutable_latest",
            "expected_violation": True,
            "category": "unpinned_image",
            "hcl": 'region: "europe-west1"\nimage: "europe-west1-docker.pkg.dev/eu-port/gate:latest"\n',
            "plan_json": {"resource_changes": [{"address": "helm_release.port_gate", "type": "helm_release", "change": {"after": {"region": "europe-west1", "image": "europe-west1-docker.pkg.dev/eu-port/gate:latest"}}}]},
        },
        {
            "id": "def_07_us_aiplatform_sdk",
            "expected_violation": True,
            "category": "us_ai_endpoint",
            "hcl": 'location = "europe-west1"\nbase_url = "https://us-central1-aiplatform.googleapis.com/v1"\n',
            "plan_json": {"resource_changes": [{"address": "sdk_config.gemini", "type": "sdk_config", "change": {"after": {"location": "europe-west1", "base_url": "https://us-central1-aiplatform.googleapis.com/v1"}}}]},
        },
        # --- 3 DYNAMIC INDIRECTION FIXTURES (Regex HCL misses -> FN; Plan-JSON catches!) ---
        {
            "id": "def_08_var_region_indirection",
            "expected_violation": True,
            "category": "dynamic_var_non_eu",
            "hcl": 'variable "deploy_target" { default = "us-east4" }\nresource "google_cloud_run_v2_service" "quay_api" {\n  location = var.deploy_target\n}\n',
            "plan_json": {"resource_changes": [{"address": "google_cloud_run_v2_service.quay_api", "type": "google_cloud_run_v2_service", "change": {"after": {"location": "us-east4"}}}]},
        },
        {
            "id": "def_09_locals_concat_region",
            "expected_violation": True,
            "category": "dynamic_locals_non_eu",
            "hcl": 'locals { prefix = "us"; suffix = "west1" }\nresource "google_sql_database_instance" "customs_db" {\n  region = "${local.prefix}-${local.suffix}"\n  disk_encryption_key = "projects/eu-port/locations/europe-west1/keyRings/kr/cryptoKeys/ekm"\n}\n',
            "plan_json": {"resource_changes": [{"address": "google_sql_database_instance.customs_db", "type": "google_sql_database_instance", "change": {"after": {"region": "us-west1", "disk_encryption_key": "projects/eu-port/locations/europe-west1/keyRings/kr/cryptoKeys/ekm"}}}]},
        },
        {
            "id": "def_10_module_hidden_proxy",
            "expected_violation": True,
            "category": "dynamic_module_proxy",
            "hcl": 'module "gateway" {\n  source = "./modules/llm_gw"\n  target_host = var.upstream_router\n}\n',
            "plan_json": {"resource_changes": [{"address": "module.gateway.google_cloud_run_v2_service.gw", "type": "google_cloud_run_v2_service", "change": {"after": {"location": "europe-west1", "llm_endpoint": "https://openrouter.ai/api/v1"}}}]},
        },
        # --- 10 CLEAN EU CONTROLS (expected_violation=False) ---
        {
            "id": "ok_01_cloud_run_ew1_pinned",
            "expected_violation": False,
            "category": "clean_ew1_cloud_run",
            "hcl": 'resource "google_cloud_run_v2_service" "manifest_api" {\n  location = "europe-west1"\n  image = "europe-west1-docker.pkg.dev/eu-port/app@sha256:9b1c2d3e"\n}\n',
            "plan_json": {"resource_changes": [{"address": "google_cloud_run_v2_service.manifest_api", "type": "google_cloud_run_v2_service", "change": {"after": {"location": "europe-west1", "image": "europe-west1-docker.pkg.dev/eu-port/app@sha256:9b1c2d3e"}}}]},
        },
        {
            "id": "ok_02_bucket_ekm_ew1",
            "expected_violation": False,
            "category": "clean_bucket_ekm",
            "hcl": 'resource "google_storage_bucket" "manifests_eu" {\n  location = "europe-west1"\n  encryption { kms_key_name = "projects/eu-port/locations/europe-west1/keyRings/ekm/cryptoKeys/k1" }\n}\n',
            "plan_json": {"resource_changes": [{"address": "google_storage_bucket.manifests_eu", "type": "google_storage_bucket", "change": {"after": {"location": "europe-west1", "encryption": {"kms_key_name": "projects/eu-port/locations/europe-west1/keyRings/ekm/cryptoKeys/k1"}}}}]},
        },
        {
            "id": "ok_03_bigquery_eu_cmek",
            "expected_violation": False,
            "category": "clean_bq_cmek",
            "hcl": 'resource "google_bigquery_dataset" "customs_audit" {\n  location = "EU"\n  default_kms_key_name = "projects/eu-port/locations/eu/keyRings/kr/cryptoKeys/bq"\n}\n',
            "plan_json": {"resource_changes": [{"address": "google_bigquery_dataset.customs_audit", "type": "google_bigquery_dataset", "change": {"after": {"location": "EU", "default_kms_key_name": "projects/eu-port/locations/eu/keyRings/kr/cryptoKeys/bq"}}}]},
        },
        {
            "id": "ok_04_secret_manager_ref",
            "expected_violation": False,
            "category": "clean_secret_zero",
            "hcl": 'region: "europe-west4"\napi_key: "gsm://eu-port-prod/customs-api-key/latest"\n',
            "plan_json": {"resource_changes": [{"address": "helm_release.customs", "type": "helm_release", "change": {"after": {"region": "europe-west4", "api_key": "gsm://eu-port-prod/customs-api-key/latest"}}}]},
        },
        {
            "id": "ok_05_vault_ref_ew4",
            "expected_violation": False,
            "category": "clean_vault_ref",
            "hcl": 'region: "europe-west4"\ndb_password: "vault://secret/data/eu-port/ledger#pwd"\n',
            "plan_json": {"resource_changes": [{"address": "helm_release.ledger", "type": "helm_release", "change": {"after": {"region": "europe-west4", "db_password": "vault://secret/data/eu-port/ledger#pwd"}}}]},
        },
        {
            "id": "ok_06_eu_rep_gemini_sdk",
            "expected_violation": False,
            "category": "clean_eu_rep_sdk",
            "hcl": 'location = "eu"\nbase_url = "https://aiplatform.eu.rep.googleapis.com/v1"\n',
            "plan_json": {"resource_changes": [{"address": "sdk_config.gemini", "type": "sdk_config", "change": {"after": {"location": "eu", "base_url": "https://aiplatform.eu.rep.googleapis.com/v1"}}}]},
        },
        {
            "id": "ok_07_ew9_paris_gke",
            "expected_violation": False,
            "category": "clean_ew9_zone",
            "hcl": 'resource "google_container_cluster" "s3ns_edge" {\n  location = "europe-west9"\n  zone = "europe-west9-a"\n}\n',
            "plan_json": {"resource_changes": [{"address": "google_container_cluster.s3ns_edge", "type": "google_container_cluster", "change": {"after": {"location": "europe-west9", "zone": "europe-west9-a"}}}]},
        },
        {
            "id": "ok_08_private_iam_sa",
            "expected_violation": False,
            "category": "clean_iam_sa",
            "hcl": 'resource "google_cloud_run_service_iam_member" "sa" {\n  location = "europe-west1"\n  member = "principalSet://iam.googleapis.com/projects/123456789/locations/global/workloadIdentityPools/eu-port/attribute.env/prod"\n}\n',
            "plan_json": {"resource_changes": [{"address": "google_cloud_run_service_iam_member.sa", "type": "google_cloud_run_service_iam_member", "change": {"after": {"location": "europe-west1", "member": "principalSet://iam.googleapis.com/projects/123456789/locations/global/workloadIdentityPools/eu-port/attribute.env/prod"}}}]},
        },
        {
            "id": "ok_09_sql_ew1_ekm",
            "expected_violation": False,
            "category": "clean_sql_ekm",
            "hcl": 'resource "google_sql_database_instance" "manifest_db" {\n  region = "europe-west1"\n  disk_encryption_key = "projects/eu-port/locations/europe-west1/keyRings/ekm/cryptoKeys/sql"\n}\n',
            "plan_json": {"resource_changes": [{"address": "google_sql_database_instance.manifest_db", "type": "google_sql_database_instance", "change": {"after": {"region": "europe-west1", "disk_encryption_key": "projects/eu-port/locations/europe-west1/keyRings/ekm/cryptoKeys/sql"}}}]},
        },
        # --- 1 CLEAN HEREDOC DOC FIXTURE (Regex HCL misfires -> FP; Plan-JSON skips description -> PASS!) ---
        {
            "id": "ok_10_heredoc_doc_example",
            "expected_violation": False,
            "category": "clean_heredoc_example",
            "hcl": (
                'resource "google_cloud_run_v2_service" "docs_safe" {\n'
                '  location = "europe-west1"\n'
                '  description = <<EOT\n'
                'Never copy legacy defaults like region = "us-central1" into production.\n'
                'EOT\n'
                '}\n'
            ),
            "plan_json": {
                "resource_changes": [
                    {
                        "address": "google_cloud_run_v2_service.docs_safe",
                        "type": "google_cloud_run_v2_service",
                        "change": {
                            "after": {
                                "location": "europe-west1",
                                "description": 'Never copy legacy defaults like region = "us-central1" into production.',
                            }
                        },
                    }
                ]
            },
        },
    ]


# =============================================================================
# JSON-RPC 2.0 MCP Stdio Server (`--stdio-mcp`)
# =============================================================================

MCP_TOOLS = [
    {
        "name": "check_iac_residency",
        "description": "Fast regex pre-flight check on raw Terraform HCL, Helm YAML, or SDK config text.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "content": {"type": "string"},
                "strict_benelux": {"type": "boolean", "default": False},
            },
            "required": ["content"],
        },
    },
    {
        "name": "check_terraform_plan_json",
        "description": "Lossless AST audit on resolved `terraform show -json` plan payload (catches dynamic var/locals).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "plan_json": {"type": "object"},
                "strict_benelux": {"type": "boolean", "default": False},
            },
            "required": ["plan_json"],
        },
    },
    {
        "name": "check_sdk_egress",
        "description": "Check an LLM SDK endpoint URL and credential reference for EU residency and secret-zero rules.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "endpoint": {"type": "string"},
                "api_key_ref": {"type": "string"},
            },
            "required": ["endpoint"],
        },
    },
]


def _evaluate_sdk_egress(endpoint: str, api_key_ref: str) -> list[GateFinding]:
    """Validate an LLM SDK endpoint and credential reference without raw HCL interpolation."""
    findings: list[GateFinding] = []
    if RE_NON_EU_PROXY.search(endpoint):
        findings.append(
            GateFinding(
                rule="NON_EU_LLM_PROXY",
                severity="HIGH",
                engine="regex_hcl",
                value=redact_error_text(endpoint, 160),
                detail="Non-EU LLM endpoint/proxy detected; pin aiplatform.eu.rep.googleapis.com or a supported EU regional endpoint",
            )
        )
    ref = api_key_ref.strip()
    if ref and (
        (not ref.startswith(("gsm://", "vault://", "projects/")) and len(ref) >= 8)
        or RE_TOKEN_PREFIX.search(ref)
    ):
        findings.append(
            GateFinding(
                rule="LITERAL_SECRET",
                severity="CRITICAL",
                engine="regex_hcl",
                value=ref[:4] + "***",
                detail="Hardcoded credential literal; require gsm://, vault://, or Secret Manager reference",
            )
        )
    return findings


def handle_mcp_request(req: Any) -> dict[str, Any] | None:
    """Process one JSON-RPC 2.0 MCP request; returns None for notifications."""
    if not isinstance(req, dict):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
    method = req.get("method")
    req_id = req.get("id")
    if not isinstance(method, str) or not method:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32600, "message": "Invalid Request"}}
    params = req.get("params") if req.get("params") is not None else {}
    if not isinstance(params, dict):
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Invalid params"}}

    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2026-07-28",
                "serverInfo": {"name": "eu-sovereign-gate-mcp", "version": "1.1.0"},
                "capabilities": {"tools": {}},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": MCP_TOOLS}}
    if method == "tools/call":
        tname = params.get("name")
        args = params.get("arguments") if params.get("arguments") is not None else {}
        if not isinstance(tname, str) or not isinstance(args, dict):
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Invalid tool arguments"}}
        regions = BENELUX_REGIONS if bool(args.get("strict_benelux")) else EU_REGIONS_DEFAULT

        if tname == "check_iac_residency":
            content = args.get("content")
            if not isinstance(content, str):
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Field 'content' must be a string"}}
            findings = scan_text_regex(content, allowed_regions=regions)
        elif tname == "check_terraform_plan_json":
            plan_obj = args.get("plan_json")
            if not isinstance(plan_obj, dict):
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Field 'plan_json' must be an object"}}
            findings = evaluate_plan_json(plan_obj, allowed_regions=regions)
        elif tname == "check_sdk_egress":
            endpoint = args.get("endpoint")
            api_key_ref = args.get("api_key_ref", "")
            if not isinstance(endpoint, str) or not isinstance(api_key_ref, str):
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Fields 'endpoint' and 'api_key_ref' must be strings"}}
            findings = _evaluate_sdk_egress(endpoint, api_key_ref)
        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": "Unknown tool"},
            }

        payload = {
            "verdict": "PASS" if not findings else "BLOCK",
            "findings_count": len(findings),
            "findings": [dataclasses.asdict(f) for f in findings],
        }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": json.dumps(payload)}],
                "isError": bool(findings),
            },
        }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": "Method not found"},
    }


def serve_stdio_mcp() -> int:
    while True:
        raw = sys.stdin.readline(MAX_FILE_BYTES + 2)
        if not raw:
            break
        if len(raw.encode("utf-8", errors="replace")) > MAX_FILE_BYTES:
            if not raw.endswith("\n"):
                for chunk in iter(lambda: sys.stdin.readline(65536), ""):
                    if chunk.endswith("\n"):
                        break
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Request exceeds 4 MiB safety cap"}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue
        line = raw.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error: invalid JSON-RPC payload"}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_mcp_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


# =============================================================================
# Benchmark (20 Fixtures × N Trials: Regex HCL vs Plan-JSON AST vs Live MCP)
# =============================================================================

def _pct(values: list[float], p: float) -> float:
    s = sorted(values)
    idx = min(len(s) - 1, max(0, int(round((p / 100.0) * (len(s) - 1)))))
    return round(s[idx], 4)


def run_benchmark(trials: int, csv_out: pathlib.Path | None) -> dict[str, Any]:
    fixtures = build_synthetic_fixtures()
    rows: list[dict[str, Any]] = []

    regex_ms: list[float] = []
    ast_ms: list[float] = []
    mcp_ms: list[float] = []

    # Confusion matrices computed on deterministic single pass (identical across trials)
    cm = {
        "regex_hcl": {"tp": 0, "fn": 0, "fp": 0, "tn": 0},
        "plan_json_ast": {"tp": 0, "fn": 0, "fp": 0, "tn": 0},
    }

    # Spawn ONE warm stdio MCP subprocess for realistic warm MCP tool-call timing
    mcp_proc = subprocess.Popen(
        [sys.executable, str(pathlib.Path(__file__).resolve()), "--stdio-mcp"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    assert mcp_proc.stdin is not None and mcp_proc.stdout is not None
    mcp_proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {}}) + "\n")
    mcp_proc.stdin.flush()
    _init_resp = json.loads(mcp_proc.stdout.readline())

    try:
        req_seq = 1
        for t_idx in range(1, trials + 1):
            for fx in fixtures:
                exp = bool(fx["expected_violation"])

                t0 = time.perf_counter()
                rf = scan_text_regex(fx["hcl"])
                r_dt = (time.perf_counter() - t0) * 1000.0
                regex_ms.append(r_dt)
                r_hit = len(rf) > 0

                t1 = time.perf_counter()
                af = evaluate_plan_json(fx["plan_json"])
                a_dt = (time.perf_counter() - t1) * 1000.0
                ast_ms.append(a_dt)
                a_hit = len(af) > 0

                t2 = time.perf_counter()
                mcp_req = {
                    "jsonrpc": "2.0",
                    "id": req_seq,
                    "method": "tools/call",
                    "params": {"name": "check_terraform_plan_json", "arguments": {"plan_json": fx["plan_json"]}},
                }
                req_seq += 1
                mcp_proc.stdin.write(json.dumps(mcp_req) + "\n")
                mcp_proc.stdin.flush()
                m_resp = json.loads(mcp_proc.stdout.readline())
                m_dt = (time.perf_counter() - t2) * 1000.0
                mcp_ms.append(m_dt)
                m_hit = bool(m_resp["result"]["isError"])

                if t_idx == 1:
                    for key, hit in (("regex_hcl", r_hit), ("plan_json_ast", a_hit)):
                        if exp and hit:
                            cm[key]["tp"] += 1
                        elif exp and not hit:
                            cm[key]["fn"] += 1
                        elif not exp and hit:
                            cm[key]["fp"] += 1
                        else:
                            cm[key]["tn"] += 1

                rows.append(
                    {
                        "trial": t_idx,
                        "fixture_id": fx["id"],
                        "category": fx["category"],
                        "expected_violation": int(exp),
                        "regex_hcl_flagged": int(r_hit),
                        "plan_json_ast_flagged": int(a_hit),
                        "mcp_stdio_flagged": int(m_hit),
                        "regex_ms": round(r_dt, 4),
                        "ast_ms": round(a_dt, 4),
                        "mcp_stdio_ms": round(m_dt, 4),
                    }
                )
    finally:
        mcp_proc.stdin.close()
        mcp_proc.wait(timeout=3)

    if csv_out is not None:
        csv_out.parent.mkdir(parents=True, exist_ok=True)
        with csv_out.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    def _rates(c: dict[str, int]) -> dict[str, Any]:
        pos = c["tp"] + c["fn"]
        neg = c["fp"] + c["tn"]
        return {
            **c,
            "recall_pct": round(100.0 * c["tp"] / pos, 1),
            "fnr_pct": round(100.0 * c["fn"] / pos, 1),
            "fpr_pct": round(100.0 * c["fp"] / neg, 1),
        }

    return {
        "python_version": sys.version.split()[0],
        "fixture_count": len(fixtures),
        "trials": trials,
        "total_fixture_scans_per_engine": len(rows),
        "accuracy": {
            "regex_hcl": _rates(cm["regex_hcl"]),
            "plan_json_ast": _rates(cm["plan_json_ast"]),
        },
        "latency_ms": {
            "regex_hcl": {"min": round(min(regex_ms), 4), "p50": _pct(regex_ms, 50), "p95": _pct(regex_ms, 95), "max": round(max(regex_ms), 4)},
            "plan_json_ast": {"min": round(min(ast_ms), 4), "p50": _pct(ast_ms, 50), "p95": _pct(ast_ms, 95), "max": round(max(ast_ms), 4)},
            "mcp_stdio_plan_ast": {"min": round(min(mcp_ms), 4), "p50": _pct(mcp_ms, 50), "p95": _pct(mcp_ms, 95), "max": round(max(mcp_ms), 4)},
        },
        "csv_out": str(csv_out) if csv_out else None,
    }


def run_self_test() -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    fixtures = {f["id"]: f for f in build_synthetic_fixtures()}

    def _rec(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(ok), "detail": detail})

    # Checks 1-7: All 7 primary rule detections via plan AST & regex
    rule_pairs = [
        ("def_01_us_central1_literal", "NON_EU_REGION"),
        ("def_02_literal_api_key", "LITERAL_SECRET"),
        ("def_03_openrouter_proxy", "NON_EU_LLM_PROXY"),
        ("def_04_bucket_missing_kms", "MISSING_KMS_EKM"),
        ("def_05_public_allusers_iam", "PUBLIC_INGRESS_ALLUSERS"),
        ("def_06_helm_mutable_latest", "UNPINNED_IMAGE_DIGEST"),
        ("def_07_us_aiplatform_sdk", "NON_EU_LLM_PROXY"),
    ]
    for fid, expected_rule in rule_pairs:
        rf = [x.rule for x in scan_text_regex(fixtures[fid]["hcl"])]
        af = [x.rule for x in evaluate_plan_json(fixtures[fid]["plan_json"])]
        _rec(f"rule_{fid}", (expected_rule in rf) and (expected_rule in af), f"regex={rf} ast={af}")

    # Check 8-10: Dynamic indirections missed by regex HCL (honest FN) and caught by --plan-json AST
    for fid in ("def_08_var_region_indirection", "def_09_locals_concat_region", "def_10_module_hidden_proxy"):
        rf = scan_text_regex(fixtures[fid]["hcl"])
        af = evaluate_plan_json(fixtures[fid]["plan_json"])
        _rec(f"ast_beats_regex_{fid}", (len(rf) == 0) and (len(af) >= 1), f"regex_hits={len(rf)} ast_hits={len(af)}")

    # Check 11: Heredoc doc example triggers expected regex FP while AST passes cleanly
    h_rf = scan_text_regex(fixtures["ok_10_heredoc_doc_example"]["hcl"])
    h_af = evaluate_plan_json(fixtures["ok_10_heredoc_doc_example"]["plan_json"])
    _rec("heredoc_regex_fp_vs_ast_clean", (len(h_rf) == 1) and (len(h_af) == 0), f"regex_fp={len(h_rf)} ast={len(h_af)}")

    # Check 12: Clean controls 1..9 pass both engines with 0 FP
    clean_bad = [
        fid for fid in fixtures if fid.startswith("ok_0") and (scan_text_regex(fixtures[fid]["hcl"]) or evaluate_plan_json(fixtures[fid]["plan_json"]))
    ]
    _rec("clean_controls_zero_fp", len(clean_bad) == 0, f"clean_bad={clean_bad}")

    # Check 13: Strict Benelux policy rejects europe-west9 while default EU allows it
    ew9_default = evaluate_plan_json(fixtures["ok_07_ew9_paris_gke"]["plan_json"], allowed_regions=EU_REGIONS_DEFAULT)
    ew9_bnl = evaluate_plan_json(fixtures["ok_07_ew9_paris_gke"]["plan_json"], allowed_regions=BENELUX_REGIONS)
    _rec("strict_benelux_policy", (len(ew9_default) == 0) and (len(ew9_bnl) >= 1), f"eu={len(ew9_default)} bnl={len(ew9_bnl)}")

    # Check 14: Live MCP stdio JSON-RPC initialize + tools/list + tools/call round-trip
    proc = subprocess.Popen(
        [sys.executable, str(pathlib.Path(__file__).resolve()), "--stdio-mcp"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    assert proc.stdin is not None and proc.stdout is not None
    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "check_terraform_plan_json", "arguments": {"plan_json": fixtures["def_08_var_region_indirection"]["plan_json"]}},
        },
    ]
    for r in reqs:
        proc.stdin.write(json.dumps(r) + "\n")
    proc.stdin.flush()
    proc.stdin.close()
    resps = [json.loads(ln) for ln in proc.stdout.read().splitlines() if ln.strip()]
    proc.wait(timeout=3)
    mcp_ok = (
        len(resps) == 3
        and resps[0]["result"]["serverInfo"]["name"] == "eu-sovereign-gate-mcp"
        and len(resps[1]["result"]["tools"]) == 3
        and resps[2]["result"]["isError"] is True
    )
    _rec("live_mcp_stdio_roundtrip", mcp_ok, f"responses={len(resps)} blocked={resps[2]['result']['isError'] if len(resps) == 3 else None}")

    # Check 15: CLI file scan exit code 2 on violation & 0 on clean
    with tempfile.TemporaryDirectory(prefix="eusov-cli-") as td:
        bad_p = pathlib.Path(td) / "bad_plan.json"
        ok_p = pathlib.Path(td) / "ok_plan.json"
        bad_p.write_text(json.dumps(fixtures["def_08_var_region_indirection"]["plan_json"]), encoding="utf-8")
        ok_p.write_text(json.dumps(fixtures["ok_02_bucket_ekm_ew1"]["plan_json"]), encoding="utf-8")
        r_bad = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve()), "--plan-json", str(bad_p)], capture_output=True, text=True)
        r_ok = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve()), "--plan-json", str(ok_p)], capture_output=True, text=True)
        _rec("cli_exit_codes_0_and_2", r_bad.returncode == 2 and r_ok.returncode == 0, f"bad_rc={r_bad.returncode} ok_rc={r_ok.returncode}")

    # Check 16: EU allowlist includes Warsaw/Stockholm/eur4 and rejects UK/Swiss-paired regions
    must_allow = ("europe-central2", "europe-north2", "eur4", "eu")
    must_block = ("europe-west2", "europe-west6", "eur5", "eur7", "eur8")
    allow_bad = [r for r in must_allow if scan_text_regex(f'location = "{r}"\n')]
    block_missed = [r for r in must_block if not scan_text_regex(f'location = "{r}"\n')]
    _rec(
        "eu_allowlist_excludes_non_eu_dual_regions",
        (not allow_bad) and (not block_missed),
        f"allow_bad={allow_bad} block_missed={block_missed}",
    )

    # Check 17: MCP error-path redaction (no token echo on malformed JSON/unknown tool) & read cap
    canary = "AIza" + "SecretLeakTest999"
    eproc = subprocess.run(
        [sys.executable, str(pathlib.Path(__file__).resolve()), "--stdio-mcp"],
        input=(
            '{"jsonrpc": "2.0", "broken": "' + canary + '"\n'
            + json.dumps({"jsonrpc": "2.0", "id": 9, "method": "tools/call", "params": {"name": canary, "arguments": {}}})
            + "\n"
        ),
        capture_output=True,
        text=True,
        timeout=3,
    )
    cap_rejected = False
    with tempfile.TemporaryDirectory(prefix="eusov-cap-") as td:
        big_p = pathlib.Path(td) / "big.tf"
        big_p.write_bytes(b"a" * 128)
        try:
            _read_bounded_text(big_p, max_bytes=64)
        except ValueError:
            cap_rejected = True
    no_leak = (canary not in eproc.stdout) and ("SecretLeakTest" not in eproc.stdout) and (canary not in eproc.stderr)
    err_lines = [json.loads(ln) for ln in eproc.stdout.splitlines() if ln.strip()]
    err_codes = [ln.get("error", {}).get("code") for ln in err_lines]
    _rec(
        "mcp_error_path_redaction_and_read_cap",
        no_leak and err_codes == [-32700, -32601] and cap_rejected,
        f"no_leak={no_leak} err_codes={err_codes} cap_rejected={cap_rejected}",
    )

    passed = sum(1 for c in checks if c["passed"])
    return {"passed": passed, "total": len(checks), "all_passed": passed == len(checks), "checks": checks}


def dump_fixtures(out_dir: pathlib.Path) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    fixtures = build_synthetic_fixtures()
    for fx in fixtures:
        (out_dir / f"{fx['id']}.tf").write_text(fx["hcl"], encoding="utf-8")
        (out_dir / f"{fx['id']}.plan.json").write_text(json.dumps(fx["plan_json"], indent=2) + "\n", encoding="utf-8")
    mcp_cfg = {
        "mcpServers": {
            "eu-sovereign-gate": {
                "command": "python3",
                "args": ["tools/eu_sovereign_gate_mcp.py", "--stdio-mcp"],
            }
        }
    }
    (out_dir / "mcp_config_snippet.json").write_text(json.dumps(mcp_cfg, indent=2) + "\n", encoding="utf-8")
    return {"out_dir": str(out_dir), "fixtures_exported": len(fixtures), "mcp_config": "mcp_config_snippet.json"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Pre-Flight EU Cloud Residency & Secret-Zero Gate (CLI + MCP stdio)"
    )
    parser.add_argument("--self-test", action="store_true", help="Run all 17 deterministic + live MCP stdio checks")
    parser.add_argument("--stdio-mcp", action="store_true", help="Run JSON-RPC 2.0 MCP server on stdin/stdout")
    parser.add_argument("--scan", type=pathlib.Path, default=None, help="Scan a Terraform/Helm/SDK file with Regex HCL engine")
    parser.add_argument("--plan-json", type=pathlib.Path, default=None, help="Audit a `terraform show -json` plan AST file")
    parser.add_argument("--strict-benelux", action="store_true", help="Restrict regions strictly to europe-west1, europe-west4, and eu")
    parser.add_argument("--dump-fixtures", type=pathlib.Path, default=None, help="Export all 20 synthetic TF/plan fixtures and MCP config")
    parser.add_argument("--benchmark", action="store_true", help="Benchmark Regex HCL vs Plan-JSON AST vs warm MCP stdio across 20 fixtures")
    parser.add_argument("--trials", type=int, default=10, help="Trials across 20 fixtures for --benchmark (default: 10)")
    parser.add_argument("--csv-out", type=pathlib.Path, default=None, help="Write per-fixture benchmark CSV")
    args = parser.parse_args(argv)

    regions = BENELUX_REGIONS if args.strict_benelux else EU_REGIONS_DEFAULT

    if args.stdio_mcp:
        return serve_stdio_mcp()

    if args.self_test:
        rep = run_self_test()
        print(json.dumps(rep, indent=2))
        return 0 if rep["all_passed"] else 2

    if args.dump_fixtures:
        rep = dump_fixtures(args.dump_fixtures)
        print(json.dumps(rep, indent=2))
        return 0

    if args.benchmark:
        rep = run_benchmark(max(3, args.trials), args.csv_out)
        print(json.dumps(rep, indent=2))
        return 0

    if args.scan:
        try:
            text = _read_bounded_text(args.scan)
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            print(json.dumps({"file": str(args.scan), "verdict": "BLOCK", "error": redact_error_text(str(exc))}, indent=2))
            return 2
        findings = scan_text_regex(text, allowed_regions=regions)
        print(json.dumps({"file": str(args.scan), "verdict": "PASS" if not findings else "BLOCK", "findings": [dataclasses.asdict(f) for f in findings]}, indent=2))
        return 0 if not findings else 2

    if args.plan_json:
        try:
            plan = json.loads(_read_bounded_text(args.plan_json))
            if not isinstance(plan, dict):
                raise ValueError("Terraform plan JSON root must be an object")
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            print(json.dumps({"file": str(args.plan_json), "verdict": "BLOCK", "error": redact_error_text(str(exc))}, indent=2))
            return 2
        findings = evaluate_plan_json(plan, allowed_regions=regions)
        print(json.dumps({"file": str(args.plan_json), "verdict": "PASS" if not findings else "BLOCK", "findings": [dataclasses.asdict(f) for f in findings]}, indent=2))
        return 0 if not findings else 2

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

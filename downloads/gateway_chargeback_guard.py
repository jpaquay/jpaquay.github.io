#!/usr/bin/env python3
"""Keyless EU LLM Gateway NO_CONTENT Chargeback & Monthly Budget Breaker.

Zero-dependency Python 3.11+ reference guard for multi-broker Scion v0.4.0
Software Factories running on Google Cloud (europe-west1).

Guarantees:
1. Keyless WIF/ADC enforcement (forbids static GEMINI_API_KEY / GOOGLE_API_KEY).
2. EU regional endpoint pinning (aiplatform.eu.rep.googleapis.com + EU Model Armor).
3. Fail-closed Model Armor verdict inspection (403 MATCH_FOUND, 503 PARTIAL/error).
4. Strictly metadata-only NO_CONTENT usageMetadata chargeback logs for BigQuery.
5. Synthetic OTLP probe filtering so health probes cannot inflate spend dashboards.
6. Thread-safe per-agent RPM, daily cap, and UTC monthly USD budget circuit breaker.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, timezone
import json
import math
import os
import re
import sys
import threading
import time
from typing import Any, Literal

EU_AGENT_PLATFORM_RE = re.compile(
    r"^https://(?:aiplatform\.eu\.rep|europe-[a-z0-9-]+-aiplatform)\.googleapis\.com$"
)
EU_MODEL_ARMOR_RE = re.compile(
    r"^https://modelarmor\.europe-[a-z0-9-]+\.rep\.googleapis\.com$"
)
SAFE_IDENTIFIER_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")

FORBIDDEN_STATIC_KEY_ENVS: tuple[str, ...] = ("GEMINI_API_KEY", "GOOGLE_API_KEY")
FORBIDDEN_LOG_CONTENT_KEYS: frozenset[str] = frozenset(
    {"prompt", "response", "contents", "candidates", "text", "messages", "raw_body"}
)
SYNTHETIC_PROBE_MARKERS: tuple[str, ...] = (
    "[agent platform observability probe",
    "synthetic-health-probe",
    "otlp-canary-probe",
)

CACHED_INPUT_MULTIPLIER = 0.10  # 90% context-cache discount

# Published per-1M token (input_usd, output_usd) Standard on-demand rates for
# approved EU multi-region models. `gemini-helium` (alias `gemini-4-helium`)
# is excluded here: its Standard rate is $1.50/$7.50 ($0.75/$3.75 is Batch/Flex
# only) and it supports `global`/`us` only until EU multi-region launches.
APPROVED_EU_MODEL_RATES_1M: dict[str, tuple[float, float]] = {
    "gemini-4-carbon": (4.00, 20.00),
    "gemini-4-neon": (3.00, 15.00),
    "gemini-4-hydrogen": (1.50, 7.50),
    "gemini-3.5-flash": (1.50, 9.00),
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gemini-2.5-pro": (1.25, 10.00),
    "gemini-2.5-flash": (0.30, 2.50),
}


class KeylessAuthError(RuntimeError):
    """Raised when static API keys are injected into a keyless WIF gateway."""


class PolicyBlockedError(Exception):
    """Raised on Model Armor MATCH_FOUND (HTTP 403)."""

    def __init__(self, direction: Literal["prompt", "response"], filters: list[str]) -> None:
        super().__init__(f"{direction} blocked by EU Model Armor ({', '.join(filters) or 'policy'})")
        self.status_code = 403
        self.direction = direction
        self.filters = filters


class GuardrailUnavailableError(Exception):
    """Raised fail-closed when Model Armor returns PARTIAL/error/malformed state (HTTP 503)."""

    def __init__(self, direction: Literal["prompt", "response"], reason: str) -> None:
        super().__init__(f"{direction} screening unavailable ({reason})")
        self.status_code = 503
        self.direction = direction
        self.reason = reason


@dataclass(frozen=True)
class GatewayPolicy:
    agent_platform_endpoint: str = "https://aiplatform.eu.rep.googleapis.com"
    model_armor_endpoint: str = "https://modelarmor.europe-west1.rep.googleapis.com"
    monthly_budget_usd: float = 100.0
    daily_fleet_cap_usd: float = 50.0
    daily_agent_cap_usd: float = 10.0
    max_rpm_per_agent: int = 60

    def validate_limits(self) -> None:
        for label, value in (
            ("monthly_budget_usd", self.monthly_budget_usd),
            ("daily_fleet_cap_usd", self.daily_fleet_cap_usd),
            ("daily_agent_cap_usd", self.daily_agent_cap_usd),
        ):
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0.0:
                raise ValueError(f"{label} must be finite and > 0, got {value!r}")
        if (
            not isinstance(self.max_rpm_per_agent, int)
            or isinstance(self.max_rpm_per_agent, bool)
            or self.max_rpm_per_agent <= 0
        ):
            raise ValueError(f"max_rpm_per_agent must be a positive int, got {self.max_rpm_per_agent!r}")

    def validate(self, env: Mapping[str, str] | None = None) -> None:
        active_env = os.environ if env is None else env
        for key in FORBIDDEN_STATIC_KEY_ENVS:
            if active_env.get(key):
                raise KeylessAuthError(
                    f"Forbidden static key {key} detected; gateway requires keyless WIF/ADC."
                )
        if not EU_AGENT_PLATFORM_RE.match(self.agent_platform_endpoint.rstrip("/")):
            raise ValueError(
                f"Non-EU Agent Platform endpoint rejected: {self.agent_platform_endpoint!r}"
            )
        if not EU_MODEL_ARMOR_RE.match(self.model_armor_endpoint.rstrip("/")):
            raise ValueError(
                f"Non-EU Model Armor endpoint rejected: {self.model_armor_endpoint!r}"
            )
        self.validate_limits()


def _non_negative_int(value: Any) -> int:
    if isinstance(value, bool) or value is None:
        return 0
    if isinstance(value, int):
        return max(value, 0)
    if isinstance(value, str):
        stripped = value.strip()
        if stripped and stripped.isascii() and stripped.isdigit():
            return int(stripped)
    return 0


def extract_usage_metadata(response_payload: Mapping[str, Any]) -> dict[str, int]:
    """Extract normalized, non-negative token counters from usageMetadata."""
    raw = response_payload.get("usageMetadata") if isinstance(response_payload, Mapping) else None
    usage = raw if isinstance(raw, Mapping) else {}
    prompt_tokens = _non_negative_int(usage.get("promptTokenCount"))
    output_tokens = _non_negative_int(usage.get("candidatesTokenCount"))
    thought_tokens = _non_negative_int(usage.get("thoughtsTokenCount"))
    cached_tokens = min(_non_negative_int(usage.get("cachedContentTokenCount")), prompt_tokens)
    total_tokens = max(
        _non_negative_int(usage.get("totalTokenCount")),
        prompt_tokens + output_tokens + thought_tokens,
    )
    return {
        "prompt_tokens": prompt_tokens,
        "output_tokens": output_tokens,
        "thought_tokens": thought_tokens,
        "cached_tokens": cached_tokens,
        "total_tokens": total_tokens,
    }


def sanitize_identifier(raw: str | None, default: str) -> str:
    """Allow strictly safe metadata tokens; prevents CRLF/NUL/prompt/log injection."""
    if not raw or not isinstance(raw, str):
        return default
    if any(ch in raw for ch in ("\r", "\n", "\x00")):
        return default
    cleaned = raw.strip()
    return cleaned if SAFE_IDENTIFIER_RE.match(cleaned) else default


def extract_attribution(headers: Mapping[str, str]) -> dict[str, str]:
    lowered = {str(k).lower(): str(v) for k, v in headers.items()}
    out = {
        "agent_name": sanitize_identifier(lowered.get("x-scion-agent"), "unknown-agent"),
        "session_user": sanitize_identifier(lowered.get("x-session-user"), "scion-burst"),
    }
    wave = sanitize_identifier(lowered.get("x-scion-wave"), "")
    if wave:
        out["scion_wave"] = wave
    return out


def is_verified_synthetic_probe(*, trusted_probe: bool = False, span_label: str = "") -> bool:
    """Gate synthetic probe exclusion strictly on server-verified OIDC/SA identity.

    Untrusted caller HTTP headers (e.g. X-Observability-Probe) must NEVER zero out spend.
    """
    if not trusted_probe:
        return False
    lowered = span_label.lower()
    return not lowered or any(marker in lowered for marker in SYNTHETIC_PROBE_MARKERS)


def estimate_cost_usd(model_name: str, usage: Mapping[str, int]) -> float:
    """Compute deterministic USD cost for an allowlisted EU model."""
    normalized = (model_name or "").strip().lower()
    if normalized not in APPROVED_EU_MODEL_RATES_1M:
        raise ValueError(f"Unapproved model rejected fail-closed: {model_name!r}")
    input_rate, output_rate = APPROVED_EU_MODEL_RATES_1M[normalized]
    prompt_tokens = _non_negative_int(usage.get("prompt_tokens"))
    cached_tokens = min(_non_negative_int(usage.get("cached_tokens")), prompt_tokens)
    uncached_input = prompt_tokens - cached_tokens
    output_tokens = _non_negative_int(usage.get("output_tokens"))
    thought_tokens = _non_negative_int(usage.get("thought_tokens"))

    usd = (
        (uncached_input / 1_000_000.0) * input_rate
        + (cached_tokens / 1_000_000.0) * (input_rate * CACHED_INPUT_MULTIPLIER)
        + ((output_tokens + thought_tokens) / 1_000_000.0) * output_rate
    )
    return round(usd, 6)


def evaluate_model_armor_verdict(
    direction: Literal["prompt", "response"], body: Any
) -> None:
    """Fail-closed Model Armor check: only SUCCESS + NO_MATCH_FOUND passes."""
    if not isinstance(body, Mapping):
        raise GuardrailUnavailableError(direction, "non_object_response")
    result = body.get("sanitizationResult")
    if not isinstance(result, Mapping):
        raise GuardrailUnavailableError(direction, "missing_sanitization_result")
    if result.get("invocationResult") != "SUCCESS":
        raise GuardrailUnavailableError(
            direction, f"invocation_result:{result.get('invocationResult')}"
        )
    match_state = result.get("filterMatchState")
    if match_state == "NO_MATCH_FOUND":
        return
    if match_state == "MATCH_FOUND":
        matched: list[str] = []
        raw_filters = result.get("filterResults")
        if isinstance(raw_filters, Mapping):
            for name, wrapper in raw_filters.items():
                if isinstance(wrapper, Mapping):
                    for sub in wrapper.values():
                        if isinstance(sub, Mapping) and sub.get("matchState") == "MATCH_FOUND":
                            matched.append(str(name))
        raise PolicyBlockedError(direction, sorted(set(matched)))
    raise GuardrailUnavailableError(direction, f"unexpected_match_state:{match_state}")


class ChargebackBudgetGuard:
    """Thread-safe RPM + UTC daily + UTC monthly USD circuit breaker & NO_CONTENT logger."""

    def __init__(self, policy: GatewayPolicy, *, start_day: date | None = None) -> None:
        policy.validate_limits()
        self.policy = policy
        today = start_day or datetime.now(timezone.utc).date()
        self._lock = threading.Lock()
        self._spend_day: date = today
        self._spend_month: tuple[int, int] = (today.year, today.month)
        self._daily_agent_usd: dict[str, float] = {}
        self._daily_total_usd: float = 0.0
        self._monthly_total_usd: float = 0.0
        self._rpm_windows: dict[str, list[float]] = {}

    def _roll_windows_locked(self, today: date) -> None:
        if (today.year, today.month) > self._spend_month:
            self._spend_month = (today.year, today.month)
            self._monthly_total_usd = 0.0
        if today > self._spend_day:
            self._spend_day = today
            self._daily_agent_usd.clear()
            self._daily_total_usd = 0.0

    def admit(
        self,
        agent_name: str,
        *,
        now_mono: float | None = None,
        today: date | None = None,
    ) -> tuple[bool, str | None]:
        agent = sanitize_identifier(agent_name, "unknown-agent")
        now = time.monotonic() if now_mono is None else now_mono
        day = datetime.now(timezone.utc).date() if today is None else today
        with self._lock:
            self._roll_windows_locked(day)
            if self._monthly_total_usd >= self.policy.monthly_budget_usd:
                return False, "monthly_budget_exceeded"
            if self._daily_total_usd >= self.policy.daily_fleet_cap_usd:
                return False, "daily_fleet_budget_exceeded"
            if self._daily_agent_usd.get(agent, 0.0) >= self.policy.daily_agent_cap_usd:
                return False, "daily_agent_budget_exceeded"
            cutoff = now - 60.0
            recent = [ts for ts in self._rpm_windows.get(agent, []) if ts > cutoff]
            if len(recent) >= self.policy.max_rpm_per_agent:
                self._rpm_windows[agent] = recent
                return False, "agent_rpm_exceeded"
            recent.append(now)
            self._rpm_windows[agent] = recent
            return True, None

    def record_and_build_log(
        self,
        *,
        model_name: str,
        headers: Mapping[str, str],
        response_payload: Mapping[str, Any],
        trusted_probe: bool = False,
        span_label: str = "",
        today: date | None = None,
    ) -> dict[str, Any]:
        day = datetime.now(timezone.utc).date() if today is None else today
        attribution = extract_attribution(headers)
        usage = extract_usage_metadata(response_payload)
        synthetic = is_verified_synthetic_probe(trusted_probe=trusted_probe, span_label=span_label)
        cost_usd = 0.0 if synthetic else estimate_cost_usd(model_name, usage)
        if not math.isfinite(cost_usd) or cost_usd < 0.0:
            raise ValueError(f"Invalid cost calculation: {cost_usd!r}")

        with self._lock:
            self._roll_windows_locked(day)
            agent = attribution["agent_name"]
            self._daily_agent_usd[agent] = round(self._daily_agent_usd.get(agent, 0.0) + cost_usd, 6)
            self._daily_total_usd = round(self._daily_total_usd + cost_usd, 6)
            self._monthly_total_usd = round(self._monthly_total_usd + cost_usd, 6)
            monthly_snapshot = self._monthly_total_usd

        record: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "severity": "INFO",
            "service": "swfactory-llm-gateway",
            "platform": "swfactory_llm_gateway",
            "event": "request_allowed",
            "capture_mode": "NO_CONTENT",
            "model": model_name.strip().lower(),
            "agent_name": attribution["agent_name"],
            "session_user": attribution["session_user"],
            "usage": usage,
            "estimated_cost_usd": cost_usd,
            "monthly_spend_usd": monthly_snapshot,
            "monthly_budget_usd": self.policy.monthly_budget_usd,
            "synthetic_probe_filtered": synthetic,
        }
        if "scion_wave" in attribution:
            record["scion_wave"] = attribution["scion_wave"]

        leaked = FORBIDDEN_LOG_CONTENT_KEYS.intersection(record.keys())
        if leaked:
            raise AssertionError(f"NO_CONTENT invariant violated: {sorted(leaked)}")
        return record


def run_self_tests() -> int:
    passed = 0

    def check(name: str, condition: bool, detail: str = "") -> None:
        nonlocal passed
        if not condition:
            raise AssertionError(f"FAIL [{name}]: {detail}")
        passed += 1
        print(f"PASS [{passed:02d}] {name}")

    # 1. Keyless startup rejects static API keys
    policy = GatewayPolicy()
    policy.validate(env={})
    key_blocked = False
    try:
        policy.validate(env={"GEMINI_API_KEY": "stub-static-value"})
    except KeylessAuthError:
        key_blocked = True
    check("keyless_blocks_static_api_key", key_blocked)

    # 2. EU endpoint pinning blocks non-EU & SSRF lookalike domains
    bad_endpoints = [
        "https://us-central1-aiplatform.googleapis.com",
        "https://aiplatform.eu.rep.googleapis.com.evil.example",
        "http://aiplatform.eu.rep.googleapis.com",
    ]
    all_rejected = True
    for ep in bad_endpoints:
        try:
            GatewayPolicy(agent_platform_endpoint=ep).validate(env={})
            all_rejected = False
        except ValueError:
            pass
    check("eu_endpoint_rejects_non_eu_and_ssrf", all_rejected)

    # 3. Model allowlist rejects unknown models fail-closed
    model_blocked = False
    try:
        estimate_cost_usd("unapproved-legacy-model", {"prompt_tokens": 1000, "output_tokens": 500})
    except ValueError:
        model_blocked = True
    check("model_allowlist_fail_closed", model_blocked)

    # 4. usageMetadata rejects booleans/negatives/Unicode digits & clamps cached <= prompt
    usage = extract_usage_metadata(
        {
            "usageMetadata": {
                "promptTokenCount": 1000,
                "candidatesTokenCount": True,
                "thoughtsTokenCount": "²",
                "cachedContentTokenCount": 5000,
                "totalTokenCount": "٣",
            }
        }
    )
    check(
        "usage_metadata_sanitizes_booleans_unicode_and_clamps_cache",
        usage == {
            "prompt_tokens": 1000,
            "output_tokens": 0,
            "thought_tokens": 0,
            "cached_tokens": 1000,
            "total_tokens": 1000,
        },
        str(usage),
    )

    # 5. Attribution header sanitizer blocks CRLF and prompt injection
    attr = extract_attribution(
        {
            "X-Scion-Agent": "wave2-runtime\r\n{\"severity\":\"ERROR\"}",
            "X-Session-User": "platform-ci",
            "X-Scion-Wave": "wave-02",
        }
    )
    check(
        "header_sanitizer_blocks_log_injection",
        attr == {"agent_name": "unknown-agent", "session_user": "platform-ci", "scion_wave": "wave-02"},
        str(attr),
    )

    # 6. NO_CONTENT log record never leaks prompt/response payload fields
    guard = ChargebackBudgetGuard(
        GatewayPolicy(monthly_budget_usd=100.0, daily_fleet_cap_usd=50.0, daily_agent_cap_usd=10.0, max_rpm_per_agent=2),
        start_day=date(2026, 12, 21),
    )
    log_rec = guard.record_and_build_log(
        model_name="gemini-4-neon",
        headers={"x-scion-agent": "wave2-runtime", "x-session-user": "cymbal-ci"},
        response_payload={
            "candidates": [{"content": {"parts": [{"text": "SECRET_CODE_DIFF"}]}}],
            "usageMetadata": {
                "promptTokenCount": 200_000,
                "cachedContentTokenCount": 100_000,
                "candidatesTokenCount": 20_000,
                "thoughtsTokenCount": 10_000,
            },
        },
        today=date(2026, 12, 21),
    )
    serialized = json.dumps(log_rec)
    check(
        "no_content_log_omits_prompt_and_response_text",
        "SECRET_CODE_DIFF" not in serialized and log_rec["capture_mode"] == "NO_CONTENT",
        serialized,
    )

    # 7. Deterministic cost arithmetic:
    # uncached 100k * $3/1M = $0.30; cached 100k * $0.30/1M = $0.03; (20k+10k) * $15/1M = $0.45 => $0.78
    check(
        "deterministic_cached_and_thought_pricing",
        math.isclose(log_rec["estimated_cost_usd"], 0.78, rel_tol=1e-9),
        str(log_rec["estimated_cost_usd"]),
    )

    # 8. Server-verified synthetic observability probe filtered to $0.00
    probe_rec = guard.record_and_build_log(
        model_name="gemini-4-carbon",
        headers={"x-scion-agent": "probe-runner"},
        response_payload={"usageMetadata": {"promptTokenCount": 5_000_000, "candidatesTokenCount": 1_000_000}},
        trusted_probe=True,
        span_label="[Agent Platform Observability Probe]",
        today=date(2026, 12, 21),
    )
    check(
        "verified_synthetic_probe_filtered_to_zero_cost",
        probe_rec["synthetic_probe_filtered"] is True and probe_rec["estimated_cost_usd"] == 0.0,
        str(probe_rec),
    )

    # 9. Monthly $100 budget breaker trips and resets cleanly on Jan 01 rollover
    tight_guard = ChargebackBudgetGuard(
        GatewayPolicy(monthly_budget_usd=100.0, daily_fleet_cap_usd=150.0, daily_agent_cap_usd=150.0),
        start_day=date(2026, 12, 31),
    )
    tight_guard.record_and_build_log(
        model_name="gemini-4-carbon",
        headers={"x-scion-agent": "heavy-wave"},
        response_payload={"usageMetadata": {"promptTokenCount": 5_000_000, "candidatesTokenCount": 4_000_000}},
        today=date(2026, 12, 31),
    )  # $20 + $80 = $100.00
    dec_ok, dec_reason = tight_guard.admit("other-agent", now_mono=10.0, today=date(2026, 12, 31))
    jan_ok, jan_reason = tight_guard.admit("other-agent", now_mono=20.0, today=date(2027, 1, 1))
    check(
        "monthly_budget_breaker_trips_and_rolls_over",
        (not dec_ok and dec_reason == "monthly_budget_exceeded") and (jan_ok and jan_reason is None),
        f"dec={(dec_ok, dec_reason)} jan={(jan_ok, jan_reason)}",
    )

    # 10. Per-agent RPM + daily cap isolates noisy neighbor
    rpm_ok1, _ = guard.admit("noisy-agent", now_mono=100.0, today=date(2026, 12, 21))
    rpm_ok2, _ = guard.admit("noisy-agent", now_mono=101.0, today=date(2026, 12, 21))
    rpm_ok3, rpm_reason = guard.admit("noisy-agent", now_mono=102.0, today=date(2026, 12, 21))
    peer_ok, _ = guard.admit("healthy-agent", now_mono=102.0, today=date(2026, 12, 21))
    check(
        "rpm_limiter_isolates_noisy_neighbor",
        rpm_ok1 and rpm_ok2 and (not rpm_ok3 and rpm_reason == "agent_rpm_exceeded") and peer_ok,
    )

    # 11. Non-finite budget policy rejected in BOTH validate() AND ChargebackBudgetGuard.__init__()
    bad_budget_blocked = True
    for bad in (-1.0, 0.0, float("nan"), float("inf")):
        try:
            GatewayPolicy(monthly_budget_usd=bad).validate(env={})
            bad_budget_blocked = False
        except ValueError:
            pass
        try:
            ChargebackBudgetGuard(GatewayPolicy(monthly_budget_usd=bad))
            bad_budget_blocked = False
        except ValueError:
            pass
    check("invalid_budget_values_rejected_in_init_and_validate", bad_budget_blocked)

    # 12. Fail-closed Model Armor evaluator (PASS / 403 / 503)
    evaluate_model_armor_verdict(
        "prompt",
        {"sanitizationResult": {"invocationResult": "SUCCESS", "filterMatchState": "NO_MATCH_FOUND"}},
    )
    blocked_403 = False
    try:
        evaluate_model_armor_verdict(
            "prompt",
            {
                "sanitizationResult": {
                    "invocationResult": "SUCCESS",
                    "filterMatchState": "MATCH_FOUND",
                    "filterResults": {"pi_and_jailbreak": {"piAndJailbreakFilterResult": {"matchState": "MATCH_FOUND"}}},
                }
            },
        )
    except PolicyBlockedError as exc:
        blocked_403 = exc.status_code == 403 and exc.filters == ["pi_and_jailbreak"]
    partial_503 = False
    try:
        evaluate_model_armor_verdict(
            "response",
            {"sanitizationResult": {"invocationResult": "PARTIAL", "filterMatchState": "NO_MATCH_FOUND"}},
        )
    except GuardrailUnavailableError as exc:
        partial_503 = exc.status_code == 503
    check("model_armor_fail_closed_403_and_503", blocked_403 and partial_503)

    # 13. Backward clock skew cannot reset budget; trailing CRLF rejected
    skew_guard = ChargebackBudgetGuard(
        GatewayPolicy(monthly_budget_usd=100.0, daily_fleet_cap_usd=150.0, daily_agent_cap_usd=150.0),
        start_day=date(2026, 12, 21),
    )
    skew_guard.record_and_build_log(
        model_name="gemini-4-carbon",
        headers={"x-scion-agent": "wave-x"},
        response_payload={"usageMetadata": {"promptTokenCount": 5_000_000, "candidatesTokenCount": 4_000_000}},
        today=date(2026, 12, 21),
    )
    back_ok, back_reason = skew_guard.admit("wave-x", now_mono=5.0, today=date(2026, 12, 20))
    crlf_sanitized = sanitize_identifier("valid-agent\r\n", "unknown-agent")
    check(
        "clock_skew_cannot_wipe_spend_and_trailing_crlf_rejected",
        (not back_ok and back_reason == "monthly_budget_exceeded") and crlf_sanitized == "unknown-agent",
        f"back={(back_ok, back_reason)} crlf={crlf_sanitized!r}",
    )

    # 14. admit() canonicalizes agent identity identically to record_and_build_log()
    id_guard = ChargebackBudgetGuard(
        GatewayPolicy(monthly_budget_usd=100.0, daily_fleet_cap_usd=50.0, daily_agent_cap_usd=1.0, max_rpm_per_agent=10),
        start_day=date(2026, 12, 21),
    )
    id_guard.record_and_build_log(
        model_name="gemini-4-carbon",
        headers={"x-scion-agent": " wave2-runtime "},
        response_payload={"usageMetadata": {"promptTokenCount": 1_000_000, "candidatesTokenCount": 0}},
        today=date(2026, 12, 21),
    )  # $4.00 > $1.00 daily cap stored under canonical "wave2-runtime"
    ws_ok, ws_reason = id_guard.admit(" wave2-runtime ", now_mono=1.0, today=date(2026, 12, 21))
    id_guard.record_and_build_log(
        model_name="gemini-4-carbon",
        headers={"x-scion-agent": "wave2-runtime\r\n"},
        response_payload={"usageMetadata": {"promptTokenCount": 1_000_000, "candidatesTokenCount": 0}},
        today=date(2026, 12, 21),
    )  # $4.00 > $1.00 daily cap stored under canonical "unknown-agent"
    crlf_ok, crlf_reason = id_guard.admit("wave2-runtime\r\n", now_mono=2.0, today=date(2026, 12, 21))
    check(
        "admit_normalizes_agent_identity_for_caps_and_rpm",
        (not ws_ok and ws_reason == "daily_agent_budget_exceeded")
        and (not crlf_ok and crlf_reason == "daily_agent_budget_exceeded"),
        f"ws={(ws_ok, ws_reason)} crlf={(crlf_ok, crlf_reason)}",
    )

    # 15. Spoofed X-Observability-Probe header without trusted_probe=True is billed & trips breaker
    spoof_guard = ChargebackBudgetGuard(
        GatewayPolicy(monthly_budget_usd=100.0, daily_fleet_cap_usd=150.0, daily_agent_cap_usd=150.0),
        start_day=date(2026, 12, 21),
    )
    spoof_rec = spoof_guard.record_and_build_log(
        model_name="gemini-4-carbon",
        headers={"x-scion-agent": "synthetic-health-probe", "x-observability-probe": "true"},
        response_payload={"usageMetadata": {"promptTokenCount": 5_000_000, "candidatesTokenCount": 5_000_000}},
        span_label="[Agent Platform Observability Probe]",
        today=date(2026, 12, 21),
    )  # trusted_probe defaults to False -> $20 + $100 = $120.00 billed!
    spoof_ok, spoof_reason = spoof_guard.admit("synthetic-health-probe", now_mono=1.0, today=date(2026, 12, 21))
    check(
        "untrusted_probe_header_cannot_zero_spend_or_bypass_cap",
        (spoof_rec["synthetic_probe_filtered"] is False)
        and math.isclose(spoof_rec["estimated_cost_usd"], 120.0, rel_tol=1e-9)
        and (not spoof_ok and spoof_reason == "monthly_budget_exceeded"),
        f"rec={spoof_rec['estimated_cost_usd']} admit={(spoof_ok, spoof_reason)}",
    )

    print(f"ALL {passed}/15 SELF-TESTS PASSED")
    return 0


def run_demo() -> int:
    policy = GatewayPolicy()
    policy.validate(env={})
    guard = ChargebackBudgetGuard(policy, start_day=date(2026, 12, 21))
    admitted, reason = guard.admit("wave2-runtime", today=date(2026, 12, 21))
    rec = guard.record_and_build_log(
        model_name="gemini-4-neon",
        headers={
            "x-scion-agent": "wave2-runtime",
            "x-session-user": "cymbal-factory",
            "x-scion-wave": "wave-2",
        },
        response_payload={
            "usageMetadata": {
                "promptTokenCount": 148_200,
                "cachedContentTokenCount": 92_000,
                "candidatesTokenCount": 6_400,
                "thoughtsTokenCount": 4_100,
            }
        },
        today=date(2026, 12, 21),
    )
    print(json.dumps({"admitted": admitted, "reason": reason, "chargeback_record": rec}, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Keyless EU LLM Gateway NO_CONTENT Chargeback Guard")
    parser.add_argument("--self-test", action="store_true", help="Run all 15 adversarial unit tests")
    parser.add_argument("--demo", action="store_true", help="Emit a sample NO_CONTENT BigQuery chargeback log")
    args = parser.parse_args(argv)
    if args.self_test:
        return run_self_tests()
    if args.demo:
        return run_demo()
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())

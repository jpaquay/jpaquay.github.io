---
layout: post
title: "Redaction on the Success Path Is Not Redaction: Auditing MCP Error Leaks with webmcp-lint v0.2.0"
subtitle: "At 2026-12-25 23:44 UTC, modelcontextprotocol/servers v2.10.0 disclosed GHSA-wmqp-mjqx-wrvr: mcp-server-git sanitized happy-path git_remote URLs while leaking raw credentials on error paths. We upgraded zero-dependency webmcp_lint.py to v0.2.0 with Python AST and JS/TS error-path checks, hitting 300/300 synthetic self-tests (0.407 ms p50 error-path audit) and catching 11 real asymmetric leaks before sealing."
description: "Why sanitizing MCP tool success outputs leaves credentials exposed on stderr and exceptions. Ship webmcp-lint v0.2.0 (Python 3.11+ stdlib CLI + stdio MCP server, 30/30 self-tests, 320-row benchmark CSV) alongside Python 3.10 downgrade guards and 4 MiB read caps."
date: 2026-12-31 09:00:00 +0100
categories: [Security, AI Agents, Software Engineering, Open Source, Brussels]
tags: [jerome-paquay, cybersecurity, zero-trust, mcp, webmcp, python, software-engineering, google-cloud, brussels, belgium, europe, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-12-31-redaction-on-success-is-not-redaction-webmcp-lint-hero.webp
heroImage: /assets/img/posts/2026-12-31-redaction-on-success-is-not-redaction-webmcp-lint-hero.webp
cover-img: /assets/img/posts/2026-12-31-redaction-on-success-is-not-redaction-webmcp-lint-hero.webp
thumbnail-img: /assets/img/posts/2026-12-31-redaction-on-success-is-not-redaction-webmcp-lint-hero.webp
share-img: /assets/img/posts/2026-12-31-redaction-on-success-is-not-redaction-webmcp-lint-hero.webp
comments: true
social-share: true
readtime: true
---

At **`2026-12-25 23:44 UTC`**, the upstream `modelcontextprotocol/servers` **`v2.10.0`** release landed with a security advisory that cuts straight to how engineers write tool wrappers: **`GHSA-wmqp-mjqx-wrvr`** in `mcp-server-git` (`<= 2026.12.18`).

The bug was not an absent redactor. The tool already scrubbed `https://user:token@host` on `git_remote` success output. It leaked when `git` failed. When a lazy partial-clone fetch or broken remote call threw `CalledProcessError`, raw `stderr` and the credential-bearing URL sailed straight back into the MCP tool error payload and the model context window.

Reading the advisory on December 26 in Brussels—rain streaking the office glass under falling barometric pressure ahead of an Atlantic storm front, an **espresso doppio** cooling beside my stickered Chromebook—felt uncomfortably familiar. Almost every MCP wrapper starts life with a clean happy-path sanitizer and an `except Exception as exc: return str(exc)` escape hatch.

![Belgian Ligne Claire illustration of a Brussels workshop desk overlooking rain-streaked glass and storm clouds: a sticker-bombed dark Chromebook sits beside a porcelain espresso cup and a brass customs inspection manifold whose green front latch is sealed while a side pressure-relief valve vents red tags stamped REDACTED](/assets/img/posts/2026-12-31-redaction-on-success-is-not-redaction-webmcp-lint-hero.webp)
*Happy-path inspection seals the front chute while unhandled error pressure blows raw `[REDACTED]` slips out the flank valve.*

This release extends our [previous WebMCP contract linter](/2026-12-19-stop-letting-agents-scrape-buttons-webmcp-lint/) into backend Python and JS/TS MCP servers. The updated single-file auditor, **[`webmcp_lint.py`](/downloads/webmcp_lint.py)** (`v0.2.0`, Python 3.11+ standard library only, zero external packages), ships today alongside a companion builder walkthrough and raw benchmark telemetry ([`webmcp-lint-v02-benchmark-2026-12-31.csv`](/downloads/webmcp-lint-v02-benchmark-2026-12-31.csv)).

---

## Anatomy of Three Coupled Traps in `v2.10.0`

Treating `GHSA-wmqp-mjqx-wrvr` as a one-line regex fix misses three separate failure mechanics bundled in the same `2026-12-25` upstream release.

First, **asymmetric redaction and trailing error text**. Redacting `user:pass@` or `?token=...` inside a URL is still incomplete if error text immediately following the URL remains intact on the same line. Git and HTTP clients regularly echo parsed query material or server diagnostics right after the quoted URL (for example, `'https://git.example.com/r?token=sec': invalid ...`). In `mcp-server-git` `2026.12.25`, detecting a credential-bearing query string or fragment triggers fail-safe withholding of unquoted trailing text on that line (`[REDACTED_TRAILING_ERROR]`).

Second, **the Python 3.10 silent downgrade trap**. The patched `mcp-server-git` (`2026.12.25`) requires **Python 3.11+**. Run unpinned `pip install mcp-server-git` or `uvx mcp-server-git` inside a legacy Python `3.10` container, and the package resolver emits no security warning. It silently picks the latest metadata-compatible build (`<= 2026.12.18`), leaving the vulnerable error path active in production.

Third, **the `4 MiB` / `--compact-tree` filesystem boundary**. In the same `v2.10.0` bundle, `@modelcontextprotocol/server-filesystem` bumped to **`2.6.0`**, enforcing a `4 MiB` (`4 * 1024 * 1024` bytes) read cap and adding `--compact-tree` to keep directory listings from flooding agent context windows. Reading unbounded files with `.read_text()` invites stdio OOM crashes and TOCTOU overshoots on huge log bundles.

---

## Unified Error+Success Defense Across Three Layers

Patching individual `except` blocks by hand does not scale across repositories. We wired the fix into three layers that reinforce one another from local editor checks through CI gates and live MCP gateways:

![Architecture diagram comparing Asymmetric Success-Path-Only Redaction against a three-layer Unified Error+Success Boundary across webmcp_lint.py v0.2.0 static AST, factory_gate.py CS-MCP-001 through CS-MCP-004 CI rules, and netdev-mcp-gateway runtime redact_url with REDACTED_TRAILING_ERROR withholding](/assets/img/posts/2026-12-31-redaction-on-success-is-not-redaction-webmcp-lint-arch.webp)
*Three layers stop asymmetric leaks before merge and at runtime: static AST scanning in `webmcp_lint.py`, CI policy checks (`CS-MCP-001..004`), and fail-safe URL/trailing redaction on gateway error envelopes.*

In `webmcp_lint.py` `v0.2.0`, three additions enforce those rules without adding external dependencies:

1. **`WEBMCP_UNREDACTED_ERROR_PATH` (JS/TS + Python stdlib `ast`):** Python `.py` files stay in `SCANNABLE_SUFFIXES` and route exclusively through `lint_python_mcp` (never `HTMLParser`). When a module calls `redact*`, `sanitize*`, `mask*`, `scrub*`, or `strip*Token` on a normal branch while returning raw `str(exc)`, `exc.stderr`, `resp.text`, or `url` inside an `except` handler, `returncode != 0` branch, `catch (...)`, or `isError: True` payload, the linter fails with `CRITICAL` (`exit 2`). Direct subprocess `stderr` leakage without any redactor fires `HIGH`.
2. **`WEBMCP_UNPINNED_MCP_SERVER` (`HIGH` / `CRITICAL`):** Flags unpinned or outdated `mcp-server-git` (`< 2026.12.25`) and `@modelcontextprotocol/server-filesystem` (`< 2.6.0`) across JS, TS, Python, and HTML snippets.
3. **Self-hardened `serve_stdio()` and `4 MiB` bounded reads:** `MAX_FILE_BYTES = 4 * 1024 * 1024` runs via `stat().st_size` pre-check and bounded binary reads (`WEBMCP_OVERSIZED_FILE`), while every JSON-RPC parse error, unknown method, and `isError: True` tool exception routes through `redact_error_text()`.

```python
# WHY: Mirror mcp-server-git 2026.12.25 fail-safe URL handling inside webmcp_lint.py v0.2.0
# so query/fragment secrets also withhold unquoted trailing error diagnostics on the same line.
def _redact_url_line(line: str) -> str:
    if "://" not in line:
        return line
    out: list[str] = []
    pos = 0
    for m in _URL_RE.finditer(line):
        out.append(line[pos : m.start()])
        scheme, rest = m.group(1), m.group(2)
        auth_end = min((idx for sep in ("/", "?", "#") if (idx := rest.find(sep)) != -1), default=len(rest))
        authority, tail = rest[:auth_end], rest[auth_end:]
        if "@" in authority:
            _, host_part = authority.rsplit("@", 1)
            authority = f"[REDACTED]@{host_part}"

        path_part, frag = tail.split("#", 1) if "#" in tail else (tail, "")
        path_part, query = path_part.split("?", 1) if "?" in path_part else (path_part, "")

        query_has_cred = any(
            k.lower() in _SENSITIVE_QUERY_KEYS or _TOKEN_VALUE_RE.search(v)
            for k, v in urllib.parse.parse_qsl(query, keep_blank_values=True)
        )
        frag_has_cred = bool(frag and _FRAG_CRED_RE.search(frag))

        if query_has_cred:
            rebuilt_tail = f"{path_part}?[REDACTED]"
        elif frag_has_cred:
            rebuilt_tail = f"{path_part}{f'?{query}' if query else ''}#[REDACTED]"
        else:
            rebuilt_tail = f"{path_part}{f'?{query}' if query else ''}{f'#{frag}' if frag else ''}"

        out.append(f"{scheme}{authority}{rebuilt_tail}")
        pos = m.end()
        if query_has_cred or frag_has_cred:
            rem = line[pos:]
            if rem and rem[0] in {"'", '"', "`", ">", ")", "]"}:
                out.append(rem[0])
                rem = rem[1:]
            if rem.strip():
                out.append(" [REDACTED_TRAILING_ERROR]")
            return "".join(out)
    out.append(line[pos:])
    return "".join(out)
```

In CI, our repository gate (`factory_gate.py`) pairs four dedicated rules (`CS-MCP-001` pinned versions, `CS-MCP-002` Python `>= 3.11` guard, `CS-MCP-003` Python AST error-path check, and `CS-MCP-004` `--compact-tree` warning) with runtime `redact_url()` and `redact_text()` inside `netdev-mcp-gateway`, which additionally catches `glpat-`, `glcbt-`, `npm_`, `pypi-`, `xox*`, and `Basic` headers.

---

## Measured Receipts: 300 Fixture Runs & Four Real Codebases

All self-test metrics below come from **`30` deterministic synthetic fixtures** (`7` clean controls + `23` defective/adversarial probes, including `10` new `v0.2.0` error-path, pin, URL-withholding, `4 MiB`, and `stdio` fixtures) repeated for `n = 10` trials (`300` runs) on **Python `3.13.18`**, Linux, zero external packages. Synthetic `--self-test` fixtures are reported separately from real repositories (`5` trials each).

![Benchmark chart plotting 100 percent catch rates across all 30 synthetic fixtures (0.055 ms to 0.407 ms p50), four real-repo audit timings (64.5 ms to 218.6 ms), and the Python 3.10 silent downgrade versus 3.11 plus explicit pin matrix](/assets/img/posts/2026-12-31-redaction-on-success-is-not-redaction-webmcp-lint-chart.webp)
*Measured benchmark (`webmcp-lint-v02-benchmark-2026-12-31.csv`): `300/300` synthetic assertions pass in `< 0.5 ms` p50, and real Python MCP modules scan with zero AST false positives.*

| Rule / Target Group | Scope & Trials | Catch / Status | `p50` Latency | `p95` Latency |
| :--- | :--- | :---: | :---: | :---: |
| **`WEBMCP_HIDDEN_PROMPT_INJECTION`** | `8` synthetic fixtures × `10` | `80 / 80` (`100%`) | `0.055 ms` | `0.116 ms` |
| **`WEBMCP_UNGUARDED_MUTATION`** | `6` synthetic fixtures × `10` | `60 / 60` (`100%`) | `0.087 ms` | `0.244 ms` |
| **`WEBMCP_UNPINNED_MCP_SERVER`** (`v0.2`) | `1` synthetic fixture × `10` | `10 / 10` (`100%`) | `0.140 ms` | `0.458 ms` |
| **`URL_CRED_WITHHOLDING`** (`v0.2`) | `4` URLs × `10` (`redact_error_text`) | `10 / 10` (`100%`) | `0.153 ms` | `0.402 ms` |
| **`WEBMCP_OVERSIZED_FILE` + `stdio`** (`v0.2`) | `4 MiB` cap + JSON-RPC × `10` | `10 / 10` (`100%`) | `0.326 ms` | `0.489 ms` |
| **`WEBMCP_UNREDACTED_ERROR_PATH`** (`v0.2`) | `4` JS/TS + Py AST fixtures × `10` | `40 / 40` (`100%`) | `0.407 ms` | `0.587 ms` |
| **Clean Controls (HTML / JS / Py)** | `7` synthetic controls × `10` | `70 / 70` (`0% FP`) | `0.148 ms` | `0.781 ms` |
| **Warm MCP `stdio` JSON-RPC (`v0.2`)** | `8` code fixtures × `10` (`80` calls) | `80 / 80` (`100%`) | `0.284 ms` | `0.703 ms` |
| **Audit: `barogroove` + `myshippedpy` MCP** | `8` `.py` files each × `5` | `PASS` (`0` blocking) | `66.4 ms` / `64.5 ms` | `77.3 ms` / `78.3 ms` |
| **Audit: `netdev-mcp-gateway` (`mcp_gateway`)** | `12` `.py` files × `5` (post-fix) | `PASS` (`0` blocking) | `155.4 ms` | `187.7 ms` |
| **Audit: `jerome-paquay-bio`** | `5` HTML/JS/Py files × `5` | `FAIL` (`2` HTML `<form>`) | `218.6 ms` | `286.3 ms` |

Running `webmcp-lint` `v0.2.0` against `mcp-gateway/mcp_gateway` before our hardening patch flagged **`11` `CRITICAL` `WEBMCP_UNREDACTED_ERROR_PATH` findings** in `app.py`, where success handlers scrubbed payloads with `redact_text(...)` while error branches handed raw `str(exc)` to `make_error_envelope(...)`. After routing every exception, `URLError`, and transport failure through `redact_url()` and `redact_text()`, all `12` files passed with zero findings. Across `jerome-paquay-bio`, `barogroove`, and `myshippedpy`, Python AST analysis produced **zero false positives**.

---

## Verify Locally in Three Commands

Download and run the self-test suite, directory audit, and hardened JSON-RPC `stdio` server on any Python `3.11+` machine with zero `pip install` steps:

```bash
curl -fsSLO https://web3.netdev.be/downloads/webmcp_lint.py

# 1. Run all 30 deterministic fixtures (expected: 30/30 passed, exit 0)
python3 webmcp_lint.py --self-test

# 2. Audit your own HTML, JS/TS, or Python MCP directory (exit 0 PASS, exit 2 FAIL)
python3 webmcp_lint.py --target ./src/mcp_server --strict

# 3. Verify stdio error-path redaction live over JSON-RPC
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"lint_directory","arguments":{"path":"/missing/https://user:secret@git.example/r?token=tok123 invalid-remote"}}}' \
  | python3 webmcp_lint.py --stdio
```

Notice that the final probe passes a fake credential URL inside a nonexistent path and returns a redacted `isError: true` JSON-RPC payload containing `[REDACTED]@git.example/r?[REDACTED] [REDACTED_TRAILING_ERROR]`—never echoing `secret`, `tok123`, or `invalid-remote`.

---

## Trade-Offs and Limits of Static AST

Zero-dependency static analysis runs fast enough for pre-commit hooks, yet a clean `exit 0` never proves runtime safety:

| Audit Surface | What `webmcp_lint.py` `v0.2.0` Catches | What Requires Runtime / Other Tools |
| :--- | :--- | :--- |
| **Intra-file Python AST (`except`, `returncode != 0`, `isError`)** | Asymmetric redactor usage and raw `exc.stderr` / `str(exc)` returns inside a single `.py` file | Cross-module helper taint chains and dynamic middleware wrappers |
| **JS/TS `catch` & `.catch()` Blocks** | Balanced brace extraction inside `registerTool`, `provideContext`, and MCP `server.tool` handlers | Deeply nested promise chains or obfuscated error wrappers |
| **Package & Runtime Pinning** | `mcp-server-git < 2026.12.25` and `@modelcontextprotocol/server-filesystem < 2.6.0` in code/configs | Base image Python `3.10` checks in `Dockerfile` / CI YAML (use `CS-MCP-002` or container linters) |
| **Secret Values in Live Errors** | Self-hardened `redact_error_text()` across `serve_stdio()` and `lint_target()` | Every production MCP server must call `redact_url()` / `redact_text()` at its own error boundary |

As Brussels storm clouds roll across the canal toward New Year's Eve, the lesson from `GHSA-wmqp-mjqx-wrvr` is direct: **any redactor limited to `return ok` is cosmetic.** Put the exact same redaction boundary on `except`, `catch`, `stderr`, and `isError: true`, pin `Python >= 3.11`, and let AST checks catch regressions before merge.

*Runnable GitHub Actions YAML, `mcp_config.json`, the bounded file reader excerpt, and failure modes live in the [DEV.to builder companion](https://dev.to/jpaquay/building-webmcp-lint-v020-python-ast-error-path-audits-ghsa-wmqp-mjqx-wrvr-hardening-4cf0).*

---

## Sources & References

- **Advisory (`GHSA-wmqp-mjqx-wrvr` / `mcp-server-git` `2026.12.25`):** [GitHub Advisory GHSA-wmqp-mjqx-wrvr](https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-wmqp-mjqx-wrvr)
- **MCP Reference Servers `v2.10.0` (`server-filesystem@2.6.0`):** [modelcontextprotocol/servers Releases](https://github.com/modelcontextprotocol/servers/releases)
- **Downloadable Linter (`v0.2.0`):** [`webmcp_lint.py`](/downloads/webmcp_lint.py)
- **Related Post:** [Stop Letting Agents Scrape Your Buttons: Shipping `webmcp-lint` (`v0.1.0`)](/2026-12-19-stop-letting-agents-scrape-buttons-webmcp-lint/)

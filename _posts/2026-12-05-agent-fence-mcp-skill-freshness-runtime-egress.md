---
layout: post
title: "Runbooks Rot, and So Do Agent Skills: Shipping agent-fence-mcp"
subtitle: "Why day-one supply-chain scans miss six-week skill drift and ambient TCP 443 egress—and a zero-dependency Python MCP server that enforces freshness and runtime confinement on Google Cloud."
description: "Static supply-chain scanners catch poisoned SKILL.md files at git clone time, but fail when production code drifts or coding agents inherit cloud credentials and open TCP 443 egress. Build and run agent-fence-mcp with Git freshness checks, environment scrubbing, default-deny egress rules, and Google Cloud VPC-SC, Model Armor, and Agent Anomaly Detection."
date: 2026-12-05 13:30:00 +0100
categories: [AI Agents, Security, Cloud Architecture, Open Source, Brussels]
tags: [jerome-paquay, cybersecurity, cloud-computing, software-engineering, 2020s, brussels, belgium, europe, ai-agents, cloud-agents, mcp, agent-sandbox, model-armor, cloud-run, cloud-build, ligne-claire]
author: Jerome CG Paquay
image: /assets/img/posts/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress-hero.webp
heroImage: /assets/img/posts/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress-hero.webp
cover-img: /assets/img/posts/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress-hero.webp
thumbnail-img: /assets/img/posts/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress-hero.webp
share-img: /assets/img/posts/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress-hero.webp
comments: true
social-share: true
readtime: true
---

> **Quick Answer:** Static agent scanners catch tampered `SKILL.md` and MCP configs on day one, but leave two runtime blind spots wide open: skills that silently drift behind production code, and coding agents that inherit full shell secrets with unrestricted outbound `TCP 443` egress. Running a deterministic `agent-fence-mcp` gate enforces Git-backed skill freshness, scrubs child environments, and locks outbound hosts before handing high-risk tool calls to an isolated Google Cloud sandbox in `europe-west1`.

## Berlaymont Bollards, Stale Inspection Stickers, and the Unlocked Loading Dock

It is a crisp early-December Saturday morning along *Rue de la Loi* in Brussels. Pale winter mist still clings to the stone bollards outside the European Quarter as I lean the Ahooga against a brick gatehouse wall and take the first sip of an **espresso doppio**.

Walk past any institutional building around Schuman and you notice two separate layers of discipline. Front-lobby badge checks keep strangers out on day one. Around the back, however, is the loading dock—the service bay where crates actually move in and out every week. Nobody cares how spotless last month's lobby sign-in ledger looks if the inspection sticker on the loading bay expired six weeks ago and crates of unredacted dossiers can roll straight out into the alley.

Two weeks ago, in [Shipping mcp-skill-guard](/2026-11-21-mcp-skill-guard-supply-chain-auditor/), we locked the front lobby: pinning canonical `SHA-256` hashes over `SKILL.md`, `AGENTS.md`, hooks, and `mcp_config.json` before a coding agent wakes up. That stops install-time tampering and silent rug pulls cold.

Yet spend six weeks running real local and cloud agents against active production repositories, and two quieter failure modes walk straight past the front desk:

1. **Your skills rot faster than your wiki ever did.** As [incident.io noted this week](https://incident.io/blog/runbooks-rot-your-agents-skills-will-too) (*Runbooks rot. Your agent's skills will too.*), an engineer refactors a payment settlement signature, renames a Cloud Run flag, or changes a rollback procedure on Tuesday—and nobody touches `skills/payments-triage/SKILL.md`. Unlike a human operator who pauses and frowns at a weird flag at 03:00, an autonomous agent obeys the stale Markdown with polite confidence.
2. **Your runtime inherits the keys to the kingdom.** Open a local coding harness or spin up a cloud runner, and child `stdio` MCP servers quietly inherit `GITHUB_TOKEN`, `GOOGLE_APPLICATION_CREDENTIALS`, `AWS_SECRET_ACCESS_KEY`, `SSH_AUTH_SOCK`, and wide-open outbound `TCP 443`. One indirect prompt injection inside an issue comment or external webpage turns ambient environment inheritance into silent exfiltration.

![Belgian Ligne Claire editorial illustration of a dark-steel Brussels European Quarter loading-dock gatehouse in cool winter mist with Jerome CG Paquay holding a steaming espresso doppio beside his parked chalk-white Ahooga e-bike; overhead, a brass mechanical date-stamper suspends a green tag FRESH beside yellowed STALE and red BLOCK tags, while a striped EGRESS barrier halts a rolling ENV crate on a steel conveyor](/assets/img/posts/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress-hero.webp)
*Early-December morning behind Rue de la Loi: parked beside the Ahooga with an espresso doppio, the loading-dock gatehouse enforces both runtime checks—a brass date-stamper marks valid manifests `FRESH` while stamping drifted ones `STALE` and `BLOCK`, and a striped `EGRESS` barrier halts an unguarded `ENV` crate before it ever reaches the alley.*

**Atelier Note:** This *How-To* for **The Builder** (DevSecOps, AppSec, and platform engineers) is the runtime follow-up to [mcp-skill-guard](/2026-11-21-mcp-skill-guard-supply-chain-auditor/) and Part 2 of our **MCP Hygiene Trilogy** alongside [tool-diet-mcp](/2026-12-16-tool-diet-mcp-progressive-context-disclosure/). All synthetic fixtures target `cymbal-payments-service` in `europe-west1`.
{: .box-note}

---

## Why Runtime Confinement Became Unavoidable

Four operational signals converged across production engineering teams in early December:

- **Agent identities outpaced runtime guardrails:** Infisical reported [active AI agents grew 174× in a single year](https://infisical.com/blog/ai-agent-identity-growth-2026), while GitGuardian mapped the [OWASP Top 10 for Agentic Applications 2026](https://blog.gitguardian.com/owasp-top-10-agentic-applications/) directly back to ambient credential inheritance.
- **Invisible egress kept burning developers:** Viral disclosures around unexpected coding-tool telemetry ([`1,616` pts](https://news.ycombinator.com/item?id=50385272)), silent plugin auto-installs ([`1,533` pts](https://news.ycombinator.com/item?id=50354960)), and inference provider data incidents ([`297` pts](https://news.ycombinator.com/item?id=50595554)) all share one root cause: **giving probabilistic models ambient secrets and unrestricted network reach.**
- **Deterministic gates beat LLM self-policing:** As WorkOS noted in [Why Workato wraps agents in deterministic workflows](https://workos.com/blog/workato-deterministic-workflows-for-agents), reliable systems never ask a model to verify its own freshness or network perimeter.
- **Google Cloud shipped two runtime layers for the cloud perimeter:** [Semantic governance policies](https://developers.googleblog.com/did-the-user-ask-for-this-securing-ai-agents-against-intent-hijacking-with-semantic-governance-policies/) cut AgentDojo indirect prompt-injection success from **`48.7%` to `0.9%`** on Gemini 2.5 Flash, while [Agent Anomaly Detection's Token Misuse detector](https://developers.googleblog.com/catch-token-misuse-with-agent-anomaly-detection/) catches runaway loops and token spikes.

Before a tool call ever reaches a cloud gateway, nothing locally asks two boring questions: *has the code this skill describes changed since sign-off, and is the runner handing this MCP server ambient secrets and an open `TCP 443` pipe?*

| Blind Spot | Static Scan (`mcp-skill-guard`) | Six Weeks Later | Deterministic Runtime Fix (`agent-fence-mcp`) |
| :--- | :--- | :--- | :--- |
| **Skill & Runbook Rot** | Day-one `SHA-256` matches lockfile | `src/payments/api.py` changes; untouched `SKILL.md` stays hash-valid | Check `last_verified`/`max_age_days` + `git rev-list --count <sha>..HEAD -- <tracks>`; fail closed (`BLOCK`) |
| **Ambient Secrets** | No hardcoded token in `mcp_config.json` | Child `stdio` server inherits shell `os.environ` (`GITHUB_TOKEN`, GCP/AWS keys) | Flag exposed secret **names only** (never values) and launch children via `build_fenced_env()` |
| **Open `TCP 443` Egress** | No `curl \| bash` in Markdown | Prompt-injected call posts data externally or hits `169.254.169.254` | Default-deny local host check (blocking metadata & raw IPs) + Cloud Run `VPC-SC` in production |

---

## Reference Architecture on Google Cloud (`europe-west1`)

Keep deterministic checks in **Tier-0 code** (fast, zero-LLM-cost, fail-closed) and delegate high-risk execution to an isolated, keyless perimeter in Belgium (`europe-west1`):

![Google Cloud Dendrite architecture diagram of the Runtime Skill Freshness and Egress Fence showing four zones: 1. Developer and Cloud Agent Entry, 2. agent-fence-mcp Gate with TTL Check, Git Drift, Env Scrubber, and Host Allowlist, 3. Isolated Cloud Runtime in europe-west1 with Agent Gateway, Model Armor, Semantic Governance, Cloud Run gVisor Sandbox, VPC-SC, and Agent Anomaly Detection, and 4. CI, Trust and Telemetry backed by Cloud Build, Secret Manager, Cloud KMS, and Cloud Audit Logs](/assets/img/posts/2026-12-05-agent-fence-mcp-skill-freshness-runtime-egress-arch.webp)
*The 4-zone runtime fence (`europe-west1` Belgium): `agent-fence-mcp` enforces TTL freshness, Git drift, env scrubbing, and host allowlists before remote tools cross **Agent Gateway**, **Model Armor**, and **Semantic Governance** into a gVisor **Cloud Run** sandbox locked inside **VPC Service Controls**.*

1. **Zone 1 (Agent Entry):** Local `stdio` harnesses and CI runners load `SKILL.md` / `AGENTS.md` alongside repository code.
2. **Zone 2 (`agent-fence-mcp` Tier-0 Gate):** Rejects missing metadata, expired TTLs, or tracked Git drift (`CODE_DRIFT`), flags inherited secret names without echoing values, and denies unallowlisted or metadata SSRF hosts.
3. **Zone 3 (Cloud Runtime in `europe-west1`):** **Agent Gateway**, **Model Armor**, and **Semantic Governance** guard a non-root gVisor **Cloud Run** sandbox inside **VPC Service Controls**, watched by **Agent Anomaly Detection**.
4. **Zone 4 (CI & Trust Anchor):** **Cloud Build** blocks drifted PRs (`exit 2`), **Secret Manager** injects scoped runtime secrets into Cloud Run, and **Cloud KMS** + **Cloud Audit Logs** anchor provenance.

---

## The Runtime Fence Contract: How `agent-fence-mcp` Works

First, annotate high-risk repository skills with four lines of YAML frontmatter so **freshness becomes a verifiable contract** rather than a hope:

```markdown
---
name: payments-triage
last_verified: 2026-12-05
max_age_days: 30
verified_commit: 8a1f3c9b2e4d
tracks: [src/payments/api.py, deploy/cloudrun.yaml]
---
```

Instead of asking an LLM to police its own staleness or shell environment, [`/downloads/agent_fence_mcp.py`](/downloads/agent_fence_mcp.py) (zero third-party dependencies, Python 3.11+ stdlib over MCP JSON-RPC 2.0 `--stdio`, `--self-test`, and blocking CI CLI) enforces one fail-closed **Tier-0 contract** (excerpt from `/downloads/agent_fence_mcp.py`):

```python
# WHY: Fail closed (exit 2 / BLOCK) on skill TTL expiry, Git ancestry drift,
# ambient secret inheritance, or unallowlisted outbound hosts before tool dispatch.
def build_fenced_env(raw_env: dict[str, str], allow_extra: set[str] | None = None) -> dict[str, str]:
    """Scrub child stdio MCP environments down to SAFE_BASE_ENV + explicit allowlist."""
    allowed = set(SAFE_BASE_ENV) | (allow_extra or set())
    return {k: v for k, v in raw_env.items() if k in allowed}

def evaluate_egress_host(host: str, allowlist: set[str]) -> tuple[bool, str]:
    """Default-deny egress: block cloud metadata IPs, raw IPs, and unallowlisted domains."""
    normalized = host.strip().lower().rstrip(".")
    if not normalized:
        return False, "EMPTY_HOST"
    if normalized in BLOCKED_METADATA_HOSTS:
        return False, "METADATA_SSRF_BLOCKED"
    for pattern in allowlist:
        p = pattern.strip().lower().rstrip(".")
        if normalized == p or (p.startswith("*.") and normalized.endswith(p[1:])):
            return True, f"MATCHED:{p}"
    return False, "HOST_NOT_ALLOWLISTED"

def audit_runtime_posture(repo_path: Path, allow_hosts: list[str], candidate_urls: list[str] | None = None) -> dict:
    """Combine Git freshness + egress checks; emit exposed secret NAMES only (never values)."""
    freshness = check_skill_freshness(repo_path)
    egress = audit_sandbox_egress(dict(os.environ), allow_hosts, candidate_urls, repo_path)
    verdict = "PASS" if (freshness["verdict"] == "PASS" and egress["verdict"] == "PASS") else "BLOCK"
    return {"verdict": verdict, "repo": str(repo_path), "freshness": freshness, "egress": egress}
```

Three design rules hold this contract together: **zero secret echoing** (diagnostics report variable names only, never values), **real Git ancestry over `mtime`** (checkout timestamps lie; `git rev-list --count` does not), and **one binary for two gates** (`--stdio` locally, `--audit` with `exit 2` in Cloud Build).

**Runnable Download & DEV.to Companion:** Download standalone [`/downloads/agent_fence_mcp.py`](/downloads/agent_fence_mcp.py) (Python 3.11+, 0 deps; run `python3 agent_fence_mcp.py --self-test` for `5/5` fail-closed security tests, exit `0`). Full `cloudbuild.yaml`, Cloud Run + VPC-SC commands, and failure-modes matrix live in the [DEV.to Builder Companion](https://dev.to/jpaquay/building-agent-fence-mcp-a-zero-dependency-git-skill-freshness-runtime-egress-gate-in-python-8p8).
{: .box-note}

---

## When NOT to Rely on a User-Space Fence (Honest Exit-Ramp Table)

A user-space Python MCP gate is fast, readable, and kills the two most common operational blind spots in minutes—**and it is strictly NOT a kernel sandbox.** Know exactly where each control stops:

| Control Layer | What It Stops Deterministically | Where It Loses (When NOT to Rely on It Alone) |
| :--- | :--- | :--- |
| **Static scanner (`mcp-skill-guard`)** | Install-time `SKILL.md` injections, invisible Unicode, remote schema rug pulls | Six-week code drift after `git clone`; runtime secret leakage over `os.environ` or `TCP 443` |
| **User-space gate (`agent-fence-mcp`)** | Expired skill TTLs, Git code drift on `tracks:`, inherited shell env vars, unallowlisted config hosts | Malicious binaries or untrusted subprocesses opening raw sockets directly—user-space checks **never** replace kernel/microVM isolation |
| **MicroVM / gVisor + Cloud Run + `VPC-SC`** | Container escapes, arbitrary outbound `TCP 443`, metadata SSRF, cross-tenant blast radius | Offline laptop-only hacking with no cloud control plane (see Boxd's [MicroVM vs. container breakdown](https://boxd.sh/blog/microvm/)) |
| **Model Armor + Semantic Governance + Anomaly Detection** | Indirect natural-language intent hijacking (`48.7% → 0.9%` on AgentDojo) and runaway token loops | Replacing deterministic IAM, Secret Manager scoping, or Git-pinned CI gates |

> **Benchmark Honesty Note:** Tested locally on Linux (`Python 3.13.18`) across **`n = 25`** invocations against a Git-initialized `cymbal-payments-service` fixture plus **5/5** automated fail-closed security tests (47-day expired TTL, 1-commit Git code drift, 3 ambient secrets scrubbed with zero value leakage, metadata SSRF `169.254.169.254`, raw IPs, and unallowlisted URLs): **`p50 = 32.4 ms` / `p95 = 36.2 ms`** warm `--stdio`, and **`p50 = 175.5 ms` / `p95 = 203.6 ms`** cold CLI subprocess. Monorepos with deep Git histories will run slower—measure locally before wiring into every pre-commit hook.

---

## Railway Tracks to Compass: Your 15-Minute Loading-Dock Audit

```bash
curl -sSLO https://web3.netdev.be/downloads/agent_fence_mcp.py
python3 agent_fence_mcp.py --self-test                          # 5/5 security checks (exit 0)
python3 agent_fence_mcp.py . --allow-host=*.europe-west1.run.app # exit 0 PASS / exit 2 BLOCK
```

1. **Audit your ambient shell (3 min):** Run `python3 agent_fence_mcp.py . --allow-host=*.europe-west1.run.app` from your coding terminal and inspect `ambient_secret_names`.
2. **Pin `tracks:` on your riskiest skill (7 min):** Add `last_verified`, `max_age_days: 30`, `verified_commit`, and 2–3 dependent files to one deployment `SKILL.md`; touch a tracked file on a scratch branch and watch it exit **`2` (`CODE_DRIFT`)**.
3. **Lock remote egress (5 min):** On every `europe-west1` MCP service, verify `--no-allow-unauthenticated`, `--vpc-egress=all-traffic`, and `--set-secrets=...`—paired with **Model Armor** and **Semantic Governance**.

---

## Locking the Gate Behind Rue de la Loi

The espresso doppio is gone, the winter mist over the European Quarter has lifted into pale sunlight, and I wheel the Ahooga back onto the cycle lane.

Good platform security is rarely glamorous. Pin your skills at the front lobby with `mcp-skill-guard`, stamp their freshness and lock the loading dock with `agent-fence-mcp`, and let gVisor, `VPC Service Controls`, and Semantic Governance hold the heavy perimeter in `europe-west1`. No pride, no theatre—just putting things in order before a drifted runbook or an open socket does it for you.

---

## Further Reading & Public Sources

- **incident.io:** [Runbooks rot. Your agent's skills will too.](https://incident.io/blog/runbooks-rot-your-agents-skills-will-too) · **WorkOS:** [Why Workato wraps agents in deterministic workflows](https://workos.com/blog/workato-deterministic-workflows-for-agents)
- **Google Developers Blog:** [Semantic governance policies](https://developers.googleblog.com/did-the-user-ask-for-this-securing-ai-agents-against-intent-hijacking-with-semantic-governance-policies/) · [Token Misuse in Agent Anomaly Detection](https://developers.googleblog.com/catch-token-misuse-with-agent-anomaly-detection/) · [Internal Cloud Run MCP servers with Gemini Enterprise](https://developers.googleblog.com/how-to-securely-connect-internal-cloud-run-mcp-servers-to-gemini-enterprise/)
- **Security & Sandboxing:** [Boxd: MicroVM vs. container](https://boxd.sh/blog/microvm/) · [Infisical: AI Agent Identity Growth](https://infisical.com/blog/ai-agent-identity-growth-2026) · [GitGuardian: OWASP Top 10 for Agentic Applications 2026](https://blog.gitguardian.com/owasp-top-10-agentic-applications/)
- **Companion Atelier reads:** [mcp-skill-guard](/2026-11-21-mcp-skill-guard-supply-chain-auditor/) · [tool-diet-mcp](/2026-12-16-tool-diet-mcp-progressive-context-disclosure/) · [Tear Down the Scaffolding](/2026-11-26-agent-harness-ablation-playbook/) · [IAP Proxy Guard](/2026-09-20-cloud-security-baselining-gcp-waf-iap-proxy-guard-codemender/)

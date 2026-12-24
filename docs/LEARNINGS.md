# Engineering Learnings & Operational Notes — `jpaquay.github.io`

| Field | Value |
| :--- | :--- |
| **Module** | `Apps/jpaquay.github.io` |
| **Primary Region** | `europe-west1` |
| **Author Identity** | `jpaquay+github@gmail.com` |
| **Last Audited** | `2026-11-04` |

---

## 1. Architecture & Operational Learnings

- **Documentation Standard**: Standardized on lowercase `docs/` (`docs/LEARNINGS.md`) and canonical `AGENTS.md` with relative `GEMINI.md -> AGENTS.md` and `CLAUDE.md -> AGENTS.md` symlinks under the 3-Tier Workspace Architecture.
- **Security & FinOps Baseline**: Enforces least-privilege IAM, Secret Manager credential loading, regional anchoring in `europe-west1`, and bounded query/API resource guards.
- **AI Model Baseline**: Targets `gemini-2.5-pro` for agentic reasoning and evaluation workflows and `gemini-2.5-flash` for low-latency multimodal synthesis where applicable.
- **Canonical Mirror & Portal Honesty (2026-12-24)**: `_includes/canonical-url.html` + `_includes/head.html` map every Jekyll post/page on `blog.netdev.be` to its canonical `https://web3.netdev.be/...` URL alongside a top mirror banner in `_includes/header.html`. `public/index.html` (`netdev.be` portal) clearly labels the `v3.netdev.be` Aether iframe, adds ISO dates and clickable post links to the X static snapshot, uses a click-to-play `youtube-nocookie` facade instead of a black autoplay iframe, and points `/go/devfest` & `/go/gh` to `https://web3.netdev.be/garage/...`.
- **Jekyll Accessibility & Polish (2026-12-24)**: Added descriptive post-title `aria-label` / `alt` attributes to `_layouts/home.html` thumbnails and `[Read More]` links, stripped leading ```` ```text ```` / code fences from truncated excerpts, set descriptive `share-title` on `index.html`, renamed `"be healthier"` to `"Google Health"`, and harmonized `aboutme.md` (`Jerome CG Paquay`, `Customer Engineering Manager & Cloud Architect @ Google Cloud`, sized avatar placeholder).

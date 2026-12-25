---
layout: page
title: About Jerome CG Paquay
subtitle: Customer Engineering Manager & Cloud Architect @ Google Cloud · 30+ years in IT · Brussels
cover-img: /assets/img/ai_act_transparency_provenance_map.webp
thumbnail-img: /assets/img/author.jpg
share-img: /assets/img/author.jpg
tags: [about, story, architecture, google-cloud, pqc, sre]
readtime: true
---

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://images.credly.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;600&family=IBM+Plex+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">

<style>
.nd-about-wrap {
  --nd-bg-page: #faf6ee;
  --nd-bg-surface: #fffdf9;
  --nd-bg-subtle: #f2ece0;
  --nd-ink-1: #111827;
  --nd-ink-2: #475569;
  --nd-ink-3: #526072;
  --nd-border: rgba(30, 41, 59, 0.22);
  --nd-border-ink: #1e293b;
  --nd-accent: #0369a1;
  --nd-accent-hover: #075985;
  --nd-accent-soft: #f0f9ff;
  --nd-emerald: #047857;
  --nd-emerald-soft: #ecfdf5;
  --nd-amber: #92400e;
  --nd-amber-soft: #fffbeb;
  --nd-crimson: #b91c1c;
  --nd-crimson-soft: #fef2f2;
  --nd-font-display: 'Space Grotesk', system-ui, -apple-system, sans-serif;
  --nd-font-sans: 'IBM Plex Sans', 'Open Sans', system-ui, -apple-system, sans-serif;
  --nd-font-mono: 'Fira Code', ui-monospace, SFMono-Regular, monospace;
  font-family: var(--nd-font-sans);
  color: var(--nd-ink-1);
  display: flex;
  flex-direction: column;
  gap: 2.4rem;
}
.nd-about-wrap h2, .nd-about-wrap h3, .nd-about-wrap h4 {
  font-family: var(--nd-font-display);
  color: var(--nd-ink-1);
  letter-spacing: -0.015em;
}
.nd-section-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.6rem 1.25rem;
  padding-bottom: 0.65rem;
  margin-bottom: 1.35rem;
  border-bottom: 1px solid var(--nd-border);
}
.nd-section-head h3 {
  margin: 0;
  font-size: 1.55rem;
  font-weight: 600;
}
.nd-kicker {
  font-family: var(--nd-font-mono);
  font-size: 0.74rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--nd-accent);
}
.nd-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.22rem 0.68rem;
  border-radius: 9999px;
  font-family: var(--nd-font-mono);
  font-size: 0.72rem;
  font-weight: 600;
  background: var(--nd-accent-soft);
  color: var(--nd-accent);
  border: 1px solid rgba(3, 105, 161, 0.26);
}
.nd-turing-btn {
  cursor: pointer;
  transition: border-color 0.15s ease, transform 0.15s ease;
}
.nd-turing-btn:hover {
  border-color: var(--nd-accent);
  transform: translateY(-1px);
}
.nd-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.42rem;
  padding: 0.5rem 0.95rem;
  border-radius: 10px;
  border: 1px solid var(--nd-border);
  font-family: var(--nd-font-sans);
  font-size: 0.88rem;
  font-weight: 600;
  text-decoration: none !important;
  cursor: pointer;
  transition: transform 0.15s ease, background-color 0.15s ease, border-color 0.15s ease;
}
.nd-btn-primary {
  background: var(--nd-accent);
  color: #ffffff !important;
  border-color: var(--nd-accent);
}
.nd-btn-primary:hover {
  background: var(--nd-accent-hover);
  transform: translateY(-1px);
}
.nd-btn-secondary {
  background: var(--nd-bg-surface);
  color: var(--nd-ink-1) !important;
}
.nd-btn-secondary:hover {
  background: var(--nd-accent-soft);
  color: var(--nd-accent) !important;
  border-color: var(--nd-accent);
  transform: translateY(-1px);
}

/* Hero + Flagship Profile Plate */
.nd-hero-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(290px, 340px);
  gap: 2rem;
  align-items: center;
  padding-bottom: 1.9rem;
  border-bottom: 1px solid var(--nd-border);
}
.nd-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin-bottom: 0.85rem;
}
.nd-hero-title {
  margin: 0 0 0.7rem 0;
  font-size: clamp(1.9rem, 3.2vw, 2.55rem);
  font-weight: 700;
  line-height: 1.15;
}
.nd-hero-accent {
  color: var(--nd-accent);
}
.nd-hero-lead {
  margin: 0 0 1.25rem 0;
  font-size: 1.02rem;
  line-height: 1.65;
  color: var(--nd-ink-2);
}
.nd-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.55rem;
}
.nd-socials {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  margin-left: 0.2rem;
}
.nd-social-circle {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: 1px solid var(--nd-border);
  background: var(--nd-bg-surface);
  color: var(--nd-ink-1) !important;
  text-decoration: none !important;
  transition: border-color 0.16s ease, color 0.16s ease, background-color 0.16s ease, transform 0.16s ease;
}
.nd-social-circle:hover {
  border-color: var(--nd-accent);
  color: var(--nd-accent) !important;
  background: var(--nd-accent-soft);
  transform: translateY(-2px);
}
.nd-proof-strip {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.6rem;
  margin-top: 1.25rem;
}
.nd-proof-cell {
  padding: 0.62rem 0.72rem;
  border-radius: 10px;
  background: var(--nd-bg-subtle);
  border: 1px solid var(--nd-border);
  display: flex;
  flex-direction: column;
  gap: 0.12rem;
}
.nd-proof-val {
  font-family: var(--nd-font-mono);
  font-size: 0.88rem;
  font-weight: 700;
  color: var(--nd-ink-1);
}
.nd-proof-lbl {
  font-size: 0.72rem;
  color: var(--nd-ink-2);
  line-height: 1.3;
}

/* Flagship 260x260 Portrait Plate */
.nd-profile-plate {
  padding: 1.55rem 1.4rem 1.35rem;
  text-align: center;
  background: var(--nd-bg-surface);
  border: 1.5px solid var(--nd-border-ink);
  border-radius: 12px;
  box-shadow: 4px 4px 0 var(--nd-border-ink);
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}
.nd-profile-plate:hover {
  transform: translate(-1px, -1px);
  box-shadow: 5px 5px 0 var(--nd-accent);
}
.nd-avatar-frame {
  position: relative;
  width: min(260px, 100%);
  aspect-ratio: 1;
  margin: 0 auto 1.1rem;
}
.nd-avatar-img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 18px;
  border: 3px solid var(--nd-border-ink);
  background: var(--nd-bg-subtle);
  box-shadow: 0 8px 24px -10px rgba(17, 24, 39, 0.24);
  transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1);
}
.nd-avatar-frame:hover .nd-avatar-img {
  transform: scale(1.03) rotate(1deg);
}
.nd-avatar-badge {
  position: absolute;
  bottom: -10px;
  right: -10px;
  width: 44px;
  height: 44px;
  padding: 0;
  border-radius: 50%;
  background: var(--nd-bg-surface);
  border: 2.5px solid var(--nd-border-ink);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
  line-height: 1;
  box-shadow: 0 2px 6px rgba(17, 24, 39, 0.16);
  cursor: pointer;
  z-index: 3;
  transition: transform 0.2s ease, background-color 0.2s ease;
}
.nd-avatar-badge:hover {
  transform: scale(1.12) rotate(-8deg);
  background: var(--nd-accent-soft);
}
.nd-profile-name {
  margin: 0 0 0.22rem 0;
  font-size: 1.25rem;
  font-weight: 700;
}
.nd-profile-meta {
  margin: 0 0 0.4rem 0;
  font-family: var(--nd-font-mono);
  font-size: 0.78rem;
  color: var(--nd-ink-2);
}
.nd-profile-motto {
  margin: 0;
  min-height: 2.4em;
  font-size: 0.85rem;
  font-style: italic;
  color: var(--nd-accent);
  transition: opacity 0.16s ease;
}

/* Philosophy Card */
.nd-philosophy-card {
  padding: 1.4rem 1.6rem;
  background: var(--nd-bg-surface);
  border: 1px solid var(--nd-border);
  border-radius: 12px;
  box-shadow: 0 2px 0 rgba(30, 41, 59, 0.08);
  font-size: 1.01rem;
  line-height: 1.7;
  color: var(--nd-ink-2);
}
.nd-philosophy-card p {
  margin: 0 0 0.9rem 0;
}
.nd-philosophy-card p:last-child {
  margin-bottom: 0;
}

/* Traits & Credly */
.nd-traits-cloud {
  display: flex;
  flex-wrap: wrap;
  gap: 0.48rem;
  margin-bottom: 1.35rem;
}
.nd-trait-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.36rem;
  padding: 0.32rem 0.75rem;
  border-radius: 9999px;
  background: var(--nd-bg-surface);
  border: 1px solid var(--nd-border);
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--nd-ink-1);
}
.nd-credly-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1rem;
}
.nd-credly-card {
  display: flex;
  align-items: stretch;
  gap: 0.9rem;
  padding: 1.05rem;
  border-radius: 12px;
  background: var(--nd-bg-surface);
  border: 1px solid var(--nd-border);
  box-shadow: 0 2px 0 rgba(30, 41, 59, 0.08);
  text-decoration: none !important;
  color: inherit !important;
  transition: transform 0.16s ease, border-color 0.16s ease;
}
.nd-credly-card:hover {
  transform: translateY(-2px);
  border-color: var(--nd-accent);
}
.nd-credly-img {
  width: 64px;
  height: 64px;
  object-fit: contain;
  flex-shrink: 0;
  align-self: flex-start;
  border-radius: 6px;
  background: #ffffff;
  padding: 0.2rem;
  border: 1px solid var(--nd-border);
}
.nd-credly-info {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-width: 0;
}
.nd-credly-issuer {
  font-family: var(--nd-font-mono);
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--nd-accent);
}
.nd-credly-info h4 {
  margin: 0.12rem 0 0.28rem 0;
  font-size: 1.02rem;
  font-weight: 600;
  line-height: 1.25;
}
.nd-credly-info p {
  margin: 0 0 0.55rem 0;
  font-size: 0.83rem;
  color: var(--nd-ink-2);
  line-height: 1.45;
}
.nd-credly-verify {
  margin-top: auto;
  font-family: var(--nd-font-mono);
  font-size: 0.74rem;
  font-weight: 700;
  color: var(--nd-accent);
}

/* Periodic Table of Derived Skills + Stack Synthesizer */
.nd-ptable-block {
  margin-top: 1.75rem;
  padding: 1.25rem 1.35rem;
  background: var(--nd-bg-surface);
  border: 1px solid var(--nd-border);
  border-radius: 12px;
  box-shadow: 0 2px 0 rgba(30, 41, 59, 0.08);
  display: flex;
  flex-direction: column;
  gap: 1.05rem;
}
.nd-ptable-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 0.75rem 1.15rem;
}
.nd-ptable-head h4 {
  margin: 0.15rem 0 0.2rem 0;
  font-size: 1.24rem;
  font-weight: 600;
}
.nd-ptable-sub {
  margin: 0;
  font-size: 0.87rem;
  color: var(--nd-ink-2);
  max-width: 64ch;
}
.nd-filter-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 0.42rem;
}
.nd-filter-btn {
  padding: 0.34rem 0.76rem;
  border-radius: 9999px;
  border: 1px solid var(--nd-border);
  background: var(--nd-bg-subtle);
  color: var(--nd-ink-2);
  font-family: var(--nd-font-sans);
  font-size: 0.8rem;
  font-weight: 600;
  cursor: pointer;
  transition: border-color 0.15s ease, background-color 0.15s ease, color 0.15s ease;
}
.nd-filter-btn:hover {
  border-color: var(--nd-accent);
  color: var(--nd-ink-1);
}
.nd-filter-btn[aria-pressed='true'] {
  background: var(--nd-accent);
  border-color: var(--nd-accent);
  color: #ffffff;
}
.nd-filter-btn[data-family-filter='agentic'][aria-pressed='true'] {
  background: var(--nd-emerald);
  border-color: var(--nd-emerald);
}
.nd-filter-btn[data-family-filter='security'][aria-pressed='true'] {
  background: var(--nd-crimson);
  border-color: var(--nd-crimson);
}
.nd-filter-btn[data-family-filter='human'][aria-pressed='true'] {
  background: var(--nd-amber);
  border-color: var(--nd-amber);
}
.nd-ptable-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 0.5rem;
}
.nd-ptable-tile {
  --tile-accent: var(--nd-accent);
  --tile-soft: var(--nd-accent-soft);
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.22rem;
  padding: 0.52rem 0.58rem;
  min-height: 78px;
  border-radius: 10px;
  border: 1.5px solid var(--nd-border);
  background: var(--nd-bg-subtle);
  color: var(--nd-ink-1);
  text-align: left;
  cursor: pointer;
  transition: border-color 0.15s ease, box-shadow 0.15s ease, background-color 0.15s ease, transform 0.14s ease;
}
.nd-ptable-tile[data-family='agentic'] {
  --tile-accent: var(--nd-emerald);
  --tile-soft: var(--nd-emerald-soft);
}
.nd-ptable-tile[data-family='security'] {
  --tile-accent: var(--nd-crimson);
  --tile-soft: var(--nd-crimson-soft);
}
.nd-ptable-tile[data-family='human'] {
  --tile-accent: var(--nd-amber);
  --tile-soft: var(--nd-amber-soft);
}
.nd-ptable-tile[hidden] {
  display: none;
}
.nd-ptable-tile:hover {
  border-color: var(--tile-accent);
  background: var(--tile-soft);
  transform: translateY(-1px);
}
.nd-ptable-tile[aria-pressed='true'] {
  border-color: var(--tile-accent);
  background: var(--tile-soft);
  box-shadow: 0 0 0 2px var(--tile-accent);
}
.nd-ptable-top {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-family: var(--nd-font-mono);
  font-size: 0.66rem;
  color: var(--nd-ink-2);
}
.nd-ptable-mult {
  font-weight: 700;
  padding: 0.04rem 0.28rem;
  border-radius: 5px;
  background: var(--nd-bg-surface);
  border: 1px solid var(--nd-border);
}
.nd-ptable-tile[data-endorsements='2'] .nd-ptable-mult {
  color: var(--tile-accent);
  border-color: var(--tile-accent);
}
.nd-ptable-symbol {
  font-family: var(--nd-font-display);
  font-size: 1.25rem;
  font-weight: 700;
  line-height: 1.05;
  color: var(--tile-accent);
}
.nd-ptable-short {
  font-size: 0.7rem;
  font-weight: 600;
  line-height: 1.2;
}
.nd-synth-panel {
  padding: 1rem 1.1rem;
  border-radius: 10px;
  background: var(--nd-bg-subtle);
  border: 1px solid var(--nd-border);
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}
.nd-synth-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.6rem 0.9rem;
}
.nd-synth-slots {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.38rem;
}
.nd-synth-slot {
  display: inline-flex;
  align-items: center;
  padding: 0.26rem 0.58rem;
  border-radius: 6px;
  border: 1px dashed var(--nd-border);
  background: var(--nd-bg-surface);
  font-family: var(--nd-font-mono);
  font-size: 0.75rem;
  color: var(--nd-ink-2);
}
.nd-synth-slot.is-filled {
  border-style: solid;
  border-color: var(--nd-accent);
  color: var(--nd-ink-1);
  font-weight: 700;
  cursor: pointer;
}
.nd-synth-plus {
  font-family: var(--nd-font-mono);
  font-weight: 700;
  color: var(--nd-ink-3);
}
.nd-synth-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.38rem;
}
.nd-synth-chip {
  padding: 0.28rem 0.64rem;
  border-radius: 9999px;
  border: 1px solid var(--nd-border);
  background: var(--nd-bg-surface);
  color: var(--nd-ink-1);
  font-size: 0.76rem;
  font-weight: 600;
  cursor: pointer;
}
.nd-synth-chip:hover {
  border-color: var(--nd-accent);
  background: var(--nd-accent-soft);
  color: var(--nd-accent);
}
.nd-synth-readout {
  padding: 0.85rem 0.95rem;
  border-radius: 10px;
  background: var(--nd-bg-surface);
  border: 1px solid var(--nd-border);
  display: flex;
  flex-direction: column;
  gap: 0.38rem;
}
.nd-synth-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.42rem 0.7rem;
}
.nd-synth-formula {
  font-family: var(--nd-font-mono);
  font-size: 0.8rem;
  font-weight: 700;
  padding: 0.14rem 0.48rem;
  border-radius: 6px;
  background: var(--nd-accent-soft);
  color: var(--nd-accent);
}
.nd-synth-title {
  margin: 0;
  font-size: 1.08rem;
  font-weight: 600;
}
.nd-synth-stability {
  margin-inline-start: auto;
  font-family: var(--nd-font-mono);
  font-size: 0.74rem;
  font-weight: 700;
  color: var(--nd-emerald);
}
.nd-synth-verdict {
  margin: 0;
  font-size: 0.87rem;
  color: var(--nd-ink-1);
  line-height: 1.5;
}
.nd-synth-provenance {
  margin: 0;
  font-family: var(--nd-font-mono);
  font-size: 0.74rem;
  color: var(--nd-ink-2);
}

/* Chronological Programming Lifeline Timeline (Distinct Format for blog.) */
.nd-chron-wrap {
  display: flex;
  flex-direction: column;
  gap: 1.35rem;
  margin-top: 1.1rem;
}
.nd-era-group[hidden] {
  display: none;
}
.nd-era-banner {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.25rem 0.75rem;
  border-radius: 9999px;
  background: var(--nd-bg-subtle);
  border: 1px solid var(--nd-border);
  font-family: var(--nd-font-mono);
  font-size: 0.73rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--nd-accent);
  margin-bottom: 0.85rem;
}
.nd-chron-rail {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 0.95rem;
  padding-left: 1.65rem;
  border-left: 2px solid var(--nd-border);
}
.nd-chron-entry {
  position: relative;
  display: grid;
  grid-template-columns: 78px minmax(0, 1fr);
  gap: 0.85rem;
  align-items: start;
}
.nd-chron-entry[hidden] {
  display: none;
}
.nd-chron-node {
  position: absolute;
  left: -2.06rem;
  top: 0.95rem;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--nd-accent);
  border: 2.5px solid #ffffff;
  box-shadow: 0 0 0 2px var(--nd-accent);
}
.nd-chron-year {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0.28rem 0.55rem;
  margin-top: 0.55rem;
  border-radius: 8px;
  background: var(--nd-accent-soft);
  border: 1px solid rgba(3, 105, 161, 0.28);
  font-family: var(--nd-font-mono);
  font-size: 0.78rem;
  font-weight: 700;
  color: var(--nd-accent);
}
.nd-chron-card {
  padding: 0.95rem 1.15rem;
  background: var(--nd-bg-surface);
  border: 1px solid var(--nd-border);
  border-radius: 12px;
  box-shadow: 0 2px 0 rgba(30, 41, 59, 0.08);
  transition: border-color 0.15s ease, transform 0.15s ease;
}
.nd-chron-card:hover {
  border-color: var(--nd-accent);
  transform: translateX(3px);
}
.nd-chron-card h4 {
  margin: 0 0 0.32rem 0;
  font-size: 1.02rem;
  font-weight: 600;
}
.nd-chron-card p {
  margin: 0 0 0.65rem 0;
  font-size: 0.89rem;
  line-height: 1.5;
  color: var(--nd-ink-2);
}
.nd-tag-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
}
.nd-mini-tag {
  font-family: var(--nd-font-mono);
  font-size: 0.71rem;
  font-weight: 600;
  padding: 0.15rem 0.48rem;
  border-radius: 6px;
  background: var(--nd-bg-subtle);
  border: 1px solid var(--nd-border);
  color: var(--nd-ink-2);
}

/* Garage CTA + Public Node Strip */
.nd-garage-cta {
  display: flex;
  align-items: center;
  gap: 1.2rem;
  padding: 1.35rem 1.5rem;
  border-radius: 12px;
  background: var(--nd-bg-surface);
  border: 1px solid var(--nd-border);
  box-shadow: 0 2px 0 rgba(30, 41, 59, 0.08);
  text-decoration: none !important;
  color: inherit !important;
  transition: transform 0.16s ease, border-color 0.16s ease;
}
.nd-garage-cta:hover {
  transform: translateY(-2px);
  border-color: var(--nd-accent);
}
.nd-garage-cta-icon {
  font-size: 2.1rem;
  flex-shrink: 0;
}
.nd-garage-cta h4 {
  margin: 0 0 0.3rem 0;
  font-size: 1.2rem;
  font-weight: 600;
}
.nd-garage-cta p {
  margin: 0 0 0.45rem 0;
  font-size: 0.91rem;
  color: var(--nd-ink-2);
}
.nd-garage-cta-link {
  font-family: var(--nd-font-mono);
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--nd-accent);
}
.nd-garage-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin-top: 0.9rem;
}
.nd-garage-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.32rem 0.72rem;
  border-radius: 9999px;
  background: var(--nd-bg-subtle);
  border: 1px solid var(--nd-border);
  font-family: var(--nd-font-mono);
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--nd-ink-1) !important;
  text-decoration: none !important;
}
.nd-garage-pill:hover {
  border-color: var(--nd-accent);
  background: var(--nd-accent-soft);
  color: var(--nd-accent) !important;
}

/* Sister Portfolio Spotlight */
.nd-cli-spotlight {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 1rem 1.4rem;
  padding: 1.1rem 1.3rem;
  background: var(--nd-bg-surface);
  border: 1px solid var(--nd-border);
  border-radius: 12px;
  box-shadow: 0 2px 0 rgba(30, 41, 59, 0.08);
}
.nd-cli-spotlight h4 {
  margin: 0.2rem 0 0.25rem 0;
  font-size: 1.15rem;
}
.nd-cli-spotlight p {
  margin: 0;
  font-size: 0.88rem;
  color: var(--nd-ink-2);
}
.nd-curl-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.42rem 0.78rem;
  border-radius: 10px;
  background: var(--nd-bg-subtle);
  border: 1px solid var(--nd-border);
  font-family: var(--nd-font-mono);
  font-size: 0.79rem;
  color: var(--nd-ink-1);
  cursor: pointer;
}
.nd-curl-pill:hover {
  border-color: var(--nd-accent);
  color: var(--nd-accent);
}

/* Experience Timeline */
.nd-exp-timeline {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 1.1rem;
  padding-left: 1.45rem;
  border-left: 2px solid var(--nd-border);
}
.nd-exp-item {
  position: relative;
}
.nd-exp-dot {
  position: absolute;
  left: -1.86rem;
  top: 1.15rem;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--nd-accent);
  border: 2px solid #ffffff;
}
.nd-exp-card {
  padding: 1.15rem 1.3rem;
  background: var(--nd-bg-surface);
  border: 1px solid var(--nd-border);
  border-radius: 12px;
  box-shadow: 0 2px 0 rgba(30, 41, 59, 0.08);
}
.nd-exp-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 0.45rem 1rem;
  margin-bottom: 0.55rem;
}
.nd-exp-role {
  margin: 0;
  font-size: 1.18rem;
  font-weight: 600;
}
.nd-exp-company {
  margin: 0.12rem 0 0 0;
  font-size: 0.92rem;
  font-weight: 700;
  color: var(--nd-accent);
}
.nd-exp-date {
  font-family: var(--nd-font-mono);
  font-size: 0.75rem;
  font-weight: 600;
  padding: 0.18rem 0.58rem;
  border-radius: 9999px;
  background: var(--nd-bg-subtle);
  border: 1px solid var(--nd-border);
  color: var(--nd-ink-2);
}
.nd-exp-body {
  margin: 0 0 0.75rem 0;
  font-size: 0.92rem;
  color: var(--nd-ink-2);
}

@media (max-width: 960px) {
  .nd-hero-grid {
    grid-template-columns: 1fr;
  }
  .nd-credly-grid {
    grid-template-columns: 1fr;
  }
}
@media (max-width: 620px) {
  .nd-proof-strip {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .nd-chron-entry {
    grid-template-columns: 1fr;
    gap: 0.35rem;
  }
  .nd-chron-year {
    width: fit-content;
    margin-top: 0;
  }
  .nd-garage-cta {
    flex-direction: column;
    align-items: flex-start;
  }
  .nd-synth-stability {
    margin-inline-start: 0;
  }
}
</style>

<div class="nd-about-wrap">

<section class="nd-hero-grid" id="about">
<div>
<div class="nd-badges">
<span class="nd-pill">Customer Engineering Manager &amp; Cloud Architect @ Google Cloud</span>
<button type="button" class="nd-pill nd-turing-btn" id="nd-turing-btn" title="Run quick human verification check">Turing Test Verified Human ✓</button>
</div>

<h2 class="nd-hero-title">Hi, I&rsquo;m <span class="nd-hero-accent">Jerome CG Paquay</span> 👋</h2>

<p class="nd-hero-lead">Building trusted relationships with people by listening to their needs and meeting them where they are in their transformation. Solving tough engineering problems and accelerating organizations to the next step in digitalization.</p>

<div class="nd-actions">
<a href="mailto:jpaquay+hugo@gmail.com" class="nd-btn nd-btn-primary">✉️ Email Jerome</a>
<a href="https://web3.netdev.be/garage/#simulators" target="_self" class="nd-btn nd-btn-secondary">⚡ Interactive Labs</a>
<div class="nd-socials" aria-label="Social Links">
<a href="https://github.com/jpaquay" target="_blank" rel="noopener noreferrer" title="GitHub" aria-label="GitHub" class="nd-social-circle">
<svg viewBox="0 0 24 24" aria-hidden="true" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"></path><path d="M9 18c-4.51 2-5-2-7-2"></path></svg>
</a>
<a href="https://twitter.com/jpaquay" target="_blank" rel="noopener noreferrer" title="X / Twitter" aria-label="X / Twitter" class="nd-social-circle">
<svg viewBox="0 0 24 24" aria-hidden="true" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4l11.733 16H20L8.267 4z"></path><path d="M4 20l6.768-6.768m2.46-2.46L20 4"></path></svg>
</a>
<a href="https://linkedin.com/in/jeromepaquay" target="_blank" rel="noopener noreferrer" title="LinkedIn" aria-label="LinkedIn" class="nd-social-circle">
<svg viewBox="0 0 24 24" aria-hidden="true" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"></path><rect x="2" y="9" width="4" height="12"></rect><circle cx="4" cy="4" r="2"></circle></svg>
</a>
<a href="https://dev.to/jpaquay" target="_blank" rel="noopener noreferrer" title="DEV.to" aria-label="DEV.to" class="nd-social-circle">
<svg viewBox="0 0 24 24" aria-hidden="true" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"></path><path d="M7 8v8h2.5c2 0 3.5-1 3.5-4s-1.5-4-3.5-4H7z"></path><path d="M17 8l-2.5 8h-1L11 8"></path></svg>
</a>
</div>
</div>

<div class="nd-proof-strip" aria-label="Atelier telemetry highlights">
<div class="nd-proof-cell"><span class="nd-proof-val">30+ yrs</span><span class="nd-proof-lbl">In IT · Est. 1996</span></div>
<div class="nd-proof-cell"><span class="nd-proof-val">1991 → 2026+</span><span class="nd-proof-lbl">C64 to Agent Swarms</span></div>
<div class="nd-proof-cell"><span class="nd-proof-val">31 Elements</span><span class="nd-proof-lbl">9 Credly Badges</span></div>
<div class="nd-proof-cell"><span class="nd-proof-val">9 Nodes · 7 Labs</span><span class="nd-proof-lbl">Zero-Auth Garage</span></div>
</div>
</div>

<div class="nd-profile-plate">
<div class="nd-avatar-frame">
<img src="/assets/img/author.jpg" alt="Jerome CG Paquay" class="nd-avatar-img" width="260" height="260" loading="eager" fetchpriority="high" decoding="async">
<button type="button" class="nd-avatar-badge" id="nd-badge-btn" aria-label="Cycle Brussels Atelier motto" title="Click to cycle Atelier motto">🍃</button>
</div>
<h3 class="nd-profile-name">Handsome Genius ™</h3>
<p class="nd-profile-meta">Brussels, Belgium 🇧🇪 · 30+ Years in IT</p>
<p class="nd-profile-motto" id="nd-profile-motto">&ldquo;Hakuna matata — take it easy, no worries&rdquo;</p>
</div>
</section>

<section id="philosophy">
<div class="nd-section-head">
<h3>Philosophy &amp; Leadership 📖</h3>
<span class="nd-kicker">30+ years in IT · Est. 1996</span>
</div>

<div class="nd-philosophy-card">
<p>I&rsquo;m a passionate technologist with a recognized customer-centric attitude working for over 30 years in IT. I strive to provide my teams with the best solutions taking into account their needs and expectations.</p>
<p>This produced dozens of successful projects to launch and land. In my role, I&rsquo;ve been designing and developing architectures for on-premise and cloud-based systems to solve large global organizations&rsquo; business requirements.</p>
<p>I have a natural leadership that expresses best when organizing cross-functional teams around concrete goals. Born and raised in <a href="https://goo.gl/maps/Xhy4aBu1WYrbBHe97" target="_blank" rel="noopener noreferrer">Brussels, Belgium 🇧🇪</a>, <code>/net/dev</code> is my online garage.</p>
</div>
</section>

</div>

{: .box-note}
**Cybersecurity for the Quantum Era 🛡️⚡** — Quantum computers are expected to soon break traditional public-key cryptography (`RSA-2048` / `ECC`). Transitioning enterprise systems to Post-Quantum Cryptography (`FIPS 203/204` — `ML-KEM / Kyber` &amp; `Dilithium`) hybrid mode ensures long-term protection against store-now-decrypt-later attacks. Become [crypto-agile](https://cloud.google.com/blog/products/identity-security/how-google-is-preparing-for-a-post-quantum-world).

<div class="nd-about-wrap">

<section id="traits">
<div class="nd-section-head">
<h3>Verified Attributes &amp; Credentials 🎯</h3>
<span class="nd-kicker">Independently validated</span>
</div>

<div class="nd-traits-cloud">
<span class="nd-trait-badge">🌱 Eco Hacker</span>
<span class="nd-trait-badge">❤️ Dad of 3</span>
<span class="nd-trait-badge">🚴 I bike</span>
<span class="nd-trait-badge">🤝 I meet</span>
<span class="nd-trait-badge">📚 I learn</span>
<span class="nd-trait-badge">🧗 I climb</span>
<span class="nd-trait-badge">😄 I laugh</span>
<span class="nd-trait-badge">💻 I code</span>
<span class="nd-trait-badge">🧔 Great Beard</span>
<span class="nd-trait-badge">🧠 Handsome Genius ™</span>
<span class="nd-trait-badge">🛡️ Crypto-Agile</span>
<span class="nd-trait-badge">🎯 Turing Verified</span>
</div>

<div class="nd-credly-grid">
<a href="https://www.credly.com/badges/eaea15ea-eb91-4a22-84c5-53013f122ecf" target="_blank" rel="noopener noreferrer" class="nd-credly-card">
<img src="https://images.credly.com/images/71c579e0-51fd-4247-b493-d2fa8167157a/linkedin_thumb_image.png" alt="Google Cloud Professional Cloud Architect Certification" class="nd-credly-img" width="64" height="64" loading="lazy" decoding="async">
<div class="nd-credly-info">
<span class="nd-credly-issuer">Google Cloud</span>
<h4>Professional Cloud Architect</h4>
<p>Design, develop &amp; manage scalable, highly available, secure cloud architecture driving business outcomes.</p>
<span class="nd-credly-verify">Verify on Credly ↗</span>
</div>
</a>

<a href="https://www.credly.com/badges/2840fdb9-da00-4819-8a5a-f352ffb4f135" target="_blank" rel="noopener noreferrer" class="nd-credly-card">
<img src="https://images.credly.com/images/a45057f4-ec6b-4c13-ab9d-60f54b4fc7e2/linkedin_thumb_blob" alt="Accelerate 2026 Hackathon Participant" class="nd-credly-img" width="64" height="64" loading="lazy" decoding="async">
<div class="nd-credly-info">
<span class="nd-credly-issuer">Explore Google Cloud</span>
<h4>Accelerate 2026 Hackathon Participant</h4>
<p>Earned for hacking into the future &amp; accelerating cloud/AI architecture models at Accelerate 2026.</p>
<span class="nd-credly-verify">Verify on Credly ↗</span>
</div>
</a>

<a href="https://www.credly.com/badges/fa756e41-54a0-4dd0-8698-5167ceaf90f6" target="_blank" rel="noopener noreferrer" class="nd-credly-card">
<img src="https://images.credly.com/images/e5786f33-ff5b-4a0f-a4f0-48e025756d49/linkedin_thumb_blob" alt="Agentic AI Accreditation" class="nd-credly-img" width="64" height="64" loading="lazy" decoding="async">
<div class="nd-credly-info">
<span class="nd-credly-issuer">Explore Google Cloud</span>
<h4>Agentic AI Accreditation</h4>
<p>Earned for completing all three sections of the Elevate Agentic AI Capstone across Agents, Agentic Data &amp; Agentic Security.</p>
<span class="nd-credly-verify">Verify on Credly ↗</span>
</div>
</a>
</div>

<div class="nd-ptable-block" id="credly-skills">
<div class="nd-ptable-head">
<div>
<span class="nd-kicker">9 Credly Badges → 31 Elements</span>
<h4>Periodic Table of Derived Skills</h4>
<p class="nd-ptable-sub">Every skill derived from my public Credly badges (including two surprise Model Armor soft-skill cameos). Select 1 element to inspect provenance, or combine 2–3 in the <strong>Stack Synthesizer</strong>.</p>
</div>
<a href="https://www.credly.com/users/jerome-paquay/skills" target="_blank" rel="noopener noreferrer" class="nd-btn nd-btn-secondary">Verify on Credly ↗</a>
</div>

<div class="nd-filter-bar" role="group" aria-label="Filter derived skills by domain">
<button type="button" class="nd-filter-btn" data-family-filter="all" aria-pressed="true">All Elements (31)</button>
<button type="button" class="nd-filter-btn" data-family-filter="cloud" aria-pressed="false">Cloud Infra (11)</button>
<button type="button" class="nd-filter-btn" data-family-filter="agentic" aria-pressed="false">Agentic &amp; GenAI (11)</button>
<button type="button" class="nd-filter-btn" data-family-filter="security" aria-pressed="false">Zero-Trust Shield (4)</button>
<button type="button" class="nd-filter-btn" data-family-filter="human" aria-pressed="false">Human &amp; Hackathon (5)</button>
</div>

<div class="nd-ptable-grid" id="nd-ptable-grid"></div>

<div class="nd-synth-panel" id="nd-stack-synthesizer">
<div class="nd-synth-bar">
<div class="nd-synth-slots" id="nd-synth-slots" aria-label="Selected Stack Synthesizer elements">
<span class="nd-synth-slot">Slot 1</span>
<span class="nd-synth-plus" aria-hidden="true">+</span>
<span class="nd-synth-slot">Slot 2</span>
<span class="nd-synth-plus" aria-hidden="true">+</span>
<span class="nd-synth-slot">Slot 3</span>
</div>
<div class="nd-synth-actions">
<button type="button" class="nd-synth-chip" data-synth-preset="Kr,I,As">✨ Zero-Trust Agentic</button>
<button type="button" class="nd-synth-chip" data-synth-preset="Am,Ir,Se">🛡️ Model Armor Diplomacy</button>
<button type="button" class="nd-synth-chip" data-synth-preset="Ag,Ds,As">🔥 Elevate Capstone</button>
<button type="button" class="nd-synth-chip" id="nd-synth-random-btn">🎲 Random</button>
<button type="button" class="nd-synth-chip" id="nd-synth-clear-btn">Clear</button>
</div>
</div>

<div class="nd-synth-readout" id="nd-synth-readout" aria-live="polite">
<div class="nd-synth-head">
<span class="nd-synth-formula" id="nd-synth-formula">Stack Synthesizer</span>
<h4 class="nd-synth-title" id="nd-synth-title">Pick 2–3 Credly elements above (or try a preset)</h4>
<span class="nd-synth-stability" id="nd-synth-stability">14 ×2 reinforced · 17 ×1 2026 sprint</span>
</div>
<p class="nd-synth-verdict" id="nd-synth-verdict">Combine classic 2018–2021 Cloud Infrastructure elements with 2026 Agentic AI, Zero-Trust Shield, or Human Transfer isotopes to synthesize an architectural compound.</p>
<p class="nd-synth-provenance" id="nd-synth-provenance">Source: https://www.credly.com/users/jerome-paquay/skills (9 public badges)</p>
</div>
</div>
</div>
</section>

<section id="lifeline">
<div class="nd-section-head">
<h3>Programming Lifeline (1991–2026+) 🚀</h3>
<span class="nd-kicker" id="nd-lifeline-count">12 / 12 milestones · Chronological Spine</span>
</div>

<div class="nd-filter-bar" role="group" aria-label="Filter chronological timeline by stack">
<button type="button" class="nd-filter-btn" data-lifeline-filter="all" aria-pressed="true">🌐 All Stack</button>
<button type="button" class="nd-filter-btn" data-lifeline-filter="programming" aria-pressed="false">💻 Programming &amp; Web</button>
<button type="button" class="nd-filter-btn" data-lifeline-filter="cloud" aria-pressed="false">☁️ Cloud &amp; Infra</button>
<button type="button" class="nd-filter-btn" data-lifeline-filter="ai" aria-pressed="false">🤖 AI &amp; ML</button>
<button type="button" class="nd-filter-btn" data-lifeline-filter="network" aria-pressed="false">🛡️ Network &amp; Security</button>
</div>

<div class="nd-chron-wrap" id="nd-lifeline-timeline">

<div class="nd-era-group" data-era="1990s">
<div class="nd-era-banner">1990s · 8-Bit &amp; Web Dawn</div>
<div class="nd-chron-rail">

<article class="nd-chron-entry" data-category="programming">
<div class="nd-chron-node" aria-hidden="true"></div>
<span class="nd-chron-year">1991</span>
<div class="nd-chron-card">
<h4>🕹️ Commodore 64 &amp; BASIC</h4>
<p>First after-school coding lessons. Typing POKE &amp; PEEK commands in BASIC on 8-bit hardware.</p>
<div class="nd-tag-row"><span class="nd-mini-tag">BASIC</span><span class="nd-mini-tag">C64</span></div>
</div>
</article>

<article class="nd-chron-entry" data-category="programming">
<div class="nd-chron-node" aria-hidden="true"></div>
<span class="nd-chron-year">1995</span>
<div class="nd-chron-card">
<h4>💻 First PC &amp; Web Dawn</h4>
<p>Pentium 133MHz, 64MB RAM. Writing MS Office Macros, MS Access DBs, VBScript, HTML, CSS, JavaScript, and Flash ActionScript.</p>
<div class="nd-tag-row"><span class="nd-mini-tag">HTML/CSS</span><span class="nd-mini-tag">JavaScript</span><span class="nd-mini-tag">ActionScript</span></div>
</div>
</article>

<article class="nd-chron-entry" data-category="programming">
<div class="nd-chron-node" aria-hidden="true"></div>
<span class="nd-chron-year">1997</span>
<div class="nd-chron-card">
<h4>🌐 56kbps Dial-Up &amp; LAMP Stack</h4>
<p>Building full-stack web applications with ASP.NET (IIS/Access), WAMP/LAMP, PHP, MySQL &amp; Bash scripts.</p>
<div class="nd-tag-row"><span class="nd-mini-tag">PHP</span><span class="nd-mini-tag">MySQL</span><span class="nd-mini-tag">Bash</span><span class="nd-mini-tag">ASP.NET</span></div>
</div>
</article>

<article class="nd-chron-entry" data-category="programming">
<div class="nd-chron-node" aria-hidden="true"></div>
<span class="nd-chron-year">1999</span>
<div class="nd-chron-card">
<h4>⚙️ Computer Science &amp; Systems</h4>
<p>University CS engineering. Deep dive into MATLAB, C, C++, Java, UML architectural design, x86 Assembler, and SQL database design.</p>
<div class="nd-tag-row"><span class="nd-mini-tag">C</span><span class="nd-mini-tag">C++</span><span class="nd-mini-tag">Java</span><span class="nd-mini-tag">Assembly</span><span class="nd-mini-tag">SQL</span></div>
</div>
</article>

</div>
</div>

<div class="nd-era-group" data-era="2000s">
<div class="nd-era-banner">2000s–2010s · Networks &amp; Cloud</div>
<div class="nd-chron-rail">

<article class="nd-chron-entry" data-category="network programming">
<div class="nd-chron-node" aria-hidden="true"></div>
<span class="nd-chron-year">2006</span>
<div class="nd-chron-card">
<h4>🐍 Python, Rust &amp; Cisco TCL</h4>
<p>Joined Cisco Systems. Scripting network infrastructure with Cisco IOS TCL, adopting Python, Rust, CoffeeScript, and server-side Node.js.</p>
<div class="nd-tag-row"><span class="nd-mini-tag">Python</span><span class="nd-mini-tag">Rust</span><span class="nd-mini-tag">Node.js</span><span class="nd-mini-tag">Cisco TCL</span></div>
</div>
</article>

<article class="nd-chron-entry" data-category="cloud ai">
<div class="nd-chron-node" aria-hidden="true"></div>
<span class="nd-chron-year">2018</span>
<div class="nd-chron-card">
<h4>☁️ Google Cloud, Go &amp; Machine Learning</h4>
<p>Joined Google Cloud as Customer Engineer. Scaling Go architectures, TensorFlow with Keras, Flutter cross-platform apps &amp; TypeScript.</p>
<div class="nd-tag-row"><span class="nd-mini-tag">Go</span><span class="nd-mini-tag">TensorFlow</span><span class="nd-mini-tag">TypeScript</span><span class="nd-mini-tag">Flutter</span></div>
</div>
</article>

</div>
</div>

<div class="nd-era-group" data-era="2020s">
<div class="nd-era-banner">2020s · Quantum &amp; Agentic AI</div>
<div class="nd-chron-rail">

<article class="nd-chron-entry" data-category="network ai">
<div class="nd-chron-node" aria-hidden="true"></div>
<span class="nd-chron-year">2021</span>
<div class="nd-chron-card">
<h4>🤖 Quantum Security &amp; Scratch Education</h4>
<p>PQC Crypto-Agility, Post-Quantum security design, and teaching fundamental block programming to the next generation with Scratch.</p>
<div class="nd-tag-row"><span class="nd-mini-tag">Scratch</span><span class="nd-mini-tag">PQC</span><span class="nd-mini-tag">GKE</span></div>
</div>
</article>

<article class="nd-chron-entry" data-category="ai">
<div class="nd-chron-node" aria-hidden="true"></div>
<span class="nd-chron-year">2022</span>
<div class="nd-chron-card">
<h4>⚡ GPT &amp; LLMs</h4>
<p>GPT &amp; Transformer architectures emerge. LLMs accelerate tech transformation, making the once-impossible possible.</p>
<div class="nd-tag-row"><span class="nd-mini-tag">BERT</span><span class="nd-mini-tag">GPT</span><span class="nd-mini-tag">LLMs</span></div>
</div>
</article>

<article class="nd-chron-entry" data-category="ai">
<div class="nd-chron-node" aria-hidden="true"></div>
<span class="nd-chron-year">2023</span>
<div class="nd-chron-card">
<h4>🧠 Open Weights &amp; Local LLMs</h4>
<p>Open-weight models explode (Llama, Gemma, Ollama). Running local LLM inference engines and MCP protocol integrations.</p>
<div class="nd-tag-row"><span class="nd-mini-tag">Gemini</span><span class="nd-mini-tag">MCP</span><span class="nd-mini-tag">Ollama</span></div>
</div>
</article>

<article class="nd-chron-entry" data-category="ai cloud">
<div class="nd-chron-node" aria-hidden="true"></div>
<span class="nd-chron-year">2024</span>
<div class="nd-chron-card">
<h4>🔮 Multimodal Gemini &amp; Vibe Coding</h4>
<p>1M+ token context windows, native multimodal reasoning (video/audio), and AI-driven engineering workflows taking flight.</p>
<div class="nd-tag-row"><span class="nd-mini-tag">Gemini</span><span class="nd-mini-tag">Vibe Coding</span><span class="nd-mini-tag">Agent Platform</span></div>
</div>
</article>

<article class="nd-chron-entry" data-category="ai cloud">
<div class="nd-chron-node" aria-hidden="true"></div>
<span class="nd-chron-year">2025</span>
<div class="nd-chron-card">
<h4>🐝 Agentic Revolution &amp; Swarms</h4>
<p>Multi-agent swarms working on long-running code refactoring, automated security audits, and complex science breakthroughs.</p>
<div class="nd-tag-row"><span class="nd-mini-tag">ADK Agents</span><span class="nd-mini-tag">DeepSeek</span><span class="nd-mini-tag">Unsloth</span></div>
</div>
</article>

<article class="nd-chron-entry" data-category="ai cloud network">
<div class="nd-chron-node" aria-hidden="true"></div>
<span class="nd-chron-year">2026+</span>
<div class="nd-chron-card">
<h4>🚀 Gemini 3.8 &amp; Autonomous AI Engineering</h4>
<p>Autonomous AI pair programmers &amp; SRE co-piloting. Deploying serverless multi-agent architectures with zero-downtime chaos resilience.</p>
<div class="nd-tag-row"><span class="nd-mini-tag">Gemini 3.8</span><span class="nd-mini-tag">Antigravity</span><span class="nd-mini-tag">SRE Chaos</span></div>
</div>
</article>

</div>
</div>

</div>
</section>

<section id="garage-cta">
<div class="nd-section-head">
<h3>Garage Mechanics &amp; Simulators 🛠️</h3>
<a href="https://web3.netdev.be/garage/" target="_self" class="nd-kicker">Open Garage →</a>
</div>

<a href="https://web3.netdev.be/garage/" target="_self" class="nd-garage-cta">
<span class="nd-garage-cta-icon" aria-hidden="true">🚀</span>
<div>
<h4>Explore the Garage (9 Public Web Properties) &amp; 7 Interactive Simulators</h4>
<p>Jump directly into 9 live public apps &amp; technical deep dives, plus 7 live SRE, PQC, SLSA L3/L4 &amp; EU AI Act sandboxes.</p>
<span class="nd-garage-cta-link">Open Garage Page (web3.netdev.be/garage/) →</span>
</div>
</a>

<div class="nd-garage-pills" aria-label="Public Garage Web Properties">
<a href="https://shelfbox.netdev.be" target="_self" class="nd-garage-pill">📚 shelfbox.netdev.be</a>
<a href="https://quiz.netdev.be" target="_self" class="nd-garage-pill">🎯 quiz.netdev.be</a>
<a href="https://bg.netdev.be" target="_self" class="nd-garage-pill">🎛️ bg.netdev.be</a>
<a href="https://fb.netdev.be" target="_self" class="nd-garage-pill">🔥 fb.netdev.be</a>
<a href="https://v3.netdev.be" target="_self" class="nd-garage-pill">☁️ v3.netdev.be</a>
<a href="https://beyond.netdev.be/" target="_self" class="nd-garage-pill">🚀 beyond.netdev.be</a>
<a href="https://netdev.be" target="_self" class="nd-garage-pill">🌐 netdev.be</a>
<a href="https://web3.netdev.be/" target="_self" class="nd-garage-pill">✍️ web3.netdev.be</a>
<a href="https://blog.netdev.be" target="_self" class="nd-garage-pill">📰 blog.netdev.be</a>
</div>
</section>

<section class="nd-cli-spotlight" aria-label="Interactive Bio and curl CLI">
<div>
<span class="nd-kicker">Sister Portfolio · Zero Auth</span>
<h4>Live Interactive Edition: jerome.paquay.org</h4>
<p>Includes the 5-act <em>Dr. Jekyll / Mr. Hyde</em> toggle, Vim IDE (<code>/cli</code>), OpenAPI Console, and a 24-bit TrueColor ANSI terminal view.</p>
</div>
<div>
<button type="button" class="nd-curl-pill" id="nd-copy-curl-btn" aria-label="Copy curl command for jerome.paquay.org" title="Click to copy curl command">
<span>$ curl -sL https://jerome.paquay.org</span>
<span id="nd-copy-curl-status">📋</span>
</button>
</div>
</section>

<section id="experience">
<div class="nd-section-head">
<h3>Work Experience 💼</h3>
<span class="nd-kicker">30+ years in IT · Enterprise &amp; Public Sector</span>
</div>

<div class="nd-exp-timeline">
<div class="nd-exp-item">
<div class="nd-exp-dot" aria-hidden="true"></div>
<div class="nd-exp-card">
<div class="nd-exp-header">
<div>
<h4 class="nd-exp-role">Customer Engineering Manager &amp; Cloud Architect</h4>
<div class="nd-exp-company">Google Cloud</div>
</div>
<span class="nd-exp-date">September 2018 – Present</span>
</div>
<p class="nd-exp-body">Cloud Architect for EU public sector. Partnering with innovative teams to design resilient Google Cloud Platform solutions, solve complex engineering challenges, and accelerate digital maturity.</p>
<div class="nd-tag-row">
<span class="nd-mini-tag">Google Cloud</span>
<span class="nd-mini-tag">Enterprise Architecture</span>
<span class="nd-mini-tag">EU Public Sector</span>
<span class="nd-mini-tag">Security &amp; Compliance</span>
</div>
</div>
</div>

<div class="nd-exp-item">
<div class="nd-exp-dot" aria-hidden="true"></div>
<div class="nd-exp-card">
<div class="nd-exp-header">
<div>
<h4 class="nd-exp-role">Systems Engineer / Solutions Architect</h4>
<div class="nd-exp-company">Cisco Systems</div>
</div>
<span class="nd-exp-date">June 2006 – August 2018</span>
</div>
<p class="nd-exp-body">Solutions Architect for EU institutions, NATO, and Belgian Governments. Engineered mission-critical networking, cybersecurity, and infrastructure solutions across large global organizations.</p>
<div class="nd-tag-row">
<span class="nd-mini-tag">Cisco</span>
<span class="nd-mini-tag">NATO &amp; EU Institutions</span>
<span class="nd-mini-tag">Network Security</span>
<span class="nd-mini-tag">Infrastructure</span>
</div>
</div>
</div>

<div class="nd-exp-item">
<div class="nd-exp-dot" aria-hidden="true"></div>
<div class="nd-exp-card">
<div class="nd-exp-header">
<div>
<h4 class="nd-exp-role">IT Manager</h4>
<div class="nd-exp-company">Missil Petroleum</div>
</div>
<span class="nd-exp-date">September 2002 – June 2006</span>
</div>
<p class="nd-exp-body">Responsible for end-to-end IT operations, infrastructure availability, and internal systems deployment.</p>
<div class="nd-tag-row">
<span class="nd-mini-tag">IT Management</span>
<span class="nd-mini-tag">Operations</span>
<span class="nd-mini-tag">Infrastructure</span>
</div>
</div>
</div>
</div>
</section>

</div>

<script id="nd-credly-data" type="application/json">
{
  "families": {
    "cloud": { "label": "Cloud Infra", "shortLabel": "Cloud Infra", "count": 11 },
    "agentic": { "label": "Agentic & GenAI", "shortLabel": "Agentic AI", "count": 11 },
    "security": { "label": "Zero-Trust Shield", "shortLabel": "Zero-Trust", "count": 4 },
    "human": { "label": "Human & Hackathon", "shortLabel": "Human Edge", "count": 5 }
  },
  "skills": [
    { "num": 1, "symbol": "Ca", "name": "Cloud Architecture", "short": "Cloud Arch", "family": "cloud", "endorsements": 2, "era": "2018–2021", "badges": ["Professional Cloud Architect Certification (2021)", "Professional Cloud Architect Certification (2018)"], "note": "Core GCP blueprint element — reinforced across two Professional Cloud Architect cycles." },
    { "num": 2, "symbol": "Co", "name": "Cloud Computing", "short": "Cloud Comp", "family": "cloud", "endorsements": 2, "era": "2018–2021", "badges": ["Professional Cloud Architect Certification (2021)", "Professional Cloud Architect Certification (2018)"] },
    { "num": 3, "symbol": "Gd", "name": "Google Cloud Platform (GCP)", "short": "GCP", "family": "cloud", "endorsements": 2, "era": "2018–2021", "badges": ["Professional Cloud Architect Certification (2021)", "Professional Cloud Architect Certification (2018)"] },
    { "num": 4, "symbol": "Kr", "name": "GKE", "short": "GKE", "family": "cloud", "endorsements": 2, "era": "2018–2021", "badges": ["Professional Cloud Architect Certification (2021)", "Professional Cloud Architect Certification (2018)"], "note": "From Raspberry Pi edge K3s clusters to Autopilot scale-to-zero fleets." },
    { "num": 5, "symbol": "Ne", "name": "Networking", "short": "Networking", "family": "cloud", "endorsements": 2, "era": "2018–2021", "badges": ["Professional Cloud Architect Certification (2021)", "Professional Cloud Architect Certification (2018)"] },
    { "num": 6, "symbol": "Sc", "name": "Scalability", "short": "Scalability", "family": "cloud", "endorsements": 2, "era": "2018–2021", "badges": ["Professional Cloud Architect Certification (2021)", "Professional Cloud Architect Certification (2018)"] },
    { "num": 7, "symbol": "Cs", "name": "Cloud Storage", "short": "Storage", "family": "cloud", "endorsements": 2, "era": "2018–2021", "badges": ["Professional Cloud Architect Certification (2021)", "Professional Cloud Architect Certification (2018)"] },
    { "num": 8, "symbol": "Db", "name": "Databases", "short": "Databases", "family": "cloud", "endorsements": 2, "era": "2018–2021", "badges": ["Professional Cloud Architect Certification (2021)", "Professional Cloud Architect Certification (2018)"] },
    { "num": 9, "symbol": "Mn", "name": "workload migration", "short": "Migration", "family": "cloud", "endorsements": 2, "era": "2018–2021", "badges": ["Professional Cloud Architect Certification (2021)", "Professional Cloud Architect Certification (2018)"] },
    { "num": 10, "symbol": "Dy", "name": "System Deployment", "short": "Sys Deploy", "family": "cloud", "endorsements": 1, "era": "2026", "badges": ["Deploy Gemini with Workspace Data Sources and Model Armor"], "note": "Production cutover discipline bonded with Model Armor guardrails." },
    { "num": 11, "symbol": "Cl", "name": "Google Cloud", "short": "Google Cloud", "family": "cloud", "endorsements": 1, "era": "2026", "badges": ["Accelerate 2026 Hackathon Participant"] },
    { "num": 12, "symbol": "At", "name": "AI Agents", "short": "AI Agents", "family": "agentic", "endorsements": 2, "era": "2026", "badges": ["Add Agents to Gemini", "Deploy an Agent with Agent Development Kit (ADK)"], "note": "Heavyweight 2026 agentic isotope — double-endorsed across Gemini & ADK." },
    { "num": 13, "symbol": "Ge", "name": "Gemini", "short": "Gemini", "family": "agentic", "endorsements": 2, "era": "2026", "badges": ["Add Agents to Gemini", "Extend Gemini with controlled generation and Tool use"] },
    { "num": 14, "symbol": "Ga", "name": "Generative AI", "short": "GenAI", "family": "agentic", "endorsements": 2, "era": "2026", "badges": ["Deploy and Evaluate Model Garden Models", "Extend Gemini with controlled generation and Tool use"] },
    { "num": 15, "symbol": "Ag", "name": "Agents", "short": "Agents", "family": "agentic", "endorsements": 1, "era": "2026", "badges": ["Agentic AI Accreditation"] },
    { "num": 16, "symbol": "Ds", "name": "Agentic Data", "short": "Agentic Data", "family": "agentic", "endorsements": 1, "era": "2026", "badges": ["Agentic AI Accreditation"] },
    { "num": 17, "symbol": "K", "name": "ADK", "short": "ADK", "family": "agentic", "endorsements": 1, "era": "2026", "badges": ["Add Agents to Gemini"] },
    { "num": 18, "symbol": "Pd", "name": "Agent Development Kit", "short": "Agent Dev Kit", "family": "agentic", "endorsements": 1, "era": "2026", "badges": ["Deploy an Agent with Agent Development Kit (ADK)"] },
    { "num": 19, "symbol": "Er", "name": "Agent Engine", "short": "Agent Engine", "family": "agentic", "endorsements": 1, "era": "2026", "badges": ["Deploy an Agent with Agent Development Kit (ADK)"] },
    { "num": 20, "symbol": "Fe", "name": "Function Calling", "short": "Func Calling", "family": "agentic", "endorsements": 1, "era": "2026", "badges": ["Extend Gemini with controlled generation and Tool use"] },
    { "num": 21, "symbol": "Mg", "name": "Model Garden", "short": "Model Garden", "family": "agentic", "endorsements": 1, "era": "2026", "badges": ["Deploy and Evaluate Model Garden Models"] },
    { "num": 22, "symbol": "In", "name": "Artificial Intelligence (AI)", "short": "AI", "family": "agentic", "endorsements": 1, "era": "2026", "badges": ["Deploy and Evaluate Model Garden Models"] },
    { "num": 23, "symbol": "Sg", "name": "Cloud Security", "short": "Cloud Sec", "family": "security", "endorsements": 2, "era": "2018–2021", "badges": ["Professional Cloud Architect Certification (2021)", "Professional Cloud Architect Certification (2018)"] },
    { "num": 24, "symbol": "I", "name": "Identity And Access Management (IAM)", "short": "IAM", "family": "security", "endorsements": 2, "era": "2018–2021", "badges": ["Professional Cloud Architect Certification (2021)", "Professional Cloud Architect Certification (2018)"], "note": "Least-privilege Zero-Trust backbone — pairs well with everything." },
    { "num": 25, "symbol": "As", "name": "agentic security", "short": "Agentic Sec", "family": "security", "endorsements": 1, "era": "2026", "badges": ["Agentic AI Accreditation"], "note": "Tool-call containment, MCP freshness guards, and prompt-injection defense." },
    { "num": 26, "symbol": "Se", "name": "Secure Environments", "short": "Secure Envs", "family": "security", "endorsements": 1, "era": "2026", "badges": ["Deploy Gemini with Workspace Data Sources and Model Armor"] },
    { "num": 27, "symbol": "W", "name": "Google Workspace", "short": "Workspace", "family": "human", "endorsements": 1, "era": "2026", "badges": ["Deploy Gemini with Workspace Data Sources and Model Armor"] },
    { "num": 28, "symbol": "Ac", "name": "Accelerate 2026", "short": "Accel 2026", "family": "human", "endorsements": 1, "era": "2026", "badges": ["Accelerate 2026 Hackathon Participant"] },
    { "num": 29, "symbol": "Hs", "name": "Hackathon", "short": "Hackathon", "family": "human", "endorsements": 1, "era": "2026", "badges": ["Accelerate 2026 Hackathon Participant"] },
    { "num": 30, "symbol": "Ir", "name": "Internal Relations", "short": "Internal Rel", "family": "human", "endorsements": 1, "era": "2026", "badges": ["Deploy Gemini with Workspace Data Sources and Model Armor"], "note": "Derived by Credly from Model Armor deployment — stakeholder alignment compiled to policy." },
    { "num": 31, "symbol": "Am", "name": "Dealing With Ambiguity", "short": "Ambiguity ★", "family": "human", "endorsements": 1, "era": "2026", "badges": ["Deploy Gemini with Workspace Data Sources and Model Armor"], "note": "Officially Credly-certified via the Model Armor badge. Essential fuel for Friday 17:55 deploys." }
  ],
  "recipes": [
    { "symbols": ["Am", "Ir"], "name": "Certified Model Armor Diplomacy", "stability": "99.999% Calm Under Pressure", "formulaTag": "Belgian Zwanze Compound", "verdict": "Both officially derived from the Model Armor badge — proofs that calm stakeholder alignment and ambiguity handling beat panic." },
    { "symbols": ["As", "I", "Kr"], "name": "Zero-Trust Agentic Cluster", "stability": "SLSA-Grade · Zero-Trust", "formulaTag": "Production Alloy (2018→2026)", "verdict": "Classic GKE + IAM discipline fused with 2026 Agentic Security. Sandboxed pods, strict tool fences, zero leaked secrets." },
    { "symbols": ["As", "Kr", "Sg"], "name": "Hardened Kubernetes Agent Mesh", "stability": "99.99% BeyondCorp Ready", "formulaTag": "Production Alloy (2018→2026)", "verdict": "Cloud Security + GKE + Agentic Security yields an autonomous workload runtime with cryptographic guardrails." },
    { "symbols": ["Fe", "Ge", "K"], "name": "Deterministic ADK Toolsmith", "stability": "Sub-20ms Tool Routing", "formulaTag": "2026 Agentic Compound", "verdict": "Gemini structured generation + Function Calling + ADK: agents invoke typed contracts instead of hallucinating flags." },
    { "symbols": ["At", "Fe", "Ge"], "name": "Grounded Multimodal Orchestrator", "stability": "Schema-Locked Inference", "formulaTag": "2026 Agentic Compound", "verdict": "Double-endorsed AI Agents and Gemini paired with controlled Function Calling for predictable multi-step execution." },
    { "symbols": ["Ag", "As", "Ds"], "name": "Elevate Agentic Capstone Triad", "stability": "Accredited 3/3 Capstone", "formulaTag": "Elevate Capstone Compound", "verdict": "Exact three-pillar formula of the Agentic AI Accreditation: Agents, Agentic Data, and Agentic Security." },
    { "symbols": ["As", "At", "Ds"], "name": "Sovereign Agentic Data Fabric", "stability": "DLP & Egress Audited", "formulaTag": "2026 Agentic Compound", "verdict": "High-autonomy AI Agents reading governed Agentic Data behind an Agentic Security inspection boundary." },
    { "symbols": ["Ga", "Ge", "Mg"], "name": "Multi-Model Evaluation Lab", "stability": "Benchmark Verified", "formulaTag": "2026 Model Garden Compound", "verdict": "Pairing Gemini with Model Garden open weights (Gemma, Claude, Llama) for side-by-side latency and cost tuning." },
    { "symbols": ["Ac", "Hs"], "name": "Place Jourdan Espresso Sprint", "stability": "Rapid Prototype Velocity", "formulaTag": "Hackathon Catalyst", "verdict": "Accelerate 2026 + Hackathon energy: take an architectural napkin sketch to working multi-agent demo before midnight." },
    { "symbols": ["Ca", "Ne", "Sc"], "name": "Continental Edge Backbone", "stability": "99.999% HA VRRP + Cloud", "formulaTag": "2018–2021 Cloud Foundation", "verdict": "Triple double-endorsed foundation: Cloud Architecture + Networking + Scalability across Brussels edge and europe-west1." },
    { "symbols": ["Cs", "Db", "Mn"], "name": "Zero-Downtime State Teleport", "stability": "Consistent Cutover", "formulaTag": "2018–2021 Cloud Foundation", "verdict": "Storage, Databases, and Workload Migration aligned for clean state transitions without dropping production traffic." },
    { "symbols": ["Am", "Se", "W"], "name": "Boardroom-Proof Model Armor", "stability": "Enterprise Safe", "formulaTag": "Workspace × Security Alloy", "verdict": "Workspace data sources inside Secure Environments, supervised by someone officially certified in Dealing With Ambiguity." },
    { "symbols": ["Er", "Pd", "Se"], "name": "Managed Runtime Sandbox", "stability": "Container-Isolated", "formulaTag": "ADK Runtime Compound", "verdict": "Agent Development Kit deployed cleanly into Agent Engine inside a Secure Environment perimeter." }
  ]
}
</script>

<script>
(function () {
  var badgeBtn = document.getElementById('nd-badge-btn');
  var mottoEl = document.getElementById('nd-profile-motto');
  var mottos = [
    '“Hakuna matata — take it easy, no worries”',
    '“30+ years in IT: from C64 POKE 53280,0 to multi-agent swarms”',
    '“No pride, no fame — just putting things in order.”',
    '“Espresso doppio first. Calm error budgets second.”'
  ];
  var mottoIdx = 0;
  if (badgeBtn && mottoEl) {
    badgeBtn.addEventListener('click', function () {
      mottoIdx = (mottoIdx + 1) % mottos.length;
      mottoEl.style.opacity = '0.25';
      setTimeout(function () {
        mottoEl.textContent = mottos[mottoIdx];
        mottoEl.style.opacity = '1';
      }, 130);
    });
  }

  var turingBtn = document.getElementById('nd-turing-btn');
  if (turingBtn) {
    var turingBusy = false;
    turingBtn.addEventListener('click', function () {
      if (turingBusy) return;
      turingBusy = true;
      turingBtn.textContent = 'Checking espresso doppio levels…';
      setTimeout(function () {
        turingBtn.textContent = '✓ 100% Carbon-Based · Brussels Verified';
        setTimeout(function () {
          turingBtn.textContent = 'Turing Test Verified Human ✓';
          turingBusy = false;
        }, 3200);
      }, 500);
    });
  }

  var copyCurlBtn = document.getElementById('nd-copy-curl-btn');
  var copyCurlStatus = document.getElementById('nd-copy-curl-status');
  if (copyCurlBtn && copyCurlStatus && navigator.clipboard) {
    copyCurlBtn.addEventListener('click', function () {
      navigator.clipboard.writeText('curl -sL https://jerome.paquay.org').then(function () {
        copyCurlStatus.textContent = '✓ Copied';
        setTimeout(function () { copyCurlStatus.textContent = '📋'; }, 1800);
      }).catch(function () {});
    });
  }

  var lifelineBtns = Array.prototype.slice.call(document.querySelectorAll('[data-lifeline-filter]'));
  var chronEntries = Array.prototype.slice.call(document.querySelectorAll('#nd-lifeline-timeline .nd-chron-entry'));
  var eraGroups = Array.prototype.slice.call(document.querySelectorAll('#nd-lifeline-timeline .nd-era-group'));
  var lifelineCountEl = document.getElementById('nd-lifeline-count');
  lifelineBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var filter = btn.getAttribute('data-lifeline-filter') || 'all';
      lifelineBtns.forEach(function (b) {
        b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
      });
      var visible = 0;
      chronEntries.forEach(function (entry) {
        var cat = entry.getAttribute('data-category') || '';
        var show = filter === 'all' || cat.indexOf(filter) !== -1;
        entry.hidden = !show;
        if (show) visible += 1;
      });
      eraGroups.forEach(function (grp) {
        var anyVisible = Array.prototype.some.call(grp.querySelectorAll('.nd-chron-entry'), function (el) {
          return !el.hidden;
        });
        grp.hidden = !anyVisible;
      });
      if (lifelineCountEl) {
        lifelineCountEl.textContent = visible + ' / ' + chronEntries.length + ' milestones · Chronological Spine';
      }
    });
  });

  var dataEl = document.getElementById('nd-credly-data');
  var gridEl = document.getElementById('nd-ptable-grid');
  if (!dataEl || !gridEl) return;

  var pdata = JSON.parse(dataEl.textContent || '{}');
  var skills = Array.isArray(pdata.skills) ? pdata.skills : [];
  var recipes = Array.isArray(pdata.recipes) ? pdata.recipes : [];
  var families = pdata.families || {};
  var skillMap = {};
  var recipeMap = {};
  skills.forEach(function (sk) { skillMap[sk.symbol] = sk; });
  recipes.forEach(function (rec) {
    var k = (rec.symbols || []).slice().sort().join('+');
    recipeMap[k] = rec;
  });

  var tilesFrag = document.createDocumentFragment();
  var tiles = [];
  skills.forEach(function (sk) {
    var tile = document.createElement('button');
    tile.type = 'button';
    tile.className = 'nd-ptable-tile';
    tile.setAttribute('data-symbol', sk.symbol);
    tile.setAttribute('data-family', sk.family);
    tile.setAttribute('data-endorsements', String(sk.endorsements));
    tile.setAttribute('aria-pressed', 'false');
    tile.title = sk.name + ' — ' + sk.era + ' (×' + sk.endorsements + ' badge' + (sk.endorsements === 1 ? '' : 's') + ')';

    var top = document.createElement('span');
    top.className = 'nd-ptable-top';
    var numSpan = document.createElement('span');
    numSpan.textContent = (sk.num < 10 ? '0' : '') + String(sk.num);
    var multSpan = document.createElement('span');
    multSpan.className = 'nd-ptable-mult';
    multSpan.textContent = '×' + sk.endorsements;
    top.appendChild(numSpan);
    top.appendChild(multSpan);

    var sym = document.createElement('span');
    sym.className = 'nd-ptable-symbol';
    sym.textContent = sk.symbol;

    var shortSpan = document.createElement('span');
    shortSpan.className = 'nd-ptable-short';
    shortSpan.textContent = sk.short;

    tile.appendChild(top);
    tile.appendChild(sym);
    tile.appendChild(shortSpan);
    tiles.push(tile);
    tilesFrag.appendChild(tile);
  });
  gridEl.replaceChildren(tilesFrag);

  var famBtns = Array.prototype.slice.call(document.querySelectorAll('[data-family-filter]'));
  var presetBtns = Array.prototype.slice.call(document.querySelectorAll('[data-synth-preset]'));
  var slotsEl = document.getElementById('nd-synth-slots');
  var formulaEl = document.getElementById('nd-synth-formula');
  var titleEl = document.getElementById('nd-synth-title');
  var stabilityEl = document.getElementById('nd-synth-stability');
  var verdictEl = document.getElementById('nd-synth-verdict');
  var provEl = document.getElementById('nd-synth-provenance');
  var randomBtn = document.getElementById('nd-synth-random-btn');
  var clearBtn = document.getElementById('nd-synth-clear-btn');
  var selected = [];

  function subscriptFormula(items) {
    return items.map(function (sk) {
      return sk.symbol + (sk.endorsements >= 2 ? '₂' : '');
    }).join(' · ');
  }

  function uniqueBadges(items) {
    var seen = {};
    var out = [];
    items.forEach(function (sk) {
      (sk.badges || []).forEach(function (b) {
        if (!seen[b]) {
          seen[b] = true;
          out.push(b);
        }
      });
    });
    return out;
  }

  function synthesizeFallback(items) {
    var famSet = {};
    var eras = {};
    items.forEach(function (sk) {
      famSet[sk.family] = true;
      eras[sk.era] = true;
    });
    var fams = Object.keys(famSet);
    var hasOld = Boolean(eras['2018–2021']);
    var hasNew = Boolean(eras['2026']);
    var eraSpan = hasOld && hasNew ? '2018→2026 Hybrid Alloy' : (hasNew ? '2026 Sprint Compound' : '2018–2021 Foundation Compound');
    var totalPower = items.reduce(function (acc, sk) { return acc + (sk.endorsements || 1); }, 0);
    var names = items.map(function (sk) { return sk.short; }).join(' + ');
    var compoundName = names + ' Stack';
    var verdict = 'Synthesizes ' + items.map(function (sk) { return sk.name; }).join(', ') + ' across ' + fams.map(function (f) { return (families[f] && families[f].shortLabel) || f; }).join(' × ') + '.';
    if (famSet.human && famSet.agentic) {
      compoundName = 'Human-in-the-Loop ' + items[0].short + ' Rig';
      verdict = 'Pairs 2026 Agentic velocity with human-grade diplomacy and hackathon execution.';
    } else if (famSet.cloud && famSet.agentic && famSet.security) {
      compoundName = 'Sovereign Enterprise Agent Topology';
      verdict = 'Full-stack Ligne Claire triad: Cloud Infra + Agentic Runtime + Zero-Trust Guardrails.';
    } else if (famSet.cloud && famSet.security) {
      compoundName = 'Hardened Cloud Perimeter (' + items[0].short + ')';
      verdict = 'Classic Brussels enterprise cloud foundation reinforced with Zero-Trust controls.';
    } else if (famSet.agentic && famSet.security) {
      compoundName = 'Guarded Agentic Execution Loop';
      verdict = 'Autonomous agent capability bound to strict security and environment isolation.';
    }
    return { name: compoundName, stability: eraSpan + ' · Bond ×' + totalPower, verdict: verdict };
  }

  function renderSynthesizer() {
    tiles.forEach(function (tile) {
      var sym = tile.getAttribute('data-symbol') || '';
      tile.setAttribute('aria-pressed', selected.indexOf(sym) !== -1 ? 'true' : 'false');
    });

    if (slotsEl) {
      var slotFrag = document.createDocumentFragment();
      for (var i = 0; i < 3; i += 1) {
        if (i > 0) {
          var plus = document.createElement('span');
          plus.className = 'nd-synth-plus';
          plus.setAttribute('aria-hidden', 'true');
          plus.textContent = '+';
          slotFrag.appendChild(plus);
        }
        var sym = selected[i];
        if (sym && skillMap[sym]) {
          var slotBtn = document.createElement('button');
          slotBtn.type = 'button';
          slotBtn.className = 'nd-synth-slot is-filled';
          slotBtn.title = 'Click to remove ' + skillMap[sym].name;
          slotBtn.textContent = sym + ' · ' + skillMap[sym].short + ' ×';
          slotBtn.addEventListener('click', (function (targetSym) {
            return function () {
              selected = selected.filter(function (s) { return s !== targetSym; });
              renderSynthesizer();
            };
          })(sym));
          slotFrag.appendChild(slotBtn);
        } else {
          var emptySlot = document.createElement('span');
          emptySlot.className = 'nd-synth-slot';
          emptySlot.textContent = 'Slot ' + (i + 1);
          slotFrag.appendChild(emptySlot);
        }
      }
      slotsEl.replaceChildren(slotFrag);
    }

    var items = selected.map(function (s) { return skillMap[s]; }).filter(Boolean);
    if (!items.length) {
      formulaEl.textContent = 'Stack Synthesizer';
      titleEl.textContent = 'Pick 2–3 Credly elements above (or try a preset)';
      stabilityEl.textContent = '14 ×2 reinforced · 17 ×1 2026 sprint';
      verdictEl.textContent = 'Combine classic 2018–2021 Cloud Infrastructure elements with 2026 Agentic AI, Zero-Trust Shield, or Human Transfer isotopes to synthesize an architectural compound.';
      provEl.textContent = 'Source: https://www.credly.com/users/jerome-paquay/skills (9 public badges)';
      return;
    }

    if (items.length === 1) {
      var one = items[0];
      var famInfo = families[one.family] || {};
      var pad = one.num < 10 ? '0' : '';
      formulaEl.textContent = '[' + pad + one.num + ' · ' + one.symbol + '] ' + (famInfo.label || one.family);
      titleEl.textContent = one.name;
      stabilityEl.textContent = one.era + ' · ×' + one.endorsements + ' badge' + (one.endorsements === 1 ? '' : 's');
      verdictEl.textContent = one.note || 'Verified Credly element. Pick 1–2 more elements above to synthesize an architecture stack.';
      provEl.textContent = 'Credly badges: ' + uniqueBadges([one]).join(' • ');
      return;
    }

    var key = items.map(function (sk) { return sk.symbol; }).sort().join('+');
    var match = recipeMap[key];
    var result = match || synthesizeFallback(items);
    formulaEl.textContent = subscriptFormula(items) + (match ? ' · ' + match.formulaTag : '');
    titleEl.textContent = result.name;
    stabilityEl.textContent = result.stability;
    verdictEl.textContent = result.verdict;
    var badges = uniqueBadges(items);
    provEl.textContent = 'Backed by ' + badges.length + ' Credly badge' + (badges.length === 1 ? '' : 's') + ': ' + badges.join(' • ');
  }

  tiles.forEach(function (tile) {
    tile.addEventListener('click', function () {
      var sym = tile.getAttribute('data-symbol');
      if (!sym) return;
      var idx = selected.indexOf(sym);
      if (idx !== -1) {
        selected.splice(idx, 1);
      } else {
        if (selected.length >= 3) selected.shift();
        selected.push(sym);
      }
      renderSynthesizer();
    });
  });

  famBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var fam = btn.getAttribute('data-family-filter') || 'all';
      famBtns.forEach(function (b) {
        b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
      });
      tiles.forEach(function (tile) {
        tile.hidden = !(fam === 'all' || tile.getAttribute('data-family') === fam);
      });
    });
  });

  presetBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var raw = btn.getAttribute('data-synth-preset') || '';
      selected = raw.split(',').filter(function (s) { return Boolean(skillMap[s]); }).slice(0, 3);
      famBtns.forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-family-filter') === 'all' ? 'true' : 'false');
      });
      tiles.forEach(function (tile) { tile.hidden = false; });
      renderSynthesizer();
    });
  });

  if (randomBtn) {
    randomBtn.addEventListener('click', function () {
      var pool = skills.map(function (s) { return s.symbol; });
      for (var i = pool.length - 1; i > 0; i -= 1) {
        var j = Math.floor(Math.random() * (i + 1));
        var tmp = pool[i];
        pool[i] = pool[j];
        pool[j] = tmp;
      }
      selected = pool.slice(0, 3);
      renderSynthesizer();
    });
  }

  if (clearBtn) {
    clearBtn.addEventListener('click', function () {
      selected = [];
      renderSynthesizer();
    });
  }

  renderSynthesizer();
})();
</script>

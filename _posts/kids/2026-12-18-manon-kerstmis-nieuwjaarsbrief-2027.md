---
layout: post
title: "Manon : Met de Kerstmuts op de Fiets & een Oranje Nieuwjaarsbrief voor 2027"
subtitle: "Manon — 18 december 2026 : Van onze winterse fietsrit naar GO! Basisschool Hendrik Conscience in Schaarbeek tot de warmste wensen voor het nieuwe jaar."
date: 2026-12-18 17:30:00 +0100
cover-img: /assets/img/posts/2026-12-18-manon-kerstmis-2026-hero.webp
thumbnail-img: /assets/img/posts/2026-12-18-manon-kerstmis-2026-hero.webp
share-img: /assets/img/posts/2026-12-18-manon-kerstmis-2026-hero.webp
gh-repo: jpaquay/jpaquay.github.io/
gh-badge: [star, fork, follow]
tags: [jerome-paquay, kids, family, christmas, schaarbeek, brussels, 2020s, belgium]
lang: nl
readtime: true
author: Jerome CG Paquay
---

<style>
  .manon-xmas-wrap {
    --mx-tangerine: #f37021;
    --mx-tangerine-soft: rgba(243, 112, 33, 0.11);
    --mx-pine: #14532d;
    --mx-pine-deep: #0c3520;
    --mx-teal: #0f766e;
    --mx-crimson: #b91c1c;
    --mx-gold: #d97706;
    --mx-gold-bright: #fbbf24;
    --mx-cream: #fffdf7;
  }
  [data-theme='dark'] .manon-xmas-wrap {
    --mx-pine: #34d399;
    --mx-pine-deep: #092118;
    --mx-teal: #2dd4bf;
    --mx-crimson: #f87171;
    --mx-gold: #fbbf24;
    --mx-cream: #10241d;
    --mx-tangerine-soft: rgba(251, 146, 60, 0.14);
  }

  /* Bilingual visibility engine: default NL, switches seamlessly to FR */
  .manon-xmas-wrap[data-active-lang='nl'] [data-lang='fr'] { display: none !important; }
  .manon-xmas-wrap[data-active-lang='fr'] [data-lang='nl'] { display: none !important; }

  /* Sticky Top Language Switcher Banner */
  .manon-lang-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    margin: 0 0 1.65rem 0;
    padding: 0.7rem 1rem;
    border-radius: 14px;
    background: linear-gradient(135deg, var(--bg-surface, #fffdf8), var(--mx-tangerine-soft));
    border: 1.5px solid var(--mx-gold);
    box-shadow: 3px 3px 0 rgba(20, 83, 45, 0.28);
  }
  .manon-lang-label {
    font-family: var(--font-mono, monospace);
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--ink-1);
    letter-spacing: 0.02em;
  }
  .manon-lang-pills {
    display: inline-flex;
    gap: 0.4rem;
    padding: 3px;
    border-radius: 9999px;
    background: var(--bg-subtle, #f7efe0);
    border: 1px solid var(--border-hairline, rgba(146, 64, 14, 0.22));
  }
  .manon-lang-pill {
    padding: 0.36rem 0.9rem;
    border-radius: 9999px;
    border: none;
    background: transparent;
    color: var(--ink-2);
    font-family: var(--font-mono, monospace);
    font-size: 0.78rem;
    font-weight: 700;
    cursor: pointer;
    transition: background-color 0.18s ease, color 0.18s ease, transform 0.15s ease;
  }
  .manon-lang-pill:hover { color: var(--ink-1); }
  .manon-lang-pill.is-active {
    background: var(--mx-crimson);
    color: #fffdf7;
    box-shadow: 0 2px 8px rgba(185, 28, 28, 0.3);
  }

  /* Museum-Grade Evergreen Keepsake Card Stage */
  .manon-card-stage {
    margin: 2rem 0;
    padding: 1.75rem 1.5rem 1.6rem;
    border-radius: 20px;
    background:
      radial-gradient(circle at 18% 12%, rgba(251, 191, 36, 0.16), transparent 42%),
      radial-gradient(circle at 86% 88%, rgba(243, 112, 33, 0.15), transparent 44%),
      linear-gradient(155deg, #0d3622 0%, #14482f 52%, #0a281a 100%);
    border: 2px solid var(--mx-gold-bright);
    box-shadow: 0 18px 40px -16px rgba(8, 28, 18, 0.55), 5px 5px 0 var(--mx-gold);
    text-align: center;
    color: #fefce8;
    position: relative;
    overflow: hidden;
  }
  .manon-card-stage::before {
    content: '';
    position: absolute;
    inset: 10px;
    border: 1px solid rgba(251, 191, 36, 0.32);
    border-radius: 13px;
    pointer-events: none;
  }
  .manon-card-kicker {
    position: relative;
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.22rem 0.75rem;
    border-radius: 9999px;
    background: rgba(251, 191, 36, 0.15);
    border: 1px solid rgba(251, 191, 36, 0.42);
    font-family: var(--font-mono, monospace);
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #fde68a;
    margin-bottom: 0.65rem;
  }
  .manon-card-heading {
    position: relative;
    margin: 0 0 0.4rem 0 !important;
    font-size: 1.44rem !important;
    border-bottom: none !important;
    padding-bottom: 0 !important;
    color: #fffdf7 !important;
  }
  .manon-card-hint {
    position: relative;
    margin: 0 auto 1.35rem !important;
    max-width: 52ch;
    font-size: 0.92rem;
    color: #d6e9df;
  }

  /* Tactile 3D Paper Greeting Card */
  .manon-card-book {
    position: relative;
    perspective: 1800px;
    max-width: 720px;
    margin: 0 auto 1.3rem;
  }
  .manon-card-btn {
    display: block;
    width: 100%;
    padding: 0;
    border: none;
    background: transparent;
    cursor: pointer;
    text-align: center;
  }
  .manon-card-face {
    position: relative;
    border-radius: 8px;
    overflow: hidden;
    box-shadow:
      0 22px 44px -14px rgba(0, 0, 0, 0.6),
      0 0 0 1px rgba(255, 255, 255, 0.14);
    background: #f37021;
    transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease;
  }
  .manon-card-front {
    max-width: 365px;
    margin: 0 auto;
    transform: rotate(-0.8deg);
  }
  .manon-card-btn:hover .manon-card-front {
    transform: rotate(0deg) translateY(-4px) scale(1.015);
    box-shadow: 0 28px 50px -12px rgba(0, 0, 0, 0.68), 0 0 22px rgba(251, 191, 36, 0.3);
  }
  /* Subtle folded paper left edge on closed cover */
  .manon-card-front::before {
    content: '';
    position: absolute;
    top: 0;
    bottom: 0;
    left: 0;
    width: 14px;
    background: linear-gradient(90deg, rgba(0, 0, 0, 0.24), rgba(255, 255, 255, 0.18) 38%, transparent);
    pointer-events: none;
    z-index: 2;
  }
  /* Wax Seal Open Ribbon on Front Cover */
  .manon-wax-seal {
    position: absolute;
    bottom: 14px;
    right: 14px;
    z-index: 3;
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.4rem 0.82rem;
    border-radius: 9999px;
    background: rgba(153, 27, 27, 0.93);
    color: #fef3c7;
    border: 1.5px solid #fbbf24;
    font-family: var(--font-mono, monospace);
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.42);
    backdrop-filter: blur(4px);
  }
  .manon-card-inside {
    display: none;
    animation: manon-unfold 0.6s cubic-bezier(0.22, 1, 0.36, 1);
  }
  /* Authentic 3D center paper fold crease on open spread */
  .manon-card-inside::after {
    content: '';
    position: absolute;
    top: 0;
    bottom: 0;
    left: 50%;
    width: 28px;
    transform: translateX(-50%);
    background: linear-gradient(
      90deg,
      transparent 0%,
      rgba(15, 23, 42, 0.16) 44%,
      rgba(255, 255, 255, 0.22) 50%,
      rgba(15, 23, 42, 0.14) 56%,
      transparent 100%
    );
    pointer-events: none;
    z-index: 2;
  }
  .manon-card-face img {
    display: block;
    width: 100%;
    height: auto;
    margin: 0 !important;
    border: none !important;
    border-radius: 0 !important;
  }
  .manon-card-stage.is-open .manon-card-front { display: none; }
  .manon-card-stage.is-open .manon-card-inside { display: block; }
  @keyframes manon-unfold {
    0% { opacity: 0; transform: rotateY(-22deg) scale(0.92); }
    100% { opacity: 1; transform: rotateY(0deg) scale(1); }
  }

  .manon-card-actions {
    position: relative;
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 0.55rem;
    margin-bottom: 1.3rem;
  }
  .manon-pill-btn {
    display: inline-flex;
    align-items: center;
    gap: 0.38rem;
    padding: 0.5rem 1.05rem;
    border-radius: 9999px;
    border: 1.5px solid #fbbf24;
    background: linear-gradient(135deg, #b91c1c, #dc2626);
    color: #fffdf7;
    font-family: var(--font-mono, monospace);
    font-size: 0.78rem;
    font-weight: 700;
    cursor: pointer;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.28);
    transition: transform 0.16s ease, filter 0.16s ease;
  }
  .manon-pill-btn:hover { transform: translateY(-1px); filter: brightness(1.07); }
  .manon-pill-btn.is-ghost {
    background: rgba(255, 253, 247, 0.1);
    color: #fef3c7;
    border-color: rgba(251, 191, 36, 0.55);
  }
  .manon-pill-btn.is-ghost:hover { background: rgba(255, 253, 247, 0.18); }

  /* Letter Transcription Sheet inside the evergreen mat */
  .manon-letter-sheet {
    position: relative;
    text-align: left;
    max-width: 640px;
    margin: 0 auto;
    padding: 1.5rem 1.7rem;
    border-radius: 12px;
    background: #fffdf7;
    color: #1e293b;
    border: 2px solid #f37021;
    box-shadow: 0 12px 26px rgba(0, 0, 0, 0.28), inset 0 0 0 5px rgba(243, 112, 33, 0.1);
    font-size: 1rem;
    line-height: 1.74;
  }
  [data-theme='dark'] .manon-letter-sheet {
    background: #0d1f19;
    color: #fefce8;
    border-color: #fb923c;
    box-shadow: 0 12px 26px rgba(0, 0, 0, 0.45), inset 0 0 0 5px rgba(251, 146, 60, 0.12);
  }
  .manon-letter-date {
    font-family: var(--font-mono, monospace);
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--mx-tangerine);
    text-align: right;
    margin: 0 0 0.65rem 0 !important;
  }
  .manon-letter-stanza {
    margin: 0 0 0.95rem 0 !important;
    color: inherit;
  }
  .manon-letter-sign {
    margin: 0.95rem 0 0 0 !important;
    font-style: italic;
    font-weight: 700;
    color: var(--mx-crimson);
    text-align: right;
  }

  /* Native Lightbox Dialog for Card Inspection */
  dialog.manon-lightbox {
    margin: auto;
    padding: 0.75rem;
    border: 2px solid #fbbf24;
    border-radius: 16px;
    background: #091d14;
    color: #fefce8;
    max-width: min(94vw, 1120px);
    max-height: 92dvh;
    box-shadow: 0 28px 70px rgba(0, 0, 0, 0.78);
  }
  dialog.manon-lightbox::backdrop {
    background: rgba(4, 12, 9, 0.82);
    backdrop-filter: blur(6px);
  }
  .manon-lb-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    padding: 0.25rem 0.35rem 0.65rem;
    font-family: var(--font-mono, monospace);
    font-size: 0.8rem;
    color: #fde68a;
  }
  .manon-lb-img {
    display: block;
    max-width: 100%;
    max-height: calc(92dvh - 5.5rem);
    width: auto;
    height: auto;
    margin: 0 auto !important;
    border-radius: 8px;
    border: none !important;
  }

  /* Interactive 5 Wishes Star Garland */
  .manon-wishes-box {
    margin: 2rem 0;
    padding: 1.5rem;
    border-radius: 16px;
    background: var(--bg-surface, #fffdf8);
    border: 1.5px solid var(--mx-pine);
    box-shadow: 4px 4px 0 var(--mx-gold);
  }
  .manon-wishes-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    margin-bottom: 1rem;
  }
  .manon-wishes-counter {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.28rem 0.75rem;
    border-radius: 9999px;
    font-family: var(--font-mono, monospace);
    font-size: 0.78rem;
    font-weight: 700;
    background: linear-gradient(135deg, #fef3c7, #ffedd5);
    color: #92400e;
    border: 1px solid #d97706;
  }
  .manon-wishes-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 0.85rem;
  }
  .manon-wish-star {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 0.45rem;
    width: 100%;
    padding: 1rem 1.05rem;
    border-radius: 12px;
    border: 1.5px solid var(--border-hairline, rgba(146, 64, 14, 0.25));
    background: var(--bg-subtle, #f7efe0);
    color: var(--ink-1);
    text-align: left;
    cursor: pointer;
    transition: transform 0.18s ease, border-color 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease;
  }
  .manon-wish-star:hover {
    transform: translateY(-2px);
    border-color: var(--mx-gold);
  }
  .manon-wish-star.is-lit {
    background: linear-gradient(145deg, rgba(254, 243, 199, 0.68), rgba(255, 237, 213, 0.58));
    border-color: var(--mx-gold);
    box-shadow: 0 8px 20px -10px rgba(217, 119, 6, 0.5), 0 0 0 1px rgba(217, 119, 6, 0.35);
  }
  [data-theme='dark'] .manon-wish-star.is-lit {
    background: linear-gradient(145deg, rgba(251, 191, 36, 0.16), rgba(249, 115, 22, 0.14));
  }
  .manon-wish-badge {
    font-family: var(--font-mono, monospace);
    font-size: 0.72rem;
    font-weight: 700;
    color: var(--mx-gold);
    letter-spacing: 0.04em;
    text-transform: uppercase;
  }
  .manon-wish-quote {
    font-style: italic;
    font-size: 0.93rem;
    line-height: 1.48;
    color: var(--ink-1);
  }
  .manon-wish-reply {
    display: none;
    margin-top: 0.25rem;
    padding-top: 0.5rem;
    border-top: 1px dashed var(--mx-gold);
    font-size: 0.87rem;
    line-height: 1.5;
    color: var(--ink-2);
  }
  .manon-wish-star.is-lit .manon-wish-reply { display: block; }
  .manon-secret-banner {
    display: none;
    margin-top: 1.15rem;
    padding: 1rem 1.2rem;
    border-radius: 12px;
    background: linear-gradient(135deg, #991b1b, #b91c1c 55%, #ea580c);
    color: #fefce8;
    border: 1.5px solid #fbbf24;
    text-align: center;
    font-size: 0.96rem;
    line-height: 1.55;
    box-shadow: 0 10px 26px -10px rgba(185, 28, 28, 0.5);
    animation: manon-unfold 0.45s ease;
  }
  .manon-secret-banner.is-visible { display: block; }

  /* Holiday Portrait Keepsake Frame */
  .manon-polaroid {
    max-width: 370px;
    margin: 1.9rem auto;
    padding: 0.9rem 0.9rem 1.25rem;
    background: #fffdf8;
    color: #1e293b;
    border: 2px solid #d97706;
    border-radius: 12px;
    box-shadow: 0 16px 34px -14px rgba(17, 24, 39, 0.34), 5px 5px 0 #14532d;
    transform: rotate(-1deg);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
  }
  .manon-polaroid:hover {
    transform: rotate(0deg) scale(1.015);
    box-shadow: 0 20px 38px -12px rgba(185, 28, 28, 0.28), 6px 6px 0 #b91c1c;
  }
  .manon-polaroid img {
    display: block;
    width: 100%;
    height: auto;
    margin: 0 0 0.8rem 0 !important;
    border-radius: 7px !important;
    border: none !important;
  }
  .manon-polaroid-cap {
    text-align: center;
    font-family: var(--font-display, Georgia, serif);
    font-style: italic;
    font-size: 0.93rem;
    line-height: 1.44;
    color: #334155;
    margin: 0 !important;
  }

  /* Festive Poem Card */
  .manon-poem-plate {
    margin: 2rem 0;
    padding: 1.6rem 1.8rem;
    border-radius: 14px;
    background: var(--bg-surface, #fffdf8);
    border: 1.5px solid var(--mx-crimson);
    border-left: 5px solid var(--mx-crimson);
    box-shadow: var(--shadow-card, 0 2px 0 rgba(30, 41, 59, 0.08));
  }
  .manon-poem-plate p {
    font-family: var(--font-display, Georgia, serif);
    font-size: 1.08rem;
    line-height: 1.76;
    color: var(--ink-1);
  }
</style>

<div class="manon-xmas-wrap" id="manon-xmas-wrap" data-active-lang="nl">

  <div class="manon-lang-bar" role="region" aria-label="Taalkeuze / Choix de la langue">
    <span class="manon-lang-label">
      <span data-lang="nl">🎄 Lees het hele verhaal in jouw taal</span>
      <span data-lang="fr">🎄 Lire toute l'histoire dans votre langue</span>
    </span>
    <div class="manon-lang-pills" role="group" aria-label="Language switcher">
      <button type="button" class="manon-lang-pill is-active" data-set-lang="nl" aria-pressed="true">🇳🇱 Nederlands</button>
      <button type="button" class="manon-lang-pill" data-set-lang="fr" aria-pressed="false">🇫🇷 Français</button>
    </div>
  </div>

  <div data-lang="nl">
    <p>Op vrijdagochtend <strong>18 december 2026</strong> hing er al een echte kerstsfeer in de straten van <strong>Schaarbeek</strong>. De koude decemberlucht prikte op onze wangen terwijl we samen op de fiets sprongen richting <a href="https://bshcgo.wordpress.com/" target="_blank" rel="noopener noreferrer"><strong>GO! Basisschool Hendrik Conscience</strong></a> — jij met je favoriete rode <strong>kerstmutsje</strong> fier boven op je paardenstaart en je warme <strong>kersttrui</strong> aan, helemaal klaar voor de laatste schooldag vóór de kerstvakantie.</p>

    <p>Het zijn precies die kleine Brusselse ochtendritten die een vader nooit vergeet: de kerstlichtjes langs de bomen, het gerinkel van de fietsbel, en een negenjarige kapoen die meer warmte meebrengt dan een hele kachel.</p>

    <p>Negen en een half jaar geleden, op de kortste nacht van het jaar, schreef ik voor jou <a href="/2017-06-20-manon/">Manon : Lumière du Solstice (20 juin 2017)</a>. En kijk nu: zelfs in de donkerste week van december neem jij diezelfde zon nog altijd overal mee naartoe.</p>

    <p>En ’s avonds, na schooltijd, kwam er uit jouw boekentas de allermooiste schat van de week tevoorschijn: jouw <strong>zelfgemaakte oranje kerstkaart</strong> met drie geschilderde kerstboompjes, zilveren sneeuwvlokjes, gouden slingers, zilveren hartjes — én een superschattige kleine zilveren <strong>“A S”</strong> naast het rechtse boompje omdat <em>“MERRY CHRISTMAS”</em> nét iets grootser werd dan het blad.</p>
  </div>

  <div data-lang="fr">
    <p>Le vendredi matin <strong>18 décembre 2026</strong>, la magie de Noël flottait déjà dans les rues de <strong>Schaerbeek</strong>. L’air vif de décembre nous piquait les joues tandis que nous enfourchions le vélo ensemble direction l’école <a href="https://bshcgo.wordpress.com/" target="_blank" rel="noopener noreferrer"><strong>GO! Basisschool Hendrik Conscience</strong></a> — toi avec ton petit <strong>bonnet de Noël</strong> rouge fièrement perché sur ta queue-de-cheval et ton doux <strong>pull de Noël</strong>, fin prête pour le dernier jour d’école avant les vacances.</p>

    <p>Ce sont exactement ces petits trajets bruxellois du matin qu’un papa n’oublie jamais : les guirlandes lumineuses dans les arbres, le tintement de la sonnette, et une petite coquine de neuf ans qui apporte plus de chaleur qu’un feu de cheminée.</p>

    <p>Il y a neuf ans et demi, à la veille de la nuit la plus courte de l’année, j’écrivais pour toi <a href="/2017-06-20-manon/">Manon : Lumière du Solstice (20 juin 2017)</a>. Et regarde aujourd’hui : même au cœur de la semaine la plus sombre de décembre, tu emportes toujours ce même soleil partout avec toi.</p>

    <p>Le soir, au retour de l’école, le plus beau trésor de la semaine est sorti de ton cartable : ta <strong>carte de Noël orange faite main</strong>, ornée de trois sapins peints à l’aquarelle, de flocons argentés, de guirlandes dorées, de petits cœurs — et d’un adorable petit <strong>« A S »</strong> argenté glissé tout contre le sapin de droite parce que <em>« MERRY CHRISTMAS »</em> voyait juste un peu plus grand que la feuille.</p>
  </div>

  <hr />

  <h2>
    <span data-lang="nl">Jouw Oranje Kerstkaart &amp; Nieuwjaarsbrief voor 2027</span>
    <span data-lang="fr">Ta Carte de Noël Orange &amp; Lettre de Nouvel An pour 2027</span>
  </h2>

  <div class="manon-card-stage" id="manon-card-stage">
    <div class="manon-card-kicker">
      <span data-lang="nl">🎄 GO! Basisschool Hendrik Conscience · Schaarbeek · 18 dec 2026</span>
      <span data-lang="fr">🎄 GO! Basisschool Hendrik Conscience · Schaerbeek · 18 déc. 2026</span>
    </div>
    <h3 class="manon-card-heading">
      <span data-lang="nl">Manons Zelfgemaakte Nieuwjaarsbrief</span>
      <span data-lang="fr">La Lettre de Nouvel An faite main par Manon</span>
    </h3>
    <p class="manon-card-hint">
      <span data-lang="nl">Tik op de oranje kerstkaart om ze open te vouwen en Manons handschrift van dichtbij te bewonderen.</span>
      <span data-lang="fr">Clique sur la carte orange pour l’ouvrir et admirer l’écriture manuscrite de Manon de tout près.</span>
    </p>

    <div class="manon-card-book">
      <button type="button" class="manon-card-btn" id="manon-card-flip" aria-expanded="false" aria-label="Open of sluit Manons kerstkaart / Ouvrir ou fermer la carte de Manon">
        <div class="manon-card-face manon-card-front">
          <img src="/assets/img/posts/2026-12-18-manon-kerstmis-2026-card-cover.webp" alt="Manons zelfgemaakte oranje kerstkaart met drie geschilderde kerstbomen, gouden slinger, zilveren hartjes en MERRY CHRISTMAS" />
          <span class="manon-wax-seal">
            <span data-lang="nl">✉️ Tik om te openen</span>
            <span data-lang="fr">✉️ Cliquer pour ouvrir</span>
          </span>
        </div>
        <div class="manon-card-face manon-card-inside">
          <img src="/assets/img/posts/2026-12-18-manon-kerstmis-2026-nieuwjaarsbrief.webp" alt="Manons handgeschreven Nieuwjaarsbrief uit Schaarbeek voor 1 januari 2027 versierd met gouden sterren" />
        </div>
      </button>
    </div>

    <div class="manon-card-actions">
      <button type="button" class="manon-pill-btn" id="manon-card-toggle-btn">
        <span data-lang="nl" id="manon-toggle-label-nl">✉️ Open de kerstkaart</span>
        <span data-lang="fr" id="manon-toggle-label-fr">✉️ Ouvrir la carte de Noël</span>
      </button>
      <button type="button" class="manon-pill-btn is-ghost" id="manon-card-zoom-btn">
        <span data-lang="nl">🔍 Vergroot op volledig scherm</span>
        <span data-lang="fr">🔍 Agrandir en plein écran</span>
      </button>
    </div>

    <div class="manon-letter-sheet">
      <div data-lang="nl">
        <p class="manon-letter-date">Schaarbeek, 1 januari 2027</p>
        <p class="manon-letter-stanza"><strong>Liefste papa,</strong></p>
        <p class="manon-letter-stanza">
          De dagen, weken, maanden raasden voorbij,<br>
          het nieuwe jaar maakt me echt blij.<br>
          Want elk einde betekent een nieuw begin.<br>
          In 2027 heb ik echt veel zin.
        </p>
        <p class="manon-letter-stanza">
          Samen veel leuke momenten beleven, elkaar leuke geschenkjes geven.<br>
          Maar elkaar ook helpen waar het kan.<br>
          2027, wat ben je allemaal van plan?
        </p>
        <p class="manon-letter-stanza">
          Maar het liefst van al wens ik vrede op aarde,<br>
          schat elke mens naar waarde.<br>
          Wees ook blij met wat je bezit en<br>
          steek in elke dag wat pit.
        </p>
        <p class="manon-letter-stanza">
          Het waren 12 maanden dolle pret<br>
          en nu heb ik nog 1 wens klaargezet:<br>
          dat 2027 even mooi voor jullie zal zijn<br>
          met liefde, geluk en zonneschijn.
        </p>
        <p class="manon-letter-sign">Van je kapoen,<br>Manon ⭐</p>
      </div>

      <div data-lang="fr">
        <p class="manon-letter-date">Schaerbeek, le 1er janvier 2027 (traduction du néerlandais)</p>
        <p class="manon-letter-stanza"><strong>Mon cher papa,</strong></p>
        <p class="manon-letter-stanza">
          Les jours, les semaines, les mois ont filé à toute allure,<br>
          la nouvelle année me rend vraiment heureuse.<br>
          Car chaque fin annonce un nouveau départ,<br>
          et j’ai vraiment très envie de découvrir 2027.
        </p>
        <p class="manon-letter-stanza">
          Vivre ensemble plein de beaux moments, s’offrir de jolis petits cadeaux,<br>
          mais aussi s’entraider dès qu’on le peut.<br>
          Dis-moi 2027, qu’as-tu donc prévu pour nous ?
        </p>
        <p class="manon-letter-stanza">
          Mais par-dessus tout, je souhaite la paix sur la terre,<br>
          et qu’on estime chaque personne à sa juste valeur.<br>
          Sois aussi heureux de ce que tu as,<br>
          et mets chaque jour un peu de peps et de joie !
        </p>
        <p class="manon-letter-stanza">
          Ce furent 12 mois de folle gaieté,<br>
          et il me reste encore 1 vœu bien préparé :<br>
          que 2027 soit tout aussi beau pour vous,<br>
          rempli d’amour, de bonheur et de soleil.
        </p>
        <p class="manon-letter-sign">De ta petite coquine,<br>Manon ⭐</p>
      </div>
    </div>
  </div>

  <dialog class="manon-lightbox" id="manon-lightbox" aria-label="Zoom kerstkaart">
    <div class="manon-lb-top">
      <span id="manon-lb-title">Manon · 2026–2027</span>
      <button type="button" class="manon-pill-btn is-ghost" id="manon-lb-close">✕</button>
    </div>
    <img class="manon-lb-img" id="manon-lb-img" src="" alt="" />
  </dialog>

  <hr />

  <h2>
    <span data-lang="nl">Steek Manons 5 Kerststerren voor 2027 aan ✨</span>
    <span data-lang="fr">Allume les 5 Étoiles de Noël de Manon pour 2027 ✨</span>
  </h2>

  <p data-lang="nl">Elk versje uit jouw brief is een kleine kerstster waard. <strong>Tik op alle 5 sterren hieronder</strong> om ze te laten stralen — en ontdek papa’s geheime kerstboodschap wanneer ze allemaal branden!</p>
  <p data-lang="fr">Chaque strophe de ta lettre mérite sa propre étoile de Noël. <strong>Clique sur les 5 étoiles ci-dessous</strong> pour les illuminer — et découvre le message secret de papa quand elles brillent toutes !</p>

  <div class="manon-wishes-box" id="manon-wishes-box">
    <div class="manon-wishes-head">
      <strong>
        <span data-lang="nl">🌟 Manons 5 Wensen uit Schaarbeek</span>
        <span data-lang="fr">🌟 Les 5 Vœux de Manon venus de Schaerbeek</span>
      </strong>
      <span class="manon-wishes-counter" id="manon-wishes-counter">⭐ 0 / 5</span>
    </div>

    <div class="manon-wishes-grid">
      <button type="button" class="manon-wish-star" data-wish="1">
        <span class="manon-wish-badge">
          <span class="wish-star-glyph">☆</span>
          <span data-lang="nl"> Ster 1 · Nieuw Begin</span>
          <span data-lang="fr"> Étoile 1 · Nouveau Départ</span>
        </span>
        <span class="manon-wish-quote" data-lang="nl">“Want elk einde betekent een nieuw begin. In 2027 heb ik echt veel zin.”</span>
        <span class="manon-wish-quote" data-lang="fr">« Car chaque fin annonce un nouveau départ, et j’ai très envie de découvrir 2027. »</span>
        <span class="manon-wish-reply" data-lang="nl">🚲 <strong>Papa zegt:</strong> Met jouw enthousiasme wordt elke maandag een klein avontuur — op de fiets én daarbuiten!</span>
        <span class="manon-wish-reply" data-lang="fr">🚲 <strong>Papa répond :</strong> Avec ton enthousiasme, chaque lundi devient une petite aventure — à vélo et partout ailleurs !</span>
      </button>

      <button type="button" class="manon-wish-star" data-wish="2">
        <span class="manon-wish-badge">
          <span class="wish-star-glyph">☆</span>
          <span data-lang="nl"> Ster 2 · Samen Genieten</span>
          <span data-lang="fr"> Étoile 2 · Moments Partagés</span>
        </span>
        <span class="manon-wish-quote" data-lang="nl">“Samen veel leuke momenten beleven, elkaar leuke geschenkjes geven.”</span>
        <span class="manon-wish-quote" data-lang="fr">« Vivre ensemble plein de beaux moments, s’offrir de jolis petits cadeaux. »</span>
        <span class="manon-wish-reply" data-lang="nl">🍩 <strong>Papa zegt:</strong> Zonsverduisteringen in Roscoff, langs de zijlijn supporteren, roze donuts met spikkels — en nog veel meer in 2027!</span>
        <span class="manon-wish-reply" data-lang="fr">🍩 <strong>Papa répond :</strong> Des éclipses à Roscoff, des encouragements au bord du terrain, des donuts roses aux vermicelles — et plein d’autres souvenirs en 2027 !</span>
      </button>

      <button type="button" class="manon-wish-star" data-wish="3">
        <span class="manon-wish-badge">
          <span class="wish-star-glyph">☆</span>
          <span data-lang="nl"> Ster 3 · Elkaar Helpen</span>
          <span data-lang="fr"> Étoile 3 · S’entraider</span>
        </span>
        <span class="manon-wish-quote" data-lang="nl">“Maar elkaar ook helpen waar het kan.”</span>
        <span class="manon-wish-quote" data-lang="fr">« Mais aussi s’entraider dès qu’on le peut. »</span>
        <span class="manon-wish-reply" data-lang="nl">🏫 <strong>Papa zegt:</strong> Precies zoals op Hendrik Conscience: <em>samen leren, samen leven, samen groeien</em>. Jouw grote hart maakt me elke dag trots.</span>
        <span class="manon-wish-reply" data-lang="fr">🏫 <strong>Papa répond :</strong> Tout comme la devise d’Hendrik Conscience : <em>apprendre, vivre et grandir ensemble</em>. Ton grand cœur me rend fier chaque jour.</span>
      </button>

      <button type="button" class="manon-wish-star" data-wish="4">
        <span class="manon-wish-badge">
          <span class="wish-star-glyph">☆</span>
          <span data-lang="nl"> Ster 4 · Vrede &amp; Pit</span>
          <span data-lang="fr"> Étoile 4 · Paix &amp; Peps</span>
        </span>
        <span class="manon-wish-quote" data-lang="nl">“Vrede op aarde, schat elke mens naar waarde… steek in elke dag wat pit.”</span>
        <span class="manon-wish-quote" data-lang="fr">« La paix sur la terre, estimer chacun à sa valeur… mettre chaque jour un peu de peps ! »</span>
        <span class="manon-wish-reply" data-lang="nl">🌍 <strong>Papa zegt:</strong> Wat een wijze woorden voor mijn 9-jarige kapoen! Beloofd: ik steek in elke dag van 2027 extra pit.</span>
        <span class="manon-wish-reply" data-lang="fr">🌍 <strong>Papa répond :</strong> Quelle sagesse pour ma petite coquine de 9 ans ! Promis : je mettrai un maximum de peps dans chaque jour de 2027.</span>
      </button>

      <button type="button" class="manon-wish-star" data-wish="5">
        <span class="manon-wish-badge">
          <span class="wish-star-glyph">☆</span>
          <span data-lang="nl"> Ster 5 · Zonneschijn</span>
          <span data-lang="fr"> Étoile 5 · Soleil &amp; Amour</span>
        </span>
        <span class="manon-wish-quote" data-lang="nl">“Dat 2027 even mooi voor jullie zal zijn, met liefde, geluk en zonneschijn.”</span>
        <span class="manon-wish-quote" data-lang="fr">« Que 2027 soit tout aussi beau pour vous, rempli d’amour, de bonheur et de soleil. »</span>
        <span class="manon-wish-reply" data-lang="nl">☀️ <strong>Papa zegt:</strong> De mooiste zonneschijn van ons hele huis, dat ben jij — al sinds 20 juni 2017!</span>
        <span class="manon-wish-reply" data-lang="fr">☀️ <strong>Papa répond :</strong> Le plus beau rayon de soleil de toute la maison, c’est toi — depuis le 20 juin 2017 !</span>
      </button>
    </div>

    <div class="manon-secret-banner" id="manon-secret-banner" role="status" aria-live="polite">
      <div data-lang="nl">
        🎄✨ <strong>ALLE 5 KERSTSTERREN STRALEN, MANON!</strong> ✨🎄<br>
        Dikke kerstknuffel van papa! Beloofd: in 2027 maken we samen nog honderd nieuwe fietsritten, lachen we nog harder en bewaren we deze oranje kaart voor altijd als onze mooiste schat. ❤️🚲⭐
      </div>
      <div data-lang="fr">
        🎄✨ <strong>LES 5 ÉTOILES DE NOËL BRILLENT, MANON !</strong> ✨🎄<br>
        Un immense câlin de Noël de ton papa ! Promis : en 2027, on fera encore cent nouvelles balades à vélo, on rira encore plus fort, et on gardera cette belle carte orange pour toujours comme notre plus précieux trésor. ❤️🚲⭐
      </div>
    </div>
  </div>

  <hr />

  <h2>
    <span data-lang="nl">Een Klein Kerstgedichtje terug van Papa</span>
    <span data-lang="fr">Un Petit Poème de Noël en Réponse de Papa</span>
  </h2>

  <figure class="manon-polaroid">
    <img src="/assets/img/posts/2026-12-18-manon-kerstmis-2026-santa-hat.webp" alt="Manon voor de kerstboom met haar rode minikerstmutsje, glinsterende trui en roze donut met spikkels" loading="lazy" />
    <figcaption class="manon-polaroid-cap">
      <span data-lang="nl">Het beroemde rode kerstmutsje, een roze donut met spikkels en de twinkelende kerstboom op de achtergrond — klaar voor de kerstvakantie!</span>
      <span data-lang="fr">Le fameux petit bonnet de Noël rouge, un donut rose aux vermicelles et le sapin scintillant en arrière-plan — prête pour les vacances de Noël !</span>
    </figcaption>
  </figure>

  <div class="manon-poem-plate">
    <div data-lang="nl">
      <p>In december door de straten van Schaarbeek op de fiets,<br>
      Jouw kleine rode kerstmuts danst vrolijk in de wind,<br>
      Een warme trui vol winterpret, een stralend vrolijk kind —<br>
      Geen enkel groot geschenk ter wereld haalt het bij zoiets.</p>

      <p>Uit Hendrik Conscience breng je ’s avonds heel wat zon,<br>
      Een kaart zo warm oranje met drie boompjes vol van pracht,<br>
      Met gouden sterren, zilverhartjes, liefdevol bedacht,<br>
      En twaalf maanden dolle pret, geschreven door Manon.</p>

      <p>Jij wenst de wereld vrede, elke dag een beetje pit,<br>
      En leert ons blij te zijn met al het moois dat om ons straalt.<br>
      Geen enkel groot cadeau dat ooit jouw warme woorden haalt,<br>
      Jij blijft het zonnestraaltje waar het echte kerstlicht zit.</p>

      <p><em>Ma petite lumière du solstice, mon rayon de décembre,<br>
      Garde toujours ce cœur immense et ce sourire malicieux :<br>
      Ensemble en 2027, on ira toucher les cieux,<br>
      À vélo, sous les étoiles, le bonheur plein les yeux.</em></p>
    </div>

    <div data-lang="fr">
      <p>En décembre à vélo dans les rues de Schaerbeek,<br>
      Ton petit bonnet rouge danse gaîment dans le vent,<br>
      Un pull doux tout d’hiver, un sourire éclatant —<br>
      Aucun cadeau au monde ne vaut ce pur moment.</p>

      <p>D’Hendrik Conscience tu ramènes le soir un vrai soleil,<br>
      Une carte tout orange aux trois sapins peints avec cœur,<br>
      D’étoiles d’or et de cœurs tendres, remplie de douceur,<br>
      Et douze mois de rires signés Manon, merveille.</p>

      <p>Tu veux la paix sur terre, et du peps chaque matin,<br>
      Savourer ce qu’on a, chérir chacun dans sa lumière.<br>
      Jamais aucun présent n’égalera tes mots sincères,<br>
      C’est toi l’étoile vive qui réchauffe nos chemins.</p>

      <p><em>Ma petite lumière du solstice, mon rayon de décembre,<br>
      Garde toujours ce cœur immense et ce sourire malicieux :<br>
      Ensemble en 2027, on ira toucher les cieux,<br>
      À vélo, sous les étoiles, le bonheur plein les yeux.</em></p>
    </div>
  </div>

  <div class="box-note">
    <div data-lang="nl">
      <strong>Zalige Kerstmis &amp; een magisch 2027, liefste kapoen! 🎄🚲✨</strong><br>
      Bedankt voor je schitterende nieuwjaarsbrief, Manon — en een grote dankjewel aan de juffen en meesters van <a href="https://bshcgo.wordpress.com/" target="_blank" rel="noopener noreferrer">GO! Basisschool Hendrik Conscience</a> in Schaarbeek voor een prachtig schooljaar vol warmte en creativiteit.
    </div>
    <div data-lang="fr">
      <strong>Joyeux Noël &amp; une merveilleuse année 2027, ma petite coquine ! 🎄🚲✨</strong><br>
      Merci pour ta magnifique lettre de Nouvel An, Manon — et un immense merci aux enseignantes et enseignants de la <a href="https://bshcgo.wordpress.com/" target="_blank" rel="noopener noreferrer">GO! Basisschool Hendrik Conscience</a> à Schaerbeek pour une année scolaire remplie de bienveillance et de créativité.
    </div>
  </div>

</div>

<script>
  (function () {
    var wrap = document.getElementById('manon-xmas-wrap');
    var stage = document.getElementById('manon-card-stage');
    var flipBtn = document.getElementById('manon-card-flip');
    var toggleBtn = document.getElementById('manon-card-toggle-btn');
    var zoomBtn = document.getElementById('manon-card-zoom-btn');
    var toggleLblNl = document.getElementById('manon-toggle-label-nl');
    var toggleLblFr = document.getElementById('manon-toggle-label-fr');
    var lb = document.getElementById('manon-lightbox');
    var lbImg = document.getElementById('manon-lb-img');
    var lbTitle = document.getElementById('manon-lb-title');
    var lbClose = document.getElementById('manon-lb-close');
    var langBtns = Array.from(document.querySelectorAll('[data-set-lang]'));
    var wishBtns = Array.from(document.querySelectorAll('.manon-wish-star'));
    var counterEl = document.getElementById('manon-wishes-counter');
    var secretEl = document.getElementById('manon-secret-banner');
    var litSet = new Set();
    var currentLang = 'nl';

    function fireSparkleFrom(el, count) {
      if (!el) return;
      var r = el.getBoundingClientRect();
      window.dispatchEvent(
        new CustomEvent('xmas:sparkle', {
          detail: { x: r.left + r.width / 2, y: r.top + r.height / 2, count: count || 34 },
        })
      );
    }

    function updateCounterText() {
      if (!counterEl) return;
      counterEl.textContent =
        currentLang === 'fr'
          ? '⭐ ' + litSet.size + ' / ' + wishBtns.length + ' étoiles allumées'
          : '⭐ ' + litSet.size + ' / ' + wishBtns.length + ' sterren aangestoken';
    }

    function updateCardLabels() {
      var isOpen = stage && stage.classList.contains('is-open');
      if (toggleLblNl) {
        toggleLblNl.textContent = isOpen ? '🎄 Bekijk de oranje voorkant' : '✉️ Open de kerstkaart';
      }
      if (toggleLblFr) {
        toggleLblFr.textContent = isOpen ? '🎄 Voir la couverture orange' : '✉️ Ouvrir la carte de Noël';
      }
    }

    function setLanguage(lang, persist) {
      currentLang = lang === 'fr' ? 'fr' : 'nl';
      if (wrap) wrap.setAttribute('data-active-lang', currentLang);
      langBtns.forEach(function (b) {
        var active = b.getAttribute('data-set-lang') === currentLang;
        b.classList.toggle('is-active', active);
        b.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
      updateCounterText();
      updateCardLabels();
      window.dispatchEvent(new CustomEvent('post:lang', { detail: { lang: currentLang } }));
      if (persist) {
        try { localStorage.setItem('manon_xmas_lang', currentLang); } catch (_) {}
      }
    }

    var hashLang = (window.location.hash || '').replace('#', '').toLowerCase();
    var savedLang = '';
    try { savedLang = localStorage.getItem('manon_xmas_lang') || ''; } catch (_) {}
    var initialLang = hashLang === 'fr' || hashLang === 'nl' ? hashLang : (savedLang === 'fr' ? 'fr' : 'nl');
    setLanguage(initialLang, false);

    langBtns.forEach(function (b) {
      b.addEventListener('click', function () {
        setLanguage(b.getAttribute('data-set-lang'), true);
      });
    });

    function setCardOpen(open) {
      if (!stage) return;
      stage.classList.toggle('is-open', open);
      if (flipBtn) flipBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      updateCardLabels();
      if (open) fireSparkleFrom(stage, 46);
    }

    if (flipBtn) {
      flipBtn.addEventListener('click', function () {
        setCardOpen(!stage.classList.contains('is-open'));
      });
    }
    if (toggleBtn) {
      toggleBtn.addEventListener('click', function () {
        setCardOpen(!stage.classList.contains('is-open'));
      });
    }

    if (zoomBtn && lb && lbImg) {
      zoomBtn.addEventListener('click', function () {
        var isOpen = stage && stage.classList.contains('is-open');
        var targetImg = stage.querySelector(isOpen ? '.manon-card-inside img' : '.manon-card-front img');
        if (!targetImg) return;
        lbImg.src = targetImg.src;
        lbImg.alt = targetImg.alt;
        if (lbTitle) {
          lbTitle.textContent = isOpen
            ? (currentLang === 'fr' ? 'Lettre manuscrite de Manon · 1er janvier 2027' : 'Manons Nieuwjaarsbrief · 1 januari 2027')
            : (currentLang === 'fr' ? 'Carte de Noël de Manon · Décembre 2026' : 'Manons Kerstkaart · December 2026');
        }
        if (typeof lb.showModal === 'function') lb.showModal();
      });
    }
    if (lbClose && lb) {
      lbClose.addEventListener('click', function () { lb.close(); });
      lb.addEventListener('click', function (e) { if (e.target === lb) lb.close(); });
    }

    wishBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var id = btn.getAttribute('data-wish');
        if (!btn.classList.contains('is-lit')) {
          btn.classList.add('is-lit');
          var glyph = btn.querySelector('.wish-star-glyph');
          if (glyph) glyph.textContent = '⭐';
          litSet.add(id);
          fireSparkleFrom(btn, 28);
        } else {
          fireSparkleFrom(btn, 18);
        }
        updateCounterText();
        if (litSet.size === wishBtns.length && secretEl && !secretEl.classList.contains('is-visible')) {
          secretEl.classList.add('is-visible');
          setTimeout(function () { fireSparkleFrom(secretEl, 75); }, 120);
        }
      });
    });
  })();
</script>

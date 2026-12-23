---
layout: post
title: "Manon : Nieuwjaarsbrief 2027"
subtitle: "18 december 2026 — Schaarbeek, GO! Basisschool Hendrik Conscience"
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
--mx-tangerine-soft: rgba(243, 112, 33, 0.1);
--mx-pine: #14532d;
--mx-crimson: #b91c1c;
--mx-gold: #d97706;
--mx-gold-bright: #fbbf24;
}
[data-theme='dark'] .manon-xmas-wrap {
--mx-pine: #34d399;
--mx-crimson: #f87171;
--mx-gold: #fbbf24;
--mx-tangerine-soft: rgba(251, 146, 60, 0.14);
}
[data-theme='crt'] .manon-xmas-wrap {
--mx-pine: #4ade80;
--mx-crimson: #fb7185;
--mx-gold: #ffd166;
--mx-tangerine-soft: rgba(251, 146, 60, 0.14);
}
.manon-xmas-wrap[data-active-lang='nl'] [data-lang='fr'] { display: none !important; }
.manon-xmas-wrap[data-active-lang='fr'] [data-lang='nl'] { display: none !important; }
.manon-lang-row {
display: flex;
justify-content: flex-end;
margin: 0 0 1.4rem 0;
}
.manon-lang-pills {
display: inline-flex;
gap: 3px;
padding: 3px;
border-radius: 9999px;
background: var(--bg-subtle, #f7efe0);
border: 1px solid var(--border-hairline, rgba(146, 64, 14, 0.24));
}
.manon-lang-pill {
padding: 0.3rem 0.85rem;
border-radius: 9999px;
border: none;
background: transparent;
color: var(--ink-2);
font-family: var(--font-mono, monospace);
font-size: 0.76rem;
font-weight: 700;
cursor: pointer;
transition: background-color 0.16s ease, color 0.16s ease;
}
.manon-lang-pill:hover { color: var(--ink-1); }
.manon-lang-pill.is-active {
background: var(--mx-crimson);
color: #fffdf7;
}
.manon-card-stage {
margin: 1.9rem 0;
padding: 1.65rem 1.4rem 1.55rem;
border-radius: 18px;
background:
radial-gradient(circle at 18% 12%, rgba(251, 191, 36, 0.14), transparent 42%),
linear-gradient(155deg, #0d3622 0%, #14482f 55%, #0a281a 100%);
border: 2px solid var(--mx-gold-bright);
box-shadow: 0 18px 38px -16px rgba(8, 28, 18, 0.52), 4px 4px 0 var(--mx-gold);
text-align: center;
color: #fefce8;
position: relative;
overflow: hidden;
}
.manon-card-stage::before {
content: '';
position: absolute;
inset: 9px;
border: 1px solid rgba(251, 191, 36, 0.28);
border-radius: 12px;
pointer-events: none;
}
.manon-card-hint {
position: relative;
margin: 0 auto 1.2rem !important;
font-family: var(--font-mono, monospace);
font-size: 0.78rem;
color: #fde68a;
letter-spacing: 0.02em;
}
.manon-card-book {
position: relative;
perspective: 1800px;
max-width: 720px;
margin: 0 auto 1.25rem;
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
box-shadow: 0 22px 44px -14px rgba(0, 0, 0, 0.6), 0 0 0 1px rgba(255, 255, 255, 0.14);
background: #f37021;
transition: transform 0.4s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.3s ease;
}
.manon-card-front {
max-width: 355px;
margin: 0 auto;
transform: rotate(-0.6deg);
}
.manon-card-btn:hover .manon-card-front {
transform: rotate(0deg) translateY(-3px) scale(1.012);
}
.manon-card-front::before {
content: '';
position: absolute;
top: 0;
bottom: 0;
left: 0;
width: 14px;
background: linear-gradient(90deg, rgba(0, 0, 0, 0.22), rgba(255, 255, 255, 0.16) 38%, transparent);
pointer-events: none;
z-index: 2;
}
.manon-wax-seal {
position: absolute;
bottom: 13px;
right: 13px;
z-index: 3;
display: inline-flex;
align-items: center;
gap: 0.32rem;
padding: 0.36rem 0.78rem;
border-radius: 9999px;
background: rgba(153, 27, 27, 0.93);
color: #fef3c7;
border: 1.5px solid #fbbf24;
font-family: var(--font-mono, monospace);
font-size: 0.72rem;
font-weight: 700;
box-shadow: 0 6px 16px rgba(0, 0, 0, 0.42);
}
.manon-card-inside {
display: none;
animation: manon-unfold 0.55s cubic-bezier(0.22, 1, 0.36, 1);
}
.manon-card-inside::after {
content: '';
position: absolute;
top: 0;
bottom: 0;
left: 50%;
width: 26px;
transform: translateX(-50%);
background: linear-gradient(90deg, transparent 0%, rgba(15, 23, 42, 0.16) 44%, rgba(255, 255, 255, 0.22) 50%, rgba(15, 23, 42, 0.14) 56%, transparent 100%);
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
0% { opacity: 0; transform: rotateY(-20deg) scale(0.93); }
100% { opacity: 1; transform: rotateY(0deg) scale(1); }
}
.manon-card-actions {
position: relative;
display: flex;
flex-wrap: wrap;
justify-content: center;
gap: 0.55rem;
margin-bottom: 1.25rem;
}
.manon-pill-btn {
display: inline-flex;
align-items: center;
gap: 0.35rem;
padding: 0.46rem 0.98rem;
border-radius: 9999px;
border: 1.5px solid #fbbf24;
background: linear-gradient(135deg, #b91c1c, #dc2626);
color: #fffdf7;
font-family: var(--font-mono, monospace);
font-size: 0.77rem;
font-weight: 700;
cursor: pointer;
transition: transform 0.15s ease, filter 0.15s ease;
}
.manon-pill-btn:hover { transform: translateY(-1px); filter: brightness(1.06); }
.manon-pill-btn.is-ghost {
background: rgba(255, 253, 247, 0.1);
color: #fef3c7;
border-color: rgba(251, 191, 36, 0.5);
}
.manon-pill-btn.is-ghost:hover { background: rgba(255, 253, 247, 0.18); }
.manon-letter-sheet {
position: relative;
text-align: left;
max-width: 620px;
margin: 0 auto;
padding: 1.45rem 1.65rem;
border-radius: 12px;
background: #fffdf7;
color: #1e293b;
border: 2px solid #f37021;
box-shadow: 0 12px 24px rgba(0, 0, 0, 0.25), inset 0 0 0 4px rgba(243, 112, 33, 0.09);
font-size: 1rem;
line-height: 1.74;
}
[data-theme='dark'] .manon-letter-sheet {
background: #0d1f19;
color: #fefce8;
border-color: #fb923c;
}
[data-theme='crt'] .manon-letter-sheet {
background: #111a0f;
color: #ffd166;
border-color: #fb923c;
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
dialog.manon-lightbox {
margin: auto;
padding: 0.75rem;
border: 2px solid #fbbf24;
border-radius: 14px;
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
padding: 0.2rem 0.35rem 0.6rem;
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
.manon-wishes-box {
margin: 2rem 0;
padding: 1.4rem 1.45rem;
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
gap: 0.65rem;
margin-bottom: 0.95rem;
}
.manon-wishes-title {
font-family: var(--font-display, system-ui, sans-serif);
font-size: 1.05rem;
font-weight: 700;
color: var(--ink-1);
}
.manon-wishes-counter {
display: inline-flex;
align-items: center;
gap: 0.3rem;
padding: 0.24rem 0.72rem;
border-radius: 9999px;
font-family: var(--font-mono, monospace);
font-size: 0.76rem;
font-weight: 700;
background: linear-gradient(135deg, #fef3c7, #ffedd5);
color: #92400e;
border: 1px solid #d97706;
}
.manon-wishes-grid {
display: grid;
grid-template-columns: repeat(auto-fit, minmax(225px, 1fr));
gap: 0.8rem;
}
.manon-wish-star {
display: flex;
flex-direction: column;
align-items: flex-start;
gap: 0.4rem;
width: 100%;
padding: 0.95rem 1rem;
border-radius: 12px;
border: 1.5px solid var(--border-hairline, rgba(146, 64, 14, 0.24));
background: var(--bg-subtle, #f7efe0);
color: var(--ink-1);
text-align: left;
cursor: pointer;
transition: transform 0.16s ease, border-color 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease;
}
.manon-wish-star:hover {
transform: translateY(-2px);
border-color: var(--mx-gold);
}
.manon-wish-star.is-lit {
background: linear-gradient(145deg, rgba(254, 243, 199, 0.68), rgba(255, 237, 213, 0.56));
border-color: var(--mx-gold);
box-shadow: 0 8px 18px -10px rgba(217, 119, 6, 0.45);
}
[data-theme='dark'] .manon-wish-star.is-lit {
background: linear-gradient(145deg, rgba(251, 191, 36, 0.16), rgba(249, 115, 22, 0.14));
}
[data-theme='crt'] .manon-wish-star.is-lit {
background: linear-gradient(145deg, rgba(255, 209, 102, 0.18), rgba(251, 146, 60, 0.15));
}
.manon-wish-badge {
font-family: var(--font-mono, monospace);
font-size: 0.7rem;
font-weight: 700;
color: var(--mx-gold);
letter-spacing: 0.04em;
text-transform: uppercase;
}
.manon-wish-quote {
font-style: italic;
font-size: 0.92rem;
line-height: 1.46;
color: var(--ink-1);
}
.manon-wish-reply {
display: none;
margin-top: 0.2rem;
padding-top: 0.48rem;
border-top: 1px dashed var(--mx-gold);
font-size: 0.87rem;
line-height: 1.48;
color: var(--ink-2);
}
.manon-wish-star.is-lit .manon-wish-reply { display: block; }
.manon-secret-banner {
display: none;
margin-top: 1.05rem;
padding: 0.95rem 1.15rem;
border-radius: 12px;
background: linear-gradient(135deg, #991b1b, #b91c1c 55%, #ea580c);
color: #fefce8;
border: 1.5px solid #fbbf24;
text-align: center;
font-size: 0.95rem;
line-height: 1.52;
box-shadow: 0 10px 24px -10px rgba(185, 28, 28, 0.48);
animation: manon-unfold 0.45s ease;
}
.manon-secret-banner.is-visible { display: block; }
.manon-secret-banner strong { color: #fefce8; }
.manon-polaroid {
max-width: 360px;
margin: 2.1rem auto 1.9rem;
padding: 0.85rem 0.85rem 1.15rem;
background: #fffdf8;
color: #1e293b;
border: 2px solid #d97706;
border-radius: 12px;
box-shadow: 0 16px 32px -14px rgba(17, 24, 39, 0.32), 5px 5px 0 #14532d;
transform: rotate(-0.8deg);
transition: transform 0.25s ease;
}
.manon-polaroid:hover { transform: rotate(0deg) scale(1.012); }
.manon-polaroid img {
display: block;
width: 100%;
height: auto;
margin: 0 0 0.75rem 0 !important;
border-radius: 7px !important;
border: none !important;
}
.manon-polaroid-cap {
text-align: center;
font-family: var(--font-display, Georgia, serif);
font-style: italic;
font-size: 0.92rem;
color: #334155;
margin: 0 !important;
}
.manon-ps {
margin: 1.35rem 0 0 !important;
padding-top: 0.85rem;
border-top: 1px dashed var(--border-hairline, rgba(146, 64, 14, 0.25));
font-size: 0.9rem;
line-height: 1.55;
color: var(--ink-3);
font-style: italic;
}
</style>
<div class="manon-xmas-wrap" id="manon-xmas-wrap" data-active-lang="nl">
<div class="manon-lang-row" role="region" aria-label="Taal / Langue">
<div class="manon-lang-pills" role="group" aria-label="Language switcher">
<button type="button" class="manon-lang-pill is-active" data-set-lang="nl" aria-pressed="true">🇳🇱 NL</button>
<button type="button" class="manon-lang-pill" data-set-lang="fr" aria-pressed="false">🇫🇷 FR</button>
</div>
</div>
<div data-lang="nl">
<p>Vrijdag 18 december, laatste schooldag vóór de kerstvakantie. Met <strong>Manon</strong> op de fiets naar <a href="https://bshcgo.wordpress.com/" target="_blank" rel="noopener noreferrer">GO! Basisschool Hendrik Conscience</a> in Schaarbeek — kersttrui aan, rode kerstmuts op.</p>
<p>’s Avonds kwam de zelfgemaakte nieuwjaarsbrief voor 2027 uit de boekentas. Negen jaar na <a href="/2017-06-20-manon/">Lumière du Solstice</a> brengt <strong>Manon</strong> in hartje winter nog altijd evenveel licht mee naar huis.</p>
</div>
<div data-lang="fr">
<p>Vendredi 18 décembre, dernier jour d’école avant les vacances. Avec <strong>Manon</strong> à vélo jusqu’à l’école <a href="https://bshcgo.wordpress.com/" target="_blank" rel="noopener noreferrer">GO! Basisschool Hendrik Conscience</a> à Schaerbeek — pull de Noël et petit bonnet rouge sur la tête.</p>
<p>Le soir, la lettre de Nouvel An pour 2027 est sortie du cartable. Neuf ans après <a href="/2017-06-20-manon/">Lumière du Solstice</a>, <strong>Manon</strong> ramène toujours autant de lumière à la maison, même au cœur de décembre.</p>
</div>
<div class="manon-card-stage" id="manon-card-stage">
<p class="manon-card-hint">
<span data-lang="nl">Tik op de kaart om Manons nieuwjaarsbrief te openen</span>
<span data-lang="fr">Cliquez sur la carte pour ouvrir la lettre de Manon</span>
</p>
<div class="manon-card-book">
<button type="button" class="manon-card-btn" id="manon-card-flip" aria-expanded="false" aria-label="Open of sluit Manons kerstkaart">
<div class="manon-card-face manon-card-front">
<img src="/assets/img/posts/2026-12-18-manon-kerstmis-2026-card-cover.webp" alt="Manons zelfgemaakte kerstkaart" />
<span class="manon-wax-seal">
<span data-lang="nl">✉️ Open kaart</span>
<span data-lang="fr">✉️ Ouvrir</span>
</span>
</div>
<div class="manon-card-face manon-card-inside">
<img src="/assets/img/posts/2026-12-18-manon-kerstmis-2026-nieuwjaarsbrief.webp" alt="Manons handgeschreven Nieuwjaarsbrief voor 1 januari 2027" />
</div>
</button>
</div>
<div class="manon-card-actions">
<button type="button" class="manon-pill-btn" id="manon-card-toggle-btn">
<span data-lang="nl" id="manon-toggle-label-nl">✉️ Open de kaart</span>
<span data-lang="fr" id="manon-toggle-label-fr">✉️ Ouvrir la carte</span>
</button>
<button type="button" class="manon-pill-btn is-ghost" id="manon-card-zoom-btn">
<span data-lang="nl">🔍 Vergroot</span>
<span data-lang="fr">🔍 Agrandir</span>
</button>
</div>
<div class="manon-letter-sheet">
<div data-lang="nl">
<p class="manon-letter-date">Schaarbeek, 1 januari 2027</p>
<p class="manon-letter-stanza"><strong>Liefste papa,</strong></p>
<p class="manon-letter-stanza">De dagen, weken, maanden raasden voorbij,<br>het nieuwe jaar maakt me echt blij.<br>Want elk einde betekent een nieuw begin.<br>In 2027 heb ik echt veel zin.</p>
<p class="manon-letter-stanza">Samen veel leuke momenten beleven, elkaar leuke geschenkjes geven.<br>Maar elkaar ook helpen waar het kan.<br>2027, wat ben je allemaal van plan?</p>
<p class="manon-letter-stanza">Maar het liefst van al wens ik vrede op aarde,<br>schat elke mens naar waarde.<br>Wees ook blij met wat je bezit en<br>steek in elke dag wat pit.</p>
<p class="manon-letter-stanza">Het waren 12 maanden dolle pret<br>en nu heb ik nog 1 wens klaargezet:<br>dat 2027 even mooi voor jullie zal zijn<br>met liefde, geluk en zonneschijn.</p>
<p class="manon-letter-sign">Van je kapoen,<br>Manon</p>
</div>
<div data-lang="fr">
<p class="manon-letter-date">Schaerbeek, le 1er janvier 2027 (traduction)</p>
<p class="manon-letter-stanza"><strong>Mon cher papa,</strong></p>
<p class="manon-letter-stanza">Les jours, les semaines, les mois ont filé à toute allure,<br>la nouvelle année me rend vraiment heureuse.<br>Car chaque fin annonce un nouveau départ,<br>et j’ai vraiment très envie de découvrir 2027.</p>
<p class="manon-letter-stanza">Vivre ensemble plein de beaux moments, s’offrir de jolis cadeaux,<br>mais aussi s’entraider dès qu’on le peut.<br>Dis-moi 2027, qu’as-tu donc prévu pour nous ?</p>
<p class="manon-letter-stanza">Mais par-dessus tout, je souhaite la paix sur la terre,<br>et qu’on estime chaque personne à sa juste valeur.<br>Sois aussi heureux de ce que tu as,<br>et mets chaque jour un peu de peps.</p>
<p class="manon-letter-stanza">Ce furent 12 mois de folle gaieté,<br>et il me reste encore 1 vœu bien préparé :<br>que 2027 soit tout aussi beau pour vous,<br>rempli d’amour, de bonheur et de soleil.</p>
<p class="manon-letter-sign">De ta petite coquine,<br>Manon</p>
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
<div class="manon-wishes-box" id="manon-wishes-box">
<div class="manon-wishes-head">
<span class="manon-wishes-title">
<span data-lang="nl">🌟 Manons 5 wensen — tik om papa’s antwoord te lezen</span>
<span data-lang="fr">🌟 Les 5 vœux de Manon — cliquez pour lire la réponse de papa</span>
</span>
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
<span class="manon-wish-reply" data-lang="nl"><strong>Papa:</strong> Met Manon wordt elke week een klein avontuur.</span>
<span class="manon-wish-reply" data-lang="fr"><strong>Papa :</strong> Avec Manon, chaque semaine devient une petite aventure.</span>
</button>
<button type="button" class="manon-wish-star" data-wish="2">
<span class="manon-wish-badge">
<span class="wish-star-glyph">☆</span>
<span data-lang="nl"> Ster 2 · Samen Genieten</span>
<span data-lang="fr"> Étoile 2 · Moments Partagés</span>
</span>
<span class="manon-wish-quote" data-lang="nl">“Samen veel leuke momenten beleven, elkaar leuke geschenkjes geven.”</span>
<span class="manon-wish-quote" data-lang="fr">« Vivre ensemble plein de beaux moments, s’offrir de jolis cadeaux. »</span>
<span class="manon-wish-reply" data-lang="nl"><strong>Papa:</strong> Van Roscoff tot langs de zijlijn — op naar nog veel meer in 2027.</span>
<span class="manon-wish-reply" data-lang="fr"><strong>Papa :</strong> De Roscoff au bord du terrain — vivement la suite en 2027.</span>
</button>
<button type="button" class="manon-wish-star" data-wish="3">
<span class="manon-wish-badge">
<span class="wish-star-glyph">☆</span>
<span data-lang="nl"> Ster 3 · Elkaar Helpen</span>
<span data-lang="fr"> Étoile 3 · S’entraider</span>
</span>
<span class="manon-wish-quote" data-lang="nl">“Maar elkaar ook helpen waar het kan.”</span>
<span class="manon-wish-quote" data-lang="fr">« Mais aussi s’entraider dès qu’on le peut. »</span>
<span class="manon-wish-reply" data-lang="nl"><strong>Papa:</strong> Daar is Manon nu al een kampioen in.</span>
<span class="manon-wish-reply" data-lang="fr"><strong>Papa :</strong> Manon est déjà une vraie championne pour ça.</span>
</button>
<button type="button" class="manon-wish-star" data-wish="4">
<span class="manon-wish-badge">
<span class="wish-star-glyph">☆</span>
<span data-lang="nl"> Ster 4 · Vrede &amp; Pit</span>
<span data-lang="fr"> Étoile 4 · Paix &amp; Peps</span>
</span>
<span class="manon-wish-quote" data-lang="nl">“Vrede op aarde, schat elke mens naar waarde… steek in elke dag wat pit.”</span>
<span class="manon-wish-quote" data-lang="fr">« La paix sur la terre, estimer chacun à sa valeur… mettre chaque jour un peu de peps. »</span>
<span class="manon-wish-reply" data-lang="nl"><strong>Papa:</strong> Wijze woorden op je negende — beloofd, elke dag wat pit.</span>
<span class="manon-wish-reply" data-lang="fr"><strong>Papa :</strong> Quelle sagesse à neuf ans — promis, du peps chaque matin.</span>
</button>
<button type="button" class="manon-wish-star" data-wish="5">
<span class="manon-wish-badge">
<span class="wish-star-glyph">☆</span>
<span data-lang="nl"> Ster 5 · Zonneschijn</span>
<span data-lang="fr"> Étoile 5 · Soleil &amp; Amour</span>
</span>
<span class="manon-wish-quote" data-lang="nl">“Dat 2027 even mooi voor jullie zal zijn, met liefde, geluk en zonneschijn.”</span>
<span class="manon-wish-quote" data-lang="fr">« Que 2027 soit tout aussi beau pour vous, rempli d’amour, de bonheur et de soleil. »</span>
<span class="manon-wish-reply" data-lang="nl"><strong>Papa:</strong> De mooiste zonneschijn in huis, dat blijft Manon — al sinds 20 juni 2017.</span>
<span class="manon-wish-reply" data-lang="fr"><strong>Papa :</strong> Le plus beau rayon de soleil à la maison, c’est Manon — depuis le 20 juin 2017.</span>
</button>
</div>
<div class="manon-secret-banner" id="manon-secret-banner" role="status" aria-live="polite">
<div data-lang="nl">
<strong>✨ Alle 5 sterren stralen, Manon!</strong><br>
Fijne winterzonnewende &amp; dikke knuffel van papa — deze oranje kaart bewaren we voor altijd. ⭐
</div>
<div data-lang="fr">
<strong>✨ Les 5 étoiles brillent, Manon !</strong><br>
Joyeux solstice d’hiver &amp; gros câlin de papa — on gardera cette carte orange pour toujours. ⭐
</div>
</div>
</div>
<figure class="manon-polaroid">
<img src="/assets/img/posts/2026-12-18-manon-kerstmis-2026-santa-hat.webp" alt="Manon met haar rode kerstmutsje voor de kerstboom" loading="lazy" />
<figcaption class="manon-polaroid-cap">
<span data-lang="nl">Manon — december 2026</span>
<span data-lang="fr">Manon — décembre 2026</span>
</figcaption>
</figure>
<div class="box-note">
<div data-lang="nl">
<strong>Fijne winterzonnewende &amp; een heel mooi 2027, Manon. ❄️</strong><br>
<em>“Wees ook blij met wat je bezit en steek in elke dag wat pit.”</em> — Mooier kan je het nieuwe jaar niet samenvatten.
</div>
<div data-lang="fr">
<strong>Joyeux solstice d’hiver &amp; une très belle année 2027, Manon. ❄️</strong><br>
<em>« Sois heureux de ce que tu as, et mets chaque jour un peu de peps. »</em> — Difficile de mieux résumer la nouvelle année.
</div>
</div>
<p class="manon-ps" data-lang="nl"><strong>P.S.</strong> — Afspraak op <strong>27 december</strong> voor de familieraclette 🧀 : breng grote honger mee, een sterke maag… en warm jullie hersencellen alvast op, want er staat straks een kleine uitdaging klaar op <a href="https://quiz.netdev.be" target="_blank" rel="noopener noreferrer">quiz.netdev.be</a> 😉</p>
<p class="manon-ps" data-lang="fr"><strong>P.S.</strong> — Rendez-vous le <strong>27 décembre</strong> pour la raclette familiale 🧀 : prévoyez de l’appétit, un estomac en béton… et échauffez vos neurones, un petit défi vous attend bientôt sur <a href="https://quiz.netdev.be" target="_blank" rel="noopener noreferrer">quiz.netdev.be</a> 😉</p>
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
window.dispatchEvent(new CustomEvent('xmas:sparkle', {
detail: { x: r.left + r.width / 2, y: r.top + r.height / 2, count: count || 36 },
}));
}
function updateCounterText() {
if (!counterEl) return;
counterEl.textContent = currentLang === 'fr'
? '⭐ ' + litSet.size + ' / ' + wishBtns.length + ' étoiles'
: '⭐ ' + litSet.size + ' / ' + wishBtns.length + ' sterren';
}
function updateCardLabels() {
var isOpen = stage && stage.classList.contains('is-open');
if (toggleLblNl) toggleLblNl.textContent = isOpen ? '🎄 Voorkant bekijken' : '✉️ Open de kaart';
if (toggleLblFr) toggleLblFr.textContent = isOpen ? '🎄 Voir la couverture' : '✉️ Ouvrir la carte';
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
setLanguage(hashLang === 'fr' || hashLang === 'nl' ? hashLang : (savedLang === 'fr' ? 'fr' : 'nl'), false);
langBtns.forEach(function (b) {
b.addEventListener('click', function () { setLanguage(b.getAttribute('data-set-lang'), true); });
});
function setCardOpen(open) {
if (!stage) return;
stage.classList.toggle('is-open', open);
if (flipBtn) flipBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
updateCardLabels();
if (open) fireSparkleFrom(stage, 44);
}
if (flipBtn) flipBtn.addEventListener('click', function () { setCardOpen(!stage.classList.contains('is-open')); });
if (toggleBtn) toggleBtn.addEventListener('click', function () { setCardOpen(!stage.classList.contains('is-open')); });
if (zoomBtn && lb && lbImg) {
zoomBtn.addEventListener('click', function () {
var isOpen = stage && stage.classList.contains('is-open');
var targetImg = stage.querySelector(isOpen ? '.manon-card-inside img' : '.manon-card-front img');
if (!targetImg) return;
lbImg.src = targetImg.src;
lbImg.alt = targetImg.alt;
if (lbTitle) {
lbTitle.textContent = isOpen
? (currentLang === 'fr' ? 'Lettre de Manon · 1er janvier 2027' : 'Manons Nieuwjaarsbrief · 1 januari 2027')
: (currentLang === 'fr' ? 'Carte de Manon · Décembre 2026' : 'Manons Kerstkaart · December 2026');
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
fireSparkleFrom(btn, 16);
}
updateCounterText();
if (litSet.size === wishBtns.length && secretEl && !secretEl.classList.contains('is-visible')) {
secretEl.classList.add('is-visible');
setTimeout(function () { fireSparkleFrom(secretEl, 70); }, 120);
}
});
});
})();
</script>

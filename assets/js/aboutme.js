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

/**
 * netdev.be Geek Command-Deck Runtime (portal.js)
 * - 3-way Cyber (default) / CRT / Light theme toggle + aria-live announcer (netdev_portal_theme)
 * - Live BRU // UTC clock in header
 * - Reduce Motion toggle (netdev_reduce_motion) auto-disabling [SFX]/[CRT]/[OVERLOAD]
 * - Lazy loader for /portal-atelier.js on first micro-toggle click or konami command
 * - Interactive Mini-Shell (help, ls, whoami, open, arch, trace, konami, clear)
 * - Native Quick Search <dialog> (⌘K / /) hydrated from https://web3.netdev.be/search-index.json
 * - Native Connect & Socials <dialog>
 * - Opt-in Live X Timeline + Click-to-play YouTube facade
 * - Live RSS console (web3.netdev.be/rss.xml + /rss.xml fallback) updating Hero CTA #1
 */
(function () {
  'use strict';

  var ALLOWED_THEMES = {
    cyber: { label: 'Cyber', color: '#060b09' },
    crt: { label: 'CRT terminal', color: '#090704' },
    light: { label: 'Light', color: '#faf6ee' }
  };
  var ALLOWED_HOSTS = new Set(['web3.netdev.be', 'blog.netdev.be', 'netdev.be', 'v3.netdev.be', 'beyond.netdev.be', 'jerome.paquay.org']);
  var SEARCH_INDEX_URL = 'https://web3.netdev.be/search-index.json';
  var SEARCH_FALLBACK_URL = 'https://web3.netdev.be/search/';

  function enableDialogLightDismiss(dlg) {
    if (!dlg) return;
    var pressedOutside = false;
    var isOutside = function (e) {
      var r = dlg.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    dlg.addEventListener('pointerdown', function (e) {
      pressedOutside = isOutside(e);
    });
    dlg.addEventListener('pointerup', function (e) {
      if (pressedOutside && isOutside(e)) dlg.close();
    });
  }

  function sanitizeUrl(rawUrl) {
    if (!rawUrl || typeof rawUrl !== 'string') return null;
    try {
      var parsed = new URL(rawUrl.trim());
      if (parsed.protocol !== 'https:') return null;
      if (!ALLOWED_HOSTS.has(parsed.hostname.toLowerCase())) return null;
      return parsed.href;
    } catch (e) {
      return null;
    }
  }

  function resolveSearchHref(href) {
    if (!href || typeof href !== 'string') return SEARCH_FALLBACK_URL;
    if (href.charAt(0) === '/') return 'https://web3.netdev.be' + href;
    return sanitizeUrl(href) || SEARCH_FALLBACK_URL;
  }

  // 1. Calm Brussels Local Header Clock (Europe/Brussels, no seconds)
  var clockEl = document.getElementById('clock-ticker');
  var bruFormatter = typeof Intl !== 'undefined' && Intl.DateTimeFormat
    ? new Intl.DateTimeFormat('en-GB', {
        timeZone: 'Europe/Brussels',
        hour: '2-digit',
        minute: '2-digit',
        hour12: false
      })
    : null;
  function updateClock() {
    if (!clockEl) return;
    var timeStr = bruFormatter
      ? bruFormatter.format(new Date())
      : new Date().toISOString().substring(11, 16);
    clockEl.textContent = 'BRU · ' + timeStr;
  }
  updateClock();
  setInterval(updateClock, 30000);

  // 2. 3-Way Cyber (default) / CRT / Light Theme Engine
  var themeBtns = Array.from(document.querySelectorAll('[data-theme-set]'));
  var themeAnnouncer = document.getElementById('theme-announcer');
  var themeColorMeta = document.querySelector('meta[name="theme-color"]');

  function getSavedTheme() {
    var saved = localStorage.getItem('netdev_portal_theme');
    if (saved && ALLOWED_THEMES[saved]) return saved;
    return 'cyber';
  }

  function applyTheme(theme, announce) {
    var safeTheme = ALLOWED_THEMES[theme] ? theme : 'cyber';
    document.documentElement.setAttribute('data-theme', safeTheme);
    localStorage.setItem('netdev_portal_theme', safeTheme);
    if (themeColorMeta) {
      themeColorMeta.setAttribute('content', ALLOWED_THEMES[safeTheme].color);
    }

    themeBtns.forEach(function (btn) {
      btn.setAttribute('aria-pressed', btn.getAttribute('data-theme-set') === safeTheme ? 'true' : 'false');
    });

    if (announce && themeAnnouncer) {
      themeAnnouncer.textContent = 'Theme switched to ' + ALLOWED_THEMES[safeTheme].label;
    }
  }

  applyTheme(getSavedTheme(), false);
  themeBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var target = btn.getAttribute('data-theme-set');
      if (target && ALLOWED_THEMES[target]) {
        applyTheme(target, true);
      }
    });
  });

  // 3. Reduce Motion Engine + Opt-in Atelier FX Drawer + Lazy Micro-Toggles ([SFX], [CRT], [OVERLOAD])
  var motionToggleBtn = document.getElementById('reduce-motion-toggle');
  var motionAnnouncer = document.getElementById('motion-announcer');
  var atelierDrawerToggle = document.getElementById('atelier-drawer-toggle');
  var atelierDrawer = document.getElementById('atelier-fx-drawer');
  var atelierBtns = Array.from(document.querySelectorAll('[data-atelier-action]'));
  var atelierStatusMsg = document.getElementById('atelier-status-msg');
  var atelierScriptLoaded = false;
  var atelierScriptLoading = false;
  var pendingAtelierActions = [];

  function getSavedAtelierDrawerOpen() {
    return localStorage.getItem('netdev_atelier_drawer_open') === 'true';
  }

  function applyAtelierDrawerState(open, persist) {
    var isOpen = Boolean(open);
    if (atelierDrawerToggle) {
      atelierDrawerToggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    }
    if (atelierDrawer) {
      atelierDrawer.hidden = !isOpen;
    }
    if (persist) {
      localStorage.setItem('netdev_atelier_drawer_open', isOpen ? 'true' : 'false');
    }
  }

  applyAtelierDrawerState(getSavedAtelierDrawerOpen(), false);
  if (atelierDrawerToggle) {
    atelierDrawerToggle.addEventListener('click', function () {
      var currentlyOpen = atelierDrawerToggle.getAttribute('aria-expanded') === 'true';
      applyAtelierDrawerState(!currentlyOpen, true);
    });
  }

  function getSavedReduceMotion() {
    var saved = localStorage.getItem('netdev_reduce_motion');
    if (saved === 'true' || saved === 'false') return saved === 'true';
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function syncAtelierDisabledState(disabled) {
    atelierBtns.forEach(function (btn) {
      btn.disabled = disabled;
      btn.setAttribute('aria-disabled', disabled ? 'true' : 'false');
    });
    if (disabled) {
      document.body.classList.remove('crt-flicker', 'glitch-shake');
      if (window.NetdevAtelier && typeof window.NetdevAtelier.disableAll === 'function') {
        window.NetdevAtelier.disableAll();
      }
      if (atelierStatusMsg) {
        atelierStatusMsg.textContent = 'FX locked (Reduce Motion ON)';
      }
    } else if (atelierStatusMsg && atelierStatusMsg.textContent === 'FX locked (Reduce Motion ON)') {
      atelierStatusMsg.textContent = '';
    }
  }

  function applyReduceMotion(enabled, announce) {
    document.documentElement.dataset.reduceMotion = enabled ? 'true' : 'false';
    localStorage.setItem('netdev_reduce_motion', enabled ? 'true' : 'false');
    if (motionToggleBtn) {
      motionToggleBtn.setAttribute('aria-pressed', enabled ? 'true' : 'false');
    }
    syncAtelierDisabledState(enabled);
    if (announce && motionAnnouncer) {
      motionAnnouncer.textContent = enabled ? 'Reduce Motion enabled' : 'Reduce Motion disabled';
    }
  }

  function triggerAtelierAction(action) {
    if (document.documentElement.dataset.reduceMotion === 'true' && action !== 'konami') {
      if (atelierStatusMsg) atelierStatusMsg.textContent = 'FX locked (Reduce Motion ON)';
      return;
    }
    if (atelierScriptLoaded && window.NetdevAtelier && typeof window.NetdevAtelier.trigger === 'function') {
      window.NetdevAtelier.trigger(action);
      return;
    }
    pendingAtelierActions.push(action);
    if (atelierScriptLoading) return;
    atelierScriptLoading = true;
    var s = document.createElement('script');
    s.src = '/portal-atelier.js';
    s.defer = true;
    s.onload = function () {
      atelierScriptLoaded = true;
      atelierScriptLoading = false;
      var queue = pendingAtelierActions.slice();
      pendingAtelierActions = [];
      if (window.NetdevAtelier && typeof window.NetdevAtelier.trigger === 'function') {
        queue.forEach(function (act) {
          window.NetdevAtelier.trigger(act);
        });
      }
    };
    document.head.appendChild(s);
  }

  applyReduceMotion(getSavedReduceMotion(), false);
  if (motionToggleBtn) {
    motionToggleBtn.addEventListener('click', function () {
      var currentlyEnabled = document.documentElement.dataset.reduceMotion === 'true';
      applyReduceMotion(!currentlyEnabled, true);
    });
  }

  atelierBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var action = btn.getAttribute('data-atelier-action');
      if (action) triggerAtelierAction(action);
    });
  });

  // 4. Interactive Mini-Shell
  (function initMiniShell() {
    var form = document.getElementById('mini-shell-form');
    var input = document.getElementById('mini-shell-input');
    var output = document.getElementById('mini-shell-output');
    var chips = Array.from(document.querySelectorAll('[data-shell-cmd]'));
    if (!form || !input || !output) return;

    function appendLine(text, cls) {
      var div = document.createElement('div');
      div.className = cls || 'shell-line-out';
      div.textContent = text;
      output.appendChild(div);
      while (output.children.length > 24) {
        output.removeChild(output.firstChild);
      }
      output.scrollTop = output.scrollHeight;
    }

    function navigateTo(url, label) {
      appendLine('-> opening ' + label + ' (' + url + ')', 'shell-line-ok');
      window.location.assign(url);
    }

    function runCommand(raw) {
      var cmdLine = String(raw || '').trim();
      if (!cmdLine) return;
      appendLine('$ ' + cmdLine, 'shell-line-cmd');

      var parts = cmdLine.toLowerCase().split(/\s+/);
      var cmd = parts[0];
      var arg = parts[1] || '';

      if (cmd === 'help') {
        appendLine('Commands: help | ls | whoami | open <blog|garage|aether|beyond|cli|about> | arch <edge|mcp|agentic|k3s|all> | trace | konami | clear');
        return;
      }
      if (cmd === 'clear') {
        output.replaceChildren();
        return;
      }
      if (cmd === 'ls') {
        appendLine('blog/ (web3.netdev.be)   garage/ (7 sims)   aether/ (v3.netdev.be)   beyond/ (beyond.netdev.be)   cli/ (jerome.paquay.org/cli)   arch/ (GenArch europe-west1)', 'shell-line-ok');
        return;
      }
      if (cmd === 'whoami') {
        appendLine('Jerome CG Paquay (@jpaquay) · Practice CE · Google Cloud · Brussels (europe-west1)', 'shell-line-ok');
        return;
      }
      if (cmd === 'open') {
        if (arg === 'blog') return navigateTo('https://web3.netdev.be/blog/', 'Canonical Blog');
        if (arg === 'garage') return navigateTo('https://web3.netdev.be/garage/', 'Garage Labs');
        if (arg === 'aether') return navigateTo('https://v3.netdev.be/', 'Aether Platform');
        if (arg === 'beyond' || arg === 'zerotrust') return navigateTo('https://beyond.netdev.be/', 'Beyond · Zero-Trust & SLSA L3');
        if (arg === 'bio' || arg === 'cli') return navigateTo('https://jerome.paquay.org/cli', 'Bio & Interactive CLI');
        if (arg === 'about' || arg === 'cv') return navigateTo('https://web3.netdev.be/about/', 'About Jerome & CV');
        appendLine('Unknown target "' + arg + '". Try: open blog | open garage | open aether | open beyond | open cli | open about');
        return;
      }
      if (cmd === 'arch') {
        var validPlanes = { all: 'all', edge: 'edge', mcp: 'mcp', agentic: 'agentic', k3s: 'k3s-slsa', 'k3s-slsa': 'k3s-slsa' };
        var targetPlane = validPlanes[arg];
        if (!targetPlane) {
          appendLine('Usage: arch <edge|mcp|agentic|k3s|all>');
          return;
        }
        if (window.NetdevArch && typeof window.NetdevArch.selectPlane === 'function') {
          window.NetdevArch.selectPlane(targetPlane);
          var archEl = document.getElementById('aether-arch-section');
          if (archEl && archEl.scrollIntoView) {
            archEl.scrollIntoView({
              behavior: document.documentElement.dataset.reduceMotion === 'true' ? 'auto' : 'smooth',
              block: 'nearest'
            });
          }
          appendLine('Camera focused on plane [' + targetPlane + '].', 'shell-line-ok');
        }
        return;
      }
      if (cmd === 'trace') {
        if (window.NetdevArch && typeof window.NetdevArch.startTrace === 'function') {
          window.NetdevArch.startTrace();
          var archSection = document.getElementById('aether-arch-section');
          if (archSection && archSection.scrollIntoView) {
            archSection.scrollIntoView({
              behavior: document.documentElement.dataset.reduceMotion === 'true' ? 'auto' : 'smooth',
              block: 'nearest'
            });
          }
          appendLine('Request flow trace toggled on GenArch explorer.', 'shell-line-ok');
        }
        return;
      }
      if (cmd === 'konami') {
        triggerAtelierAction('konami');
        appendLine('Engaging Belgian Technologist Konami override...', 'shell-line-ok');
        return;
      }
      appendLine('Command not found: "' + cmdLine + '". Type "help" for valid commands.');
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var val = input.value;
      input.value = '';
      runCommand(val);
    });

    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        var cmd = chip.getAttribute('data-shell-cmd');
        if (cmd) runCommand(cmd);
      });
    });
  })();

  // 5. Standardized Connect & Socials Native <dialog> + Zero-Backend Composer + Reveal
  var contactModal = document.getElementById('contact-modal');
  enableDialogLightDismiss(contactModal);
  enableDialogLightDismiss(document.getElementById('konami-modal'));
  document.addEventListener('click', function (e) {
    var trigger = e.target && e.target.closest ? e.target.closest('[data-contact-trigger]') : null;
    if (trigger && contactModal) {
      e.preventDefault();
      if (!contactModal.open) contactModal.showModal();
    }
  });
  if (contactModal && /[?&]contact=1\b/.test(window.location.search)) {
    contactModal.showModal();
  }

  (function initPortalContactWidgets() {
    var EMAIL_CIPHER = [109, 106, 113, 113, 116, 69, 115, 106, 121, 105, 106, 123, 51, 103, 106];
    function decodeEmail() {
      return EMAIL_CIPHER.map(function (c) { return String.fromCharCode(c - 5); }).join('');
    }
    function copyText(text) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        return navigator.clipboard.writeText(text);
      }
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy'); } catch (_) {}
      document.body.removeChild(ta);
      return Promise.resolve();
    }

    Array.prototype.forEach.call(document.querySelectorAll('[data-nd-reveal-email]'), function (btn) {
      btn.addEventListener('click', function () {
        var wrap = btn.parentElement && btn.parentElement.querySelector('[data-nd-revealed-email]');
        if (!wrap) return;
        var email = decodeEmail();
        wrap.textContent = '';

        var link = document.createElement('a');
        link.className = 'revealed-email-link';
        link.href = 'mailto:' + email;
        link.textContent = email;

        var copyBtn = document.createElement('button');
        copyBtn.type = 'button';
        copyBtn.className = 'copy-email-btn';
        copyBtn.textContent = 'Copy';
        copyBtn.setAttribute('aria-label', 'Copy email address');
        copyBtn.addEventListener('click', function () {
          copyText(email).then(function () {
            copyBtn.textContent = 'Copied ✓';
            setTimeout(function () { copyBtn.textContent = 'Copy'; }, 2000);
          });
        });

        wrap.appendChild(link);
        wrap.appendChild(copyBtn);
        btn.hidden = true;
      });
    });

    Array.prototype.forEach.call(document.querySelectorAll('[data-nd-contact-form]'), function (form) {
      var statusEl = form.querySelector('[data-nd-contact-status]');
      var copyBtn = form.querySelector('[data-nd-copy-composed]');
      var lastComposed = '';

      form.addEventListener('submit', function (e) {
        e.preventDefault();
        var hp = form.querySelector('input[name="website"]');
        if (hp && hp.value.trim()) {
          if (statusEl) statusEl.textContent = 'Thanks — message ready.';
          return;
        }
        var nameEl = form.querySelector('input[name="name"]');
        var subjEl = form.querySelector('input[name="subject"]');
        var msgEl = form.querySelector('textarea[name="message"]');
        var fields = [
          { el: nameEl, min: 2, label: 'Please enter your name (2+ chars).' },
          { el: subjEl, min: 2, label: 'Please enter a subject (2+ chars).' },
          { el: msgEl, min: 10, label: 'Please enter a message (10+ chars).' }
        ];
        for (var i = 0; i < fields.length; i++) {
          var f = fields[i];
          var val = f.el ? f.el.value.trim() : '';
          var invalid = val.length < f.min;
          if (f.el) f.el.setAttribute('aria-invalid', invalid ? 'true' : 'false');
          if (invalid) {
            if (statusEl) statusEl.textContent = f.label;
            if (f.el) f.el.focus();
            return;
          }
        }

        var email = decodeEmail();
        var nameVal = nameEl.value.trim();
        var subjVal = subjEl.value.trim();
        var bodyVal = msgEl.value.trim() + '\n\n— ' + nameVal + ' (via ' + window.location.hostname + ')';
        lastComposed = 'To: ' + email + '\nSubject: ' + subjVal + '\n\n' + bodyVal;
        if (copyBtn) copyBtn.hidden = false;
        if (statusEl) statusEl.textContent = 'Opening mail client — or copy the composed message below.';
        window.location.href = 'mailto:' + email + '?subject=' + encodeURIComponent(subjVal) + '&body=' + encodeURIComponent(bodyVal);
      });

      if (copyBtn) {
        copyBtn.addEventListener('click', function () {
          if (!lastComposed) return;
          copyText(lastComposed).then(function () {
            copyBtn.textContent = 'Copied ✓';
            if (statusEl) statusEl.textContent = 'Composed message copied to clipboard.';
            setTimeout(function () { copyBtn.textContent = 'Copy Message'; }, 2000);
          });
        });
      }
    });
  })();

  // 6. Quick Search Native <dialog> (⌘K / / -> https://web3.netdev.be/search-index.json)
  (function initQuickSearch() {
    var dialog = document.getElementById('portal-search-dialog');
    var input = document.getElementById('cmdk-input');
    var resultsEl = document.getElementById('cmdk-results');
    var statusEl = document.getElementById('cmdk-status');
    var fullSearchLink = document.getElementById('cmdk-full-search-link');
    if (!dialog || !input || !resultsEl || !statusEl) return;

    enableDialogLightDismiss(dialog);

    var quickLinks = [
      { title: 'Blog Archive — web3.netdev.be', subtitle: 'Canonical engineering essays & Carnets d’Atelier', href: 'https://web3.netdev.be/blog/', badge: 'BLOG' },
      { title: 'Garage & 7 Interactive Simulators', subtitle: '11 public /net/dev properties & live sandboxes', href: 'https://web3.netdev.be/garage/', badge: 'GARAGE' },
      { title: 'Aether Cloud Observatory', subtitle: 'EU-Sovereign Agentic Platform blueprints', href: 'https://v3.netdev.be/', badge: 'AETHER' },
      { title: 'Bio / CLI — jerome.paquay.org/cli', subtitle: 'Interactive CLI & sovereign technologist profile', href: 'https://jerome.paquay.org/cli', badge: 'CLI' },
      { title: 'About Jerome & CV', subtitle: 'Practice CE profile, certifications & career history', href: 'https://web3.netdev.be/about/', badge: 'ABOUT' },
      { title: 'Full Search & Tag Matrix', subtitle: 'Filter by language (EN/FR/NL), pillar, and tags', href: SEARCH_FALLBACK_URL, badge: 'SEARCH' }
    ];

    var indexCache = null;
    var indexPromise = null;
    var activeIndex = -1;

    function loadIndex() {
      if (indexCache) return Promise.resolve(indexCache);
      if (indexPromise) return indexPromise;
      statusEl.textContent = 'Loading search index from web3.netdev.be…';
      indexPromise = fetch(SEARCH_INDEX_URL, { mode: 'cors', credentials: 'omit' })
        .then(function (res) {
          if (!res.ok) throw new Error('HTTP ' + res.status);
          return res.json();
        })
        .then(function (data) {
          indexCache = Array.isArray(data) ? data : [];
          return indexCache;
        })
        .catch(function () {
          statusEl.textContent = 'Search index offline — use the full search link below.';
          return [];
        });
      return indexPromise;
    }

    function createOption(item, idx, isPost) {
      var a = document.createElement('a');
      a.href = isPost ? resolveSearchHref(item.href) : item.href;
      a.className = 'cmdk-item' + (idx === activeIndex ? ' is-active' : '');
      a.setAttribute('role', 'option');
      a.setAttribute('aria-selected', idx === activeIndex ? 'true' : 'false');

      var top = document.createElement('div');
      top.className = 'cmdk-item-top';

      var titleSpan = document.createElement('span');
      titleSpan.className = 'cmdk-item-title';
      titleSpan.textContent = item.title || 'Untitled';
      top.appendChild(titleSpan);

      var badge = document.createElement('span');
      badge.className = 'cmdk-item-badge';
      badge.textContent = isPost ? (item.pillar || 'POST') : item.badge;
      top.appendChild(badge);
      a.appendChild(top);

      var sub = document.createElement('div');
      sub.className = 'cmdk-item-sub';
      sub.textContent = isPost
        ? ((item.dateLabel || '') + (item.readingTime ? ' · ' + item.readingTime + ' min · ' : ' · ') + (item.subtitle || item.excerpt || ''))
        : item.subtitle;
      a.appendChild(sub);

      a.addEventListener('click', function () {
        dialog.close();
      });
      return a;
    }

    function updateHighlight() {
      var items = resultsEl.querySelectorAll('.cmdk-item');
      items.forEach(function (el, i) {
        var selected = i === activeIndex;
        el.classList.toggle('is-active', selected);
        el.setAttribute('aria-selected', selected ? 'true' : 'false');
        if (selected) el.scrollIntoView({ block: 'nearest' });
      });
    }

    function renderResults() {
      var rawQuery = input.value.trim();
      var q = rawQuery.toLowerCase();

      if (fullSearchLink) {
        fullSearchLink.href = rawQuery
          ? (SEARCH_FALLBACK_URL + '?q=' + encodeURIComponent(rawQuery))
          : SEARCH_FALLBACK_URL;
      }

      var frag = document.createDocumentFragment();
      activeIndex = 0;

      if (!q) {
        statusEl.textContent = 'Quick navigation & latest posts';
        quickLinks.forEach(function (ql, idx) {
          frag.appendChild(createOption(ql, idx, false));
        });
        if (indexCache && indexCache.length > 0) {
          var label = document.createElement('div');
          label.className = 'cmdk-group-label';
          label.textContent = 'Latest Posts (web3.netdev.be)';
          frag.appendChild(label);
          indexCache.slice(0, 4).forEach(function (p, idx) {
            frag.appendChild(createOption(p, quickLinks.length + idx, true));
          });
        }
        resultsEl.replaceChildren(frag);
        return;
      }

      if (!indexCache) {
        resultsEl.replaceChildren();
        return;
      }

      var terms = q.split(/\s+/).filter(Boolean);
      var matches = [];
      for (var i = 0; i < indexCache.length; i++) {
        var post = indexCache[i];
        var hay = [
          post.title || '',
          post.subtitle || '',
          (post.tags || []).join(' '),
          post.pillar || '',
          post.bodyText || ''
        ].join(' ').toLowerCase();

        var hitAll = true;
        var score = 0;
        for (var t = 0; t < terms.length; t++) {
          var term = terms[t];
          if (hay.indexOf(term) === -1) {
            hitAll = false;
            break;
          }
          if ((post.title || '').toLowerCase().indexOf(term) !== -1) score += 10;
          else if ((post.tags || []).join(' ').toLowerCase().indexOf(term) !== -1) score += 6;
          else score += 2;
        }
        if (hitAll) matches.push({ post: post, score: score });
      }

      matches.sort(function (a, b) { return b.score - a.score; });
      var top = matches.slice(0, 10);

      if (top.length === 0) {
        activeIndex = -1;
        statusEl.textContent = '0 matches for "' + rawQuery + '"';
        var empty = document.createElement('div');
        empty.className = 'cmdk-empty';
        empty.textContent = 'No posts matched "' + rawQuery + '". Open web3.netdev.be/search/ to browse all tags.';
        frag.appendChild(empty);
      } else {
        statusEl.textContent = matches.length + ' match' + (matches.length === 1 ? '' : 'es') + ' (showing top ' + top.length + ')';
        top.forEach(function (entry, idx) {
          frag.appendChild(createOption(entry.post, idx, true));
        });
      }

      resultsEl.replaceChildren(frag);
    }

    function openPalette() {
      if (dialog.open) return;
      dialog.showModal();
      renderResults();
      loadIndex().then(renderResults);
      requestAnimationFrame(function () {
        input.focus();
        input.select();
      });
    }

    document.addEventListener('click', function (e) {
      var trigger = e.target && e.target.closest ? e.target.closest('[data-cmdk-trigger]') : null;
      if (trigger) {
        e.preventDefault();
        openPalette();
      }
    });

    document.addEventListener('keydown', function (e) {
      var isCmdK = (e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k';
      var tag = e.target && e.target.tagName ? e.target.tagName.toUpperCase() : '';
      var inEditable = tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (e.target && e.target.isContentEditable);
      var isSlash = !e.metaKey && !e.ctrlKey && !e.altKey && e.key === '/' && !inEditable;
      if (isCmdK || isSlash) {
        e.preventDefault();
        if (dialog.open) dialog.close();
        else openPalette();
      }
    });

    input.addEventListener('input', renderResults);
    input.addEventListener('keydown', function (e) {
      var items = resultsEl.querySelectorAll('.cmdk-item');
      if (!items.length) return;
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        activeIndex = (activeIndex + 1) % items.length;
        updateHighlight();
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        activeIndex = (activeIndex - 1 + items.length) % items.length;
        updateHighlight();
      } else if (e.key === 'Enter' && activeIndex >= 0 && items[activeIndex]) {
        e.preventDefault();
        items[activeIndex].click();
      }
    });
  })();

  // 7. Opt-in Live X Timeline Loader (Zero auto-loaded platform.x.com)
  var btnLoadX = document.getElementById('btn-load-x');
  var xLiveSlot = document.getElementById('x-live-slot');
  var xFallback = document.getElementById('x-fallback-stream');
  var xStatusLine = document.getElementById('x-status-line');

  if (btnLoadX && xLiveSlot) {
    btnLoadX.addEventListener('click', function () {
      btnLoadX.disabled = true;
      btnLoadX.textContent = 'Loading X…';
      if (xStatusLine) {
        xStatusLine.hidden = false;
        xStatusLine.textContent = 'Requesting live X timeline from platform.x.com…';
      }

      var anchor = document.createElement('a');
      anchor.className = 'twitter-timeline';
      anchor.href = 'https://x.com/jpaquay?ref_src=twsrc%5Etfw';
      anchor.textContent = 'Posts by @jpaquay';
      xLiveSlot.replaceChildren(anchor);
      xLiveSlot.hidden = false;

      window.twttr = window.twttr || { _e: [], ready: function (f) { this._e.push(f); } };
      window.twttr.ready(function (twttr) {
        if (twttr && twttr.events && twttr.events.bind) {
          twttr.events.bind('rendered', function () {
            if (xFallback) xFallback.hidden = true;
            if (xStatusLine) xStatusLine.textContent = 'Live X timeline active.';
            btnLoadX.textContent = 'X Timeline Loaded';
          });
        }
      });

      var script = document.createElement('script');
      script.async = true;
      script.src = 'https://platform.x.com/widgets.js';
      script.charset = 'utf-8';
      script.onerror = function () {
        if (xStatusLine) xStatusLine.textContent = 'Live X timeline blocked by browser or network; showing curated snapshot.';
        btnLoadX.disabled = false;
        btnLoadX.textContent = 'Retry live X timeline';
      };
      document.head.appendChild(script);
    });
  }

  // 8. Click-to-Play YouTube Facade (Respecting Reduce Motion)
  var ytFacade = document.getElementById('yt-facade-UGtKGX8B9hU');
  var ytBtn = document.getElementById('btn-play-yt');
  if (ytFacade && ytBtn) {
    ytBtn.addEventListener('click', function () {
      var reduceMotion = document.documentElement.dataset.reduceMotion === 'true';
      var iframe = document.createElement('iframe');
      iframe.width = '100%';
      iframe.height = '100%';
      iframe.style.width = '100%';
      iframe.style.height = '100%';
      iframe.style.border = '0';
      iframe.style.display = 'block';
      iframe.src = 'https://www.youtube-nocookie.com/embed/UGtKGX8B9hU?autoplay=' + (reduceMotion ? '0' : '1') + '&rel=0';
      iframe.title = 'Le Cafe - Oldelaf | FUTURE (YouTube)';
      iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
      iframe.allowFullscreen = true;
      ytFacade.replaceChildren(iframe);
    });
  }

  // 9. Live Web3 Blog RSS Console + Dynamic Hero CTA #1 Update
  (function initWeb3RssFeed() {
    var PAGE_SIZE = 5;
    var MAX_TAGS = 4;
    var FETCH_TIMEOUT_MS = 8000;
    var FEED_SOURCES = [
      { url: 'https://web3.netdev.be/rss.xml', label: 'LIVE • WEB3', mode: 'cors', credentials: 'omit', fallback: false },
      { url: '/rss.xml', label: 'MIRROR • LOCAL', mode: 'same-origin', credentials: 'same-origin', fallback: true }
    ];

    var sectionEl = document.getElementById('web3-rss-section');
    var listEl = document.getElementById('rss-feed-list');
    var badgeEl = document.getElementById('rss-status-badge');
    var countPillEl = document.getElementById('rss-count-pill');
    var footerEl = document.getElementById('rss-footer');
    var statusLineEl = document.getElementById('rss-status-line');
    var loadMoreBtn = document.getElementById('rss-load-more');
    var collapseBtn = document.getElementById('rss-collapse-btn');
    var refreshBtn = document.getElementById('rss-refresh-btn');
    var heroLatestCta = document.getElementById('hero-latest-cta');
    var heroLatestNote = document.getElementById('hero-latest-note');

    if (!listEl || !badgeEl || !footerEl || !loadMoreBtn || !collapseBtn) return;

    var allItems = [];
    var visibleCount = 0;
    var activeSourceLabel = '';
    var feedLastBuild = '';
    var loadSeq = 0;

    function cleanText(raw, maxLen) {
      var text = String(raw || '').replace(/\s+/g, ' ').trim();
      if (!maxLen || text.length <= maxLen) return text;
      return text.slice(0, maxLen - 1).trimEnd() + '…';
    }

    function formatIsoDate(dateObj) {
      if (!dateObj || Number.isNaN(dateObj.getTime())) return '—';
      return dateObj.toISOString().slice(0, 10);
    }

    function formatRelativeAge(dateObj) {
      if (!dateObj || Number.isNaN(dateObj.getTime())) return '';
      var diffMs = Date.now() - dateObj.getTime();
      if (diffMs < 0) return 'upcoming';
      var days = Math.floor(diffMs / 86400000);
      if (days === 0) {
        var hours = Math.floor(diffMs / 3600000);
        return hours < 1 ? 'just now' : hours + 'h ago';
      }
      if (days === 1) return '1d ago';
      if (days < 14) return days + 'd ago';
      if (days < 60) return Math.floor(days / 7) + 'w ago';
      if (days < 365) return Math.floor(days / 30) + 'mo ago';
      return Math.floor(days / 365) + 'y ago';
    }

    function directChildText(parent, tagName) {
      var el = parent.getElementsByTagName(tagName)[0];
      return el ? el.textContent || '' : '';
    }

    function parseRssXml(xmlText) {
      var parser = new DOMParser();
      var doc = parser.parseFromString(xmlText, 'application/xml');
      if (doc.getElementsByTagName('parsererror').length > 0) {
        throw new Error('Malformed XML payload');
      }
      var channelEl = doc.getElementsByTagName('channel')[0];
      var rawBuildDate = channelEl ? directChildText(channelEl, 'lastBuildDate') : '';
      var parsedBuild = rawBuildDate ? new Date(rawBuildDate) : null;
      var buildLabel = parsedBuild && !Number.isNaN(parsedBuild.getTime())
        ? parsedBuild.toISOString().slice(0, 16).replace('T', ' ') + ' UTC'
        : '';

      var itemNodes = Array.from(doc.getElementsByTagName('item'));
      var parsedItems = [];
      for (var i = 0; i < itemNodes.length; i++) {
        var node = itemNodes[i];
        var title = cleanText(directChildText(node, 'title'), 180);
        var safeLink = sanitizeUrl(directChildText(node, 'link'));
        if (!title || !safeLink) continue;

        var description = cleanText(directChildText(node, 'description'), 280);
        var rawDate = cleanText(directChildText(node, 'pubDate'));
        var dateObj = rawDate ? new Date(rawDate) : null;
        var catNodes = Array.from(node.getElementsByTagName('category'));
        var categories = [];
        var seenCats = new Set();
        for (var c = 0; c < catNodes.length; c++) {
          var label = cleanText(catNodes[c].textContent, 40);
          var key = label.toLowerCase();
          if (label && !seenCats.has(key)) {
            seenCats.add(key);
            categories.push(label);
          }
        }
        parsedItems.push({
          title: title,
          link: safeLink,
          description: description,
          dateObj: dateObj,
          categories: categories
        });
      }

      if (parsedItems.length === 0) throw new Error('Empty RSS channel');
      return { items: parsedItems, buildLabel: buildLabel };
    }

    function fetchWithTimeout(source, forceReload) {
      var controller = typeof AbortController !== 'undefined' ? new AbortController() : null;
      var timerId = controller ? setTimeout(function () { controller.abort(); }, FETCH_TIMEOUT_MS) : null;
      var options = {
        method: 'GET',
        mode: source.mode,
        credentials: source.credentials,
        headers: { 'Accept': 'application/rss+xml, application/xml, text/xml;q=0.9' }
      };
      if (forceReload) options.cache = 'reload';
      if (controller) options.signal = controller.signal;
      return fetch(source.url, options).then(function (resp) {
        if (timerId !== null) clearTimeout(timerId);
        if (!resp.ok) throw new Error('HTTP ' + resp.status);
        return resp.text();
      }, function (err) {
        if (timerId !== null) clearTimeout(timerId);
        throw err;
      });
    }

    function setBadge(text, stateClass) {
      badgeEl.textContent = text;
      badgeEl.classList.remove('is-fallback', 'is-error');
      if (stateClass) badgeEl.classList.add(stateClass);
    }

    function updateHeroPrimaryCta(latestItem) {
      if (!latestItem || !heroLatestCta) return;
      heroLatestCta.href = latestItem.link;
      heroLatestCta.title = latestItem.title;
      if (heroLatestNote) {
        heroLatestNote.textContent = 'Latest: ' + latestItem.title + ' (' + formatIsoDate(latestItem.dateObj) + ')';
      }
    }

    function createEntryCard(entry, index, total) {
      var article = document.createElement('article');
      article.className = index === 0 ? 'rss-entry-card is-latest' : 'rss-entry-card';
      article.setAttribute('role', 'article');
      article.setAttribute('aria-posinset', String(index + 1));
      article.setAttribute('aria-setsize', String(total));

      var meta = document.createElement('div');
      meta.className = 'rss-entry-meta';

      var idxRow = document.createElement('div');
      idxRow.className = 'rss-entry-idx';
      var idxNum = document.createElement('span');
      idxNum.textContent = '#' + String(index + 1).padStart(2, '0');
      idxRow.appendChild(idxNum);
      if (index === 0) {
        var latestPill = document.createElement('span');
        latestPill.className = 'rss-latest-tag';
        latestPill.textContent = 'LATEST';
        idxRow.appendChild(latestPill);
      }
      meta.appendChild(idxRow);

      var timeEl = document.createElement('time');
      timeEl.className = 'rss-entry-date';
      timeEl.textContent = formatIsoDate(entry.dateObj);
      if (entry.dateObj && !Number.isNaN(entry.dateObj.getTime())) {
        timeEl.setAttribute('datetime', entry.dateObj.toISOString());
      }
      meta.appendChild(timeEl);

      var ageText = formatRelativeAge(entry.dateObj);
      if (ageText) {
        var ageEl = document.createElement('span');
        ageEl.className = 'rss-entry-age';
        ageEl.textContent = ageText;
        meta.appendChild(ageEl);
      }
      article.appendChild(meta);

      var main = document.createElement('div');
      main.className = 'rss-entry-main';

      var heading = document.createElement('h3');
      heading.className = 'rss-entry-title';
      var titleLink = document.createElement('a');
      titleLink.href = entry.link;
      titleLink.textContent = entry.title;
      heading.appendChild(titleLink);
      main.appendChild(heading);

      if (entry.description) {
        var desc = document.createElement('p');
        desc.className = 'rss-entry-desc';
        desc.textContent = entry.description;
        main.appendChild(desc);
      }

      if (entry.categories.length > 0) {
        var tagsWrap = document.createElement('div');
        tagsWrap.className = 'rss-tags';
        var shownCats = entry.categories.slice(0, MAX_TAGS);
        for (var i = 0; i < shownCats.length; i++) {
          var tagEl = document.createElement('span');
          tagEl.className = 'rss-tag';
          tagEl.textContent = '#' + shownCats[i];
          tagsWrap.appendChild(tagEl);
        }
        var extraCount = entry.categories.length - shownCats.length;
        if (extraCount > 0) {
          var moreEl = document.createElement('span');
          moreEl.className = 'rss-tag';
          moreEl.textContent = '+' + extraCount;
          tagsWrap.appendChild(moreEl);
        }
        main.appendChild(tagsWrap);
      }
      article.appendChild(main);

      var cta = document.createElement('a');
      cta.className = 'cyber-btn-sm';
      cta.href = entry.link;
      cta.setAttribute('aria-label', 'Read ' + entry.title);
      cta.textContent = 'READ →';
      article.appendChild(cta);

      return article;
    }

    function updateControls() {
      var total = allItems.length;
      var remaining = Math.max(0, total - visibleCount);
      if (countPillEl) countPillEl.textContent = visibleCount + ' / ' + total;
      var buildSuffix = feedLastBuild ? ' · feed built ' + feedLastBuild : '';
      statusLineEl.textContent = 'Showing ' + visibleCount + ' of ' + total + ' posts (' + activeSourceLabel + ')' + buildSuffix;

      if (remaining > 0) {
        var nextBatch = Math.min(PAGE_SIZE, remaining);
        loadMoreBtn.hidden = false;
        loadMoreBtn.disabled = false;
        loadMoreBtn.textContent = 'LOAD MORE (+' + nextBatch + ') · ' + remaining + ' LEFT';
      } else {
        loadMoreBtn.hidden = true;
      }
      collapseBtn.hidden = visibleCount <= PAGE_SIZE;
      footerEl.hidden = false;
    }

    function renderSlice(fromIdx, toIdx, replace) {
      var frag = document.createDocumentFragment();
      for (var i = fromIdx; i < toIdx; i++) {
        frag.appendChild(createEntryCard(allItems[i], i, allItems.length));
      }
      if (replace) listEl.replaceChildren(frag);
      else listEl.appendChild(frag);
      visibleCount = toIdx;
      updateControls();
    }

    function renderSkeleton() {
      var frag = document.createDocumentFragment();
      for (var i = 0; i < PAGE_SIZE; i++) {
        var sk = document.createElement('div');
        sk.className = 'rss-skeleton';
        sk.setAttribute('aria-hidden', 'true');
        frag.appendChild(sk);
      }
      listEl.replaceChildren(frag);
      listEl.setAttribute('aria-busy', 'true');
    }

    function renderErrorState() {
      var box = document.createElement('div');
      box.className = 'rss-error-box';

      var msg = document.createElement('span');
      msg.textContent = 'Unable to load the live RSS stream from web3.netdev.be right now.';
      box.appendChild(msg);

      var actions = document.createElement('div');
      actions.className = 'rss-footer-actions';

      var retryBtn = document.createElement('button');
      retryBtn.type = 'button';
      retryBtn.className = 'cyber-btn-sm';
      retryBtn.textContent = '⟳ RETRY';
      retryBtn.addEventListener('click', function () { loadFeed(true); });
      actions.appendChild(retryBtn);

      var directLink = document.createElement('a');
      directLink.className = 'cyber-btn-sm';
      directLink.href = 'https://web3.netdev.be/blog/';
      directLink.textContent = 'OPEN BLOG ↗';
      actions.appendChild(directLink);

      box.appendChild(actions);
      listEl.replaceChildren(box);
      listEl.setAttribute('aria-busy', 'false');
      footerEl.hidden = true;
      if (countPillEl) countPillEl.textContent = '';
      setBadge('OFFLINE', 'is-error');
    }

    async function loadFeed(forceReload) {
      var seq = ++loadSeq;
      if (refreshBtn) refreshBtn.disabled = true;
      setBadge(forceReload ? 'SYNCING...' : 'FETCHING...', '');
      if (forceReload || allItems.length === 0) renderSkeleton();

      for (var i = 0; i < FEED_SOURCES.length; i++) {
        var source = FEED_SOURCES[i];
        try {
          var xmlText = await fetchWithTimeout(source, forceReload);
          var parsed = parseRssXml(xmlText);
          if (seq !== loadSeq) return;
          allItems = parsed.items;
          feedLastBuild = parsed.buildLabel;
          activeSourceLabel = source.label;
          setBadge(source.label, source.fallback ? 'is-fallback' : '');
          listEl.setAttribute('aria-busy', 'false');
          updateHeroPrimaryCta(allItems[0]);
          renderSlice(0, Math.min(PAGE_SIZE, allItems.length), true);
          if (refreshBtn) refreshBtn.disabled = false;
          return;
        } catch (err) {}
      }

      if (seq !== loadSeq) return;
      renderErrorState();
      if (refreshBtn) refreshBtn.disabled = false;
    }

    loadMoreBtn.addEventListener('click', function () {
      if (visibleCount >= allItems.length) return;
      renderSlice(visibleCount, Math.min(visibleCount + PAGE_SIZE, allItems.length), false);
    });

    collapseBtn.addEventListener('click', function () {
      renderSlice(0, Math.min(PAGE_SIZE, allItems.length), true);
      if (sectionEl && typeof sectionEl.scrollIntoView === 'function') {
        sectionEl.scrollIntoView({ behavior: 'auto', block: 'nearest' });
      }
    });

    if (refreshBtn) {
      refreshBtn.addEventListener('click', function () { loadFeed(true); });
    }

    loadFeed(false);
  })();
})();

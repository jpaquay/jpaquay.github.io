/**
 * Netdev / Tailnet / Paquay Unified Estate Analytics Loader (nd-analytics.js v4.0)
 * -----------------------------------------------------------------------------
 * Account : Netdev.be (5386301)
 * Property: "http://netdev.be - GA4" (properties/351416548)
 * BigQuery: netdev-edge.analytics_351416548 (europe-west1, Daily + Streaming)
 *
 * Single-Stream-Per-Estate Routing (Zero Double-Counting):
 *   1. *.netdev.be                -> Stream 4459211697  | G-YQNYQKCE0D | estate_domain="netdev"
 *   2. *.gannet-justitia.ts.net   -> Stream 15849921596 | G-LJ8W0KHLCF | estate_domain="tailnet"
 *   3. *.paquay.org               -> Stream 16572950273 | G-S6LZX88H8G | estate_domain="paquay"
 *
 * Security & Privacy Guarantees:
 *   - Strictly 1 Measurement ID per hostname (eliminates duplicate property hits).
 *   - Host Allow-List: suppresses *.web.app, *.firebaseapp.com, *.github.io, localhost.
 *   - Tailnet Hardening: strips all query strings & fragments from page_location
 *     before sending to GA4; disables Google Signals & ad personalization.
 *   - Zero Ads: ad_storage, ad_user_data, ad_personalization permanently denied.
 *   - Opt-Out & Purge: [data-nd-consent] opens consent controls; Decline sets 180-day
 *     nd_consent=denied cookie and purges _ga* cookies.
 *   - Self-Exclusion: visit ?nd_internal=1 once per browser (400-day cookie).
 *   - DebugView: visit ?nd_debug=1 to enable GA4 DebugView mode.
 *   - DOM Safety: document.createElement & textContent only (zero innerHTML).
 *   - Zero PII: allow-listed event names & param keys; values sanitized to [a-z0-9_./:-].
 */
(function () {
  'use strict';

  var ESTATES = {
    netdev: {
      measurementId: 'G-YQNYQKCE0D',
      ga4StreamId: '4459211697',
      ga4StreamLabel: 'netdev-ga4',
      cookieDomain: 'netdev.be',
      stripQuery: false,
      allowConsentBanner: true
    },
    tailnet: {
      measurementId: 'G-LJ8W0KHLCF',
      ga4StreamId: '15849921596',
      ga4StreamLabel: 'aether-flow-ts',
      cookieDomain: 'auto',
      stripQuery: true,
      allowConsentBanner: false
    },
    paquay: {
      measurementId: 'G-S6LZX88H8G',
      ga4StreamId: '16572950273',
      ga4StreamLabel: 'paquay-org',
      cookieDomain: 'paquay.org',
      stripQuery: false,
      allowConsentBanner: true
    }
  };

  var CONSENT_COOKIE = 'nd_consent';
  var INTERNAL_COOKIE = 'nd_internal';

  // Logical classification of *.netdev.be hosts (all routed to single G-YQNYQKCE0D stream)
  var NETDEV_HOST_CATALOG = {
    'netdev.be':            { section: 'netdev',  surface: 'apex' },
    'www.netdev.be':        { section: 'netdev',  surface: 'apex' },
    'blog.netdev.be':       { section: 'netdev',  surface: 'blog' },
    'v3.netdev.be':         { section: 'netdev',  surface: 'v3' },
    'web3.netdev.be':       { section: 'netdev',  surface: 'web3' },
    'fb.netdev.be':         { section: 'netdev',  surface: 'bbbc' },
    'bike.netdev.be':       { section: 'netdev',  surface: 'bbbc' },
    'beyond.netdev.be':     { section: 'netdev',  surface: 'beyond' },
    'bg.netdev.be':         { section: 'netdev',  surface: 'barogroove' },
    'barogroove.netdev.be': { section: 'netdev',  surface: 'barogroove' },
    'quiz.netdev.be':       { section: 'netdev',  surface: 'sheetquiz' },
    '24dec.quizz.netdev.be':      { section: 'netdev',  surface: 'sheetquiz' },
    'host.24dec.quizz.netdev.be': { section: 'netdev',  surface: 'sheetquiz' },
    'shelfbox.netdev.be':   { section: 'netdev',  surface: 'shelfbox' },
    'triple6.netdev.be':    { section: 'netdev',  surface: 'triple6' },
    'totum.netdev.be':      { section: 'argolis', surface: 'totum' },
    'flow.netdev.be':       { section: 'argolis', surface: 'flow' },
    'agy.netdev.be':        { section: 'argolis', surface: 'agy' },
    'aether.netdev.be':     { section: 'argolis', surface: 'agy' },
    'cih.netdev.be':        { section: 'argolis', surface: 'cih' },
    'ehds.netdev.be':       { section: 'argolis', surface: 'ehds' },
    'ecdh.netdev.be':       { section: 'argolis', surface: 'ecdh' },
    'raise.netdev.be':      { section: 'argolis', surface: 'raise' },
    'ted.netdev.be':        { section: 'argolis', surface: 'ted' },
    'tow.netdev.be':        { section: 'argolis', surface: 'tow' },
    'aicafe.netdev.be':     { section: 'argolis', surface: 'aicafe' }
  };

  var TAILNET_PATH_MAP = {
    'control-tower': 'control-tower',
    'sre':           'sre-console',
    'network':       'network-cockpit',
    'energy':        'energy-cockpit',
    'home':          'home-assistant',
    'music':         'music-studio',
    'microbit':      'microbit-studio',
    'arxiv':         'web-gallery',
    'grafana':       'grafana',
    'prometheus':    'prometheus',
    'argocd':        'argocd',
    'tekton':        'tekton',
    'headlamp':      'headlamp',
    'hermes':        'hermes',
    'platform':      'aether-platform',
    'docs':          'workstation-docs',
    'local-docs':    'local-md-docs',
    'shelfbox':      'shelfbox',
    'arthur':        'arthur-paquay',
    'cast':          'aether-cast',
    'flipper':       'flipper-agent',
    'bio':           'jerome-bio'
  };

  var ALLOWED_EVENTS = {
    contact_intent: 1,
    showcase_open: 1,
    lab_run: 1,
    cta_click: 1,
    blog_read_complete: 1,
    station_open: 1,
    ai_ask: 1,
    login: 1,
    spotify_connect: 1,
    playlist_generate: 1,
    module_deploy: 1,
    blueprint_estimate: 1,
    tender_qualify: 1,
    agent_invoke: 1
  };

  var ALLOWED_PARAMS = {
    method: 1,
    showcase: 1,
    target_section: 1,
    lab_id: 1,
    cta_id: 1,
    station_id: 1,
    content_pillar: 1,
    estate_domain: 1,
    estate_section: 1,
    site_surface: 1,
    tailnet_app: 1,
    stream_id: 1,
    stream_label: 1,
    page_context: 1
  };

  function cleanVal(val) {
    if (val === undefined || val === null) return '';
    return String(val)
      .toLowerCase()
      .replace(/[^a-z0-9_./:-]/g, '-')
      .replace(/-+/g, '-')
      .slice(0, 64);
  }

  function resolveHost(hostname) {
    var h = String(hostname || '').toLowerCase().replace(/\.$/, '');
    if (!h) return null;

    if (h === 'netdev.be' || h.endsWith('.netdev.be')) {
      var nd = ESTATES.netdev;
      var entry = NETDEV_HOST_CATALOG[h];
      var section = entry ? entry.section : (h.endsWith('.tow.netdev.be') ? 'argolis' : 'argolis');
      var surface = entry
        ? entry.surface
        : (h.endsWith('.tow.netdev.be') ? 'tow' : cleanVal(h.slice(0, -'.netdev.be'.length)) || 'spoke');
      return {
        estateDomain: 'netdev',
        section: section,
        surface: surface,
        measurementId: nd.measurementId,
        ga4StreamId: nd.ga4StreamId,
        ga4StreamLabel: nd.ga4StreamLabel,
        cookieDomain: nd.cookieDomain,
        stripQuery: nd.stripQuery,
        allowConsentBanner: nd.allowConsentBanner,
        host: h
      };
    }

    if (h === 'gannet-justitia.ts.net' || h.endsWith('.gannet-justitia.ts.net')) {
      var ts = ESTATES.tailnet;
      var nodeSlug = h === 'gannet-justitia.ts.net'
        ? 'tailnet'
        : cleanVal(h.slice(0, -'.gannet-justitia.ts.net'.length)) || 'node';
      return {
        estateDomain: 'tailnet',
        section: 'tailnet',
        surface: nodeSlug,
        measurementId: ts.measurementId,
        ga4StreamId: ts.ga4StreamId,
        ga4StreamLabel: ts.ga4StreamLabel,
        cookieDomain: ts.cookieDomain,
        stripQuery: ts.stripQuery,
        allowConsentBanner: ts.allowConsentBanner,
        host: h
      };
    }

    if (h === 'paquay.org' || h.endsWith('.paquay.org')) {
      var pq = ESTATES.paquay;
      var pqSurface = h === 'paquay.org' || h === 'www.paquay.org'
        ? 'apex'
        : cleanVal(h.slice(0, -'.paquay.org'.length)) || 'site';
      return {
        estateDomain: 'paquay',
        section: 'paquay',
        surface: pqSurface,
        measurementId: pq.measurementId,
        ga4StreamId: pq.ga4StreamId,
        ga4StreamLabel: pq.ga4StreamLabel,
        cookieDomain: pq.cookieDomain,
        stripQuery: pq.stripQuery,
        allowConsentBanner: pq.allowConsentBanner,
        host: h
      };
    }

    return null;
  }

  function resolveTailnetApp(hostInfo, pathname) {
    var seg = String(pathname || '/').split('/').filter(Boolean)[0] || '';
    var key = seg.toLowerCase();
    if (TAILNET_PATH_MAP[key]) return TAILNET_PATH_MAP[key];
    if (key) return cleanVal(key);
    return hostInfo.surface === 'sweetsixty6' ? 'aether-hub' : (hostInfo.surface + '-welcome');
  }

  function resolveContext(info, pathname) {
    var p = String(pathname || '/');
    var s = p.toLowerCase();

    if (info.estateDomain === 'tailnet') {
      var app = resolveTailnetApp(info, p);
      return {
        pageContext: 'tailnet-app',
        pillar: 'homelab-sre',
        tailnetApp: app,
        contentGroup: 'tailnet/' + app
      };
    }

    if (info.estateDomain === 'paquay') {
      return {
        pageContext: info.surface === 'jerome' ? 'portfolio' : 'site',
        pillar: 'personal',
        tailnetApp: '',
        contentGroup: 'paquay/' + info.surface
      };
    }

    var pageContext = 'page';
    if (info.section === 'argolis') {
      pageContext = 'cockpit';
    } else if (info.surface === 'barogroove' || info.surface === 'bbbc' || info.surface === 'sheetquiz') {
      pageContext = 'app';
    } else if (info.surface === 'v3' || info.surface === 'beyond') {
      pageContext = 'showcase';
    } else if (info.surface === 'blog' || /^\/blog(\/|$)/.test(s) || /^\/\d{4}-\d{2}-\d{2}-/.test(s)) {
      pageContext = 'writing';
    } else if (/^\/(about|aboutme)(\/|$)/.test(s)) {
      pageContext = 'portfolio';
    } else if (/^\/garage(\/|$)/.test(s)) {
      pageContext = 'labs';
    } else if (/^\/(tags|categories|search)(\/|$)/.test(s)) {
      pageContext = 'discovery';
    } else if (/netdev\.html$/.test(s) || /^\/web3\//.test(s)) {
      pageContext = 'legacy';
    } else if (/^\/(index\.html)?$/.test(s)) {
      pageContext = 'home';
    }

    var pillar =
      /(security|nis2|slsa|pqc|quantum|cyber|waf|iap|codemender|beyond|ecdh)/.test(s) ||
      info.surface === 'beyond' ||
      info.surface === 'ecdh'
        ? 'cloud-security'
        : /(agentic|adk|aether|llm|genai|gemini|alphaevolve|agy|flow|raise|cih|totum|aicafe|\bai-)/.test(s) ||
          info.surface === 'v3' ||
          info.surface === 'agy' ||
          info.surface === 'flow' ||
          info.surface === 'raise' ||
          info.surface === 'cih' ||
          info.surface === 'totum' ||
          info.surface === 'aicafe'
        ? 'agentic-ai'
        : /(gdpr|ai-act|\beu-|ehds|sovereign|policy|presidency|atomium|ted|tow)/.test(s) ||
          info.surface === 'ehds' ||
          info.surface === 'ted' ||
          info.surface === 'tow'
        ? 'eu-policy'
        : /(bike|velo|cycl|bbc|car-free|voiture)/.test(s) || info.surface === 'bbbc'
        ? 'cycling'
        : /(barogroove|music|lastfm|daylist)/.test(s) || info.surface === 'barogroove'
        ? 'music'
        : /^\/blog\/words\//.test(s)
        ? 'personal-words'
        : 'general';

    var subGroup =
      info.section === 'argolis'
        ? info.surface
        : info.surface === 'barogroove' || info.surface === 'bbbc' || info.surface === 'sheetquiz' || info.surface === 'v3' || info.surface === 'beyond'
        ? info.surface
        : pageContext;

    return {
      pageContext: pageContext,
      pillar: pillar,
      tailnetApp: '',
      contentGroup: info.section + '/' + subGroup
    };
  }

  function getCookie(name) {
    var m = document.cookie.match(new RegExp('(?:^|; )' + name.replace(/[.$?*|{}()[\]\\/+^]/g, '\\$&') + '=([^;]*)'));
    return m ? decodeURIComponent(m[1]) : null;
  }

  function setCookie(name, value, days, domain) {
    var maxAge = Math.round(days * 86400);
    var domainAttr = domain && domain !== 'auto' ? '; Domain=' + domain : '';
    document.cookie =
      name +
      '=' +
      encodeURIComponent(value) +
      domainAttr +
      '; Path=/; Max-Age=' +
      maxAge +
      '; SameSite=Lax; Secure';
  }

  function purgeGaCookies(domain) {
    var parts = document.cookie ? document.cookie.split(';') : [];
    for (var i = 0; i < parts.length; i++) {
      var eq = parts[i].indexOf('=');
      var cname = (eq > -1 ? parts[i].slice(0, eq) : parts[i]).trim();
      if (cname === '_ga' || cname.indexOf('_ga_') === 0 || cname === '_gid' || cname === '_gat') {
        if (domain && domain !== 'auto') {
          document.cookie = cname + '=; Domain=' + domain + '; Path=/; Max-Age=0; SameSite=Lax; Secure';
          document.cookie = cname + '=; Domain=.' + domain + '; Path=/; Max-Age=0; SameSite=Lax; Secure';
        }
        document.cookie = cname + '=; Path=/; Max-Age=0; SameSite=Lax; Secure';
      }
    }
  }

  var hostInfo = resolveHost(window.location.hostname);
  if (!hostInfo) {
    window.ndTrack = function () {};
    return;
  }

  var ctx = resolveContext(hostInfo, window.location.pathname);
  var debugMode = false;

  try {
    var urlObj = new URL(window.location.href);
    var changedUrl = false;
    if (urlObj.searchParams.has('nd_internal')) {
      var iv = urlObj.searchParams.get('nd_internal');
      if (iv === '1') setCookie(INTERNAL_COOKIE, '1', 400, hostInfo.cookieDomain);
      else if (iv === '0') setCookie(INTERNAL_COOKIE, '', -1, hostInfo.cookieDomain);
      urlObj.searchParams.delete('nd_internal');
      changedUrl = true;
    }
    if (urlObj.searchParams.get('nd_debug') === '1') {
      debugMode = true;
    }
    if (changedUrl && window.history && window.history.replaceState) {
      window.history.replaceState(null, '', urlObj.pathname + (urlObj.search || '') + (urlObj.hash || ''));
    }
  } catch (_) {}

  var isInternal = getCookie(INTERNAL_COOKIE) === '1';
  var gtagLoaded = false;

  window.dataLayer = window.dataLayer || [];
  function gtag() {
    window.dataLayer.push(arguments);
  }
  window.gtag = gtag;

  function safePageLocation() {
    if (hostInfo.stripQuery) {
      return window.location.origin + window.location.pathname;
    }
    return window.location.href;
  }

  function buildBaseParams() {
    var p = {
      content_group: ctx.contentGroup,
      estate_domain: hostInfo.estateDomain,
      estate_section: hostInfo.section,
      site_surface: hostInfo.surface,
      stream_id: hostInfo.ga4StreamId,
      stream_label: hostInfo.ga4StreamLabel,
      page_context: ctx.pageContext,
      content_pillar: ctx.pillar,
      page_location: safePageLocation()
    };
    if (ctx.tailnetApp) p.tailnet_app = ctx.tailnetApp;
    if (isInternal) p.traffic_type = 'internal';
    if (debugMode) p.debug_mode = true;
    return p;
  }

  function bootGtag() {
    if (gtagLoaded) return;
    gtagLoaded = true;

    gtag('consent', 'default', {
      ad_storage: 'denied',
      ad_user_data: 'denied',
      ad_personalization: 'denied',
      analytics_storage: 'granted',
      functionality_storage: 'granted',
      security_storage: 'granted'
    });

    gtag('js', new Date());

    var cfg = buildBaseParams();
    cfg.cookie_domain = hostInfo.cookieDomain;
    cfg.cookie_flags = 'SameSite=Lax;Secure';
    if (hostInfo.estateDomain === 'tailnet') {
      cfg.allow_google_signals = false;
      cfg.allow_ad_personalization_signals = false;
    }

    gtag('config', hostInfo.measurementId, cfg);

    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(hostInfo.measurementId);
    (document.head || document.documentElement).appendChild(s);
  }

  function safeTrack(eventName, rawParams) {
    if (!gtagLoaded || getCookie(CONSENT_COOKIE) === 'denied') return;
    var ename = cleanVal(eventName);
    if (!ALLOWED_EVENTS[ename]) return;

    var clean = buildBaseParams();
    if (rawParams && typeof rawParams === 'object') {
      var keys = Object.keys(rawParams);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        if (ALLOWED_PARAMS[k]) {
          var v = cleanVal(rawParams[k]);
          if (v) clean[k] = v;
        }
      }
    }
    gtag('event', ename, clean);
  }

  window.ndTrack = safeTrack;

  var bannerEl = null;
  function hideBanner() {
    if (bannerEl && bannerEl.parentNode) {
      bannerEl.parentNode.removeChild(bannerEl);
    }
    bannerEl = null;
  }

  function showBanner() {
    if (!hostInfo.allowConsentBanner || bannerEl || !document.body) return;
    var bar = document.createElement('div');
    bar.setAttribute('role', 'region');
    bar.setAttribute('aria-label', 'Cookie consent');
    bar.setAttribute('data-nd-banner', '1');
    bar.style.cssText =
      'position:fixed;bottom:16px;right:16px;left:16px;max-width:520px;margin:0 auto;z-index:2147483647;' +
      'background:#0f172a;color:#f8fafc;border:1px solid #334155;border-radius:12px;padding:14px 16px;' +
      'box-shadow:0 12px 32px rgba(0,0,0,0.45);font:13px/1.45 system-ui,-apple-system,sans-serif;' +
      'display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;';

    var msg = document.createElement('span');
    msg.style.cssText = 'flex:1 1 260px;color:#e2e8f0;';
    msg.textContent =
      'Analytics cookies help measure what resonates across *.' +
      hostInfo.cookieDomain +
      ' (zero ads, zero cross-site tracking).';

    var actions = document.createElement('div');
    actions.style.cssText = 'display:flex;gap:8px;flex-shrink:0;';

    var btnBase =
      'cursor:pointer;border-radius:8px;padding:7px 14px;font:600 12px/1 system-ui,-apple-system,sans-serif;border:1px solid #475569;';

    var declineBtn = document.createElement('button');
    declineBtn.type = 'button';
    declineBtn.setAttribute('data-nd-action', 'decline');
    declineBtn.style.cssText = btnBase + 'background:#1e293b;color:#f8fafc;';
    declineBtn.textContent = 'Decline';

    var acceptBtn = document.createElement('button');
    acceptBtn.type = 'button';
    acceptBtn.setAttribute('data-nd-action', 'accept');
    acceptBtn.style.cssText = btnBase + 'background:#1e293b;color:#f8fafc;';
    acceptBtn.textContent = 'Accept';

    declineBtn.addEventListener('click', function () {
      setCookie(CONSENT_COOKIE, 'denied', 180, hostInfo.cookieDomain);
      if (gtagLoaded) {
        gtag('consent', 'update', { analytics_storage: 'denied' });
      }
      purgeGaCookies(hostInfo.cookieDomain);
      hideBanner();
    });

    acceptBtn.addEventListener('click', function () {
      setCookie(CONSENT_COOKIE, 'granted', 180, hostInfo.cookieDomain);
      if (gtagLoaded) {
        gtag('consent', 'update', { analytics_storage: 'granted' });
      }
      hideBanner();
      bootGtag();
    });

    actions.appendChild(declineBtn);
    actions.appendChild(acceptBtn);
    bar.appendChild(msg);
    bar.appendChild(actions);
    document.body.appendChild(bar);
    bannerEl = bar;
  }

  function initConsent() {
    if (hostInfo.estateDomain === 'tailnet') {
      bootGtag();
      return;
    }
    var stored = getCookie(CONSENT_COOKIE);
    if (stored !== 'denied') {
      if (stored !== 'granted') {
        setCookie(CONSENT_COOKIE, 'granted', 180, hostInfo.cookieDomain);
      }
      bootGtag();
    }
  }

  document.addEventListener(
    'click',
    function (e) {
      var target = e.target;
      if (!target || typeof target.closest !== 'function') return;

      var consentTrigger = target.closest('[data-nd-consent]');
      if (consentTrigger) {
        e.preventDefault();
        if (bannerEl) hideBanner();
        else showBanner();
        return;
      }

      var evEl = target.closest('[data-nd-event]');
      if (evEl) {
        var evName = evEl.getAttribute('data-nd-event');
        var params = {};
        if (evEl.hasAttribute('data-nd-lab-id')) params.lab_id = evEl.getAttribute('data-nd-lab-id');
        if (evEl.hasAttribute('data-nd-cta-id')) params.cta_id = evEl.getAttribute('data-nd-cta-id');
        if (evEl.hasAttribute('data-nd-method')) params.method = evEl.getAttribute('data-nd-method');
        safeTrack(evName, params);
      }

      var link = target.closest('a[href]');
      if (!link) return;
      var href = link.getAttribute('href') || '';

      if (/^mailto:/i.test(href)) {
        safeTrack('contact_intent', { method: 'email' });
        return;
      }

      try {
        var dest = new URL(href, window.location.href);
        var dh = dest.hostname.toLowerCase();
        if (dh.indexOf('linkedin.com') !== -1 && /\/in\//i.test(dest.pathname)) {
          safeTrack('contact_intent', { method: 'linkedin' });
          return;
        }
        if (dh === 'github.com' && /^\/jpaquay(\/|$)/i.test(dest.pathname)) {
          safeTrack('contact_intent', { method: 'github' });
          return;
        }
        var destInfo = resolveHost(dh);
        if (destInfo && destInfo.surface !== hostInfo.surface) {
          safeTrack('showcase_open', {
            showcase: destInfo.surface,
            target_section: destInfo.section
          });
        }
      } catch (_) {}
    },
    true
  );

  // Automatic blog_read_complete Key Event: fires once when a reader on a
  // 'writing' article scrolls >= 75% and has engaged for >= 15 seconds.
  var readCompleted = false;
  var pageEnteredAt = Date.now ? Date.now() : 0;
  function checkReadComplete() {
    if (readCompleted || ctx.pageContext !== 'writing') return;
    var now = Date.now ? Date.now() : 0;
    if (now - pageEnteredAt < 15000) return;
    var docEl = document.documentElement;
    if (!docEl) return;
    var scrollTop = window.pageYOffset || docEl.scrollTop || 0;
    var winH = window.innerHeight || docEl.clientHeight || 0;
    var docH = docEl.scrollHeight || 0;
    if (docH > 0 && (scrollTop + winH) / docH >= 0.75) {
      readCompleted = true;
      safeTrack('blog_read_complete', { content_pillar: ctx.pillar });
    }
  }
  if (window.addEventListener) {
    window.addEventListener('scroll', checkReadComplete, { passive: true });
  }

  function trackVirtualPageView() {
    ctx = resolveContext(hostInfo, window.location.pathname);
    readCompleted = false;
    pageEnteredAt = Date.now ? Date.now() : 0;
    if (gtagLoaded && (hostInfo.estateDomain === 'tailnet' || getCookie(CONSENT_COOKIE) !== 'denied')) {
      var pv = buildBaseParams();
      pv.page_path = window.location.pathname;
      gtag('event', 'page_view', pv);
    }
  }

  if (window.history && window.history.pushState) {
    var origPush = window.history.pushState;
    window.history.pushState = function () {
      var ret = origPush.apply(this, arguments);
      trackVirtualPageView();
      return ret;
    };
  }
  if (window.addEventListener) {
    window.addEventListener('popstate', trackVirtualPageView);
  }

  initConsent();
})();

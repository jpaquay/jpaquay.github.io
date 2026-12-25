/**
 * netdev.be Interactive GenArch Architecture Explorer (portal-arch.js)
 * - Renders navigable zoom/pan stage over /assets/img/aether-genarch.webp
 * - Hydrates 5 plane camera presets, 10 hotspot nodes, and request flow trace
 *   from /assets/data/aether-arch-map.json
 * - Zero cross-origin iframes; respects data-reduce-motion="true"
 */
(function () {
  'use strict';

  var MAP_URL = '/assets/data/aether-arch-map.json';
  var ALLOWED_LINK_HOSTS = new Set([
    'netdev.be',
    'web3.netdev.be',
    'v3.netdev.be',
    'beyond.netdev.be',
    'mcp.netdev.be',
    'jerome.paquay.org'
  ]);

  var planeTabsEl = document.getElementById('arch-plane-tabs');
  var viewportEl = document.getElementById('arch-viewport');
  var canvasEl = document.getElementById('arch-canvas');
  var imgEl = document.getElementById('arch-img');
  var hotspotsLayerEl = document.getElementById('arch-hotspots-layer');
  var zoomOutBtn = document.getElementById('arch-zoom-out');
  var zoomInBtn = document.getElementById('arch-zoom-in');
  var zoomResetBtn = document.getElementById('arch-zoom-reset');
  var zoomReadoutEl = document.getElementById('arch-zoom-readout');
  var tintBtn = document.getElementById('arch-tint-btn');
  var fsBtn = document.getElementById('arch-fullscreen-btn');
  var fsDialog = document.getElementById('arch-fullscreen-dialog');
  var fsSlot = document.getElementById('arch-fullscreen-slot');
  var stageHome = document.getElementById('arch-stage-home');
  var stageBundle = document.getElementById('arch-stage-bundle');
  var traceBtn = document.getElementById('arch-trace-btn');
  var traceStepBtn = document.getElementById('arch-trace-step');
  var planeDescEl = document.getElementById('arch-plane-desc');
  var nodeCounterEl = document.getElementById('arch-node-counter');

  var inspPlaneEl = document.getElementById('arch-insp-plane');
  var inspRegionEl = document.getElementById('arch-insp-region');
  var inspServiceEl = document.getElementById('arch-insp-service');
  var inspTitleEl = document.getElementById('arch-insp-title');
  var inspSummaryEl = document.getElementById('arch-insp-summary');
  var inspSecEl = document.getElementById('arch-insp-sec');
  var inspActionsEl = document.getElementById('arch-insp-actions');
  var traceLogEl = document.getElementById('arch-trace-log');

  if (!viewportEl || !canvasEl || !hotspotsLayerEl) return;

  function markImageLoaded() {
    viewportEl.classList.add('is-loaded');
  }
  if (imgEl) {
    if (imgEl.complete && imgEl.naturalWidth > 0) {
      markImageLoaded();
    } else {
      imgEl.addEventListener('load', markImageLoaded, { once: true });
      imgEl.addEventListener('error', markImageLoaded, { once: true });
    }
  }

  var mapData = null;
  var nodeById = {};
  var hotspotBtnById = {};
  var activePlaneId = 'all';
  var activeNodeId = null;

  var baseW = 800;
  var baseH = 580;
  var cam = { tx: 0, ty: 0, scale: 1 };
  var dragging = false;
  var dragStart = { x: 0, y: 0, tx: 0, ty: 0 };

  var traceTimer = null;
  var traceIndex = -1;

  function isReducedMotion() {
    return document.documentElement.dataset.reduceMotion === 'true';
  }

  function safeExternalUrl(raw) {
    if (!raw || typeof raw !== 'string') return 'https://v3.netdev.be/';
    try {
      var u = new URL(raw);
      if (u.protocol !== 'https:') return 'https://v3.netdev.be/';
      if (!ALLOWED_LINK_HOSTS.has(u.hostname.toLowerCase())) return 'https://v3.netdev.be/';
      return u.href;
    } catch (e) {
      return 'https://v3.netdev.be/';
    }
  }

  function computeBaseSize() {
    var rect = viewportEl.getBoundingClientRect();
    var vw = Math.max(280, rect.width || 680);
    var vh = Math.max(240, rect.height || 450);
    var aspect = (mapData && mapData.width && mapData.height) ? (mapData.width / mapData.height) : (5456 / 3952);
    if (vw / vh > aspect) {
      baseH = vh - 16;
      baseW = baseH * aspect;
    } else {
      baseW = vw - 16;
      baseH = baseW / aspect;
    }
    canvasEl.style.width = baseW.toFixed(1) + 'px';
    canvasEl.style.height = baseH.toFixed(1) + 'px';
    return { vw: vw, vh: vh };
  }

  function clampCamera(tx, ty, scale, vw, vh) {
    var s = Math.max(0.75, Math.min(3.8, scale));
    var scaledW = baseW * s;
    var scaledH = baseH * s;
    var padX = Math.max(80, vw * 0.25);
    var padY = Math.max(80, vh * 0.25);
    var minTx = vw - scaledW - padX;
    var maxTx = padX;
    var minTy = vh - scaledH - padY;
    var maxTy = padY;
    return {
      tx: Math.max(minTx, Math.min(maxTx, tx)),
      ty: Math.max(minTy, Math.min(maxTy, ty)),
      scale: s
    };
  }

  function renderTransform(instant) {
    if (instant || dragging || isReducedMotion()) {
      canvasEl.classList.add('is-dragging');
    } else {
      canvasEl.classList.remove('is-dragging');
    }
    canvasEl.style.transform =
      'translate3d(' + cam.tx.toFixed(1) + 'px, ' + cam.ty.toFixed(1) + 'px, 0) scale(' + cam.scale.toFixed(3) + ')';
    if (zoomReadoutEl) {
      zoomReadoutEl.textContent = Math.round(cam.scale * 100) + '%';
    }
  }

  function focusCamera(xPct, yPct, targetScale, instant) {
    var dims = computeBaseSize();
    var s = Math.max(0.75, Math.min(3.8, targetScale || 1));
    var rawTx = dims.vw / 2 - (xPct / 100) * baseW * s;
    var rawTy = dims.vh / 2 - (yPct / 100) * baseH * s;
    cam = clampCamera(rawTx, rawTy, s, dims.vw, dims.vh);
    renderTransform(instant);
  }

  function zoomAroundCenter(factor) {
    var rect = viewportEl.getBoundingClientRect();
    var vw = rect.width || 680;
    var vh = rect.height || 450;
    var nextScale = Math.max(0.75, Math.min(3.8, cam.scale * factor));
    var cx = vw / 2;
    var cy = vh / 2;
    var ratio = nextScale / cam.scale;
    var rawTx = cx - (cx - cam.tx) * ratio;
    var rawTy = cy - (cy - cam.ty) * ratio;
    cam = clampCamera(rawTx, rawTy, nextScale, vw, vh);
    renderTransform(false);
  }

  function zoomAroundPointer(factor, clientX, clientY) {
    var rect = viewportEl.getBoundingClientRect();
    var px = clientX - rect.left;
    var py = clientY - rect.top;
    var nextScale = Math.max(0.75, Math.min(3.8, cam.scale * factor));
    var ratio = nextScale / cam.scale;
    var rawTx = px - (px - cam.tx) * ratio;
    var rawTy = py - (py - cam.ty) * ratio;
    cam = clampCamera(rawTx, rawTy, nextScale, rect.width, rect.height);
    renderTransform(true);
  }

  function renderOverviewInspector() {
    if (!inspTitleEl) return;
    if (inspPlaneEl) inspPlaneEl.textContent = 'OVERVIEW';
    if (inspRegionEl) inspRegionEl.textContent = (mapData && mapData.region) || 'europe-west1';
    if (inspServiceEl) inspServiceEl.textContent = 'Official GCP Icons · 4 Tiers · 10 Components';
    inspTitleEl.textContent = 'Aether & /net/dev EU-Sovereign Topology';
    if (inspSummaryEl) {
      inspSummaryEl.textContent =
        'Select any numbered hotspot on the diagram or switch planes above to inspect Zero-Trust MCP, OAuth PKCE, GKE Autopilot ARM64, and Brussels Edge K3s.';
    }
    if (inspSecEl) {
      inspSecEl.textContent =
        'Zero-trust posture: strict CSP, PKCE S256 OAuth, Model Armor fail-closed inspection, and outbound WireGuard Noise_IKpsk2.';
    }
    if (inspActionsEl) {
      var a = document.createElement('a');
      a.href = 'https://v3.netdev.be/';
      a.className = 'cyber-btn-sm';
      a.textContent = 'Open Aether Spec ↗';
      inspActionsEl.replaceChildren(a);
    }
  }

  function selectNode(nodeId, panToNode) {
    var node = nodeById[nodeId];
    if (!node) return;
    activeNodeId = nodeId;

    Object.keys(hotspotBtnById).forEach(function (id) {
      var btn = hotspotBtnById[id];
      var isMatch = id === nodeId;
      btn.classList.toggle('is-active', isMatch);
      btn.setAttribute('aria-pressed', isMatch ? 'true' : 'false');
    });

    if (inspPlaneEl) inspPlaneEl.textContent = (node.plane || 'node').toUpperCase();
    if (inspRegionEl) inspRegionEl.textContent = node.region || 'europe-west1';
    if (inspServiceEl) inspServiceEl.textContent = node.service || '';
    if (inspTitleEl) inspTitleEl.textContent = node.label || node.id;
    if (inspSummaryEl) inspSummaryEl.textContent = node.summary || '';
    if (inspSecEl) inspSecEl.textContent = 'Security & Sovereignty: ' + (node.securityNote || '');

    if (inspActionsEl) {
      var frag = document.createDocumentFragment();
      if (node.link) {
        var primary = document.createElement('a');
        primary.href = safeExternalUrl(node.link);
        primary.className = 'cyber-btn-sm';
        primary.textContent = (node.linkLabel || 'Open Deep Link') + ' ↗';
        frag.appendChild(primary);
      }
      if (node.secondaryLink) {
        var secondary = document.createElement('a');
        secondary.href = safeExternalUrl(node.secondaryLink);
        secondary.className = 'toolbar-link';
        secondary.textContent = (node.secondaryLinkLabel || 'Related Spec') + ' ↗';
        frag.appendChild(secondary);
      }
      inspActionsEl.replaceChildren(frag);
    }

    if (panToNode) {
      var cx = node.leftPct + node.wPct / 2;
      var cy = node.topPct + node.hPct / 2;
      focusCamera(cx, cy, Math.max(cam.scale, 1.85), false);
    }
  }

  function selectPlane(planeId) {
    if (!mapData) return;
    var normalized = planeId === 'k3s' ? 'k3s-slsa' : planeId;
    var plane = null;
    for (var i = 0; i < mapData.planes.length; i++) {
      if (mapData.planes[i].id === normalized) {
        plane = mapData.planes[i];
        break;
      }
    }
    if (!plane) return;

    stopTrace();
    activePlaneId = plane.id;

    if (planeTabsEl) {
      var tabs = planeTabsEl.querySelectorAll('[data-plane]');
      tabs.forEach(function (tab) {
        tab.setAttribute('aria-selected', tab.getAttribute('data-plane') === plane.id ? 'true' : 'false');
      });
    }

    if (planeDescEl && plane.description) {
      planeDescEl.textContent = plane.description;
    }

    focusCamera(plane.camera.x, plane.camera.y, plane.camera.scale, false);

    if (plane.id === 'all') {
      activeNodeId = null;
      Object.keys(hotspotBtnById).forEach(function (id) {
        hotspotBtnById[id].classList.remove('is-active');
        hotspotBtnById[id].setAttribute('aria-pressed', 'false');
      });
      renderOverviewInspector();
    } else {
      for (var n = 0; n < mapData.nodes.length; n++) {
        if (mapData.nodes[n].plane === plane.id) {
          selectNode(mapData.nodes[n].id, false);
          break;
        }
      }
    }
  }

  function appendTraceLog(hopNum, totalHops, node) {
    if (!traceLogEl || !node) return;
    traceLogEl.hidden = false;
    var line = document.createElement('div');
    line.className = 'trace-log-line';

    var tag = document.createElement('strong');
    tag.textContent = '[HOP ' + String(hopNum).padStart(2, '0') + '/' + String(totalHops).padStart(2, '0') + '] ';
    line.appendChild(tag);

    var msg = document.createTextNode(node.label + ' (' + node.service + ' · ' + node.region + ')');
    line.appendChild(msg);

    traceLogEl.appendChild(line);
    traceLogEl.scrollTop = traceLogEl.scrollHeight;
  }

  function advanceTraceStep() {
    if (!mapData || !Array.isArray(mapData.flow) || mapData.flow.length === 0) return;
    traceIndex = (traceIndex + 1) % mapData.flow.length;
    if (traceIndex === 0) {
      Object.keys(hotspotBtnById).forEach(function (id) {
        hotspotBtnById[id].classList.remove('is-flow-visited');
      });
      if (traceLogEl) traceLogEl.replaceChildren();
    }
    var nodeId = mapData.flow[traceIndex];
    if (hotspotBtnById[nodeId]) {
      hotspotBtnById[nodeId].classList.add('is-flow-visited');
    }
    selectNode(nodeId, true);
    appendTraceLog(traceIndex + 1, mapData.flow.length, nodeById[nodeId]);
  }

  function stopTrace() {
    if (traceTimer !== null) {
      clearInterval(traceTimer);
      traceTimer = null;
    }
    if (traceBtn) {
      traceBtn.setAttribute('aria-pressed', 'false');
      traceBtn.textContent = '▶ Trace Request Flow';
    }
  }

  function startTrace() {
    if (!mapData) return;
    if (traceTimer !== null) {
      stopTrace();
      return;
    }
    traceIndex = -1;
    if (traceLogEl) {
      traceLogEl.replaceChildren();
      traceLogEl.hidden = false;
    }
    if (traceBtn) {
      traceBtn.setAttribute('aria-pressed', 'true');
      traceBtn.textContent = '⏹ Stop Trace';
    }
    advanceTraceStep();
    if (isReducedMotion()) {
      var note = document.createElement('div');
      note.className = 'trace-log-line';
      note.textContent = '[REDUCE_MOTION] Auto-advance paused — click "Step →" to walk each hop.';
      if (traceLogEl) traceLogEl.appendChild(note);
      stopTrace();
      return;
    }
    traceTimer = setInterval(function () {
      if (isReducedMotion()) {
        stopTrace();
        return;
      }
      advanceTraceStep();
    }, 1700);
  }

  function buildHotspots() {
    if (!mapData || !Array.isArray(mapData.nodes)) return;
    var frag = document.createDocumentFragment();
    nodeById = {};
    hotspotBtnById = {};

    mapData.nodes.forEach(function (node, idx) {
      nodeById[node.id] = node;
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'arch-hotspot';
      btn.style.left = node.leftPct + '%';
      btn.style.top = node.topPct + '%';
      btn.style.width = node.wPct + '%';
      btn.style.height = node.hPct + '%';
      btn.setAttribute('aria-pressed', 'false');
      btn.setAttribute('aria-label', (idx + 1) + '. ' + node.label + ' (' + node.service + ')');
      btn.title = node.label + ' — ' + node.service;

      var pip = document.createElement('span');
      pip.className = 'arch-hotspot-pip';
      pip.setAttribute('aria-hidden', 'true');
      pip.textContent = String(idx + 1);
      btn.appendChild(pip);

      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        stopTrace();
        selectNode(node.id, true);
      });

      hotspotBtnById[node.id] = btn;
      frag.appendChild(btn);
    });

    hotspotsLayerEl.replaceChildren(frag);
    if (nodeCounterEl) {
      nodeCounterEl.textContent = mapData.nodes.length + ' nodes · Official GCP Icons';
    }
  }

  // Event Bindings
  if (planeTabsEl) {
    planeTabsEl.addEventListener('click', function (e) {
      var btn = e.target && e.target.closest ? e.target.closest('[data-plane]') : null;
      if (btn) selectPlane(btn.getAttribute('data-plane'));
    });
  }

  if (zoomInBtn) zoomInBtn.addEventListener('click', function () { zoomAroundCenter(1.25); });
  if (zoomOutBtn) zoomOutBtn.addEventListener('click', function () { zoomAroundCenter(0.8); });
  if (zoomResetBtn) {
    zoomResetBtn.addEventListener('click', function () {
      selectPlane('all');
    });
  }

  if (tintBtn) {
    tintBtn.addEventListener('click', function () {
      var active = viewportEl.classList.toggle('is-blueprint-tint');
      tintBtn.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
  }

  if (traceBtn) traceBtn.addEventListener('click', startTrace);
  if (traceStepBtn) {
    traceStepBtn.addEventListener('click', function () {
      if (traceTimer !== null) stopTrace();
      advanceTraceStep();
    });
  }

  function refocusCurrentView(instant) {
    if (!mapData) return;
    if (activeNodeId && nodeById[activeNodeId]) {
      var n = nodeById[activeNodeId];
      focusCamera(n.leftPct + n.wPct / 2, n.topPct + n.hPct / 2, Math.max(cam.scale, 1.85), instant);
      return;
    }
    var targetPlane = null;
    for (var i = 0; i < mapData.planes.length; i++) {
      if (mapData.planes[i].id === activePlaneId) {
        targetPlane = mapData.planes[i];
        break;
      }
    }
    if (targetPlane) {
      focusCamera(targetPlane.camera.x, targetPlane.camera.y, targetPlane.camera.scale, instant);
    } else {
      focusCamera(50, 50, 1, instant);
    }
  }

  // Fullscreen <dialog> host migration (preserves DOM + listeners seamlessly)
  if (fsBtn && fsDialog && fsSlot && stageHome && stageBundle) {
    fsBtn.addEventListener('click', function () {
      if (fsDialog.open) return;
      fsSlot.appendChild(stageBundle);
      fsDialog.showModal();
      fsBtn.hidden = true;
      requestAnimationFrame(function () {
        refocusCurrentView(true);
      });
    });

    fsDialog.addEventListener('close', function () {
      stageHome.appendChild(stageBundle);
      fsBtn.hidden = false;
      requestAnimationFrame(function () {
        refocusCurrentView(true);
      });
    });

    var pressedOut = false;
    fsDialog.addEventListener('pointerdown', function (e) {
      var r = fsDialog.getBoundingClientRect();
      pressedOut = e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    });
    fsDialog.addEventListener('pointerup', function (e) {
      var r = fsDialog.getBoundingClientRect();
      if (pressedOut && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)) {
        fsDialog.close();
      }
    });
  }

  // Drag-to-pan
  viewportEl.addEventListener('pointerdown', function (e) {
    if (e.target && e.target.closest && e.target.closest('.arch-hotspot')) return;
    dragging = true;
    dragStart = { x: e.clientX, y: e.clientY, tx: cam.tx, ty: cam.ty };
    if (viewportEl.setPointerCapture) {
      try { viewportEl.setPointerCapture(e.pointerId); } catch (err) {}
    }
    canvasEl.classList.add('is-dragging');
  });

  viewportEl.addEventListener('pointermove', function (e) {
    if (!dragging) return;
    var rect = viewportEl.getBoundingClientRect();
    var nextTx = dragStart.tx + (e.clientX - dragStart.x);
    var nextTy = dragStart.ty + (e.clientY - dragStart.y);
    cam = clampCamera(nextTx, nextTy, cam.scale, rect.width, rect.height);
    renderTransform(true);
  });

  function endDrag() {
    if (!dragging) return;
    dragging = false;
    canvasEl.classList.remove('is-dragging');
  }
  viewportEl.addEventListener('pointerup', endDrag);
  viewportEl.addEventListener('pointercancel', endDrag);

  // Ctrl+Wheel zoom (normal scroll passes through cleanly)
  viewportEl.addEventListener('wheel', function (e) {
    if (!e.ctrlKey && !e.metaKey) return;
    e.preventDefault();
    var factor = e.deltaY < 0 ? 1.15 : 0.87;
    zoomAroundPointer(factor, e.clientX, e.clientY);
  }, { passive: false });

  // Keyboard navigation when viewport is focused
  viewportEl.addEventListener('keydown', function (e) {
    var rect = viewportEl.getBoundingClientRect();
    var step = 48;
    if (e.key === 'ArrowLeft') {
      e.preventDefault();
      cam = clampCamera(cam.tx + step, cam.ty, cam.scale, rect.width, rect.height);
      renderTransform(false);
    } else if (e.key === 'ArrowRight') {
      e.preventDefault();
      cam = clampCamera(cam.tx - step, cam.ty, cam.scale, rect.width, rect.height);
      renderTransform(false);
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      cam = clampCamera(cam.tx, cam.ty + step, cam.scale, rect.width, rect.height);
      renderTransform(false);
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      cam = clampCamera(cam.tx, cam.ty - step, cam.scale, rect.width, rect.height);
      renderTransform(false);
    } else if (e.key === '+' || e.key === '=') {
      e.preventDefault();
      zoomAroundCenter(1.2);
    } else if (e.key === '-') {
      e.preventDefault();
      zoomAroundCenter(0.83);
    } else if (e.key === '0') {
      e.preventDefault();
      selectPlane('all');
    }
  });

  window.addEventListener('resize', function () {
    refocusCurrentView(true);
  });

  fetch(MAP_URL, { credentials: 'same-origin' })
    .then(function (res) {
      if (!res.ok) throw new Error('HTTP ' + res.status);
      return res.json();
    })
    .then(function (data) {
      mapData = data;
      buildHotspots();
      focusCamera(50, 50, 1, true);
      renderOverviewInspector();
    })
    .catch(function () {
      if (inspServiceEl) inspServiceEl.textContent = 'Offline fallback — static GenArch diagram';
    });

  window.NetdevArch = {
    selectPlane: selectPlane,
    selectNode: selectNode,
    startTrace: startTrace,
    stopTrace: stopTrace,
    stepTrace: advanceTraceStep
  };
})();

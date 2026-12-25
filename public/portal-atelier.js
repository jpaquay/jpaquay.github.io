/**
 * netdev.be Portal Atelier FX Runtime (portal-atelier.js)
 * Lazily loaded ONLY on first click of [SFX], [CRT], [OVERLOAD], or mini-shell `konami`.
 * Auto-disabled when Reduce Motion is enabled.
 */
(function () {
  'use strict';

  var btnAudio = document.getElementById('btn-audio');
  var btnScanlines = document.getElementById('btn-scanlines');
  var modalEl = document.getElementById('konami-modal');
  var statusMsg = document.getElementById('atelier-status-msg');

  var audioCtx = null;
  var audioEnabled = false;

  function isReducedMotion() {
    return document.documentElement.dataset.reduceMotion === 'true';
  }

  function playCrtDegauss() {
    if (!audioEnabled) return;
    try {
      if (!audioCtx) {
        var AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) return;
        audioCtx = new AudioCtx();
      }
      var osc = audioCtx.createOscillator();
      var gain = audioCtx.createGain();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(420, audioCtx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(45, audioCtx.currentTime + 0.28);

      gain.gain.setValueAtTime(0.16, audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.3);

      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + 0.32);
    } catch (e) {}
  }

  function disableAll() {
    audioEnabled = false;
    if (btnAudio) {
      btnAudio.setAttribute('aria-pressed', 'false');
      btnAudio.textContent = '[SFX]';
    }
    document.body.classList.remove('crt-flicker', 'glitch-shake');
    if (btnScanlines) {
      btnScanlines.setAttribute('aria-pressed', 'false');
      btnScanlines.textContent = '[CRT]';
    }
  }

  function openWaffleModal() {
    if (!modalEl) return;
    playCrtDegauss();
    if (!modalEl.open) modalEl.showModal();
  }

  function trigger(action) {
    if (isReducedMotion() && action !== 'konami') {
      disableAll();
      if (statusMsg) statusMsg.textContent = 'FX locked (Reduce Motion ON)';
      return;
    }

    if (action === 'audio') {
      audioEnabled = !audioEnabled;
      if (btnAudio) {
        btnAudio.setAttribute('aria-pressed', audioEnabled ? 'true' : 'false');
        btnAudio.textContent = audioEnabled ? '[SFX: ON]' : '[SFX]';
      }
      if (audioEnabled) {
        playCrtDegauss();
        if (statusMsg) statusMsg.textContent = 'CRT Degauss SFX enabled';
      } else if (statusMsg) {
        statusMsg.textContent = 'SFX muted';
      }
      return;
    }

    if (action === 'scanlines') {
      var active = document.body.classList.toggle('crt-flicker');
      if (btnScanlines) {
        btnScanlines.setAttribute('aria-pressed', active ? 'true' : 'false');
        btnScanlines.textContent = active ? '[CRT: ON]' : '[CRT]';
      }
      if (statusMsg) statusMsg.textContent = active ? 'Scanlines active' : 'Scanlines off';
      return;
    }

    if (action === 'panic') {
      playCrtDegauss();
      document.body.classList.add('glitch-shake');
      if (statusMsg) statusMsg.textContent = 'SYS_OVERLOAD pulse';
      setTimeout(function () {
        document.body.classList.remove('glitch-shake');
      }, 1100);
      return;
    }

    if (action === 'konami') {
      openWaffleModal();
    }
  }

  var konamiSeq = ['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'b', 'a'];
  var konamiIdx = 0;
  window.addEventListener('keydown', function (e) {
    var tag = e.target && e.target.tagName ? e.target.tagName.toUpperCase() : '';
    if (tag === 'INPUT' || tag === 'TEXTAREA') return;
    if (e.key.toLowerCase() === konamiSeq[konamiIdx].toLowerCase()) {
      konamiIdx++;
      if (konamiIdx === konamiSeq.length) {
        openWaffleModal();
        konamiIdx = 0;
      }
    } else {
      konamiIdx = 0;
    }
  });

  window.NetdevAtelier = {
    trigger: trigger,
    disableAll: disableAll
  };
})();

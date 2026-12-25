/**
 * netdev.be Portal Atelier Mode (portal-atelier.js)
 * Lazily loaded ONLY when the user expands Atelier Mode (OFF by default).
 * Auto-disabled when Reduce Motion is enabled.
 */
(function () {
  'use strict';

  var clockEl = document.getElementById('clock-ticker');
  var btnAudio = document.getElementById('btn-audio');
  var btnScanlines = document.getElementById('btn-scanlines');
  var btnPanic = document.getElementById('btn-panic');
  var btnWaffle = document.getElementById('btn-waffle-easter');
  var modalEl = document.getElementById('konami-modal');
  var statusMsg = document.getElementById('atelier-status-msg');

  var audioCtx = null;
  var audioEnabled = false;
  var clockTimer = null;

  function updateClock() {
    if (!clockEl) return;
    clockEl.textContent = new Date().toISOString().substring(11, 19) + ' UTC';
  }

  function startClock() {
    if (clockTimer !== null) return;
    updateClock();
    clockTimer = setInterval(updateClock, 1000);
  }

  function stopClock() {
    if (clockTimer !== null) {
      clearInterval(clockTimer);
      clockTimer = null;
    }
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
    stopClock();
    audioEnabled = false;
    if (btnAudio) {
      btnAudio.setAttribute('aria-pressed', 'false');
      btnAudio.textContent = 'SFX: OFF';
    }
    document.body.classList.remove('crt-flicker', 'glitch-shake');
    if (btnScanlines) {
      btnScanlines.setAttribute('aria-pressed', 'false');
      btnScanlines.textContent = 'CRT FX: OFF';
    }
  }

  function onActivate() {
    if (document.documentElement.dataset.reduceMotion === 'true') {
      disableAll();
      return;
    }
    startClock();
    if (statusMsg) statusMsg.textContent = 'Atelier runtime ready.';
  }

  if (btnAudio) {
    btnAudio.addEventListener('click', function () {
      audioEnabled = !audioEnabled;
      btnAudio.setAttribute('aria-pressed', audioEnabled ? 'true' : 'false');
      btnAudio.textContent = audioEnabled ? 'SFX: ON' : 'SFX: OFF';
      if (audioEnabled) playCrtDegauss();
    });
  }

  if (btnScanlines) {
    btnScanlines.addEventListener('click', function () {
      if (document.documentElement.dataset.reduceMotion === 'true') {
        if (statusMsg) statusMsg.textContent = 'CRT FX blocked while Reduce Motion is active.';
        return;
      }
      var active = document.body.classList.toggle('crt-flicker');
      btnScanlines.setAttribute('aria-pressed', active ? 'true' : 'false');
      btnScanlines.textContent = active ? 'CRT FX: ON' : 'CRT FX: OFF';
    });
  }

  if (btnPanic) {
    btnPanic.addEventListener('click', function () {
      if (document.documentElement.dataset.reduceMotion === 'true') {
        if (statusMsg) statusMsg.textContent = 'Glitch FX blocked while Reduce Motion is active.';
        return;
      }
      playCrtDegauss();
      document.body.classList.add('glitch-shake');
      setTimeout(function () {
        document.body.classList.remove('glitch-shake');
      }, 1200);
    });
  }

  function openWaffleModal() {
    if (!modalEl) return;
    playCrtDegauss();
    if (!modalEl.open) modalEl.showModal();
  }

  if (btnWaffle) {
    btnWaffle.addEventListener('click', openWaffleModal);
  }

  var konamiSeq = ['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'b', 'a'];
  var konamiIdx = 0;
  window.addEventListener('keydown', function (e) {
    var drawer = document.getElementById('atelier-drawer');
    if (!drawer || drawer.hidden) return;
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
    onActivate: onActivate,
    disableAll: disableAll
  };
  onActivate();
})();

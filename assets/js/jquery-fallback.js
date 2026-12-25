(function () {
  if (typeof window.jQuery !== 'undefined') return;
  var scriptEl = document.currentScript;
  var src = (scriptEl && scriptEl.getAttribute('data-jquery-src')) || 'https://code.jquery.com/jquery-3.7.1.slim.min.js';
  var sri = scriptEl && scriptEl.getAttribute('data-jquery-sri');
  var jqScript = document.createElement('script');
  jqScript.src = src;
  if (sri) {
    jqScript.integrity = sri;
    jqScript.crossOrigin = 'anonymous';
  }
  document.head.appendChild(jqScript);
})();

(function () {
  if (window.__ndBlogContactRevealBound) return;
  window.__ndBlogContactRevealBound = true;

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
      var mode = btn.getAttribute('data-nd-reveal-mode') || 'inline';
      var email = decodeEmail();
      if (mode === 'open') {
        window.location.href = 'mailto:' + email;
        btn.setAttribute('title', email);
        return;
      }
      var wrap = btn.parentElement && btn.parentElement.querySelector('[data-nd-revealed-email]');
      if (!wrap) return;
      wrap.textContent = '';

      var link = document.createElement('a');
      link.className = 'nd-revealed-email-link';
      link.href = 'mailto:' + email;
      link.textContent = email;

      var copyBtn = document.createElement('button');
      copyBtn.type = 'button';
      copyBtn.className = 'nd-btn nd-btn-secondary';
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
})();

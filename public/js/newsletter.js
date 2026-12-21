// Newsletter signup — handles every [data-newsletter] block on the site
// (hero CTA, homepage section, mid-article block).
//
// Posts to /api/newsletter and only shows a success state when the API confirms
// the address was persisted. Errors are shown verbatim — no fake success.
(function() {
  'use strict';

  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  function setStatus(el, message, kind) {
    if (!el) return;
    el.textContent = message;
    el.className = 'newsletter-status' + (kind ? ' ' + kind : '');
  }

  function wire(block) {
    if (block.__newsletterWired) return;
    block.__newsletterWired = true;

    var form = block.querySelector('[data-newsletter-form]');
    var status = block.querySelector('[data-newsletter-status]');
    if (!form) return;

    form.addEventListener('submit', async function(ev) {
      ev.preventDefault();
      var input = form.querySelector('input[type="email"], input[name="email"]');
      var btn = form.querySelector('button[type="submit"]');
      var email = input ? input.value.trim() : '';

      if (!EMAIL_RE.test(email)) {
        setStatus(status, 'Enter a valid email address, e.g. you@domain.com', 'error');
        if (input) input.focus();
        return;
      }

      var originalLabel = btn ? btn.textContent : '';
      if (btn) { btn.disabled = true; btn.textContent = 'Subscribing…'; }
      setStatus(status, 'Saving your email…', '');

      try {
        var res = await fetch('/api/newsletter', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email: email, source: block.getAttribute('data-source') || 'site' })
        });
        var data = null;
        try { data = await res.json(); } catch (e) { data = null; }

        if (res.ok && data && data.ok) {
          setStatus(status, data.message || "You're subscribed.", 'success');
          if (input) input.value = '';
          if (btn) { btn.textContent = 'Subscribed'; btn.disabled = true; }
          return;
        }

        setStatus(status, (data && data.error) || 'Subscription failed — please try again.', 'error');
        if (btn) { btn.disabled = false; btn.textContent = originalLabel; }
      } catch (err) {
        setStatus(status, 'Network error — your email was not saved. Please try again.', 'error');
        if (btn) { btn.disabled = false; btn.textContent = originalLabel; }
      }
    });
  }

  function init() {
    document.querySelectorAll('[data-newsletter]').forEach(wire);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();

/* Floating WhatsApp panel. Links already carry the full wa.me URL from the build. */
(function () {
  'use strict';
  var wa = document.querySelector('.wa');
  if (!wa) return;
  var btn = wa.querySelector('.wa__toggle');
  var panel = wa.querySelector('.wa__panel');
  function set(open) {
    panel.hidden = !open;
    btn.setAttribute('aria-expanded', String(open));
    btn.setAttribute('aria-label', open ? 'Close WhatsApp options' : 'Chat with us on WhatsApp');
    if (open) panel.querySelector('a').focus();
  }
  btn.addEventListener('click', function () { set(panel.hidden); });
  document.addEventListener('click', function (e) {
    if (!panel.hidden && !wa.contains(e.target) && !e.target.closest('[data-open-wa]')) set(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !panel.hidden) { set(false); btn.focus(); }
  });
  document.querySelectorAll('[data-open-wa]').forEach(function (el) {
    el.addEventListener('click', function (e) { e.preventDefault(); set(true); });
  });
  function reveal() {
    var past = window.scrollY > window.innerHeight * 0.6;
    var short = document.documentElement.scrollHeight <= window.innerHeight * 1.4;
    wa.classList.toggle('is-shown', past || short || !panel.hidden);
  }
  window.addEventListener('scroll', reveal, { passive: true });
  reveal();
  document.querySelectorAll('a[data-wa]').forEach(function (a) {
    a.target = '_blank';
    a.rel = 'noopener';
  });
})();

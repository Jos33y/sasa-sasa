/* Phones: the drawing register menu. */
(function () {
  'use strict';
  var btn = document.querySelector('.masthead__menu');
  var reg = document.getElementById('register');
  if (!btn || !reg) return;
  var root = document.documentElement;
  function set(open) {
    reg.hidden = !open;
    root.classList.toggle('menu-open', open);
    btn.setAttribute('aria-expanded', String(open));
    btn.textContent = open ? 'Close' : 'Menu';
    if (open) reg.querySelector('a').focus();
  }
  btn.addEventListener('click', function () { set(reg.hidden); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !reg.hidden) { set(false); btn.focus(); }
  });
  window.matchMedia('(min-width: 981px)').addEventListener('change', function (m) { if (m.matches) set(false); });
})();

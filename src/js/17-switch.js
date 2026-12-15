/* One at a time on phones: inside [data-switch], each button[data-show] shows the [data-panel] with that id.
   CSS decides when the switch applies (only where the panels stack); on wide screens every panel shows.
   A link to a panel (#option-...) selects it too, so the hero's glance rows still land on the right option. */
(function () {
  'use strict';
  document.querySelectorAll('[data-switch]').forEach(function (root) {
    var buttons = root.querySelectorAll('[data-show]');
    var panels = root.querySelectorAll('[data-panel]');
    function show(id) {
      var found = false;
      panels.forEach(function (p) { if (p.id === id) found = true; });
      if (!found) return false;
      panels.forEach(function (p) { p.classList.toggle('is-current', p.id === id); });
      buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-show') === id)); });
      return true;
    }
    buttons.forEach(function (b) {
      b.addEventListener('click', function () { show(b.getAttribute('data-show')); });
    });
    function fromHash() { if (location.hash) show(decodeURIComponent(location.hash.slice(1))); }
    window.addEventListener('hashchange', fromHash);
    // Show the panel before the browser jumps to it, so the jump lands on a visible element.
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href^="#"]');
      if (a) show(decodeURIComponent(a.getAttribute('href').slice(1)));
    }, true);
    show(buttons[0].getAttribute('data-show'));
    fromHash();
  });
})();

/* Drawings and .plays groups start paused and play when they scroll into view.
   [data-replay] restarts the nearest .plays group. */
(function () {
  'use strict';
  var targets = document.querySelectorAll('.drawing, .plays');
  function show(el) { el.classList.add('is-visible'); }
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { show(e.target); io.unobserve(e.target); }
      });
    }, { threshold: 0.2 });
    targets.forEach(function (el) { io.observe(el); });
  } else {
    targets.forEach(show);
  }

  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-replay]');
    if (!btn) return;
    var group = document.querySelector(btn.getAttribute('data-replay') || '.plays');
    if (!group) return;
    var fresh = group.cloneNode(true);
    group.replaceWith(fresh);
    fresh.querySelectorAll('.drawing').forEach(show);
    requestAnimationFrame(function () { show(fresh); });
  });
})();

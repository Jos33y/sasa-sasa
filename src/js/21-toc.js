/* "On this page" in a guide: marks the section being read (aria-current), so the list doubles as a progress
   marker. The links work without it; this only adds the highlight. */
(function () {
  'use strict';
  var toc = document.querySelector('[data-toc]');
  if (!toc || !('IntersectionObserver' in window)) return;
  var links = {};
  toc.querySelectorAll('a[href^="#"]').forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
  var sections = Object.keys(links).map(function (id) { return document.getElementById(id); }).filter(Boolean);
  var visible = {};
  function update() {
    var current = null;
    sections.forEach(function (s) { if (!current && visible[s.id]) current = s.id; });
    if (!current) return;
    Object.keys(links).forEach(function (id) {
      if (id === current) links[id].setAttribute('aria-current', 'true'); else links[id].removeAttribute('aria-current');
    });
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { visible[e.target.id] = e.isIntersecting; });
    update();
  }, { rootMargin: '-96px 0px -55% 0px' });
  sections.forEach(function (s) { io.observe(s); });
})();

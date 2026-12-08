/* Home, detail D: where we work.
   Wide and tall screens: pins the section; scrolling the page moves the track one area at a time.
   Everywhere else the track is a native swipe. In both modes the area list shows where you are
   and jumps to an area when clicked. */
(function () {
  'use strict';
  var section = document.querySelector('[data-journey]');
  if (!section) return;
  var sticky = section.querySelector('.journey__sticky');
  var head = section.querySelector('.journey__head');
  var viewport = section.querySelector('.journey__viewport');
  var track = section.querySelector('.journey__track');
  var panels = track.querySelectorAll('.journey__panel');
  var stops = section.querySelectorAll('[data-stop]');
  var pinnable = window.matchMedia('(min-width: 761px) and (min-height: 560px) and (prefers-reduced-motion: no-preference)');
  var distance = 0;
  var ticking = false;

  function pinned() { return section.classList.contains('is-pinned'); }

  function mark(active) {
    stops.forEach(function (s, i) {
      var li = s.parentNode;
      li.classList.toggle('is-active', i === active);
      li.classList.toggle('is-past', i < active);
      s.setAttribute('aria-current', i === active ? 'true' : 'false');
    });
  }

  function layout() {
    var inset = parseFloat(getComputedStyle(document.body).paddingTop) || 0;
    var gaps = parseFloat(getComputedStyle(sticky).rowGap) || 24;
    if (!pinnable.matches) {
      section.classList.remove('is-pinned');
      viewport.setAttribute('tabindex', '0');
      section.style.height = '';
      section.style.removeProperty('--panel-w');
      section.style.removeProperty('--draw-h');
      track.style.transform = '';
      swipeUpdate();
      return;
    }
    section.classList.add('is-pinned');
    viewport.removeAttribute('tabindex');
    var cs = getComputedStyle(viewport);
    var inner = viewport.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    section.style.setProperty('--panel-w', inner + 'px');
    var room = window.innerHeight - inset * 2 - head.offsetHeight - gaps * 3 - 30;
    section.style.setProperty('--draw-h', Math.max(160, room) + 'px');
    distance = Math.max(0, track.scrollWidth - inner);
    section.style.height = (sticky.offsetHeight + distance) + 'px';
    current = -1;
    update();
  }

  function progress() {
    var top = section.getBoundingClientRect().top;
    return distance ? Math.min(1, Math.max(0, -top / distance)) : 0;
  }

  /* The track moves one whole area at a time, never resting half way, so an area's facts
     are never shown beside the neighbouring area's bridge. */
  var current = -1;
  function update() {
    ticking = false;
    if (!pinned()) return;
    var i = Math.min(panels.length - 1, Math.round(progress() * (panels.length - 1)));
    if (i === current) return;
    current = i;
    track.style.transform = 'translate3d(' + (-panels[i].offsetLeft + panels[0].offsetLeft) + 'px,0,0)';
    mark(i);
  }

  function swipeUpdate() {
    if (pinned() || !panels.length) return;
    var w = panels[0].offsetWidth || 1;
    mark(Math.min(panels.length - 1, Math.round(viewport.scrollLeft / w)));
  }

  function go(i) {
    if (pinned()) {
      var target = section.getBoundingClientRect().top + window.scrollY +
        (panels.length > 1 ? (i / (panels.length - 1)) * distance : 0);
      window.scrollTo({ top: target, behavior: 'smooth' });
    } else {
      viewport.scrollTo({ left: panels[i].offsetLeft - panels[0].offsetLeft, behavior: 'smooth' });
    }
  }

  stops.forEach(function (s) {
    s.addEventListener('click', function () { go(parseInt(s.getAttribute('data-stop'), 10)); });
  });
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(update); }
  }, { passive: true });
  viewport.addEventListener('scroll', function () { requestAnimationFrame(swipeUpdate); }, { passive: true });
  window.addEventListener('resize', layout);
  pinnable.addEventListener('change', layout);

  /* Keyboard users: bring a panel into view when focus lands inside it. */
  track.addEventListener('focusin', function (e) {
    if (!pinned()) return;
    var i = Array.prototype.indexOf.call(panels, e.target.closest('.journey__panel'));
    if (i >= 0) go(i);
  });

  mark(0);
  if (document.readyState === 'complete') layout();
  else window.addEventListener('load', layout);
})();

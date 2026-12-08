/* Page turn: the title block counts from the previous sheet number to this one. */
(function () {
  'use strict';
  var el = document.querySelector('[data-sheet-no]');
  var KEY = 'sasa-sheet';
  var prev = null;
  try { prev = sessionStorage.getItem(KEY); } catch (e) { /* storage blocked */ }
  if (!el) { return; }
  var to = parseInt(el.getAttribute('data-sheet-no'), 10);
  try { sessionStorage.setItem(KEY, String(to)); } catch (e) { /* storage blocked */ }
  var from = parseInt(prev, 10);
  if (!from || from === to || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var step = from < to ? 1 : -1;
  var n = from;
  el.textContent = String(n).padStart(2, '0');
  var timer = setInterval(function () {
    n += step;
    el.textContent = String(n).padStart(2, '0');
    if (n === to) clearInterval(timer);
  }, Math.max(40, 360 / Math.abs(to - from)));
})();

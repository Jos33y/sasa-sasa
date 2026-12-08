/* Home, detail C: as each step reaches the middle of the screen, set it as the current step,
   switch the drawing state and mark the months paid so far in the ledger. */
(function () {
  'use strict';
  var story = document.querySelector('[data-story]');
  if (!story || !('IntersectionObserver' in window)) return;
  var steps = story.querySelectorAll('.story__step');
  var months = story.querySelectorAll('.ledger12__grid li');

  function setStep(step) {
    var n = parseInt(step.getAttribute('data-step'), 10);
    var paid = parseInt(step.getAttribute('data-month'), 10);
    story.setAttribute('data-step', String(n));
    steps.forEach(function (s, i) {
      s.classList.toggle('is-current', i === n - 1);
      s.classList.toggle('is-done', i < n - 1);
    });
    months.forEach(function (m, i) { m.classList.toggle('is-paid', i < paid); });
  }

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) setStep(e.target); });
  }, { rootMargin: '-45% 0px -45% 0px' });
  steps.forEach(function (s) { io.observe(s); });
  setStep(steps[0]);
})();

/* Home, detail C: the current step is the last one whose top has passed the middle of the screen.
   Worked out from positions on every scroll (not from crossings), so a fast flick, the End key or
   coming back with the Back button still lands on the right month and the right number of months paid. */
(function () {
  'use strict';
  var story = document.querySelector('[data-story]');
  if (!story) return;
  var steps = story.querySelectorAll('.story__step');
  var months = story.querySelectorAll('.ledger12__grid li');
  var current = 0, queued = false;

  function setStep(n) {
    if (n === current) return;
    current = n;
    var paid = parseInt(steps[n - 1].getAttribute('data-month'), 10);
    story.setAttribute('data-step', String(n));
    steps.forEach(function (s, i) {
      s.classList.toggle('is-current', i === n - 1);
      s.classList.toggle('is-done', i < n - 1);
    });
    months.forEach(function (m, i) { m.classList.toggle('is-paid', i < paid); });
  }

  function update() {
    queued = false;
    var mid = window.innerHeight / 2, n = 1;
    steps.forEach(function (s, i) { if (s.getBoundingClientRect().top < mid) n = i + 1; });
    setStep(n);
  }

  function queue() { if (!queued) { queued = true; requestAnimationFrame(update); } }
  window.addEventListener('scroll', queue, { passive: true });
  window.addEventListener('resize', queue);
  window.addEventListener('pageshow', queue);
  update();
})();

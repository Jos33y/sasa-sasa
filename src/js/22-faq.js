/* The FAQ hub: filter by group, search as you type, and open a question that a link points to.
   Without this script the tools stay hidden and every group shows in full. */
(function () {
  'use strict';
  var tools = document.querySelector('[data-faq-tools]');
  if (!tools) return;
  var search = tools.querySelector('[data-faq-search]');
  var buttons = tools.querySelectorAll('[data-filter]');
  var groups = document.querySelectorAll('[data-faq-group]');
  var empty = document.querySelector('[data-faq-empty]');
  var status = document.querySelector('[data-faq-status]');
  var filter = 'all';
  var timer;
  tools.hidden = false;

  function words(s) { return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }

  function apply(announce) {
    var terms = words(search.value).split(/\s+/).filter(Boolean);
    var shown = 0;
    groups.forEach(function (g) {
      var inGroup = filter === 'all' || g.getAttribute('data-faq-group') === filter;
      var visible = 0;
      g.querySelectorAll('[data-faq-item]').forEach(function (item) {
        var text = words(item.textContent);
        var match = inGroup && terms.every(function (t) { return text.indexOf(t) !== -1; });
        item.hidden = !match;
        if (match) visible++;
        // While searching, open the matches so the answers are visible without another click.
        if (terms.length) item.open = match;
      });
      g.hidden = visible === 0;
      shown += visible;
    });
    empty.hidden = shown !== 0;
    if (announce) status.textContent = shown === 1 ? '1 question shown' : shown + ' questions shown';
  }

  buttons.forEach(function (b) {
    b.addEventListener('click', function () {
      filter = b.getAttribute('data-filter');
      buttons.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      apply(true);
    });
  });
  search.addEventListener('input', function () {
    clearTimeout(timer);
    timer = setTimeout(function () { apply(true); }, 150);
  });

  // A link to one answer (#q-...) or one group (#landlords) shows and opens it.
  function fromHash() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (!id) return;
    var el = document.getElementById(id);
    if (!el) return;
    if (el.hasAttribute('data-faq-item')) {
      search.value = '';
      filter = 'all';
      buttons.forEach(function (x) { x.setAttribute('aria-pressed', String(x.getAttribute('data-filter') === 'all')); });
      apply(false);
      el.open = true;
      el.scrollIntoView({ block: 'start' });
      el.querySelector('summary').focus({ preventScroll: true });
    } else if (el.hasAttribute('data-faq-group')) {
      var b = tools.querySelector('[data-filter="' + id + '"]');
      if (b) b.click();
    }
  }
  window.addEventListener('hashchange', fromHash);
  fromHash();
})();

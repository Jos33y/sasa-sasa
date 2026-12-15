/* Linked highlights: inside [data-link-hover], pointing at a list item with data-for="key" lights every
   element with the same data-for (parts of a drawing) and dims the rest. The lists carry the meaning;
   this only adds emphasis, so nothing depends on it. */
(function () {
  'use strict';
  document.querySelectorAll('[data-link-hover]').forEach(function (root) {
    var linked = root.querySelectorAll('[data-for]');
    function set(key) {
      root.classList.toggle('has-active', !!key);
      linked.forEach(function (el) { el.classList.toggle('is-active', !!key && el.getAttribute('data-for') === key); });
    }
    root.querySelectorAll('li[data-for]').forEach(function (item) {
      item.addEventListener('pointerenter', function () { set(item.getAttribute('data-for')); });
      item.addEventListener('pointerleave', function () { set(''); });
    });
  });
})();

(function () {
  'use strict';
  var y = document.querySelector('[data-year]');
  if (y) y.textContent = new Date().getFullYear();
})();

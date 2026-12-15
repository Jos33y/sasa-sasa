/* SASA Properties: /status/ daily chart. One series (visitors per day) as thin bars with rounded tops,
   a recessive grid, and a tooltip on hover or tap. The numbers are also in a table for screen readers. */
(function () {
  'use strict';
  var box = document.querySelector('[data-chart]');
  var src = document.getElementById('st-data');
  if (!box || !src) return;
  var data = JSON.parse(src.textContent);
  var NS = 'http://www.w3.org/2000/svg';
  var tip = document.createElement('div');
  tip.className = 'st-tip';
  tip.hidden = true;
  box.appendChild(tip);

  function el(name, attrs, parent) {
    var n = document.createElementNS(NS, name);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  // The top of the scale: four steps of 1, 2, 2.5 or 5 times a power of ten, with a little room above the tallest bar,
  // so the gridlines (0, half, top) always land on round numbers.
  function nice(max) {
    var raw = Math.max(max * 1.1, 4) / 4;
    var pow = Math.pow(10, Math.floor(Math.log10(raw)));
    var step = [1, 2, 2.5, 5, 10].map(function (m) { return m * pow; }).filter(function (s) { return s >= raw; })[0];
    return step * 4;
  }

  var svg, bars = [];
  function draw() {
    if (svg) svg.remove();
    bars = [];
    var w = box.clientWidth, h = box.clientHeight, left = 36, bottom = 26, top = 6;
    var max = nice(Math.max.apply(null, data.map(function (d) { return d.v; })));
    var plotW = w - left, plotH = h - bottom - top;
    var slot = plotW / data.length;
    var gap = Math.min(2 + slot * 0.25, 10);
    var bw = Math.max(2, slot - gap);
    svg = el('svg', { viewBox: '0 0 ' + w + ' ' + h, preserveAspectRatio: 'none' });
    box.insertBefore(svg, tip);
    [0, 0.5, 1].forEach(function (f) {
      var y = top + plotH - plotH * f;
      el('line', { x1: left, x2: w, y1: y, y2: y, 'class': 'grid' }, svg);
      var t = el('text', { x: left - 8, y: y + 4, 'text-anchor': 'end', 'class': 'axis' }, svg);
      t.textContent = Math.round(max * f).toLocaleString('en-GB');
    });
    var marks = [0, Math.floor((data.length - 1) / 2), data.length - 1];
    marks.forEach(function (i, n) {
      var t = el('text', { x: left + slot * i + slot / 2, y: h - 6, 'class': 'axis',
        'text-anchor': n === 0 ? 'start' : n === 2 ? 'end' : 'middle' }, svg);
      t.textContent = data[i].label.replace(/^\w+ /, '');
    });
    data.forEach(function (d, i) {
      var x = left + slot * i + gap / 2;
      var bh = d.v > 0 ? Math.max(2, plotH * d.v / max) : 0;
      var y = top + plotH - bh;
      var r = Math.min(4, bw / 2, bh);
      var path = bh > 0
        ? 'M' + x + ',' + (top + plotH) + 'V' + (y + r) + 'Q' + x + ',' + y + ' ' + (x + r) + ',' + y +
          'H' + (x + bw - r) + 'Q' + (x + bw) + ',' + y + ' ' + (x + bw) + ',' + (y + r) + 'V' + (top + plotH) + 'Z'
        : '';
      var bar = el('path', { d: path, 'class': 'bar' }, svg);
      var hit = el('rect', { x: left + slot * i, y: top, width: slot, height: plotH, 'class': 'hit' }, svg);
      bars.push(bar);
      function show() {
        bars.forEach(function (b) { b.classList.remove('is-on'); });
        bar.classList.add('is-on');
        tip.innerHTML = '<b>' + d.label + '</b><span>Visitors <strong>' + d.v.toLocaleString('en-GB') + '</strong></span>' +
          '<span>Page views <strong>' + d.p.toLocaleString('en-GB') + '</strong></span>' +
          '<span>Enquiries <strong>' + d.q.toLocaleString('en-GB') + '</strong></span>';
        tip.hidden = false;
        var cx = left + slot * i + slot / 2;
        tip.style.left = Math.min(Math.max(cx, 90), w - 90) + 'px';
        tip.style.top = Math.max(y - 8, 0) + 'px';
      }
      hit.addEventListener('mouseenter', show);
      hit.addEventListener('click', show);
    });
    svg.addEventListener('mouseleave', function () {
      tip.hidden = true;
      bars.forEach(function (b) { b.classList.remove('is-on'); });
    });
  }
  draw();
  var t;
  window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(draw, 120); });
})();

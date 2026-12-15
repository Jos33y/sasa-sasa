/* Multi-step forms (tools/sasa/forms.py renders them from data/forms.json).
   The schema inside each form ([data-schema]) is the same one send.php checks against, so labels, order,
   options and limits are never written twice. Without this script every step shows and the form posts normally.

   Flow: one step at a time, each checked before moving on; the last step shows every answer with Edit links
   and the two confirmations; Send posts JSON to send.php. If sending fails (offline, server error, too many
   tries) the request is not lost: the visitor can send it by WhatsApp or email with everything filled in.
   A draft is kept for this browser tab only (sessionStorage), never the confirmations. */
(function () {
  'use strict';

  var EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  var TEL = /^[0-9+()\s.-]{6,40}$/;

  function each(list, fn) { Array.prototype.forEach.call(list, fn); }

  function init(form) {
    var schema = JSON.parse(form.querySelector('[data-schema]').textContent);
    var steps = form.querySelectorAll('[data-step]');
    var dots = form.querySelectorAll('[data-step-dot]');
    var errorBox = form.querySelector('[data-error]');
    var status = form.querySelector('[data-status]');
    var nav = form.querySelector('[data-nav]');
    var back = form.querySelector('[data-back]');
    var next = form.querySelector('[data-next]');
    var done = form.querySelector('[data-done]');
    var review = form.querySelector('[data-review]');
    var STORE = 'sasa-form-' + schema.form;
    var opened = Date.now();
    var current = 0;
    var busy = false;

    // Every question, in order, with the step it belongs to. The confirmations belong to the last step.
    var fields = [];
    schema.steps.forEach(function (s, i) { s.fields.forEach(function (f) { f.step = i; fields.push(f); }); });
    var lastStep = steps.length - 1;
    schema.confirm.forEach(function (c) { fields.push({ name: c.name, type: 'confirm', required: true, error: c.error, step: lastStep }); });

    function control(name) { return form.elements[name]; }

    function value(name) {
      var el = control(name);
      if (!el) return '';
      if (el.length !== undefined && el[0] && el[0].type === 'radio') {
        var v = '';
        each(el, function (r) { if (r.checked) v = r.value; });
        return v;
      }
      if (el.type === 'checkbox') return el.checked ? 'Yes' : '';
      return String(el.value).trim();
    }

    function isStudent() { return value('work') === 'Student'; }
    // optional_when in data/forms.json: a required field stops being required while another answer has one of the listed values.
    function optionalNow(f) {
      var o = f.optional_when;
      return !!o && Object.keys(o).some(function (k) { return o[k].indexOf(value(k)) !== -1; });
    }
    function needed(f) { return !!f.required && !optionalNow(f); }
    function labelOf(f) { return (isStudent() && f.student_label) || f.label; }
    function shown(f, v) { return f.summary ? f.summary.replace('{value}', v) : v; }

    function syncLabels() {
      each(form.querySelectorAll('[data-label]'), function (s) {
        s.textContent = isStudent() ? s.getAttribute('data-label-student') : s.getAttribute('data-label');
      });
      fields.forEach(function (f) {
        if (!f.optional_when) return;
        var wrap = form.querySelector('[data-field="' + f.name + '"]');
        if (!wrap) return;
        var note = wrap.querySelector('[data-optional-note]');
        if (note) note.hidden = needed(f);
        each(wrap.querySelectorAll('input, select, textarea'), function (el) { el.required = needed(f); });
        if (!needed(f) && !value(f.name)) mark(f, '');
      });
    }

    // ---- checking --------------------------------------------------------------
    function problem(f) {
      var v = value(f.name);
      if (!v) return needed(f) ? f.error : '';
      if (f.type === 'email' && !EMAIL.test(v)) return f.error;
      if (f.type === 'tel' && !TEL.test(v)) return f.error;
      if (f.type === 'number') {
        var n = Number(v);
        if (!isFinite(n) || n < f.min || n > f.max || Math.floor(n) !== n) return f.error;
      }
      if (f.max && f.type !== 'number' && v.length > f.max) return f.error;
      return '';
    }

    function mark(f, message) {
      var wrap = form.querySelector('[data-field="' + f.name + '"]');
      if (!wrap) return;
      var err = wrap.querySelector('.field__error');
      wrap.classList.toggle('is-invalid', !!message);
      if (err) { err.hidden = !message; if (message) err.textContent = message; }
      each(wrap.querySelectorAll('input, select, textarea'), function (el) {
        if (message) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid');
      });
    }

    function focusField(name) {
      var el = control(name);
      if (el && el.length !== undefined && el[0] && el[0].type === 'radio') el = el[0];
      if (el && el.focus) el.focus();
    }

    function checkStep(i) {
      var bad = [];
      fields.forEach(function (f) {
        if (f.step !== i) return;
        var m = problem(f);
        mark(f, m);
        if (m) bad.push(f);
      });
      if (bad.length) {
        errorBox.textContent = bad.length === 1 ? bad[0].error : 'Please check the ' + bad.length + ' answers marked below.';
        focusField(bad[0].name);
        return false;
      }
      errorBox.textContent = '';
      return true;
    }

    // ---- the answers -----------------------------------------------------------
    function answers() {
      var out = { form: schema.form, website: value('website'), elapsed: String(Date.now() - opened) };
      fields.forEach(function (f) { out[f.name] = value(f.name); });
      return out;
    }

    function esc(s) {
      return String(s).replace(/[&<>"']/g, function (c) {
        return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
      });
    }

    function buildReview() {
      var html = '';
      schema.steps.forEach(function (s, i) {
        var rows = '';
        s.fields.forEach(function (f) {
          var v = value(f.name);
          if (v) rows += '<div class="review__row"><dt>' + esc(labelOf(f)) + '</dt><dd>' + esc(shown(f, v)) + '</dd></div>';
        });
        html += '<div class="review__block"><div class="review__head"><h4 class="review__title">' + esc(s.title) + '</h4>' +
          '<button type="button" class="review__edit" data-goto="' + i + '">Edit<span class="visually-hidden"> ' +
          esc(s.title.toLowerCase()) + '</span></button></div><dl>' + rows + '</dl></div>';
      });
      review.innerHTML = html;
    }

    function messageText() {
      var lines = [schema.heading, 'Sent from ' + location.host + location.pathname, ''];
      schema.steps.forEach(function (s) {
        lines.push(s.title.toUpperCase());
        s.fields.forEach(function (f) {
          var v = value(f.name);
          if (v) lines.push(labelOf(f) + ': ' + shown(f, v));
        });
        lines.push('');
      });
      schema.confirm.forEach(function (c) { lines.push('Confirmed: ' + c.label); });
      return lines.join('\n');
    }

    function subject() {
      return schema.subject.replace(/\{(\w+)\}/g, function (_, k) { return value(k); });
    }

    // ---- draft for this tab ----------------------------------------------------
    function save() {
      try {
        var d = {};
        fields.forEach(function (f) { if (f.type !== 'confirm') d[f.name] = value(f.name); });
        sessionStorage.setItem(STORE, JSON.stringify(d));
      } catch (e) { /* storage unavailable: the form still works */ }
    }
    function restore() {
      try {
        var d = JSON.parse(sessionStorage.getItem(STORE) || '{}');
        fields.forEach(function (f) {
          var v = d[f.name], el = control(f.name);
          if (!v || !el || f.type === 'confirm') return;
          if (f.type === 'choice') each(el, function (r) { r.checked = r.value === v; });
          else el.value = v;
        });
      } catch (e) { /* ignore a broken draft */ }
    }
    function forget() { try { sessionStorage.removeItem(STORE); } catch (e) { /* ignore */ } }

    // ---- moving between steps ---------------------------------------------------
    function show(i, focus) {
      each(steps, function (s, n) { s.hidden = n !== i; });
      each(dots, function (d, n) {
        d.classList.toggle('is-done', n < i);
        if (n === i) d.setAttribute('aria-current', 'step'); else d.removeAttribute('aria-current');
      });
      back.hidden = i === 0;
      next.textContent = i === lastStep ? 'Send request' : 'Continue';
      if (i === lastStep) buildReview();
      errorBox.textContent = '';
      status.textContent = 'Step ' + (i + 1) + ' of ' + steps.length + ': ' + steps[i].querySelector('legend').textContent;
      current = i;
      if (focus) {
        var top = form.getBoundingClientRect().top + window.scrollY - 96;
        if (window.scrollY > top) window.scrollTo({ top: top, behavior: 'smooth' });
        steps[i].querySelector('legend').focus({ preventScroll: true });
      }
    }

    function finish(sent) {
      each(steps, function (s) { s.hidden = true; });
      nav.hidden = true;
      errorBox.textContent = '';
      form.classList.add('is-finished');
      each(dots, function (d) { d.classList.add('is-done'); d.removeAttribute('aria-current'); });
      done.hidden = false;
      done.querySelector('[data-sent]').hidden = !sent;
      done.querySelector('[data-fallback]').hidden = sent;
      if (sent) {
        forget();
        document.dispatchEvent(new CustomEvent('sasa:sent'));
      } else {
        var text = messageText();
        var wa = done.querySelector('[data-send-wa]');
        wa.href = 'https://wa.me/' + form.getAttribute('data-wa') + '?text=' + encodeURIComponent(text);
        wa.target = '_blank';
        wa.rel = 'noopener';
        done.querySelector('[data-send-email]').href = 'mailto:' + form.getAttribute('data-email') +
          '?subject=' + encodeURIComponent(subject()) + '&body=' + encodeURIComponent(text);
      }
      done.focus();
    }

    function send() {
      if (busy) return;
      busy = true;
      next.disabled = true;
      next.textContent = 'Sending';
      form.setAttribute('aria-busy', 'true');
      fetch(form.getAttribute('action'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify(answers())
      }).then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (body) {
          if (!r.ok || !body.ok) { body.status = r.status; throw body; }
        });
      }).then(function () {
        finish(true);
      }).catch(function (err) {
        busy = false;
        next.disabled = false;
        form.removeAttribute('aria-busy');
        // The server disagreed with an answer: take the visitor straight to it.
        var f = err && err.error === 'invalid' && fields.filter(function (x) { return x.name === err.field; })[0];
        if (f) {
          show(f.step, false);
          mark(f, err.message || f.error);
          errorBox.textContent = err.message || f.error;
          focusField(f.name);
          return;
        }
        finish(false);
      });
    }

    // ---- events ---------------------------------------------------------------------
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (busy || !checkStep(current)) return;
      save();
      if (current < lastStep) show(current + 1, true);
      else send();
    });
    back.addEventListener('click', function () { if (current > 0) show(current - 1, true); });
    form.addEventListener('click', function (e) {
      var g = e.target.closest('[data-goto]');
      if (g) show(parseInt(g.getAttribute('data-goto'), 10), true);
    });
    function changed(e) {
      var wrap = e.target.closest('[data-field]');
      if (wrap && wrap.classList.contains('is-invalid')) {
        var f = fields.filter(function (x) { return x.name === wrap.getAttribute('data-field'); })[0];
        if (f && !problem(f)) mark(f, '');
        if (!steps[current].querySelector('.is-invalid')) errorBox.textContent = '';
      }
      if (e.target.name === 'work') syncLabels();
      save();
    }
    form.addEventListener('input', changed);
    form.addEventListener('change', changed);

    form.classList.add('is-stepped');
    restore();
    syncLabels();
    show(0, false);
  }

  each(document.querySelectorAll('form[data-form]'), init);
})();

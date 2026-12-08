/* SASA Properties. Accommodation request form (multi-step).
 *
 * Sending: if the form has data-endpoint="/send.php" (or any URL), the request is
 * POSTed there as JSON and a thank-you screen shows. While data-endpoint is empty,
 * the visitor sends the finished request by email or WhatsApp with one tap.
 */
(function () {
  'use strict';
  var form = document.getElementById('apply-form');
  if (!form) return;

  var steps = Array.prototype.slice.call(form.querySelectorAll('.apply-step'));
  var dots = document.querySelectorAll('[data-step-dot]');
  var bar = document.querySelector('.stepper-bar span');
  var btnNext = form.querySelector('[data-next]');
  var btnBack = form.querySelector('[data-back]');
  var errorBox = form.querySelector('.form-error');
  var review = form.querySelector('[data-review]');
  var done = form.querySelector('[data-done]');
  var nav = form.querySelector('.apply-nav');
  var endpoint = (form.getAttribute('data-endpoint') || '').trim();
  var STORE = 'sasa-apply-draft';
  var current = 0;

  var LABELS = {
    area: 'Area', type: 'Looking for', move: 'Moving', budget: 'Monthly budget', upfront: 'Can pay 2 months upfront',
    name: 'Full name', email: 'Email', phone: 'Phone', work: 'Work status', occupation: 'Occupation or course',
    employer: 'Employer or university', gender: 'Gender', household: 'Living with me', landlord: 'Current landlord',
    guarantor: 'Guarantor', emergency: 'Emergency contact'
  };
  var STEP_FIELDS = [
    ['area', 'type', 'move', 'budget', 'upfront'],
    ['name', 'email', 'phone', 'work', 'occupation', 'employer', 'gender'],
    ['household', 'landlord', 'guarantor', 'emergency']
  ];
  var STEP_TITLES = ['Your search', 'About you', 'Household and references'];

  function data() {
    var fd = new FormData(form);
    var out = {};
    fd.forEach(function (v, k) { out[k] = String(v).trim(); });
    if (out.budget) out.budgetText = '£' + out.budget + ' per month';
    return out;
  }

  /* Draft kept for this browser tab only, so a refresh does not lose progress */
  function saveDraft() {
    try {
      var d = data();
      delete d.documents; delete d.declaration;
      sessionStorage.setItem(STORE, JSON.stringify(d));
    } catch (e) { /* storage unavailable */ }
  }
  function loadDraft() {
    try {
      var d = JSON.parse(sessionStorage.getItem(STORE) || '{}');
      Object.keys(d).forEach(function (k) {
        var els = form.elements[k];
        if (!els || k === 'budgetText') return;
        if (els.length && els[0] && els[0].type === 'radio') {
          Array.prototype.forEach.call(els, function (r) { r.checked = r.value === d[k]; });
        } else if (els.type !== 'checkbox') {
          els.value = d[k];
        }
      });
    } catch (e) { /* ignore */ }
  }

  /* Student wording for the job fields */
  function syncWorkLabels() {
    var student = (form.elements.work && form.elements.work.value) === 'Student';
    form.querySelectorAll('[data-label-default]').forEach(function (lab) {
      var text = student ? lab.getAttribute('data-label-student') : lab.getAttribute('data-label-default');
      lab.firstChild.nodeValue = text + ' ';
    });
  }

  function fieldsIn(step) {
    return Array.prototype.slice.call(step.querySelectorAll('input, select, textarea'));
  }

  function validate(step) {
    var firstBad = null;
    var seenRadio = {};
    fieldsIn(step).forEach(function (el) {
      var bad = false;
      if (el.type === 'radio') {
        if (seenRadio[el.name]) return;
        seenRadio[el.name] = true;
        var group = form.querySelectorAll('input[name="' + el.name + '"]');
        var required = Array.prototype.some.call(group, function (r) { return r.required; });
        var checked = Array.prototype.some.call(group, function (r) { return r.checked; });
        bad = required && !checked;
        var wrap = el.closest('.field');
        if (wrap) wrap.classList.toggle('is-invalid', bad);
      } else {
        bad = !el.checkValidity();
        el.setAttribute('aria-invalid', bad ? 'true' : 'false');
        var f = el.closest('.field, .check');
        if (f) f.classList.toggle('is-invalid', bad);
      }
      if (bad && !firstBad) firstBad = el;
    });
    if (firstBad) {
      var msg = 'Please complete the highlighted fields.';
      if (firstBad.type === 'email' && firstBad.value) msg = 'Please check the email address.';
      if (firstBad.name === 'budget' && firstBad.value) msg = 'Please enter your monthly budget in pounds, for example 550.';
      if (firstBad.type === 'checkbox') msg = 'Please tick both boxes to confirm.';
      errorBox.textContent = msg;
      firstBad.focus({ preventScroll: false });
      return false;
    }
    errorBox.textContent = '';
    return true;
  }

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function buildReview() {
    var d = data();
    var html = '';
    STEP_FIELDS.forEach(function (keys, i) {
      html += '<div class="review-block"><div class="review-head"><h4>' + STEP_TITLES[i] + '</h4>' +
        '<button type="button" class="review-edit" data-goto="' + i + '">Edit</button></div><dl>';
      keys.forEach(function (k) {
        var v = k === 'budget' ? d.budgetText : d[k];
        if (!v) return;
        html += '<div><dt>' + LABELS[k] + '</dt><dd>' + esc(v) + '</dd></div>';
      });
      html += '</dl></div>';
    });
    review.innerHTML = html;
  }

  function show(i, focus) {
    steps.forEach(function (s, n) {
      var on = n === i;
      s.hidden = !on;
      s.classList.toggle('is-active', on);
    });
    dots.forEach(function (d, n) {
      d.classList.toggle('is-current', n === i);
      d.classList.toggle('is-done', n < i);
    });
    bar.style.width = ((i) / (steps.length - 1)) * 100 + '%';
    btnBack.hidden = i === 0;
    btnNext.innerHTML = i === steps.length - 1
      ? 'Finish request <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>'
      : 'Continue <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
    if (i === steps.length - 1) buildReview();
    current = i;
    errorBox.textContent = '';
    if (focus) {
      var legend = steps[i].querySelector('legend');
      var card = document.querySelector('.apply-card');
      var top = card.getBoundingClientRect().top + window.scrollY - 100;
      if (window.scrollY > top) window.scrollTo({ top: top, behavior: 'smooth' });
      if (legend) legend.focus({ preventScroll: true });
    }
  }

  function messageText() {
    var d = data();
    var lines = ['ACCOMMODATION REQUEST', 'Sent from bosasaglobal.com', ''];
    STEP_FIELDS.forEach(function (keys, i) {
      lines.push(STEP_TITLES[i].toUpperCase());
      keys.forEach(function (k) {
        var v = k === 'budget' ? d.budgetText : d[k];
        if (v) lines.push(LABELS[k] + ': ' + v);
      });
      lines.push('');
    });
    lines.push('Documents: I understand I need to email my documents to admin@bosasaglobal.com.');
    lines.push('Declaration: I confirm the information is accurate and authorise SASA Properties to contact my references and carry out suitability checks.');
    return lines.join('\n');
  }

  function finish() {
    var d = data();
    steps.forEach(function (s) { s.hidden = true; });
    nav.hidden = true;
    document.querySelector('.stepper').classList.add('is-complete');
    dots.forEach(function (dot) { dot.classList.add('is-done'); dot.classList.remove('is-current'); });
    bar.style.width = '100%';
    done.hidden = false;

    var email = form.getAttribute('data-email');
    var wa = form.getAttribute('data-whatsapp');
    var text = messageText();
    var subject = 'Accommodation request: ' + (d.name || '') + ', ' + (d.area || '');
    var emailLink = done.querySelector('[data-send="email"]');
    var waLink = done.querySelector('[data-send="whatsapp"]');
    emailLink.href = 'mailto:' + email + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(text);
    waLink.href = 'https://wa.me/' + wa + '?text=' + encodeURIComponent(text);
    waLink.target = '_blank';
    waLink.rel = 'noopener';
    [emailLink, waLink].forEach(function (a) {
      a.addEventListener('click', function () {
        done.querySelector('[data-send-note]').textContent = 'Once you have pressed send in your email or WhatsApp app, your request is with us. Thank you.';
        try { sessionStorage.removeItem(STORE); } catch (e) { /* ignore */ }
      });
    });
    done.focus();
  }

  function submitToEndpoint() {
    btnNext.disabled = true;
    btnNext.textContent = 'Sending...';
    var payload = data();
    payload.message = messageText();
    fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    }).then(function (r) {
      if (!r.ok) throw new Error('send failed');
      steps.forEach(function (s) { s.hidden = true; });
      nav.hidden = true;
      done.hidden = false;
      done.querySelector('h3').textContent = 'Request sent. Thank you.';
      done.querySelector('[data-done-text]').textContent = 'We have your details and will be in touch with available rooms and properties. Please email your documents to admin@bosasaglobal.com.';
      done.querySelector('[data-send-choices]').hidden = true;
      done.querySelector('[data-send-note]').hidden = true;
      try { sessionStorage.removeItem(STORE); } catch (e) { /* ignore */ }
      done.focus();
    }).catch(function () {
      btnNext.disabled = false;
      show(current);
      finish(); /* fall back to email or WhatsApp */
    });
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!validate(steps[current])) return;
    saveDraft();
    if (current < steps.length - 1) {
      show(current + 1, true);
    } else if (endpoint) {
      submitToEndpoint();
    } else {
      finish();
    }
  });

  btnBack.addEventListener('click', function () {
    if (current > 0) show(current - 1, true);
  });

  form.addEventListener('click', function (e) {
    var g = e.target.closest('[data-goto]');
    if (g) show(parseInt(g.getAttribute('data-goto'), 10), true);
  });

  form.addEventListener('input', function (e) {
    var f = e.target.closest('.field, .check');
    if (f && f.classList.contains('is-invalid')) {
      f.classList.remove('is-invalid');
      e.target.removeAttribute('aria-invalid');
    }
    if (e.target.name === 'work') syncWorkLabels();
    if (!steps[current].querySelector('.is-invalid')) errorBox.textContent = '';
    saveDraft();
  });
  form.addEventListener('change', function (e) {
    if (e.target.type === 'radio') {
      var f = e.target.closest('.field');
      if (f) f.classList.remove('is-invalid');
      if (e.target.name === 'work') syncWorkLabels();
      if (!steps[current].querySelector('.is-invalid')) errorBox.textContent = '';
      saveDraft();
    }
  });

  loadDraft();
  syncWorkLabels();
  show(0, false);
})();

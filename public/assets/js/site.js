/* SASA Properties. Site behaviour. No dependencies. */
(function () {
  'use strict';
  var doc = document.documentElement;
  doc.classList.remove('no-js');

  var WA = {
    uk: '447523624880',
    ng: '2348060587514'
  };
  function waLink(team, text) {
    return 'https://wa.me/' + WA[team] + '?text=' + encodeURIComponent(text);
  }

  /* Header shadow on scroll */
  var header = document.querySelector('.site-header');
  function onScroll() {
    if (header) header.classList.toggle('is-scrolled', window.scrollY > 8);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* Mobile menu */
  var toggle = document.querySelector('.menu-toggle');
  var nav = document.getElementById('site-nav');
  function setMenu(open) {
    doc.classList.toggle('menu-open', open);
    if (toggle) {
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    }
  }
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      setMenu(!doc.classList.contains('menu-open'));
    });
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) setMenu(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && doc.classList.contains('menu-open')) {
        setMenu(false);
        toggle.focus();
      }
    });
    window.matchMedia('(min-width: 901px)').addEventListener('change', function (m) {
      if (m.matches) setMenu(false);
    });
  }

  /* Scroll reveal */
  var revealEls = document.querySelectorAll('.reveal, .reveal-stagger');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('is-visible'); });
  }

  /* WhatsApp links with a prefilled message: <a data-wa="uk" data-wa-text="..."> */
  document.querySelectorAll('[data-wa]').forEach(function (a) {
    var team = a.getAttribute('data-wa');
    var text = a.getAttribute('data-wa-text') || 'Hello SASA Properties, I found you on your website and I would like to ask about your services.';
    a.href = waLink(team, text);
    a.target = '_blank';
    a.rel = 'noopener';
  });

  /* Floating WhatsApp panel */
  var wa = document.querySelector('.wa');
  if (wa) {
    var waBtn = wa.querySelector('.wa-toggle');
    var waPanel = wa.querySelector('.wa-panel');
    function setWa(open) {
      wa.classList.toggle('is-open', open);
      waBtn.setAttribute('aria-expanded', String(open));
      waBtn.setAttribute('aria-label', open ? 'Close WhatsApp options' : 'Chat with us on WhatsApp');
      if (open) {
        var first = waPanel.querySelector('a');
        if (first) first.focus();
      }
    }
    waBtn.addEventListener('click', function () { setWa(!wa.classList.contains('is-open')); });
    document.addEventListener('click', function (e) {
      if (wa.classList.contains('is-open') && !wa.contains(e.target) && !e.target.closest('[data-open-wa]')) setWa(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && wa.classList.contains('is-open')) { setWa(false); waBtn.focus(); }
    });
    document.querySelectorAll('[data-open-wa]').forEach(function (b) {
      b.addEventListener('click', function (e) { e.preventDefault(); setWa(true); });
    });
  }

  /* Enquiry form: builds a WhatsApp message for the right team */
  var form = document.getElementById('enquiry');
  if (form) {
    var err = form.querySelector('.form-error');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var data = new FormData(form);
      var name = (data.get('name') || '').toString().trim();
      var who = (data.get('who') || '').toString();
      var location = (data.get('location') || '').toString().trim();
      var message = (data.get('message') || '').toString().trim();
      if (!name || !who || !message) {
        err.textContent = 'Please add your name, who you are and a short message.';
        var firstEmpty = !name ? form.elements.name : !who ? form.elements.who : form.elements.message;
        firstEmpty.focus();
        return;
      }
      err.textContent = '';
      var team = who === 'Property owner in Nigeria' ? 'ng' : 'uk';
      var lines = [
        'Hello SASA Properties,',
        '',
        'Name: ' + name,
        'I am a: ' + who
      ];
      if (location) lines.push('Location: ' + location);
      lines.push('', message);
      window.open(waLink(team, lines.join('\n')), '_blank', 'noopener');
    });
  }

  /* Footer year */
  var y = document.querySelector('[data-year]');
  if (y) y.textContent = new Date().getFullYear();
})();

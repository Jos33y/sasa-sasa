/* Visit counts for /status/ (public/track.php). No cookies and nothing stored in the browser: one small
   message per page view, and one per tap on an enquiry button or sent request. Not-found pages count as /404. */
(function () {
  'use strict';
  // Not counted on a local preview (python -m http.server cannot take the POST).
  if (!navigator.sendBeacon || !window.JSON || /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname)) return;
  var noindex = document.querySelector('meta[name="robots"][content*="noindex"]');
  var path = noindex ? '/404' : location.pathname.toLowerCase();

  function send(data) {
    data.p = path;
    try { navigator.sendBeacon('/track.php', JSON.stringify(data)); } catch (e) { /* counting never gets in the way */ }
  }

  var utm = (location.search.match(/[?&]utm_source=([^&#]+)/) || [])[1] || '';
  var tz = '';
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) { /* older browsers */ }
  send({ k: 'v', r: document.referrer, s: decodeURIComponent(utm).slice(0, 40), tz: tz, w: window.innerWidth });

  function kind(a) {
    var href = a.getAttribute('href') || '';
    var ng = a.getAttribute('data-wa') === 'ng' || href.indexOf('234') !== -1;
    if (href.indexOf('https://wa.me/') === 0) return ng ? 'wa_ng' : 'wa_uk';
    if (href.indexOf('tel:') === 0) return ng ? 'call_ng' : 'call_uk';
    if (href.indexOf('mailto:') === 0) return 'email';
    if (href.indexOf('calendly.com') !== -1) return 'consult';
    if (href.indexOf('t.me/') !== -1) return 'hub';
    if (href.indexOf('instagram.com') !== -1) return 'instagram';
    return '';
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    var k = a && kind(a);
    if (k) send({ k: 'e', e: k });
  }, true);
  document.addEventListener('sasa:sent', function () { send({ k: 'e', e: 'request' }); });
})();

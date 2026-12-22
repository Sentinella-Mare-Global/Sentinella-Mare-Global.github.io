// Cookie consent. Load with a plain <script src> right after the banner markup.
(function () {
  var KEY = 'sm_cookie_consent';
  var GA_ID = 'G-6FPWJM34X1';
  var gaLoaded = false;

  // Consent Mode "basic": gtag.js is injected only once consent is granted, so
  // no request reaches Google — and no IP is disclosed — until the user opts in.
  function loadGA() {
    if (gaLoaded) return;
    gaLoaded = true;
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(s);
    gtag('js', new Date());
    gtag('config', GA_ID);
  }

  // Withdrawal must be as easy as consent: drop the _ga cookies on refusal.
  function clearGaCookies() {
    document.cookie.split(';').forEach(function (c) {
      var n = c.split('=')[0].trim();
      if (n.indexOf('_ga') !== 0) return;
      var h = location.hostname;
      ['', '; domain=' + h, '; domain=.' + h].forEach(function (d) {
        document.cookie = n + '=; Max-Age=0; path=/' + d;
      });
    });
  }

  function apply(granted) {
    if (typeof gtag === 'function') {
      gtag('consent', 'update', {
        analytics_storage: granted ? 'granted' : 'denied',
        ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied'
      });
    }
    if (granted) loadGA(); else clearGaCookies();
  }

  var banner = document.getElementById('sm-cookie-banner');
  var prefs  = document.getElementById('sm-cookie-prefs');
  var manage = document.getElementById('sm-cookie-manage');
  var toggle = document.getElementById('sm-pref-analytics');

  function read() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function openPrefs(open) {
    prefs.hidden = !open;
    manage.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open) toggle.focus();
  }
  function save(granted) {
    try { localStorage.setItem(KEY, granted ? 'granted' : 'denied'); } catch (e) {}
    apply(granted);
    openPrefs(false);
    banner.style.display = 'none';
  }

  var stored = read();
  if (stored === 'granted') { toggle.checked = true; apply(true); }
  else if (stored === 'denied') { apply(false); }
  else { banner.style.display = 'block'; }

  manage.addEventListener('click', function () { openPrefs(prefs.hidden); });
  document.getElementById('sm-cookie-accept').addEventListener('click', function () { toggle.checked = true; save(true); });
  document.getElementById('sm-cookie-reject').addEventListener('click', function () { toggle.checked = false; save(false); });
  document.getElementById('sm-cookie-save').addEventListener('click', function () { save(toggle.checked); });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !prefs.hidden) { openPrefs(false); manage.focus(); }
  });

  window.smOpenCookieSettings = function () {
    toggle.checked = (read() === 'granted');
    banner.style.display = 'block';
    openPrefs(true);
  };
})();

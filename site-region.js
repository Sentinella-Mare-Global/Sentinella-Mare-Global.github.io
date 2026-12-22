/* EU / US region switcher. Chooses which set of legal documents the footer and cookie banner point to.
   Stored in the browser only (localStorage key "smRegion"); never sent anywhere. */
(function () {
  var d = document.documentElement, K = 'smRegion';
  function pick() {
    var v = null;
    try { v = localStorage.getItem(K); } catch (e) {}
    if (v === 'eu' || v === 'us') return v;
    try { if (/^America\//.test(Intl.DateTimeFormat().resolvedOptions().timeZone)) return 'us'; } catch (e) {}
    return 'eu';
  }
  function paint(r) {
    d.setAttribute('data-region', r);
    var b = document.querySelectorAll('.region-switch button');
    for (var i = 0; i < b.length; i++) b[i].setAttribute('aria-pressed', b[i].getAttribute('data-region') === r ? 'true' : 'false');
  }
  paint(pick());
  document.addEventListener('DOMContentLoaded', function () {
    paint(d.getAttribute('data-region'));
    var sw = document.querySelectorAll('.region-switch button');
    for (var i = 0; i < sw.length; i++) sw[i].addEventListener('click', function () {
      var r = this.getAttribute('data-region');
      try { localStorage.setItem(K, r); } catch (e) {}
      paint(r);
    });
  });
})();

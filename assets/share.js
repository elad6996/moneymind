/* MONEY MIND – "שיתוף": the briefing's own permanent link, ready for WhatsApp (his request, 25.12.2026) */
(function () {
  var btn = document.querySelector('.mm-share');
  if (!btn) return;
  function link() {
    var c = document.querySelector('link[rel="canonical"]');
    var u = c && c.href ? c.href : location.href.split('#')[0];
    /* WhatsApp keeps the first card it built for an address: the version makes every new publish a new card */
    var g = document.querySelector('meta[property="og:image"]'), m = g && /[?&]v=(\d+)/.exec(g.content || '');
    return m && u.indexOf('?') < 0 ? u + '?v=' + m[1] : u;
  }
  function toast(msg, url) {
    var t = document.getElementById('mm-toast');
    if (!t) { t = document.createElement('div'); t.id = 'mm-toast'; t.dir = 'rtl'; t.lang = 'he'; t.setAttribute('role', 'status'); document.body.appendChild(t); }
    t.textContent = '';
    var p = document.createElement('div'); p.textContent = msg; t.appendChild(p);
    if (url) { var i = document.createElement('input'); i.value = url; i.readOnly = true; t.appendChild(i); setTimeout(function () { i.focus(); i.select(); }, 30); }
    t.className = 'on';
    clearTimeout(t._h); t._h = setTimeout(function () { t.className = ''; }, url ? 9000 : 2600);
  }
  btn.addEventListener('click', function () {
    var url = link();
    if (navigator.share) {
      navigator.share({ url: url }).catch(function (e) { if (!e || e.name !== 'AbortError') copy(url); });
      return;
    }
    copy(url);
  });
  function copy(url) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(function () { toast('הקישור הועתק ✓ אפשר להדביק בוואטסאפ'); },
        function () { toast('העתק את הקישור:', url); });
    } else { toast('העתק את הקישור:', url); }
  }
})();

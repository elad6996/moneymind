/* MONEY MIND – מצב תצוגה (בקשת אלעד, 28.12.2026): כהה הוא ברירת המחדל לכולם, בלי קשר להגדרת המכשיר.
   סמל קטן בפס העליון מעביר לבהיר ובחזרה, והבחירה נשמרת בדפדפן של הצופה לכל דפי האתר.
   נטען ב-head בלי defer, כדי שלא יהיה הבזק של הצבע הלא נכון. */
(function () {
  var KEY = 'mm-theme', root = document.documentElement, btn;
  function saved() { try { return localStorage.getItem(KEY) === 'light' ? 'light' : 'dark'; } catch (e) { return root.getAttribute('data-theme') || 'dark'; } }
  var SUN = '<circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.4M12 19.1v2.4M2.5 12h2.4M19.1 12h2.4M5.3 5.3L7 7M17 17l1.7 1.7M18.7 5.3L17 7M7 17l-1.7 1.7"/>';
  var MOON = '<path d="M20 14.2A8.2 8.2 0 0 1 9.8 4a8.2 8.2 0 1 0 10.2 10.2z"/>';
  function apply(t) {
    root.setAttribute('data-theme', t);
    if (!btn) return;
    var dark = t === 'dark', label = dark ? 'מעבר לתצוגה בהירה' : 'מעבר לתצוגה כהה';
    btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + (dark ? SUN : MOON) + '</svg>';
    btn.setAttribute('aria-label', label); btn.title = label;
  }
  apply(saved());
  function mount() {
    if (document.querySelector('.mm-theme')) return;
    btn = document.createElement('button');
    btn.type = 'button'; btn.className = 'mm-theme';
    btn.addEventListener('click', function () {
      var t = root.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
      try { localStorage.setItem(KEY, t); } catch (e) {}
      apply(t);
    });
    // בתוך הפס העליון, אחרי הכפתורים; אף פעם לא צף על התוכן
    (document.querySelector('.mm-bar .mm-nav') || document.querySelector('header.top .in') || document.body).appendChild(btn);
    apply(root.getAttribute('data-theme'));
  }
  if (document.body) mount(); else document.addEventListener('DOMContentLoaded', mount);
  // חזרה אחורה לדף שנשמר בזיכרון, או טאב אחר שהחליף מצב
  window.addEventListener('pageshow', function (e) { if (e.persisted) apply(saved()); });
  window.addEventListener('storage', function (e) { if (e.key === KEY) apply(saved()); });
})();

#!/usr/bin/env python3
"""MONEY MIND – בדיקת פריסה ותיקון אוטומטי, בכל רוחב מסך (לא רק 390 ו-1280).

  python3 tools/layout_check.py page.html            # בדיקה בלבד
  python3 tools/layout_check.py page.html --fix      # בדיקה + תיקון בתוך הקובץ

תקלות שנבדקות, ב-WIDTHS למטה (טלפון, טאבלט, חלון חצי מסך, מחשב, PDF):
  overlap – בלוק שעולה על בלוק שכן (טבלה מתחת לכרטיס גרף)
  spill   – טבלה או תוכן שגולשים מחוץ לבלוק שלהם
  hole    – ריבוע ריק בגריד עם רקע (שורת ה-KPI)
  scroll  – גלילה הצידה של כל העמוד
  align   – מספר שנצמד לשמאל כשהכותרת שלו בימין
  cramped – עמודה בטבלה שנדחסה למילה בשורה (לא חוסם, רק משתפר אם אפשר)
התיקון הוא CSS שחל רק בטווח הרוחב שבו נמצאה התקלה, ואחריו בודקים שוב. מה שלא נפתר מודפס כ-"LAYOUT NOT CLEAN".
publish.py מריץ את זה בכל פרסום. קוד יציאה: 0 נקי, 1 נשארה תקלה.
"""
import re, sys, tempfile
from pathlib import Path

FONTS = Path(__file__).resolve().parent.parent / "assets/fonts/fonts.css"

WIDTHS = [360, 390, 430, 480, 540, 600, 601, 660, 699, 700, 718, 760, 768, 800, 820, 859, 860, 899, 900, 940, 960,
          1000, 1024, 1060, 1100, 1149, 1150, 1200, 1240, 1280, 1366, 1440, 1600, 1920]

_JS = r"""
() => {
  const out = [], vw = document.documentElement.clientWidth;
  // rooted at <main> when possible, so the same CSS works in the artifact and on the public site
  const path = el => { const parts = []; while (el && el !== document.body && el.tagName !== 'MAIN') { const p = el.parentElement;
      parts.unshift(el.tagName.toLowerCase() + ':nth-child(' + ([...p.children].indexOf(el) + 1) + ')'); el = p; }
    return [el && el.tagName === 'MAIN' ? 'main' : 'body', ...parts].join('>'); };
  const vis = el => { const c = getComputedStyle(el), r = el.getBoundingClientRect();
    return c.display !== 'none' && c.visibility !== 'hidden' && r.width > 0 && r.height > 0; };
  const flow = el => !['absolute', 'fixed', 'sticky'].includes(getComputedStyle(el).position);
  const skip = el => el.closest('svg,.mm-bar,.mm-foot,script,style');
  const alpha = c => { const m = c.match(/[\d.]+/g) || []; return c === 'transparent' ? 0 : m.length > 3 && /rgba|\//.test(c) ? +m[3] : 1; };
  const clipped = el => { while (el && el !== document.body) { if (/auto|scroll/.test(getComputedStyle(el).overflowX)) return true; el = el.parentElement; } return false; };
  const say = (kind, el, extra) => out.push({kind, sel: path(el), sample: (el.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 45), ...extra});
  for (const el of document.body.querySelectorAll('*')) {
    if (skip(el) || !vis(el)) continue;
    const cs = getComputedStyle(el), r = el.getBoundingClientRect();
    const grid = cs.display.includes('grid'), flex = cs.display.includes('flex');
    if (el.tagName === 'TABLE' && !clipped(el)) {
      let p = el.parentElement, q = p.getBoundingClientRect(), pc = getComputedStyle(p);
      let L = q.left + parseFloat(pc.paddingLeft), R = q.right - parseFloat(pc.paddingRight);
      if (pc.display.includes('grid')) { // the grid column the table sits in
        const w = pc.gridTemplateColumns.split(' ').map(parseFloat).filter(x => x > 0);
        if (w.length && r.width > Math.max(...w) + 2) say('spill', el, {table: true});
      } else if (r.left < L - 2 || r.right > R + 2) say('spill', el, {table: true});
    }
    // a left-to-right number block inside Hebrew text drifts to the far left of its cell
    if (cs.direction === 'ltr' && cs.textAlign === 'start' && !cs.display.startsWith('inline') && cs.display !== 'table-cell'
        && !grid && !flex && el.innerText.trim() && getComputedStyle(el.parentElement).direction === 'rtl'
        && [...el.childNodes].some(n => n.nodeType === 3 && n.data.trim())) say('align', el, {});
    if (el.tagName === 'TD' && cs.display === 'table-cell' && r.width < 130 && /\s/.test(el.innerText.trim())) {
      const g = document.createRange(); g.selectNodeContents(el);
      if (g.getBoundingClientRect().height > parseFloat(cs.lineHeight) * 3.5) say('cramped', el.closest('table'), {}); }
    if (!grid && !flex) continue;
    const kids = [...el.children].filter(k => vis(k) && flow(k));
    const box = kids.map(k => { const a = k.getBoundingClientRect(); let l = a.left, t = a.right;
      const w = document.createTreeWalker(k, NodeFilter.SHOW_TEXT); let n;
      while (n = w.nextNode()) { if (!n.data.trim() || n.parentElement.closest('svg') || clipped(n.parentElement) || !vis(n.parentElement)) continue;
        const g = document.createRange(); g.selectNodeContents(n);
        for (const c of g.getClientRects()) { if (c.width > 1) { l = Math.min(l, c.left); t = Math.max(t, c.right); } } }
      return {l, r: t, t: a.top, b: a.bottom, a}; });
    let hit = false;
    for (let i = 0; i < box.length && !hit; i++) for (let j = i + 1; j < box.length; j++) {
      const a = box[i], b = box[j];
      if (Math.min(a.r, b.r) - Math.max(a.l, b.l) > 2 && Math.min(a.b, b.b) - Math.max(a.t, b.t) > 2) { hit = true; break; } }
    if (hit) say('overlap', el, {flex, kids: kids.filter((k, i) => box[i].l < box[i].a.left - 2 || box[i].r > box[i].a.right + 2).map(path)});
    else if (box.some(b => b.l < r.left - 3 || b.r > r.right + 3) && !clipped(el)) say('spill', el, {flex, kids: kids.filter((k, i) => box[i].l < box[i].a.left - 2 || box[i].r > box[i].a.right + 2).map(path)});
    // a painted grid whose cells do not cover it shows an empty rectangle
    if (grid && kids.length > 1 && alpha(cs.backgroundColor) > .5) {
      const own = kids.filter(k => alpha(getComputedStyle(k).backgroundColor) > .5 && getComputedStyle(k).backgroundColor !== cs.backgroundColor);
      if (own.length === kids.length) {
        const W = el.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight), rows = {};
        box.forEach(b => { const k = Math.round(b.a.top); rows[k] = (rows[k] || 0) + b.a.width; });
        if (Object.values(rows).some(w => w < W * .93 - 12)) {
          const cols = cs.gridTemplateColumns.split(' ').filter(x => parseFloat(x) > 0).length;
          say('hole', el, {cols, gap: parseFloat(cs.columnGap) || 0}); } } }
  }
  return {vw, sw: document.documentElement.scrollWidth, items: out};
}
"""


def _open(b, page_path):
    pg = b.new_page(viewport={"width": 1280, "height": 900}, color_scheme="dark")
    raw = Path(page_path).read_text(encoding="utf-8")
    if "<body" in raw.lower():
        pg.goto(Path(page_path).resolve().as_uri(), wait_until="load")
    else:  # content-only designer file
        with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as t:
            t.write('<!doctype html><html lang="he"><head><meta charset="utf-8"><meta name="viewport" '
                    'content="width=device-width, initial-scale=1"></head><body style="margin:0">' + raw + "</body></html>")
        try:
            pg.goto(Path(t.name).as_uri(), wait_until="load")
        finally:
            Path(t.name).unlink(missing_ok=True)
    if "fonts.googleapis.com" in raw:  # measure with the real Rubik + Heebo even when Google Fonts is unreachable
        pg.add_style_tag(url=FONTS.as_uri())
    pg.evaluate("document.fonts.ready.then(()=>0)")
    pg.wait_for_timeout(300)
    return pg


def scan(b, page_path):
    """{(kind, selector): {"widths": [...], ...}}"""
    pg, found = _open(b, page_path), {}
    for w in WIDTHS:
        pg.set_viewport_size({"width": w, "height": 900})
        pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")  # check the folded parts too
        r = pg.evaluate(_JS)
        items = list(r["items"])
        if r["sw"] > r["vw"] + 1:
            items.append({"kind": "scroll", "sel": "page", "sample": f"{r['sw']}px"})
        for it in items:
            f = found.setdefault((it["kind"], it["sel"]), {**it, "widths": [], "by": {}})
            f["widths"].append(w); f["by"][w] = it
    pg.close()
    return found


def _media(widths):
    """Media queries covering exactly the failing ranges, up to the neighbouring widths that were clean."""
    idx, runs = sorted(WIDTHS.index(w) for w in set(widths)), []
    for i in idx:
        if runs and i == runs[-1][1] + 1: runs[-1][1] = i
        else: runs.append([i, i])
    for a, z in runs:
        lo = f"(min-width:{WIDTHS[a - 1] + 1}px)" if a else ""
        hi = f"(max-width:{WIDTHS[z + 1] - 1}px)" if z + 1 < len(WIDTHS) else ""
        yield " and ".join(x for x in (lo, hi) if x) or "all"


def _rules(found, tried):
    css = []
    for (kind, sel), f in found.items():
        if kind == "scroll":
            continue
        n = tried[(kind, sel)] = tried.get((kind, sel), 0) + 1
        if kind == "align":
            css.append(f"{sel}{{text-align:right!important}}")
            continue
        if kind == "cramped":
            if n == 1:
                css += [f"@media {m}{{{sel} td{{white-space:normal!important}}}}" for m in _media(f["widths"])]
            continue
        if kind == "hole":
            groups = {}
            for w, it in f["by"].items(): groups.setdefault((it["cols"], it["gap"]), []).append(w)
            for (cols, gap), ws in groups.items():
                for m in _media(ws):
                    css.append(f"@media {m}{{{sel}{{display:flex!important;flex-wrap:wrap!important}}"
                               f"{sel}>*{{flex:1 1 calc({100 / cols:.3f}% - {gap + 1:g}px)!important}}}}")
            continue
        if f.get("table"):
            body = f"{sel} td,{sel} th{{white-space:normal!important}}" if n == 1 else \
                   f"{sel}{{display:block!important;max-width:100%!important;overflow-x:auto!important}}" if n > 2 else ""
        elif n == 1 and any(o.startswith(sel + ">") for (k, o) in found if k in ("overlap", "spill")):
            body = ""  # fix the inner block first; touch the outer one only if that is not enough
        elif n == 1 and f.get("kids"):  # an unbreakable text is wider than its column: let it wrap
            body = ",".join(f["kids"]) + "{white-space:normal!important}"
        elif f.get("flex"):
            body = f"{sel}{{flex-wrap:wrap!important}}{sel}>*{{max-width:100%!important}}" if n < 3 else \
                   f"{sel}{{flex-direction:column!important;align-items:stretch!important}}"
        else:
            body = f"{sel}{{grid-template-columns:minmax(0,1fr)!important}}"
        if body:
            css += [f"@media {m}{{{body}}}" for m in _media(f["widths"])]
    return css


def describe(found):
    return [f"{k} @ {min(f['widths'])}–{max(f['widths'])}px: {f['sample']}… [{s}]" for (k, s), f in found.items()]


def check(page_path, fix=True, rounds=4):
    """Returns (fixed, remaining) – two lists of text lines."""
    from playwright.sync_api import sync_playwright
    page_path, tried, css = Path(page_path), {}, []
    if fix:  # start from the page itself, not from an earlier run's fixes
        src = page_path.read_text(encoding="utf-8")
        page_path.write_text(re.sub(r'<style id="mm-layout-fix">.*?</style>', "", src, flags=re.S), encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch()
        first = found = scan(b, page_path)
        for _ in range(rounds if fix else 0):
            if not found or all(tried.get(k, 0) and k[0] == "cramped" for k in found): break
            css += _rules(found, tried)
            src = page_path.read_text(encoding="utf-8")
            src = re.sub(r'<style id="mm-layout-fix">.*?</style>', "", src, flags=re.S)
            tag = '<style id="mm-layout-fix">' + "".join(css) + "</style>"
            # after every other stylesheet; content-only files get it at the end
            src = src.replace("</head>", tag + "</head>", 1) if "</head>" in src else src + tag
            page_path.write_text(src, encoding="utf-8")
            found = scan(b, page_path)
        b.close()
    found = {k: f for k, f in found.items() if k[0] != "cramped"}
    left = describe(found)
    return [x for x in describe(first) if x not in left], left


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    bad = 0
    for f in args:
        fixed, left = check(f, fix="--fix" in sys.argv)
        for x in fixed: print("fixed:", x)
        for x in left: print("LAYOUT NOT CLEAN:", x)
        print(f, "– clean" if not left else f"– {len(left)} problems")
        bad += bool(left)
    sys.exit(1 if bad else 0)

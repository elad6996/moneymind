"""הסיכום השבועי וההכנה לשבוע כסדרה אחת בשני חלקים (בקשת אלעד, 27.12.2026).

חלק 1 = weekly-review (מה קרה), חלק 2 = weekly-prep (מה מכריע). publish.py מריץ את זה בכל פרסום של אחד מהם.
- פס "חלק 1 | חלק 2" בראש שני הדפים.
- בסוף הסיכום: כרטיס המשך עם הכותרת ושלושת הכרטיסים של ההכנה, נלקחים מהדף עצמו.
- בפתיחת ההכנה: "המשך מחלק 1" עם התזה של הסיכום.
- כל עוד ההכנה לא פורסמה, הסיכום אומר שחלק 2 עולה בהמשך הערב, בלי קישור שבור. כשהיא עולה, הסיכום מתעדכן לבד.
אפשר להריץ שוב ושוב: כל הרצה מסירה את מה שהקודמת הוסיפה.
"""
import copy, datetime as dt
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://elad6996.github.io/moneymind"
R, P = "weekly-review", "weekly-prep"

CSS = """
.mm-steps{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px;margin:0 0 20px;padding:4px;border-radius:14px;background:var(--panel);max-width:460px}
.mm-steps>*{display:block;padding:9px 12px;border-radius:11px;text-align:center;text-decoration:none;color:var(--ink);font:600 16px/1.3 Heebo,sans-serif}
.mm-steps small{display:block;font:700 15px/1.3 Rubik,sans-serif;color:var(--mut)}
.mm-steps .on{background:var(--acc);color:var(--bg)}.mm-steps .on small{color:var(--bg)}
.mm-steps a{color:var(--acc)}.mm-steps .off{color:var(--mut)}
.mm-next{display:block;text-decoration:none;color:var(--ink);background:var(--accs);border:2px solid var(--acc);border-radius:16px;padding:20px 18px;margin:26px 0 20px}
.mm-next .k{display:block;font:700 16px/1.4 Rubik,sans-serif;color:var(--acc)}
.mm-next .t{display:block;font:700 23px/1.35 Rubik,sans-serif;margin:4px 0 0;text-wrap:balance}
.mm-next ul{list-style:none;margin:14px 0 0;padding:0;display:grid;gap:8px;grid-template-columns:repeat(3,minmax(0,1fr))}
.mm-next li{display:flex;align-items:center;gap:10px;background:var(--bg);border-radius:11px;padding:11px 12px;font:600 17px/1.3 Heebo,sans-serif}
.mm-next li b{flex:1;font:inherit}
.mm-next li .w{font:700 15px/1.3 Rubik,sans-serif;color:var(--acc);white-space:nowrap}
.mm-next .go2{display:block;margin:14px 0 0;background:var(--acc);color:var(--bg);border-radius:12px;padding:14px;text-align:center;font:700 18px/1.3 Rubik,sans-serif}
.mm-from{display:block;text-decoration:none;color:var(--ink);background:var(--panel);border-right:4px solid var(--acc);border-radius:12px;padding:14px 16px;margin:18px 0 0;max-width:720px}
.mm-from .k{display:block;font:700 15px/1.4 Rubik,sans-serif;color:var(--acc)}
.mm-from .t{display:block;font:700 18px/1.4 Rubik,sans-serif;margin:2px 0 0}
.mm-from .g{display:block;font:600 16px/1.4 Heebo,sans-serif;color:var(--mut);margin:4px 0 0}
.mm-steps a:focus-visible,.mm-next:focus-visible,.mm-from:focus-visible{outline:3px solid var(--acc);outline-offset:3px}
@media(max-width:760px){.mm-next ul{grid-template-columns:minmax(0,1fr)}.mm-next .t{font-size:21px}}
@media print{.mm-next,.mm-from,.mm-next li{break-inside:avoid}}
"""


def _page(i): return ROOT / "b" / i / "index.html"
def _url(i): return f"{BASE}/b/{i}/"
def _inner(el): return "".join(str(c) for c in copy.copy(el).contents).strip() if el else ""


def pair(items, bid):
    """(review id, prep id) of the same weekend; either may be None."""
    me = next(i for i in items if i["id"] == bid)
    d = dt.date.fromisoformat(me["date"])
    other = P if me["type"] == R else R
    near = [i for i in items if i["type"] == other and abs((dt.date.fromisoformat(i["date"]) - d).days) <= 2 and _page(i["id"]).exists()]
    o = min(near, key=lambda i: abs((dt.date.fromisoformat(i["date"]) - d).days))["id"] if near else None
    return (bid, o) if me["type"] == R else (o, bid)


def _steps(cur, rid, pid):
    def cell(n, name, bid):
        t = f"<small>חלק {n}</small>{name}"
        if n == cur: return f'<span class="on" aria-current="page">{t}</span>'
        return f'<a href="{_url(bid)}">{t}</a>' if bid else f'<span class="off">{t}</span>'
    return f'<nav class="mm-steps mm-ser" aria-label="הסיכום וההכנה">{cell(1, "מה קרה", rid)}{cell(2, "מה מכריע", pid)}</nav>'


def link(items, bid):
    """Rewrites both pages of the pair. Returns the ids that changed."""
    rid, pid = pair(items, bid)
    S = {i: BeautifulSoup(_page(i).read_text(encoding="utf-8"), "html.parser") for i in (rid, pid) if i}
    frag = lambda h: BeautifulSoup(h, "html.parser")
    before = {i: str(s) for i, s in S.items()}
    for i, s in S.items():
        for el in s.select(".mm-ser,style#mm-series"): el.decompose()
        st = s.new_tag("style", id="mm-series"); st.string = CSS; s.head.append(st)
        first = s.main.find("section").find("div", class_="wrap") or s.main.find("section")
        first.insert(0, frag(_steps(1 if i == rid else 2, rid, pid)))
    if rid:
        s = S[rid]
        if pid:
            p = S[pid]; lis = ""
            for li in p.select("ul.hl > li")[:3]:
                lis += (f'<li><span aria-hidden="true">{_inner(li.find(class_="ic"))}</span><b>{_inner(li.find("b"))}</b>'
                        f'<span class="w">{_inner(li.find(class_="chip"))}</span></li>')
            card = (f'<a class="mm-next mm-ser" href="{_url(pid)}"><span class="k">ההמשך, חלק 2: מה מכריע השבוע</span>'
                    f'<span class="t">{_inner(p.main.h1)}</span>{f"<ul>{lis}</ul>" if lis else ""}<span class="go2">להמשיך לחלק 2 ←</span></a>')
        else:
            card = ('<div class="mm-next mm-ser"><span class="k">ההמשך, חלק 2: מה מכריע השבוע</span>'
                    '<span class="t">ההכנה לשבוע עולה בהמשך הערב, והקישור אליה יופיע כאן.</span></div>')
        for el in s.main.select("p.nav2"): el.decompose()
        last = s.main.find_all("section")[-1]; src = last.find("details")
        src.insert_before(frag(card)) if src else (last.find("div", class_="wrap") or last).append(frag(card))
    if pid and rid:
        s = S[pid]; q = S[rid].select_one(".qz .qq")
        for el in s.main.select("p.rt"):
            if el.find("a", href=lambda h: h and R in h):
                b = el.find("b"); el.clear()
                if b: el.append(b)
        first = s.main.find("section").find("div", class_="wrap") or s.main.find("section")
        t = f'<span class="t">{_inner(q)}</span>' if q else ""
        first.append(frag(f'<a class="mm-from mm-ser" href="{_url(rid)}"><span class="k">המשך מחלק 1 · התזה של השבוע</span>{t}<span class="g">לסיכום המלא של מה שקרה ←</span></a>'))
    ch = []
    for i, s in S.items():
        if str(s) != before[i]: _page(i).write_text(str(s), encoding="utf-8"); ch.append(i)
    return ch

#!/usr/bin/env python3
"""The events calendar (⏱️ לוח אירועים) of the morning briefing as one fixed component: a card for every day.

    python3 tools/agenda.py spec.json                    # prints the <section>
    python3 tools/agenda.py spec.json --into page.html   # replaces <section id="calendar"> in the page (keeps its place)

spec.json (**bold** allowed; numbers and Latin words are isolated automatically):
{
 "title": "דוח התעסוקה ביום שישי",                 # comes after "לוח אירועים:"
 "days": [{
   "day": "היום", "date": "1.1", "cls": "now",       # cls: "now" = today, "big" = the day that decides (gold), or omit
   "items": [{"t": "17:00", "et": "10:00",           # Israel time and New York time; omit both when no hour was published,
                                                     # or when it is the same hour as the item above
              "h": "ISM ייצור",                      # short: fits two lines on a phone
              "n": [["צפי", "55.0"], ["קודם", "55.4"]],   # forecast and previous, as chips
              "p": "one short line, only if needed"}]
 }],
 # the quieter days in the middle of a long week go behind one button, in their place:
 #   {"more": "שלישי עד חמישי: ISM, JOLTS, ADP", "days": [ ...days as above... ]}
 "fed": {"date": "26–27.1", "h": "החלטת הריבית הבאה", "n": [["להעלאה", "85%"]]}   # optional
}
"""
import html
import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from movers import iso  # noqa: E402

CSS = """
.agw{display:grid;grid-template-columns:minmax(0,1fr);gap:12px}
.ag-d{display:grid;grid-template-columns:74px minmax(0,1fr);background:var(--panel);border:1px solid var(--rule);border-radius:16px;overflow:hidden}
.ag-b{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:14px 4px;background:color-mix(in srgb,var(--acc) 13%,transparent);border-inline-end:1px solid var(--rule)}
.ag-b small{font:600 15px/1.2 Rubik,Heebo,sans-serif;color:var(--mut)}
.ag-b b{font:700 24px/1.1 Rubik,sans-serif;color:var(--acc);white-space:nowrap}
.agw ul{list-style:none;margin:0;padding:0 14px;align-self:center}
.agw li{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:9px 12px;padding:12px 0;border-top:1px solid var(--rule)}
.agw li:first-child{border-top:0}
.ag-x{flex:1 1 0;min-width:0}
.ag-h{display:block;font:600 17px/1.35 Rubik,Heebo,sans-serif;color:var(--ink)}
.ag-x p{margin:3px 0 0;font-size:16px;line-height:1.45;color:var(--mut)}
.ag-n{flex:1 1 100%;display:flex;flex-wrap:wrap;gap:6px}
.ag-n span.c{font:500 15px/1.2 Heebo,sans-serif;color:var(--mut);background:var(--bg);border:1px solid var(--rule);border-radius:8px;padding:6px 9px;white-space:nowrap}
.ag-n b{font:700 15px/1.2 Rubik,sans-serif;color:var(--ink);margin-inline-start:2px}
.ag-t{flex:none;text-align:left}
.ag-t b{display:block;font:700 20px/1.2 Rubik,sans-serif;color:var(--ink);text-align:left}
.ag-t small{display:block;margin-top:2px;font:500 15px/1.3 Heebo,sans-serif;color:var(--mut);text-align:left}
.ag-d.now .ag-b{background:transparent}.ag-d.now .ag-b b,.ag-d.now .ag-b small{color:var(--mut)}
.ag-d.big{border-color:var(--warn);background:var(--warnbg)}
.ag-d.big .ag-b{background:color-mix(in srgb,var(--warn) 20%,transparent);border-color:color-mix(in srgb,var(--warn) 40%,transparent)}
.ag-d.big .ag-b b,.ag-d.big li:first-child .ag-t b{color:var(--warn)}
.ag-d.fed .ag-b b{font-size:16px}
.ag-m{margin:0;grid-column:1/-1}.ag-m .mb{padding:12px 0 0;border-top:0}.ag-m[open]{border-color:transparent;background:none}
@media(min-width:900px){.agw{grid-template-columns:repeat(2,minmax(0,1fr))}.ag-d{grid-template-columns:88px minmax(0,1fr)}}
"""


def item(i):
    t, et = i.get("t"), i.get("et")
    if bool(t) != bool(et):
        sys.exit(f"agenda: {i['h']}: give both t (Israel) and et (New York), or neither")
    if t:
        gap = (datetime.strptime(t, "%H:%M") - datetime.strptime(et, "%H:%M")).seconds // 3600
        if gap not in (6, 7):   # 6 only in the few weeks when the clocks do not change together
            sys.exit(f"agenda: {i['h']}: {t} Israel and {et} ET are {gap} hours apart")
    if len(i["h"]) > 34:
        print(f"agenda: long title, shorten: {i['h']}", file=sys.stderr)
    time = f'<div class="ag-t"><b class="n">{t}</b><small class="n">{et} ET</small></div>' if t else ""
    chips = "".join(f'<span class="c">{html.escape(a)} <b class="n">{html.escape(b)}</b></span>' for a, b in i.get("n", []))
    note = f'<p>{iso(i["p"])}</p>' if i.get("p") else ""
    return (f'<li><div class="ag-x"><b class="ag-h">{iso(i["h"])}</b>{note}</div>{time}'
            + (f'<div class="ag-n">{chips}</div>' if chips else "") + "</li>")


def day(d, cls=""):
    if d.get("more"):   # uses the page's own fold button (.more / .mb)
        return (f'<details class="more ag-m"><summary><span>{iso(d["more"])}</span></summary><div class="mb"><div class="agw">'
                + "\n".join(day(x) for x in d["days"]) + "</div></div></details>")
    return (f'<div class="ag-d {d.get("cls", cls)}"><div class="ag-b"><small>{html.escape(d["day"])}</small>'
            f'<b class="n">{html.escape(d["date"])}</b></div><ul>{"".join(item(i) for i in d["items"])}</ul></div>')


def section(s):
    days = "\n".join(day(d) for d in s["days"])
    fed = s.get("fed")
    if fed:
        days += "\n" + day({"day": "פד", "date": fed["date"], "items": [{"h": fed["h"], "n": fed.get("n", [])}]}, "fed")
    return (f'<section class="band sec" id="calendar" data-agenda="1"><style>{CSS}</style><div class="wrap">\n'
            f'<h2>⏱️ לוח אירועים: {iso(s["title"])}</h2>\n<p class="sub">שעון ישראל, ומתחתיו ניו יורק.</p>\n'
            f'<div class="agw">\n{days}\n</div>\n</div></section>')


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    sec = section(json.load(open(args[0], encoding="utf-8")))
    if "--into" in args:
        path = args[args.index("--into") + 1]
        page = open(path, encoding="utf-8").read()
        new, hits = re.subn(r'<section\b[^>]*\bid="calendar"[^>]*>.*?</section>', lambda m: sec, page, count=1, flags=re.S)
        if not hits:
            sys.exit('agenda: no <section id="calendar"> in the page. Put an empty one where the calendar belongs')
        open(path, "w", encoding="utf-8").write(new)
        print("agenda: section replaced in", path)
    else:
        print(sec)

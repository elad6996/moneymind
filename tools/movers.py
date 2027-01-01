#!/usr/bin/env python3
"""The "news movers" section (🧭 זזות על חדשות) as one fixed component.

Every daily briefing renders the section with this file, so the design never depends on a single run.

    python3 tools/movers.py spec.json                    # prints the <section>
    python3 tools/movers.py spec.json --into page.html   # replaces the section in the page (keeps its place)

spec.json (text fields may hold **bold**; numbers and Latin words are isolated automatically):
{
 "title": "סייבר, חשמל ל־AI ומימון מעל המחיר",      # says the point
 "asof": "17:13 ישראל (10:13 ET)",
 "fold": true,                                      # morning briefing: the card shows the move and the news, the rest opens with a button
 "long": {
   "etf": {"t": "CIBR", "p": 3.8, "note": "סקטור הסייבר"},          # optional
   "cards": [{
     "t": "OKTA", "name": "Okta", "tag": "פריצה", "p": 6.5, "px": 258.36, "time": "10:11 ET",
     "lo": 248, "hi": 263.28,                       # day range, draws the holding / fading bar
     "state": "מתחת לשיא", "vs": {"t": "CIBR", "p": 3.8},
     "head": "one line: what happened",
     "facts": [["24–25.12", "מועד הפריצה"], ...],   # up to 3 deciding numbers
     "odd": "why it is unusual", "against": "what argues the other way",   # up to 3 lines each on a phone
     "next": "next dated milestone", "src": "Bloomberg, Investing.com",
     "peers": [{"t": "CRWD", "p": 5.2, "px": 276.76, "note": "..."}]  # same news, one row each
   }],
   "empty": "text when there is no card"
 },
 "short": {...same...},
 "out": [["AVXL", "why it was left out"]]           # folded, optional
}
"""
import html
import json
import re
import sys

CSS = """
.nw{--ln:var(--rule,#34374c)}
.nw-sub{margin:4px 0 16px;font-size:15.5px;color:var(--mut)}
.nw-g{display:grid;grid-template-columns:minmax(0,1fr);gap:22px}
.nw-s{min-width:0}
.nw-s.L{--c:var(--up);--cb:var(--upbg)}.nw-s.S{--c:var(--dn);--cb:var(--dnbg)}
.nw-h{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px 12px;padding:10px 14px;border-radius:12px;background:var(--cb);border:1px solid color-mix(in srgb,var(--c) 35%,transparent);margin-bottom:12px}
.nw-h h3{margin:0;font:700 18px/1.3 Rubik,Heebo,sans-serif;color:var(--c)}
.nw-h .e{font:600 15px/1.2 Rubik,Heebo,sans-serif;color:var(--ink)}
.nw-c{background:var(--panel);border:1px solid var(--ln);border-top:3px solid var(--c);border-radius:14px;padding:16px 15px 14px;margin:0 0 14px}
.nw-c:last-child{margin-bottom:0}
.nw-t{display:flex;align-items:flex-start;justify-content:space-between;gap:12px}
.nw-t .a{min-width:0}
.nw-t .k{display:block;font:700 27px/1.1 Rubik,sans-serif;letter-spacing:.01em;color:var(--ink)}
.nw-t .nm2{display:block;margin-top:5px;font-size:15px;line-height:1.35;color:var(--mut)}
.nw-t .b{flex:none;text-align:left}
.nw-t .p{display:block;font:700 27px/1.1 Rubik,sans-serif;color:var(--c);direction:ltr;font-variant-numeric:tabular-nums}
.nw-t .x{display:block;margin-top:5px;font-size:15px;line-height:1.35;color:var(--mut);direction:ltr;font-variant-numeric:tabular-nums}
.nw-tags{display:flex;flex-wrap:wrap;gap:7px;margin:12px 0 0}
.nw-tags span.g{font:600 15px/1 Rubik,Heebo,sans-serif;padding:6px 10px;border-radius:99px;border:1px solid var(--ln);color:var(--ink);background:var(--bg)}
.nw-tags span.g.m{border-color:transparent;background:color-mix(in srgb,var(--acc) 18%,transparent);color:var(--acc)}
.nw-r{margin:14px 0 0}
.nw-r .tr{position:relative;height:8px;border-radius:99px;direction:ltr;background:linear-gradient(90deg,color-mix(in srgb,var(--dn) 45%,transparent),var(--ln) 50%,color-mix(in srgb,var(--up) 60%,transparent))}
.nw-r .tr i{position:absolute;top:50%;width:16px;height:16px;margin:-8px 0 0 -8px;border-radius:50%;background:var(--ink);border:3px solid var(--panel);box-sizing:border-box}
.nw-r .lb{display:flex;justify-content:space-between;direction:ltr;margin-top:6px;font-size:15px;line-height:1.3;color:var(--mut);font-variant-numeric:tabular-nums}
.nw-c .hd{margin:14px 0 0;font:600 18px/1.45 Rubik,Heebo,sans-serif;color:var(--ink)}
.nw-f{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 0}
.nw-f div{flex:1 1 86px;min-width:0;background:var(--bg);border:1px solid var(--ln);border-radius:10px;padding:10px 10px 9px}
.nw-f b{display:block;font:700 19px/1.2 Rubik,sans-serif;color:var(--ink);direction:ltr;text-align:right;white-space:nowrap}
.nw-f small{display:block;margin-top:4px;font-size:15px;line-height:1.35;color:var(--mut)}
.nw-l{margin:12px 0 0;padding:0;list-style:none}
.nw-l li{padding:10px 0;border-top:1px solid var(--ln);font-size:16px;line-height:1.55;color:var(--ink)}
.nw-l li b.q{display:block;font:600 15px/1.3 Rubik,Heebo,sans-serif;color:var(--c);margin-bottom:2px}
.nw-l li.nx b.q{color:var(--acc)}.nw-l li.ag b.q{color:var(--warn)}
.nw-p+.sr{margin-top:14px!important}
.nw-c .sr{margin:0;padding-top:9px;border-top:1px solid var(--ln);font-size:15px;color:var(--mut)}
.nw-p{margin:12px 0 0;border:1px solid var(--ln);border-radius:10px;overflow:hidden;background:var(--bg)}
.nw-p h4{margin:0;padding:9px 12px;font:600 15px/1.3 Rubik,Heebo,sans-serif;color:var(--mut)}
.nw-p .w{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 12px;padding:10px 12px;border-top:1px solid var(--ln)}
.nw-p .w strong{font:700 18px/1.3 Rubik,sans-serif}
.nw-p .w em{font:700 18px/1.3 Rubik,sans-serif;color:var(--c);direction:ltr;text-align:left}
.nw-p .w small{font-size:15px;line-height:1.4;color:var(--mut)}
.nw-p .w small.z{direction:ltr;text-align:left}
.nw-e{background:var(--panel);border:1px dashed color-mix(in srgb,var(--c) 45%,var(--ln));border-radius:14px;padding:16px 15px;font-size:16.5px;line-height:1.55;color:var(--ink)}
.nw-d{margin:14px 0 0;border:1px solid var(--ln);border-radius:10px;background:var(--bg)}
.nw-d>summary{list-style:none;cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:12px;padding:11px 13px;min-height:48px;box-sizing:border-box;font:600 16px/1.35 Rubik,Heebo,sans-serif;color:var(--acc)}
.nw-d>summary::-webkit-details-marker{display:none}
.nw-d>summary::after{content:"+";flex:none;width:26px;height:26px;border-radius:50%;background:color-mix(in srgb,var(--acc) 20%,transparent);display:grid;place-items:center;font:700 19px/1 Rubik,sans-serif}
.nw-d[open]>summary::after{content:"−"}
.nw-d>summary:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.nw-d>div{padding:0 12px 13px;border-top:1px solid var(--ln)}
.nw-o.nw-d{margin:16px 0 0}.nw-o.nw-d>ul{border-top:1px solid var(--ln)}.nw-o.nw-d li:first-child{border-top:0}
.nw-d .nw-f div,.nw-d .nw-p{background:var(--panel)}
.nw-o{margin:16px 0 0;border:1px solid var(--ln);border-radius:12px;background:var(--panel)}
.nw-o summary{cursor:pointer;padding:13px 15px;font:600 16px/1.3 Rubik,Heebo,sans-serif;color:var(--ink)}
.nw-o ul{list-style:none;margin:0;padding:0 15px 8px}
.nw-o li{padding:9px 0;border-top:1px solid var(--ln);font-size:16px;line-height:1.5}
@media(min-width:1000px){.nw-g.two{grid-template-columns:repeat(2,minmax(0,1fr))}.nw-g.one .nw-s.L .nw-cs,.nw-g.one .nw-s.S .nw-cs{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px;align-items:start}.nw-g.one .nw-c{margin:0}}
"""

_LAT = re.compile(r"[A-Za-z][A-Za-z0-9&.'’\-]*(?: [A-Za-z0-9][A-Za-z0-9&.'’\-]*)*")


def iso(text):
    """Escape, isolate Latin runs and numbers so Hebrew punctuation stays in place, and honour **bold**."""
    def seg(t):
        t = re.sub("[\u200e\u200f]", "", t)
        out, i = [], 0
        pat = re.compile(r"\b[A-Z]{1,5} [+\-−]\d[\d.]*%|[$€£+\-−]?[$€£]?\d[\d,.:–/]*(?:%|[KMB]\b|bp\b)?(?: ?(?:GW|MW|ET)\b)?|" + _LAT.pattern)
        for m in pat.finditer(t):
            tok, tail = m.group(0), ""
            while tok and tok[-1] in ".,:":
                tok, tail = tok[:-1], tok[-1] + tail
            out.append(html.escape(t[i:m.start()]))
            if re.match(r"[A-Z]{1,5} [+\-−]", tok):  # a ticker and its move never split or flip
                out.append(f'<span class="n" style="white-space:nowrap">{html.escape(tok)}</span>{html.escape(tail)}')
                i = m.end()
                continue
            cls = "n" if re.match(r"[$€£+\-−\d]", tok) else ""
            out.append((f'<span class="n">{html.escape(tok)}</span>' if cls else f"<bdi>{html.escape(tok)}</bdi>") + html.escape(tail))
            i = m.end()
        out.append(html.escape(t[i:]))
        return "".join(out)
    parts = re.split(r"\*\*(.+?)\*\*", text)
    return "".join(f"<b>{seg(p)}</b>" if k % 2 else seg(p) for k, p in enumerate(parts))


def pct(p):
    return f"{'+' if p > 0 else ''}{p:.1f}%"


def price(v):
    return f"${v:,.2f}"


def card(c, fold=False):
    need = [k for k in ("t", "p", "time", "head", "next", "src") if c.get(k) in (None, "")]
    if need:
        sys.exit(f"movers: card {c.get('t', '?')} is missing {', '.join(need)}")
    for k, n in (("head", 16), ("odd", 22), ("against", 22), ("next", 18)):
        if len(str(c.get(k, "")).split()) > n:
            print(f"movers: WARNING {c['t']} {k} is longer than {n} words, shorten it", file=sys.stderr)
    o = ['<article class="nw-c"><div class="nw-t"><div class="a">',
         f'<bdi class="k">{html.escape(c["t"])}</bdi>',
         f'<span class="nm2">{iso(c["name"])}</span>' if c.get("name") else "",
         f'</div><div class="b"><span class="p">{pct(c["p"])}</span>',
         f'<span class="x">{(price(c["px"]) + " · ") if c.get("px") else ""}{html.escape(c["time"])}</span></div></div>']
    tags = [f'<span class="g m">{iso(c["tag"])}</span>'] if c.get("tag") else []
    if c.get("vs"):
        tags.append(f'<span class="g">מול <span class="n">{html.escape(c["vs"]["t"])} {pct(c["vs"]["p"])}</span></span>')
    if c.get("state"):
        tags.append(f'<span class="g">{iso(c["state"])}</span>')
    if tags:
        o.append(f'<div class="nw-tags">{"".join(tags)}</div>')
    if c.get("px") and c.get("lo") is not None and c.get("hi"):
        lo, hi = c["lo"], c["hi"]
        if not lo <= c["px"] <= hi:
            sys.exit(f"movers: {c['t']} price {c['px']} is outside its day range {lo}-{hi}")
        x = 50 if hi == lo else (c["px"] - lo) / (hi - lo) * 100
        o.append(f'<div class="nw-r" role="img" aria-label="מיקום בטווח היום"><div class="tr"><i style="left:{min(97, max(3, x)):.0f}%"></i></div>'
                 f'<div class="lb"><span>{lo:,.2f} <bdi>שפל</bdi></span><span><bdi>שיא</bdi> {hi:,.2f}</span></div></div>')
    o.append(f'<p class="hd">{iso(c["head"])}</p>')
    if fold:
        k = len(c.get("peers", []))
        more = f": עוד {k} מניות" if k > 1 else ": עוד מניה" if k else ""
        o.append(f'<details class="nw-d"><summary>להרחבה{more}</summary><div>')
    if c.get("facts"):
        o.append('<div class="nw-f">' + "".join(f"<div><b>{html.escape(a)}</b><small>{iso(b)}</small></div>" for a, b in c["facts"][:3]) + "</div>")
    o.append('<ul class="nw-l">')
    if c.get("odd"):
        o.append(f'<li><b class="q">למה זה חריג</b>{iso(c["odd"])}</li>')
    if c.get("against"):
        o.append(f'<li class="ag"><b class="q">מה נגד</b>{iso(c["against"])}</li>')
    o.append(f'<li class="nx"><b class="q">הצומת הבא</b>{iso(c["next"])}</li></ul>')
    if c.get("peers"):
        o.append('<div class="nw-p"><h4>זזות על אותה חדשה</h4>' + "".join(
            f'<div class="w"><strong><bdi>{html.escape(p["t"])}</bdi></strong><em>{pct(p["p"])}</em>'
            f'<small>{iso(p.get("note", ""))}</small><small class="z">{price(p["px"]) if p.get("px") else ""}</small></div>' for p in c["peers"]) + "</div>")
    o.append(f'<p class="sr">מקור: {iso(c["src"])}</p>' + ("</div></details>" if fold else "") + "</article>")
    return "".join(o)


def side(d, cls, label, fold=False):
    etf = d.get("etf")
    e = f'<span class="e">{iso(etf.get("note", "סקטור"))} <span class="n">{html.escape(etf["t"])} {pct(etf["p"])}</span></span>' if etf else ""
    cards = d.get("cards", [])[:4]
    body = "".join(card(c, fold) for c in cards) if cards else f'<div class="nw-e">{iso(d.get("empty", "אין היום תנועה על חדשה רצינית."))}</div>'
    return f'<div class="nw-s {cls}"><div class="nw-h"><h3>{label}</h3>{e}</div><div class="nw-cs">{body}</div></div>'


def section(s):
    L, S = s.get("long", {}), s.get("short", {})
    two = "two" if L.get("cards") and S.get("cards") else "one"
    out = ""
    if s.get("out"):
        out = (f'<details class="nw-o{" nw-d" if s.get("fold") else ""}"><summary>מה נבדק ונשאר בחוץ</summary><ul>'
               + "".join(f"<li><b><bdi>{html.escape(t)}</bdi></b> · {iso(w)}</li>" for t, w in s["out"]) + "</ul></details>")
    return (f'<section class="band sec nw" data-movers="1"><style>{CSS}</style><div class="wrap"><h2>🧭 זזות על חדשות: {iso(s["title"])}</h2>'
            f'<p class="nw-sub">נכון ל־{iso(s["asof"])}</p><div class="nw-g {two}">'
            f'{side(L, "L", "▲ צד הלונג: חדשה חיובית", s.get("fold"))}{side(S, "S", "▼ צד השורט: חדשה שלילית", s.get("fold"))}</div>{out}</div></section>')


def replace_in(page, new):
    i = page.find("זזות על חדשות", page.find("<main"))
    if i < 0:
        sys.exit("movers: the page has no news movers section to replace")
    a = page.rfind("<section", 0, i)
    b = page.find("</section>", i) + len("</section>")
    return page[:a] + new + page[b:]


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    sec = section(json.load(open(args[0], encoding="utf-8")))
    if "--into" in args:
        path = args[args.index("--into") + 1]
        page = open(path, encoding="utf-8").read()
        open(path, "w", encoding="utf-8").write(replace_in(page, sec))
        print("movers: section replaced in", path)
    else:
        print(sec)

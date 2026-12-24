#!/usr/bin/env python3
"""MONEY MIND – כלים לסיכום השבועי: חישוב מומנטום וגרף קו קריא.

  python3 tools/review_kit.py momentum <YYYY-MM-DD סגירת השבוע> <series1.json> [series2.json ...]
      הקבצים הם פלט get_time_series של Twelve Data (כמה סימולים, 1day, outputsize 240; עד 4 סימולים בקריאה).
      מדפיס JSON לכל תעודה: תשואה לשבוע/חודש/3 חודשים, RSI(14) לפני ואחרי, ומחירי ממוצעי 20/50/200 ומרחק מהם.

  python3 tools/review_kit.py line <spec.json> > chart.html
      גרף קו בשתי גרסאות (מחשב/טלפון) שמתחלפות לבד, בלי תוויות על הקו.
      spec: {"id":"wk","label":"תיאור נגיש","days":["11.12",...],"digits":0,
             "series":[{"name":"S&P 500","color":"var(--acc)","values":[...]}, ...]}
      עד 8 נקודות; לכל סדרה פאנל משלה. צבעים: var(--acc), var(--warn), var(--up), var(--dn).
"""
import datetime as dt, html, json, re, sys


def _ind(c):
    d = [b - a for a, b in zip(c, c[1:])]
    g = sum(max(x, 0) for x in d[:14]) / 14; l = sum(max(-x, 0) for x in d[:14]) / 14; out = []
    for x in d[14:]:
        g = (g * 13 + max(x, 0)) / 14; l = (l * 13 + max(-x, 0)) / 14
        out.append(100 - 100 / (1 + g / l) if l else 100.0)
    return out


def momentum(end, files):
    data, res = {}, {}
    for f in files:
        j = json.load(open(f, encoding="utf-8"))
        data.update({j["meta"]["symbol"]: j} if "values" in j else j)
    prev = (dt.date.fromisoformat(end) - dt.timedelta(days=dt.date.fromisoformat(end).weekday() + 1)).isoformat()
    for k, v in data.items():
        if "values" not in v:
            res[k] = {"error": str(v)[:120]}; continue
        rows = sorted((x["datetime"][:10], float(x["close"])) for x in v["values"] if x["datetime"][:10] <= end)
        days = [d for d, _ in rows]; c = [x for _, x in rows]
        p = max((i for i, d in enumerate(days) if d <= prev), default=None)  # last close of the previous week
        if len(c) < 201 or p is None:
            res[k] = {"error": f"only {len(c)} bars"}; continue
        rsi = _ind(c); off = len(c) - len(rsi)
        r = {"last_date": days[-1], "prev_week_date": days[p], "close": c[-1],
             "week_pct": (c[-1] / c[p] - 1) * 100, "month_pct": (c[-1] / c[-22] - 1) * 100,
             "quarter_pct": (c[-1] / c[-64] - 1) * 100, "rsi_prev_week": rsi[p - off], "rsi": rsi[-1]}
        for n in (20, 50, 200):
            a = sum(c[-n:]) / n; r[f"sma{n}"] = a; r[f"vs_sma{n}_pct"] = (c[-1] / a - 1) * 100
        res[k] = {a: round(b, 2) if isinstance(b, float) else b for a, b in r.items()}
    return res


def _panel(s, W, H, y0, fs, pad, digits):
    v = s["values"]; n = len(v); lo, hi = min(v), max(v); rng = (hi - lo) or 1; col = s.get("color", "var(--acc)")
    X = [pad + i * (W - 2 * pad) / (n - 1) for i in range(n)]
    top, bot = y0 + fs * 3.6, y0 + H - fs * 1.9
    Y = [bot - (x - lo) / rng * (bot - top) for x in v]
    pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in zip(X, Y)); base = bot + fs * 1.6
    o = (f'<text x="{pad - fs * .9:.0f}" y="{y0 + fs * 1.1:.0f}" fill="{col}" font-size="{fs * 1.15:.1f}" font-weight="700">{html.escape(s["name"])}</text>'
         f'<polygon points="{X[0]:.1f},{base:.1f} {pts} {X[-1]:.1f},{base:.1f}" fill="{col}" opacity=".10"/>'
         f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{fs * .17:.1f}" stroke-linejoin="round" stroke-linecap="round"/>')
    for k, (a, b) in enumerate(zip(X, Y)):
        below = 0 < k < n - 1 and v[k + 1] - v[k] > v[k] - v[k - 1]  # label on the open side of the bend
        o += (f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{fs * .32:.1f}" fill="{col}"/><text x="{a:.1f}" y="{b + fs * 1.5 if below else b - fs * .75:.1f}" '
              f'text-anchor="middle" fill="var(--ink)" font-size="{fs}" font-weight="700">{v[k]:,.{digits}f}{html.escape(s.get("suffix", ""))}</text>')
    return o, X


def line(spec):
    S, days, dg = spec["series"], spec["days"], spec.get("digits", 0)
    assert 2 <= len(days) <= 8 and all(len(s["values"]) == len(days) for s in S), "2-8 points, same length as days"
    cid = "lc-" + re.sub(r"[^a-z0-9-]", "", spec.get("id", "x").lower())
    def one(W, H, fs, pad, cls):
        out, y, X = "", 0, []
        for s in S:
            p, X = _panel(s, W, H, y, fs, pad, dg); out += p; y += H + fs * .8
        T = y - fs * .8 + fs * 2
        out += "".join(f'<text x="{x:.1f}" y="{T - fs * .5:.1f}" text-anchor="middle" fill="var(--mut)" font-size="{fs}" font-weight="600">{html.escape(d)}</text>' for x, d in zip(X, days))
        return f'<svg class="{cls}" role="img" aria-label="{html.escape(spec.get("label", ""), quote=True)}" direction="ltr" viewBox="0 0 {W} {T:.0f}">{out}</svg>'
    css = (f"#{cid}{{background:var(--panel);border-radius:10px;padding:18px 14px 12px;margin-bottom:22px}}#{cid} svg{{display:block;width:100%;height:auto}}"
           f"#{cid} text{{font-family:Rubik,Heebo,Arial,sans-serif;font-variant-numeric:tabular-nums;stroke:none}}#{cid} .lc-n{{display:none}}"
           f"@media(max-width:760px){{#{cid}{{padding:14px 6px 8px}}#{cid} .lc-n{{display:block}}#{cid} .lc-w{{display:none}}}}")
    return f'<style>{css}</style><div id="{cid}">{one(1000, 190, 21, 62, "lc-w")}{one(360, 132, 14.5, 30, "lc-n")}</div>'


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "momentum":
        print(json.dumps(momentum(a[1], a[2:]), ensure_ascii=False, indent=1))
    elif len(a) == 2 and a[0] == "line":
        print(line(json.load(open(a[1], encoding="utf-8"))))
    else:
        sys.exit(__doc__)

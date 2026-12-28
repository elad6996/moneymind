#!/usr/bin/env python3
"""MONEY MIND – פרסום סיכום לאתר הציבורי.

שימוש:
  python3 tools/publish.py --type pre-open --date 2026-12-15 \
      --title "הכנה למסחר 15.12.2026" --summary "שורת תקציר אחת" \
      --html /path/to/index.html [--pdf /path/to/file.pdf] [--time 15:55]

  python3 tools/publish.py --rebuild     # רק לבנות מחדש דף בית ולינקים קבועים

מה הסקריפט עושה:
  1. מנקה את העמוד: מסיר כפתורים שעובדים רק בתוך Claude (רענון וכו'), לינקים ל-claude.ai,
     ומחליף את Google Fonts בגופנים שמאוחסנים באתר עצמו.
  2. מוסיף פס עליון ממותג (לוגו, "כל הסיכומים", הורדת PDF), תחתית עם הסתייגות,
     ותגיות תצוגה מקדימה לוואטסאפ (כותרת, תקציר, תמונה).
  3. שומר PDF (את זה שסופק, ואם אין – מפיק מהעמוד).
  4. מייצר תמונת תצוגה מקדימה ממותגת (og.jpg) לכל סיכום.
  5. מעדכן את data/briefings.json, את דף הבית ואת הלינקים הקבועים (latest).
אחרי הריצה: git add -A && git commit && git push.
"""
import argparse, base64, datetime as dt, html, json, os, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://elad6996.github.io/moneymind"
DATA = ROOT / "data" / "briefings.json"

TYPES = {
    "morning":       {"label": "בריפינג בוקר", "last": "בריפינג הבוקר האחרון"},
    "pre-open":      {"label": "הכנה למסחר",   "last": "ההכנה למסחר האחרונה"},
    "update":        {"label": "עדכון שוטף",   "last": "העדכון השוטף האחרון"},
    "weekly-review": {"label": "סיכום שבועי",  "last": "הסיכום השבועי האחרון"},
    "weekly-prep":   {"label": "הכנה לשבוע",   "last": "ההכנה לשבוע האחרונה"},
    "special":       {"label": "סקירה מיוחדת", "last": "הסקירה המיוחדת האחרונה"},
    "setup":         {"label": "סטאפ",         "last": "הסטאפ האחרון"},
}
DISCLAIMER = ("שום דבר בסיכום זה אינו המלצה לפעולה ואינו ייעוץ השקעות. המידע הוא סקירת שוק כללית בלבד, "
              "ואינו תחליף לייעוץ המותאם לנתונים ולצרכים של כל אדם. כל החלטה היא באחריות הקורא בלבד.")
DAYS = ["שני", "שלישי", "רביעי", "חמישי", "שישי", "שבת", "ראשון"]  # weekday() 0=Monday

e = lambda s: html.escape(str(s or ""), quote=True)


def heb_date(d):
    x = dt.date.fromisoformat(d)
    return f"{x.day}.{x.month}.{x.year}"


def day_name(d):
    return "יום " + DAYS[dt.date.fromisoformat(d).weekday()]


def load():
    if DATA.exists():
        return json.loads(DATA.read_text(encoding="utf-8"))
    return []


def save(items):
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")


def sort_key(it):
    return (it["date"], it.get("time") or "00:00", it["published_at"])


# ---------------------------------------------------------------- page cleanup
# ---------------------------------------------------------------- headline (his request, 24.12.2026)
# The big headline (the page's h1) never carries a hyphen or a dash, and never breaks inside a Latin/number
# token: "ה-S&P" used to split as "ה-" at the end of one line and "S&P" on the next.
_HL_DASH = re.compile(r"\s*[–—―]\s*|\s+-\s+")                     # " – " / " — " / " - " between phrases
_HL_THE = re.compile(r"(?<![\u05d0-\u05ea])ה-(?=[A-Za-z0-9$€£+])")  # "ה-S&P" -> "S&P"
_HL_PREFIX = re.compile(r"(?<![\u05d0-\u05ea])([\u05d5\u05d1\u05dc\u05de\u05db\u05e9\u05d4]{1,3})-(?=[A-Za-z0-9$€£+])")
_HL_TOKEN = re.compile(r"[A-Za-z0-9$€£+][A-Za-z0-9$€£%&.,:+/'’\u2011]*[A-Za-z0-9%$€£]|[A-Za-z0-9$%]")
HEADLINE_CSS = ("h1{text-wrap:balance;hyphens:none;-webkit-hyphens:none;overflow-wrap:normal;word-break:normal}"
                "h1 .mm-nw{white-space:nowrap;unicode-bidi:isolate;direction:ltr}")


def headline_text(t):
    """Headline wording without hyphens/dashes: phrase dashes become commas, "ה-X" becomes "X".
    Any other Hebrew prefix before a Latin token keeps a non-breaking hyphen (and is reported)."""
    t = _HL_DASH.sub(", ", t)
    t = re.sub(r"\s*,\s*([,:;.])", r"\1", t)
    t = _HL_THE.sub("", t)
    return _HL_PREFIX.sub("\\1\u2011", t)


def fix_headline(soup):
    from bs4 import NavigableString
    h1 = soup.find("h1")
    if h1 is None:
        return
    nodes = [s for s in h1.find_all(string=True) if not s.find_parent(class_="mm-nw")]
    for i, s in enumerate(nodes):
        t = headline_text(str(s))
        if i == 0:
            t = re.sub(r"^\s*,\s*", "", t)
        if i == len(nodes) - 1:
            t = re.sub(r"\s*,\s*$", "", t)
        if "\u2011" in t:
            print(f"headline: a Hebrew prefix is joined to a Latin word with a hyphen ({t.strip()[:60]}…) – reword it", file=sys.stderr)
        parts, pos = [], 0
        for m in _HL_TOKEN.finditer(t):
            if m.start() > pos:
                parts.append(NavigableString(t[pos:m.start()]))
            # a Hebrew prefix glued by a non-breaking hyphen stays on the same line as its token
            start = m.start()
            pre = re.search(r"[\u05d0-\u05ea]{1,3}\u2011$", t[pos:start])
            if pre:
                parts[-1] = NavigableString(t[pos:start - len(pre.group(0))]) if start - len(pre.group(0)) > pos else None
                parts = [p for p in parts if p is not None]
            sp = soup.new_tag("span", attrs={"class": "mm-nw"})
            sp.string = (pre.group(0) if pre else "") + m.group(0)
            parts.append(sp); pos = m.end()
        if pos < len(t):
            parts.append(NavigableString(t[pos:]))
        for p in parts:
            s.insert_before(p)
        s.extract()
    style = soup.new_tag("style", attrs={"id": "mm-headline"})
    style.string = HEADLINE_CSS
    (soup.head or soup).append(style)


# ---------------------------------------------------------------- mixed Hebrew/English text (his request, 25.12.2026)
# A source in brackets inside a Hebrew line, "(Yahoo/Motley Fool)", used to break at the line end and show as
# "Yahoo/Motley)" on one line and "(Fool" on the next; a ticker and its move ("MRVL -2.4%") could split apart.
# Every bracketed Latin group becomes one left-to-right unit (kept on one line when short), and a ticker stays
# glued to its number.
_BIDI_HEB = re.compile(r"[\u0590-\u05FF]")
_BIDI_PAREN = re.compile(r"\(([^()\u0590-\u05FF]{1,90})\)")
_BIDI_TICK = re.compile(r"(?<![A-Za-z0-9])([A-Z][A-Z0-9.&/]{0,7})[ \u00a0]$")
_BIDI_TICK_EL = re.compile(r"^[A-Z][A-Z0-9.&/\-]{0,7}$")
BIDI_CSS = (".mm-lt{direction:ltr;unicode-bidi:isolate}.mm-lt.mm-one{white-space:nowrap}"
            ".mm-unit{direction:ltr;unicode-bidi:isolate;white-space:nowrap}"
            ".mm-q1{direction:ltr;unicode-bidi:isolate;white-space:nowrap}"
            ".mm-qb{display:block;direction:ltr;unicode-bidi:isolate;text-align:left;font-style:italic;margin:4px 0}")
_BIDI_OPEN = re.compile(r"\(([^()\u0590-\u05FF]*)$")
_BIDI_CLOSE = re.compile(r"^([^()\u0590-\u05FF]*)\)")
_BIDI_SKIP = {"script", "style", "svg", "code", "pre", "title", "textarea", "head", "h1"}
_BIDI_SHORT = 30   # characters: a bracketed group up to this long never wraps


def _bidi_skip(node):
    for par in node.parents:
        if par.name in _BIDI_SKIP:
            return True
        cl = par.get("class") or []
        if "mm-lt" in cl or "mm-unit" in cl or "mm-bar" in cl or "mm-foot" in cl:
            return True
    return False


def _is_num(el):
    return getattr(el, "name", None) == "span" and "n" in (el.get("class") or [])


def fix_bidi(soup):
    from bs4 import NavigableString, Tag
    body = soup.body or soup
    n = 0

    def unit(cls, text_len=None):
        if cls == "lt":
            c = "mm-lt mm-one" if (text_len or 0) <= _BIDI_SHORT else "mm-lt"
            return soup.new_tag("bdi", attrs={"class": c, "dir": "ltr"})
        return soup.new_tag("span", attrs={"class": "mm-unit"})

    # 1. "(Reuters)" written as plain text inside a Hebrew line
    for s in list(body.find_all(string=True)):
        if _bidi_skip(s) or "(" not in s:
            continue
        t = str(s)
        parts, pos = [], 0
        for m in _BIDI_PAREN.finditer(t):
            if not re.search(r"[A-Za-z]", m.group(1)):
                continue
            if m.start() > pos:
                parts.append(NavigableString(t[pos:m.start()]))
            b = unit("lt", len(m.group(0))); b.string = m.group(0)
            parts.append(b); pos = m.end(); n += 1
        if not parts:
            continue
        if pos < len(t):
            parts.append(NavigableString(t[pos:]))
        for x in parts:
            s.insert_before(x)
        s.extract()

    # 2. brackets around tags: "(<bdi>Yahoo/Motley Fool</bdi>)", "(<b>Al Jazeera</b>, <span class=n>24.12</span>)"
    for par in list(body.find_all(True)):
        if par.name in _BIDI_SKIP or _bidi_skip(par):
            continue
        i = 0
        while i < len(par.contents):
            c = par.contents[i]
            mo = _BIDI_OPEN.search(str(c)) if isinstance(c, NavigableString) else None
            if mo and not _bidi_skip(c):
                inner, j, ok = [], i + 1, False
                while j < len(par.contents) and len(inner) <= 8:
                    d = par.contents[j]
                    if isinstance(d, NavigableString):
                        dt_ = str(d)
                        mc = _BIDI_CLOSE.match(dt_)
                        if mc:
                            ok = True; break
                        if _BIDI_HEB.search(dt_) or "(" in dt_ or ")" in dt_:
                            break
                    elif isinstance(d, Tag):
                        if _BIDI_HEB.search(d.get_text()) or d.name in ("br", "div", "p", "li", "ul", "table"):
                            break
                    inner.append(d); j += 1
                head_t = mo.group(1)
                tail_t = mc.group(1) if ok else ""
                txt = head_t + "".join(x.get_text() if isinstance(x, Tag) else str(x) for x in inner) + tail_t
                if ok and inner and (re.search(r"[A-Za-z]", txt) or any(_is_num(x) for x in inner)):
                    close = par.contents[j]
                    b = unit("lt", len(txt) + 2)
                    c.replace_with(NavigableString(str(c)[:mo.start()]))
                    close.replace_with(NavigableString(str(close)[mc.end():]))
                    b.append(NavigableString("(" + head_t))
                    for x in inner:
                        b.append(x.extract())
                    b.append(NavigableString(tail_t + ")"))
                    par.insert(i + 1, b); n += 1
                    i += 2
                    continue
            i += 1

    # 3. a ticker and its move stay together: "MRVL -2.4%"
    for num in list(body.find_all("span")):
        if not _is_num(num) or _bidi_skip(num):
            continue
        prev = num.previous_sibling
        if isinstance(prev, NavigableString):
            if str(prev) in (" ", "\u00a0"):
                el = prev.previous_sibling
                if isinstance(el, Tag) and el.name in ("span", "b", "strong", "bdi") and _BIDI_TICK_EL.match(el.get_text()) \
                        and not _is_num(el):
                    u = unit("u"); el.insert_before(u)
                    u.append(el.extract()); u.append(prev.extract()); u.append(num.extract()); n += 1
                continue
            m = _BIDI_TICK.search(str(prev))
            if m:
                rest = str(prev)[:m.start()]
                u = unit("u")
                prev.replace_with(NavigableString(rest)) if rest else prev.extract()
                num.insert_before(u)
                u.append(NavigableString(m.group(0)))
                u.append(num.extract()); n += 1
    # 4. English quotes: a short one never wraps, a long one gets its own left-to-right line
    for el in list(body.find_all(["bdi", "q", "span", "i", "em"])):
        if _bidi_skip(el) or el.find(True):
            continue
        t = el.get_text().strip()
        if len(t) < 3 or _BIDI_HEB.search(t) or not re.match(r'^["“\'‘].*["”\'’]$', t) or not re.search(r"[A-Za-z]{2}", t):
            continue
        el["dir"] = "ltr"
        el["class"] = (el.get("class") or []) + (["mm-q1"] if len(t) <= _BIDI_SHORT else ["mm-qb"])
        if len(t) > _BIDI_SHORT:   # its own line: a comma right after it would open the next line
            nx = el.next_sibling
            if isinstance(nx, NavigableString) and re.match(r"^\s*,", nx):
                nx.replace_with(NavigableString(re.sub(r"^\s*,\s*", "", nx)))
        n += 1

    # 5. a list of left-to-right items inside a Hebrew line ("SOX -0.90%, -4.4%", "18.6B, Reuters") reads as one
    #    left-to-right run, so a comma never jumps to the other side of its number
    for par in list(body.find_all(True)):
        if par.name in _BIDI_SKIP or _bidi_skip(par) or par.name in ("table", "tr", "ul", "ol", "thead", "tbody"):
            continue
        kids = list(par.contents)
        i = 0
        while i < len(kids):
            run, j = [], i
            while j < len(kids):
                d = kids[j]
                if isinstance(d, NavigableString):
                    if _BIDI_HEB.search(d) or "(" in d or ")" in d or "\n" in d.strip("\n"):
                        break
                elif isinstance(d, Tag):
                    if d.name in ("br", "div", "p", "li", "ul", "ol", "table", "section", "h2", "h3", "svg") \
                            or _BIDI_HEB.search(d.get_text()) or "mm-qb" in (d.get("class") or []):
                        break
                else:
                    break
                run.append(d); j += 1
            while run and isinstance(run[-1], NavigableString) and not re.search(r"[A-Za-z0-9%$]", run[-1]):
                run.pop()
            while run and isinstance(run[0], NavigableString) and not re.search(r"[A-Za-z0-9%$]", run[0]):
                run.pop(0)
            items = [x for x in run if isinstance(x, Tag)]
            txt = "".join(x.get_text() if isinstance(x, Tag) else str(x) for x in run)
            # a run that opens with a bare number ("85% (FedWatch)", "$45,000. ETH", "200, RSI") or holds a full stop between
            # sentences must keep the Hebrew order: grouping it would put the source before its number (fixed 27.12.2026)
            head_ = run[0].get_text() if run and isinstance(run[0], Tag) else (str(run[0]) if run else "")
            mixed = bool(re.match(r"^[\s$\d.,:%+\-\u2212\u2013]*\d[\s$\d.,:%+\-\u2212\u2013]*(?:bp|[KMBT])?$", head_)) or bool(re.search(r"[.;]\s", txt))
            if len(items) >= 2 and re.search(r"[,;]", txt) and len(run) >= 3 and not mixed:
                b = unit("lt", len(txt))
                run[0].insert_before(b)
                for x in run:
                    b.append(x.extract())
                n += 1
                kids = list(par.contents); i = kids.index(b) + 1
                continue
            i = max(j, i + 1)

    # 6. a Hebrew bracket that opens or closes on a Latin word or a number, "(MP +3.69% אחרי … USAR +4.6%)":
    #    a right-to-left mark just inside the bracket keeps it on the Hebrew side
    texts = [t for t in body.find_all(string=True) if not _bidi_skip(t)]
    def _next_char(idx, pos):
        t = str(texts[idx])[pos:]
        while not t.strip() and idx + 1 < len(texts):
            idx += 1; t = str(texts[idx])
        return t.lstrip()[:1]
    def _prev_char(idx, pos):
        t = str(texts[idx])[:pos]
        while not t.strip() and idx > 0:
            idx -= 1; t = str(texts[idx])
        return t.rstrip()[-1:]
    edits = {}
    for k, t in enumerate(texts):
        st_ = str(t)
        if "(" not in st_ and ")" not in st_:
            continue
        out_, changed = [], False
        for pos, ch in enumerate(st_):
            if ch == ")" and re.match(r"[A-Za-z0-9%$+\-]", _prev_char(k, pos) or " "):
                out_.append("\u200f"); changed = True
            out_.append(ch)
            if ch == "(" and re.match(r"[A-Za-z0-9$+\-\u2212]", _next_char(k, pos + 1) or " "):
                out_.append("\u200f"); changed = True
        if changed:
            edits[k] = "".join(out_)
    for k, v in edits.items():
        texts[k].replace_with(NavigableString(v)); n += 1

    if n:
        st = soup.new_tag("style", attrs={"id": "mm-bidi"})
        st.string = BIDI_CSS
        (soup.head or soup).append(st)
    return n


# the share button (his request, 25.12.2026): opens the phone's share sheet with the briefing's permanent link
# (WhatsApp is one tap), or copies it where there is no share sheet; assets/share.js
SHARE_BTN = ('<button type="button" class="mm-btn mm-share mm-ghost" aria-label="שיתוף הקישור">'
             '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V4m0 0L7.5 8.5M12 4l4.5 4.5M5 13v5a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-5"/></svg>'
             'שיתוף</button>')


# dark is the default for every viewer, whatever their device is set to; a small icon in the top bar switches to light
# (his request, 28.12.2026); assets/theme.js + assets/theme.css
def theme_tags(up):
    return f'<link rel="stylesheet" href="{up}assets/theme.css">\n<script src="{up}assets/theme.js"></script>'


def set_theme(html, up):
    """Adds the dark default and the theme files to a full page. Safe to run again; the content is not touched."""
    def tag(m):
        return re.sub(r"\s+data-theme=(\"[^\"]*\"|'[^']*'|[^\s>]+)", "", m.group(0))[:-1] + ' data-theme="dark">'
    html = re.sub(r"<html\b[^>]*>", tag, html, count=1, flags=re.I)
    if "assets/theme.js" not in html:
        html = html.replace("</head>", theme_tags(up) + "\n</head>", 1)
    return html


def refresh_bars():
    """Give every published page the current site bar (share button, script) without touching its content."""
    from bs4 import BeautifulSoup
    count = 0
    for f in sorted((ROOT / "b").glob("*/index.html")):
        raw = f.read_text(encoding="utf-8")
        soup = BeautifulSoup(raw, "html.parser")
        nav = soup.select_one(".mm-bar .mm-nav")
        if nav is None:
            continue
        changed = False
        if not nav.select_one(".mm-share"):
            pdf = nav.select_one("a.mm-btn")
            frag = BeautifulSoup(SHARE_BTN, "html.parser")
            (pdf.insert_before(frag) if pdf else nav.append(frag)); changed = True
        head = soup.head
        if head is not None and not head.find("script", src=re.compile(r"assets/share\.js$")):
            head.append(BeautifulSoup('<script src="../../assets/share.js" defer></script>', "html.parser")); changed = True
        if changed:
            out = str(soup)
            if not out.lstrip().lower().startswith("<!doctype"):
                out = "<!doctype html>\n" + out
            raw = out
        themed = set_theme(raw, "../../")
        if changed or themed != raw:
            f.write_text(themed, encoding="utf-8"); count += 1
    return count


def clean_page(raw, item, has_pdf):
    from bs4 import BeautifulSoup, Comment
    if "<body" not in raw.lower():  # content-only page (designer output) – wrap it into a full document
        raw = ('<!doctype html><html lang="he"><head><meta charset="utf-8">'
               '<meta name="viewport" content="width=device-width, initial-scale=1"></head><body>' + raw + '</body></html>')
    soup = BeautifulSoup(raw, "html.parser")
    for el in soup.find_all("style", id="mm-layout-fix"):  # recomputed for the public page after the cleanup
        el.decompose()

    # scripts that only work inside Claude (refresh buttons etc.)
    for s in soup.find_all("script"):
        txt = s.string or s.get_text() or ""
        if "window.claude" in txt or "sendPrompt" in txt:
            s.decompose()
    for el_id in ("rf", "rfmsg"):
        for el in soup.find_all(id=el_id):
            parent = el.find_parent("section")
            el.decompose()
            if parent is not None and not parent.get_text(strip=True) and not parent.find(["img", "svg"]):
                parent.decompose()
    for b in soup.find_all("button"):
        if re.search(r"רענון|ריענון|Refresh", b.get_text()):
            b.decompose()
    # links into claude.ai are private to the owner – keep the text, drop the link
    for a in soup.find_all("a", href=True):
        if "claude.ai" in a["href"] or a["href"].startswith("claude:"):
            a.unwrap()
    # the site bar already has the PDF button – drop the page's own PDF pill so there is only one
    for el in soup.find_all(class_="pdfdl"):
        el.decompose()
    # any other PDF link in the page points at the artifact's file name – on the site it is briefing.pdf
    for a in soup.find_all("a", href=True):
        h = a["href"]
        if not re.match(r"^[a-z]+:", h) and h.split("?")[0].lower().endswith(".pdf"):
            a["href"] = "briefing.pdf"
    for m in soup.find_all("meta"):
        if (m.get("name") or "").startswith("claude:"):
            m.decompose()
    # self-hosted fonts instead of Google Fonts
    for l in soup.find_all("link", href=True):
        if "fonts.googleapis.com" in l["href"] or "fonts.gstatic.com" in l["href"]:
            l.decompose()
    # one brand only: the original MONEY MIND logo in the site bar, not the page's drawn icon
    for h in soup.find_all("header", class_="brand"):
        h.decompose()
    for sp in soup.find_all(class_="logo"):
        sp.decompose()
    for c in soup.find_all(string=lambda t: isinstance(t, Comment)):
        c.extract()

    head = soup.head or soup.find("head")
    if head is None:
        head = soup.new_tag("head")
        (soup.html or soup).insert(0, head)
    url = f"{BASE}/b/{item['id']}/"
    title = item["title"]
    desc = item.get("summary") or f"{item['type_label']} · {heb_date(item['date'])} · MONEY MIND"
    head_html = f"""
<meta property="og:type" content="article">
<meta property="og:site_name" content="MONEY MIND">
<meta property="og:locale" content="he_IL">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{url}og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="../../assets/favicon.png">
<link rel="apple-touch-icon" href="../../assets/apple-touch-icon.png">
<link rel="stylesheet" href="../../assets/fonts/fonts.css">
<link rel="stylesheet" href="../../assets/bar.css">
<script src="../../assets/share.js" defer></script>
"""
    head.insert(0, BeautifulSoup(head_html, "html.parser"))
    fix_headline(soup)  # after the head exists: its CSS goes into the head
    fix_bidi(soup)      # bracketed sources and ticker+move as unbroken left-to-right units
    if not head.find("meta", attrs={"name": "viewport"}):
        head.insert(0, BeautifulSoup('<meta name="viewport" content="width=device-width, initial-scale=1">', "html.parser"))
    if not head.find("meta", charset=True):
        head.insert(0, BeautifulSoup('<meta charset="utf-8">', "html.parser"))
    if not soup.find("title"):
        t = soup.new_tag("title"); t.string = title; head.append(t)

    body = soup.body or soup
    pdf_btn = (f'<a class="mm-btn" href="briefing.pdf" download>'
               f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v11m0 0l-4.5-4.5M12 15l4.5-4.5M5 19h14"/></svg>PDF</a>') if has_pdf else ""
    bar = f"""<div class="mm-bar" dir="rtl" lang="he"><div class="mm-in">
<a class="mm-brand" href="../../" aria-label="MONEY MIND – כל הסיכומים"><img src="../../assets/logo.png" alt=""><span class="mm-wm"><b>MONEY MIND</b><i>ELAD YAKOV</i></span></a>
<nav class="mm-nav"><a class="mm-link" href="../../">כל הסיכומים</a>{SHARE_BTN}{pdf_btn}</nav>
</div></div>"""
    foot = f"""<div class="mm-foot" dir="rtl" lang="he"><div class="mm-in">
<p class="mm-disc"><b>הבהרה:</b> {DISCLAIMER}</p>
<p class="mm-own"><a href="../../">MONEY MIND</a> · © {dt.date.today().year} ELAD YAKOV</p>
</div></div>"""
    body.insert(0, BeautifulSoup(bar, "html.parser"))
    body.append(BeautifulSoup(foot, "html.parser"))

    out = str(soup)
    if not out.lstrip().lower().startswith("<!doctype"):
        out = "<!doctype html>\n" + out
    return set_theme(out, "../../")


# ---------------------------------------------------------------- rendering helpers
def _browser():
    from playwright.sync_api import sync_playwright
    p = sync_playwright().start()
    return p, p.chromium.launch()


def _light_pdf_fonts(pg):
    """In the open tab only: same Rubik/Heebo, one file per weight. Chromium draws variable fonts into a PDF as
    shapes, which more than doubles its size. The page file is never touched; on any problem the page's own fonts stay."""
    css = ROOT / "tools" / "pdf_fonts" / "fonts.css"
    try:
        text = re.sub(r"url\((.+?)\)", lambda m: "url(data:font/woff2;base64,"
                      + base64.b64encode((css.parent / m[1]).read_bytes()).decode() + ")", css.read_text(encoding="utf-8"))
        links = 'link[rel="stylesheet"][href*="assets/fonts/fonts.css"]'
        if not pg.locator(links).count():
            return
        pg.add_style_tag(content=text)
        pg.evaluate("s => document.querySelectorAll(s).forEach(l => l.remove())", links)
    except Exception as ex:
        print("light pdf fonts skipped:", ex, file=sys.stderr)


def make_pdf(page_path, pdf_path):
    p, b = _browser()
    try:
        pg = b.new_page(viewport={"width": 820, "height": 1200}, color_scheme="dark")
        pg.goto(page_path.resolve().as_uri(), wait_until="load")
        pg.emulate_media(media="screen", color_scheme="dark")
        pg.add_style_tag(content=(
            ".mm-bar{position:static!important;box-shadow:none!important}.mm-nav{display:none!important}"
            ".mm-theme,.pdfdl,#rf,#rfmsg,.more>summary::after{display:none!important}"
            # whole sections/tables may span pages (keeping them whole left blank pages); small blocks stay whole
            "tr,li,figure,.card,.kpi,.tile,.box,.fig,.chart,.deep,.leg,.cbox,.cfig,.sig,.bp{break-inside:avoid}"
            "h1,h2,h3{break-after:avoid;break-inside:avoid}.mm-foot{break-inside:avoid}"))
        pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")  # the PDF is the full version
        _light_pdf_fonts(pg)
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(700)
        pg.pdf(path=str(pdf_path), format="A4", print_background=True,
               margin={"top": "12mm", "bottom": "12mm", "left": "10mm", "right": "10mm"})
    finally:
        b.close(); p.stop()


# ---------------------------------------------------------------- phone check (every publish)
_PHONE_JS = r"""
() => {
  const vw = document.documentElement.clientWidth, out = [], seen = new Set();
  const path = el => { const parts = []; while (el && el !== document.body) { const p = el.parentElement;
      parts.unshift(el.tagName.toLowerCase() + ':nth-child(' + ([...p.children].indexOf(el) + 1) + ')'); el = p; }
    return 'body>' + parts.join('>'); };
  for (const el of document.querySelectorAll('p,li,td,dd,h3,h4,span,div')) {
    const t = (el.innerText || '').trim(); if (t.length < 25) continue;
    const r = el.getBoundingClientRect(); if (!r.width || r.width >= 160) continue;
    if (el.closest('svg,table,.mm-bar,.mm-foot')) continue;
    // the multi-column container that squeezes it
    let c = el.parentElement;
    while (c && c !== document.body) { const cs = getComputedStyle(c);
      const cols = cs.display.includes('grid') ? cs.gridTemplateColumns.split(' ').filter(Boolean).length
                 : (cs.display.includes('flex') && !cs.flexDirection.startsWith('column') && cs.flexWrap === 'nowrap' && c.children.length > 1) ? 2 : 1;
      if (cols > 1) break; c = c.parentElement; }
    if (!c || c === document.body) continue;
    const sel = path(c); if (seen.has(sel)) continue; seen.add(sel);
    out.push({sel, flex: getComputedStyle(c).display.includes('flex'), sample: t.slice(0, 40), w: Math.round(r.width)});
  }
  return {vw, sw: document.documentElement.scrollWidth, narrow: out};
}
"""


def phone_check(page_path, width=390):
    """Render the public page at phone width. Any multi-column grid/flex that squeezes text into a column
    narrower than 160px is forced to one column on phones (CSS added to the page). Returns warnings."""
    p, b = _browser()
    warns = []
    try:
        def run():
            pg = b.new_page(viewport={"width": width, "height": 900}, color_scheme="dark")
            pg.goto(page_path.resolve().as_uri(), wait_until="load"); pg.wait_for_timeout(300)
            pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
            r = pg.evaluate(_PHONE_JS); pg.close(); return r
        r = run()
        if r["narrow"]:
            rules = []
            for n in r["narrow"]:
                rules.append(n["sel"] + (
                    "{flex-direction:column!important}" if n["flex"] else "{grid-template-columns:minmax(0,1fr)!important}"))
                warns.append(f"phone: stacked a {n['w']}px column ({n['sample']}…)")
            css = "<style id=\"mm-phone-fix\">@media(max-width:700px){" + "".join(rules) + "}</style>"
            html = page_path.read_text(encoding="utf-8").replace("</head>", css + "</head>", 1)
            page_path.write_text(html, encoding="utf-8")
            r = run()
            for n in r["narrow"]:
                warns.append(f"phone: STILL narrow {n['w']}px ({n['sample']}…)")
        if r["sw"] > r["vw"] + 1:
            warns.append(f"phone: sideways scroll {r['sw']}px > {r['vw']}px")
    finally:
        b.close(); p.stop()
    return warns


def make_og(item, out_path):
    fonts = (ROOT / "assets/fonts/fonts.css").resolve().as_uri()
    logo = (ROOT / "assets/logo.png").resolve().as_uri()
    summ = item.get("summary") or ""
    when = f"{day_name(item['date'])} · {heb_date(item['date'])}" + (f" · {item['time']}" if item.get("time") else "")
    doc = f"""<!doctype html><html dir="rtl" lang="he"><head><meta charset="utf-8">
<link rel="stylesheet" href="{fonts}"><style>
*{{box-sizing:border-box;margin:0}}
body{{width:1200px;height:630px;overflow:hidden;font-family:Heebo,sans-serif;color:#f4efe3;
background:radial-gradient(900px 520px at 88% 8%,#1f3a2c 0%,rgba(31,58,44,0) 60%),linear-gradient(160deg,#0b0e13 0%,#11151d 60%,#0b0e13 100%)}}
.wrap{{position:absolute;inset:0;padding:64px 72px;display:flex;flex-direction:column}}
.top{{display:flex;align-items:center;gap:22px}}
.top img{{height:112px}}
.wm{{font:700 46px Rubik,sans-serif;letter-spacing:.08em;color:#e6b84c;direction:ltr}}
.nm{{font:600 24px Rubik,sans-serif;letter-spacing:.14em;color:#cfd3dc;direction:ltr;margin-top:6px}}
.chip{{margin-top:40px;align-self:flex-start;font:600 30px Rubik,sans-serif;color:#0b0e13;background:#e6b84c;border-radius:999px;padding:8px 26px}}
h1{{margin-top:22px;font:700 66px/1.12 Rubik,sans-serif;color:#fff}}
p{{margin-top:18px;font:500 32px/1.35 Heebo,sans-serif;color:#cfd3dc;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:10px;background:linear-gradient(90deg,#3ccf8e,#e6b84c)}}
</style></head><body><div class="wrap">
<div class="top"><img src="{logo}" alt=""><div><div class="wm">MONEY MIND</div><div class="nm">ELAD YAKOV</div></div></div>
<div class="chip">{e(item['type_label'])}</div>
<h1>{e(when)}</h1>
<p>{e(summ)}</p>
</div><div class="bar"></div></body></html>"""
    tmp = out_path.parent / "_og.html"
    tmp.write_text(doc, encoding="utf-8")
    p, b = _browser()
    try:
        pg = b.new_page(viewport={"width": 1200, "height": 630})
        pg.goto(tmp.resolve().as_uri(), wait_until="load")
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(out_path), type="jpeg", quality=86)
    finally:
        b.close(); p.stop(); tmp.unlink(missing_ok=True)


# ---------------------------------------------------------------- site pages
def head_common(title, desc, url, og, depth):
    up = "../" * depth
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MONEY MIND">
<meta property="og:locale" content="he_IL">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b0e13">
<link rel="icon" href="{up}assets/favicon.png">
<link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
<link rel="stylesheet" href="{up}assets/fonts/fonts.css">"""


def card(it, big=False):
    when = f"{day_name(it['date'])} · {heb_date(it['date'])}" + (f" · <span class=\"n\">{e(it['time'])}</span>" if it.get("time") else "")
    pdf = f'<a class="pdf" href="b/{it["id"]}/briefing.pdf" download aria-label="הורדת PDF – {e(it["title"])}">PDF</a>' if it.get("pdf") else ""
    cls = "card big" if big else "card"
    return f"""<article class="{cls}" data-type="{e(it['type'])}">
<a class="hit" href="b/{it['id']}/"><span class="chip t-{e(it['type'])}">{e(it['type_label'])}</span>
<h3>{e(it['title'])}</h3>
<p class="when">{when}</p>
{f'<p class="sum">{e(it["summary"])}</p>' if it.get("summary") else ""}
{'<span class="go">לקריאת הסיכום ←</span>' if big else ""}</a>{pdf}
</article>"""


def build_index(items):
    items = sorted(items, key=sort_key, reverse=True)
    latest = items[0] if items else None
    present = [t for t in TYPES if any(i["type"] == t for i in items)]
    chips = '<button class="f on" data-f="all" aria-pressed="true">הכול</button>' + "".join(
        f'<button class="f" data-f="{t}" aria-pressed="false">{TYPES[t]["label"]}</button>' for t in present)
    groups, cur = [], None
    for it in items[1:]:
        if it["date"] != cur:
            cur = it["date"]; groups.append((cur, []))
        groups[-1][1].append(it)
    arch = "".join(
        f'<section class="day"><h2 class="dh"><span>{day_name(d)}</span> <span class="n">{heb_date(d)}</span></h2><div class="list">'
        + "".join(card(i) for i in lst) + "</div></section>" for d, lst in groups)
    quick = "".join(
        f'<a class="q" href="latest/{t}/">{TYPES[t]["last"]}</a>' for t in present)
    og = f"{BASE}/b/{latest['id']}/og.jpg" if latest else f"{BASE}/assets/og-default.jpg"
    desc = "סיכומי שוק, הכנות למסחר וסקירות של אלעד יעקב – וול סטריט, חוזים, טק ו-AI, אנרגיה, ריבית וסנטימנט."
    page = f"""<!doctype html>
<html lang="he" dir="rtl" data-theme="dark"><head>
{head_common("MONEY MIND – סיכומי שוק", desc, BASE + "/", og, 0)}
<link rel="stylesheet" href="assets/site.css">
{theme_tags("")}
</head><body>
<div class="ghero"><canvas id="globe" role="img" aria-label="גלובוס מסתובב עם מרכזי המסחר בעולם, מוקף בטבעת של נרות יפניים"></canvas>{"".join(f'<span class="lab" aria-hidden="true">{c}</span>' for c in ("ניו יורק", "לונדון", "תל אביב", "הונג קונג", "טוקיו"))}
<header class="top"><div class="in">
<a class="brand" href="./"><img src="assets/logo.png" alt=""><span class="wmb"><span class="wm">MONEY MIND</span><span class="by">ELAD YAKOV</span></span></a>
</div></header>
<div class="in"><section class="hero txt">
<p class="kick">סיכומי שוק · וול סטריט · בעברית</p>
<h1>כל מה שצריך לדעת לפני ואחרי המסחר</h1>
<p class="lead">בריפינג בוקר, הכנה לפתיחה, עדכונים שוטפים וסקירות שבועיות. נפתח בכל טלפון ובכל דפדפן.</p>
</section></div>
<div id="grab" tabindex="0" role="application" aria-label="גלובוס: גוררים לצדדים, או משתמשים בחיצים"></div></div>
<main class="in">
{f'<section class="latest"><h2 class="sh">הסיכום האחרון</h2>{card(latest, True)}</section>' if latest else '<p class="empty">הסיכום הראשון יעלה בקרוב.</p>'}
{f'<nav class="quick" aria-label="קיצורים">{quick}</nav>' if quick else ""}
{f'<section class="arch"><div class="ah"><h2 class="sh">ארכיון</h2><div class="filters" role="group" aria-label="סינון לפי סוג">{chips}</div></div>{arch}</section>' if arch else ""}
</main>
<footer class="foot"><div class="in">
<p><b>הבהרה:</b> {DISCLAIMER}</p>
<p class="own">MONEY MIND · © {dt.date.today().year} ELAD YAKOV</p>
</div></footer>
<script>
(function(){{var bs=document.querySelectorAll('.f');bs.forEach(function(b){{b.addEventListener('click',function(){{
var f=b.dataset.f;bs.forEach(function(x){{x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b)}});
document.querySelectorAll('.arch .card').forEach(function(c){{c.hidden=!(f==='all'||c.dataset.type===f)}});
document.querySelectorAll('.arch .day').forEach(function(d){{d.hidden=!d.querySelector('.card:not([hidden])')}});
}})}})}})();
</script>
<script src="assets/globe.js" defer></script>
</body></html>"""
    (ROOT / "index.html").write_text(page, encoding="utf-8")


def redirect_page(path, it, depth, label):
    url = f"{BASE}/{path}"
    target = f"{'../' * depth}b/{it['id']}/"
    title = f"{label} · {it['title']}" if label else it["title"]
    page = f"""<!doctype html>
<html lang="he" dir="rtl"><head>
{head_common(it['title'], it.get('summary') or it['type_label'], url, f"{BASE}/b/{it['id']}/og.jpg", depth)}
<meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="{BASE}/b/{it['id']}/">
<script>location.replace({json.dumps(target)});</script>
<style>body{{font:500 18px Heebo,sans-serif;background:#0b0e13;color:#f4efe3;display:grid;place-items:center;min-height:100vh;margin:0}}a{{color:#e6b84c}}</style>
</head><body><p>פותח את <a href="{target}">{e(title)}</a>…</p></body></html>"""
    d = ROOT / path
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, encoding="utf-8")


def build_latest(items):
    items = sorted(items, key=sort_key, reverse=True)
    if not items:
        return
    redirect_page("latest/", items[0], 1, "")
    for t in TYPES:
        lst = [i for i in items if i["type"] == t]
        if lst:
            redirect_page(f"latest/{t}/", lst[0], 2, TYPES[t]["last"])


def rebuild():
    items = load()
    build_index(items)
    build_latest(items)


# ---------------------------------------------------------------- main
def link_weekly(items, bid):
    """Links the pair; returns the id of the other page if it exists."""
    import weekly_series
    weekly_series.link(items, bid)
    return next((i for i in weekly_series.pair(items, bid) if i and i != bid), None)


def refresh_page(bid):
    from layout_check import check
    page = ROOT / "b" / bid / "index.html"
    _, left = check(page)
    print(f"{bid}: layout", "clean" if not left else f"NOT CLEAN {left}", file=sys.stderr)
    make_pdf(page, page.parent / "briefing.pdf")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", choices=list(TYPES))
    ap.add_argument("--date", help="YYYY-MM-DD (תאריך המסחר / הסיכום)")
    ap.add_argument("--time", help="HH:MM שעון ישראל (לעדכונים שוטפים)")
    ap.add_argument("--title")
    ap.add_argument("--summary", default="")
    ap.add_argument("--html", help="נתיב לקובץ ה-HTML של הסיכום")
    ap.add_argument("--pdf", help="נתיב ל-PDF (אם אין – יופק מהעמוד)")
    ap.add_argument("--id", help="מזהה ידני (ברירת מחדל: תאריך-סוג[-שעה])")
    ap.add_argument("--source", help="slug של הארטיפקט המקורי (למניעת כפילויות)")
    ap.add_argument("--source-version", help="גרסת הארטיפקט המקורי")
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--refresh-bars", action="store_true", help="מעדכן את הפס העליון (כפתור שיתוף, מצב כהה) בכל העמודים שפורסמו")
    ap.add_argument("--fix-bidi", metavar="FILE", help="מתקן במקום סוגריים/טיקרים בעמוד (גם לעמוד הארטיפקט)")
    ap.add_argument("--link-weekly", metavar="ID", help="מחבר סיכום שבועי והכנה לשבוע שכבר פורסמו (חלק 1 וחלק 2)")
    a = ap.parse_args()

    if a.link_weekly:
        o = link_weekly(load(), a.link_weekly)
        for i in (a.link_weekly, o):
            if i: refresh_page(i)
        print("linked:", a.link_weekly, "<->", o); return

    if a.fix_bidi:
        from bs4 import BeautifulSoup
        f = Path(a.fix_bidi); raw = f.read_text(encoding="utf-8")
        soup = BeautifulSoup(raw, "html.parser")
        for el in soup.find_all("style", id="mm-bidi"):
            el.decompose()
        cnt = fix_bidi(soup)
        out_ = str(soup)
        if raw.lstrip().lower().startswith("<!doctype") and not out_.lstrip().lower().startswith("<!doctype"):
            out_ = "<!DOCTYPE html>\n" + out_
        f.write_text(out_, encoding="utf-8"); print(f"bidi: {cnt} units"); return
    if a.refresh_bars:
        print(f"bars refreshed: {refresh_bars()} pages"); return
    if a.rebuild:
        rebuild(); print("rebuilt"); return
    for req in ("type", "date", "title", "html"):
        if not getattr(a, req):
            ap.error(f"--{req} חובה")
    dt.date.fromisoformat(a.date)

    bid = a.id or (f"{a.date}-{a.type}" + (f"-{a.time.replace(':', '')}" if a.time and a.type in ("update", "special", "setup") else ""))
    bid = re.sub(r"[^a-z0-9-]", "", bid.lower())
    out = ROOT / "b" / bid
    out.mkdir(parents=True, exist_ok=True)
    item = {"id": bid, "type": a.type, "type_label": TYPES[a.type]["label"], "date": a.date,
            "time": a.time or "", "title": a.title.strip(), "summary": (a.summary or "").strip(),
            "published_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "source": a.source or "", "source_version": a.source_version or ""}

    raw = Path(a.html).read_text(encoding="utf-8")
    has_pdf_src = bool(a.pdf and Path(a.pdf).exists())
    (out / "index.html").write_text(clean_page(raw, item, True), encoding="utf-8")
    # weekly review + weekly prep are one series in two parts: link them both ways (tools/weekly_series.py)
    partner = None
    if a.type in ("weekly-review", "weekly-prep"):
        partner = link_weekly([i for i in load() if i["id"] != bid] + [item], bid)
    # phone check on every publish: squeezed multi-column blocks are stacked to one column on phones
    try:
        for w in phone_check(out / "index.html"):
            print(w, file=sys.stderr)
    except Exception as ex:
        print("phone check failed:", ex, file=sys.stderr)
    # layout check at every screen width: overlaps, spills, empty KPI cells – fixed in the page, before the PDF
    layout = "clean"
    try:
        from layout_check import check
        fixed, left = check(out / "index.html")
        for x in fixed: print("layout fixed:", x, file=sys.stderr)
        for x in left: print("LAYOUT NOT CLEAN:", x, file=sys.stderr)
        layout = "clean" if not left else f"NOT CLEAN – {len(left)} problems, fix the HTML and publish again"
    except Exception as ex:
        layout = f"NOT CHECKED – {ex}"
        print("layout check failed:", ex, file=sys.stderr)
    # the PDF is always made from the public page, so it carries the same single logo, name and closing disclaimer
    try:
        make_pdf(out / "index.html", out / "briefing.pdf")
    except Exception as ex:  # fall back to the briefing's own PDF if rendering fails
        if not has_pdf_src:
            raise
        print("pdf render failed, using supplied pdf:", ex, file=sys.stderr)
        shutil.copyfile(a.pdf, out / "briefing.pdf")
    if partner:  # the other part changed too: check it and refresh its PDF
        refresh_page(partner)
    item["pdf"] = True
    make_og(item, out / "og.jpg")

    items = [i for i in load() if i["id"] != bid] + [item]
    save(items)
    rebuild()
    print(json.dumps({"id": bid, "url": f"{BASE}/b/{bid}/", "latest": f"{BASE}/latest/",
                      "pdf": f"{BASE}/b/{bid}/briefing.pdf", "layout": layout}, ensure_ascii=False))


if __name__ == "__main__":
    main()

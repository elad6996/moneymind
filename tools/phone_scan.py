#!/usr/bin/env python3
"""Every page on every common phone size: text over text, text cut or off screen, sideways scroll, broken images, JS errors.

    python3 tools/phone_scan.py            # the whole site (home + all briefings)
    python3 tools/phone_scan.py <id> ...   # only these briefings
publish.py runs it on every new page (field "phones"). Folded parts are checked open and closed. The sizes are emulated
in Chromium, so this checks the layout and not Safari itself. Labels inside one chart are not compared with each other.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIZES = [(280, 653), (320, 568), (344, 882), (360, 780), (360, 585), (375, 667), (390, 844), (393, 852), (402, 874), (412, 915),
         (430, 932), (440, 956), (480, 1040), (673, 841), (640, 360), (844, 390), (956, 440)]

JS = r"""()=>{const o=[],vw=document.documentElement.clientWidth,sw=document.documentElement.scrollWidth;if(sw>vw+1)o.push(['scroll',sw-vw]);
const vis=e=>{for(let d=e.closest('details:not([open])');d;d=d.parentElement.closest('details:not([open])')){const m=d.querySelector(':scope>summary');if(!m||!m.contains(e))return false}if(e.checkVisibility&&!e.checkVisibility({contentVisibilityAuto:false}))return false;const c=getComputedStyle(e);return e.getClientRects().length&&c.visibility!='hidden'&&+c.opacity>0.05};
const clipX=e=>{for(let p=e.parentElement;p&&p!==document.body;p=p.parentElement){const x=getComputedStyle(p).overflowX;if(x=='auto'||x=='scroll')return true}return false};
const T=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
while(n=w.nextNode()){if(!n.data.trim())continue;const e=n.parentElement;if(e.closest('script,style,noscript,[aria-hidden=true],.sr-only,canvas'))continue;if(!vis(e))continue;
 const g=document.createRange();g.selectNodeContents(n);const svg=!!e.closest('svg');
 for(const r of g.getClientRects()){if(r.width<2||r.height<2)continue;
  if((r.left<-1||r.right>vw+1)&&!clipX(e))o.push(['offscreen',n.data.trim().slice(0,30)]);
  T.push({l:r.left,r:r.right,t:r.top+scrollY,b:r.bottom+scrollY,e,s:n.data.trim().slice(0,22),v:svg,fix:!!e.closest('.mm-bar,#mm-toast')})}
 const fs=parseFloat(getComputedStyle(e).fontSize);if(!svg&&fs<9)o.push(['tiny '+fs,n.data.trim().slice(0,30)])}
T.sort((a,b)=>a.t-b.t);
for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length&&T[j].t<T[i].b;j++){const a=T[i],b=T[j];if(a.e===b.e||a.fix!=b.fix||(a.v&&b.v))continue;
 const x=Math.min(a.r,b.r)-Math.max(a.l,b.l),y=Math.min(a.b,b.b)-Math.max(a.t,b.t),h=Math.min(a.b-a.t,b.b-b.t);if(x>3&&y>h*.45)o.push(['overlap',a.s+' × '+b.s])}
for(const e of document.querySelectorAll('body *')){const c=getComputedStyle(e);if((c.overflowX=='hidden'||c.overflowX=='clip')&&e.scrollWidth>e.clientWidth+2&&e.clientWidth>0&&e.innerText&&e.innerText.trim()&&vis(e)&&!e.closest('svg'))o.push(['cut',(e.className||e.tagName)+': '+e.innerText.trim().slice(0,24)])}
for(const i of document.images)if(i.complete&&!i.naturalWidth)o.push(['img',i.src]);
return o}"""


def scan(files):
    from playwright.sync_api import sync_playwright
    found = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for f in files:
            bad = {}
            c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            pg = c.new_page()
            pg.on("pageerror", lambda e: bad.setdefault("JS: " + str(e)[:80], []))
            pg.goto(Path(f).resolve().as_uri(), wait_until="load"); pg.wait_for_timeout(400)
            for w, h in SIZES:
                pg.set_viewport_size({"width": w, "height": h}); pg.wait_for_timeout(80)
                for is_open in (False, True):
                    pg.evaluate("o => document.querySelectorAll('details').forEach(d => d.open = o)", is_open)
                    for kind, what in pg.evaluate(JS):
                        ws = bad.setdefault(f"{kind}: {what}", [])
                        if w not in ws: ws.append(w)
            c.close()
            if bad: found[str(f)] = [f"{k} @ {','.join(map(str, v))}" for k, v in bad.items()]
        b.close()
    return found


if __name__ == "__main__":
    ids = sys.argv[1:]
    files = [ROOT / "b" / i / "index.html" for i in ids] or [ROOT / "index.html", *sorted((ROOT / "b").glob("*/index.html"))]
    res = scan(files)
    for f, rows in res.items():
        print("##", Path(f).relative_to(ROOT)); print("\n".join("   " + r for r in rows[:20]))
    print(f"{len(files)} pages, {len(SIZES)} sizes: " + ("all clean" if not res else f"{len(res)} pages with problems"))

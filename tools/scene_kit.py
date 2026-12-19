"""Build seek()-based HTML scenes (BriefAI style). page(body, js, dur, w, h, bg) -> html str.
JS helpers available in scenes: cl, eo (easeOutCubic), back (easeOutBack), lerp, $ (getElementById),
show(el,t,t0,dur=.35,dy=30) fade+rise, pop(el,t,t0) scale pop. Write window.seek=(t)=>{...}."""
import base64,os
D=os.path.dirname(__file__)
def fonts():
    return ''.join(f"@font-face{{font-family:Inter;font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(open(f'{D}/fonts/inter-latin-{w}-normal.woff2','rb').read()).decode()}) format('woff2')}}\n" for w in (500,700,900))
BASE_CSS="""
html,body{margin:0;width:%(w)dpx;height:%(h)dpx;overflow:hidden;background:%(bg)s;font-family:Inter,Arial,sans-serif;color:#fff}
*{box-sizing:border-box}
.abs{position:absolute}.nw{white-space:nowrap}
.kick{font-size:30px;font-weight:700;letter-spacing:6px;color:#ffb020}
.h1{font-size:92px;font-weight:900;line-height:1.02}
.pill{display:inline-flex;align-items:center;gap:14px;padding:14px 28px;border-radius:999px;font-weight:700;font-size:34px;white-space:nowrap}
.ok{background:#22c55e22;color:#4ade80;border:3px solid #22c55e}
.bad{background:#ef444422;color:#f87171;border:3px solid #ef4444}
.neu{background:#ffffff14;color:#dbe4ff;border:3px solid #ffffff33}
.amber{color:#ffb020}
.card{background:#121a33;border:2px solid #2a3866;border-radius:28px;box-shadow:0 30px 80px #0008}
.strike{position:relative}.strike:after{content:'';position:absolute;left:-4%;top:52%;height:8px;border-radius:4px;background:#ef4444;width:var(--sw,0%)}
"""
BG_DARK="radial-gradient(1200px 700px at 30% 20%,#1d2a55 0%,#0b1020 60%)"
JS_HELP="""
const cl=x=>Math.max(0,Math.min(1,x));const eo=x=>1-Math.pow(1-cl(x),3);
const back=x=>{x=cl(x);const c=1.70158;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const lerp=(a,b,p)=>a+(b-a)*p;const $=id=>document.getElementById(id);
const show=(el,t,t0,d=.35,dy=30)=>{const p=eo((t-t0)/d);el.style.opacity=cl((t-t0)/(d*.7));el.style.transform=`translateY(${(1-p)*dy}px)`};
const pop=(el,t,t0,d=.4)=>{const p=back((t-t0)/d);el.style.opacity=cl((t-t0)/(d*.5));el.style.transform=`scale(${.5+.5*p})`};
"""
def page(body,js,dur,w=1920,h=1080,bg=None,transparent=False,fps=30,extra_css=""):
    bg='transparent' if transparent else (bg or "#0b1020")
    grid='' if transparent else f'<div class="abs" style="inset:0;background:{BG_DARK}"></div><div class="abs" id="__grid" style="inset:-80px 0 0 0;background-image:linear-gradient(#ffffff08 1px,transparent 1px),linear-gradient(90deg,#ffffff08 1px,transparent 1px);background-size:80px 80px"></div>'
    gridjs='' if transparent else "const __s=window.seek;window.seek=t=>{$('__grid').style.transform=`translateY(${(t*8)%80}px)`;__s(t)};"
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{fonts()}{BASE_CSS.replace("%(w)d",str(w)).replace("%(h)d",str(h)).replace("%(bg)s",bg)}{extra_css}</style></head><body>{grid}{body}
<script>{JS_HELP}window.DUR={dur};window.FPS={fps};{js};{gridjs};window.READY=document.fonts.ready;seek(0);</script></body></html>"""

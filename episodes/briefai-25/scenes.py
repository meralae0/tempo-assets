import sys,json,os
sys.path.insert(0,'/home/claude/tempo-assets/tools'); from scene_kit import page
D=json.load(open('scene_dur.json')) if os.path.exists('scene_dur.json') else {}
def d(k,v): return D.get(k,v)
S={}
# 1 hook overlay (alpha) over the DM video
S['hook_ov']=page("""
<div class="abs card" id="c" style="left:70px;top:70px;padding:34px 40px;width:620px;background:#0b1020e6">
 <div class="kick">ONE SENTENCE IN</div>
 <div id="q" class="nw" style="font-size:30px;font-weight:500;color:#c8d2ee;margin-top:12px;overflow:hidden">"How NASA still talks to Voyager 1"</div>
 <div style="height:3px;background:#2a3866;margin:22px 0"></div>
 <div class="kick" style="color:#4ade80">OUT, 10 MIN LATER</div>
 <div id="list" style="margin-top:14px"></div>
</div>""","""
const items=['4:30 video, 1080p','Script + voiceover','Captions + music','Title, tags, 8 chapters'];
$('list').innerHTML=items.map((x,i)=>`<div id="i${i}" class="nw" style="font-size:36px;font-weight:700;margin:10px 0"><span style="color:#4ade80">✓</span> ${x}</div>`).join('');
const q=$('q');const full=q.textContent;
window.seek=t=>{show($('c'),t,.1,.4,-30);q.textContent=full.slice(0,Math.round(cl((t-.5)/1.2)*full.length));
 items.forEach((x,i)=>show($('i'+i),t,2.0+i*.35,.35,20));
 const o=1-cl((t-(window.DUR-.5))/.5);$('c').style.opacity=Math.min($('c').style.opacity,o)};
""",d('hook_ov',8),transparent=True)
# 2 free plan card (Plori)
S['free']=page("""
<div class="abs" style="left:140px;top:170px"><div class="kick" id="k">NEW ON TAAFT · DEC 16, 2026</div>
<div class="h1 nw" id="t" style="margin-top:14px">Digital Maker <span class="amber">AI</span></div>
<div class="nw" id="s" style="font-size:40px;color:#9fb0d8;margin-top:18px;font-weight:500">Topic in → finished faceless video out</div></div>
<div class="abs" style="left:140px;top:600px;display:flex;gap:26px">
<div class="pill ok" id="p0">✓ No credit card</div><div class="pill neu" id="p1">1 free video per type</div><div class="pill bad" id="p2">Watermark</div></div>
""","""window.seek=t=>{show($('k'),t,.1);show($('t'),t,.3,.45,50);show($('s'),t,.7);['p0','p1','p2'].forEach((p,i)=>pop($(p),t,1.6+i*.5))};""",d('free',7))
# 4 timer overlay (alpha) on sped-up wait
S['timer_ov']=page("""
<div class="abs card" id="c" style="right:70px;top:70px;padding:30px 44px;width:560px;text-align:right;background:#0b1020e6">
 <div class="kick" style="color:#9fb0d8">GENERATION TIME</div>
 <div id="v" style="font-size:140px;font-weight:900;font-variant-numeric:tabular-nums;line-height:1.05">0:00</div>
 <div class="nw" style="font-size:32px;font-weight:700;color:#9fb0d8"><span id="pr" class="strike">promised 3–6 min</span></div>
 <div class="pill neu" id="x" style="margin-top:18px;font-size:28px;padding:8px 20px">⏩ sped up ×70</div>
</div>""","""
window.seek=t=>{show($('c'),t,0,.4,-30);const D=window.DUR;const p=cl((t-.3)/(D-1.8));const s=Math.round(p*600);
$('v').textContent=Math.floor(s/60)+':'+String(s%60).padStart(2,'0');$('v').style.color=s>360?'#f87171':'#fff';
$('pr').style.setProperty('--sw',(eo((s-360)/40)*108)+'%');pop($('x'),t,.6)};""",d('timer_ov',8),transparent=True)
# 5 stats card (Plori)
S['stats']=page("""
<div class="abs" style="left:140px;top:120px"><div class="kick" id="k">WHAT YOU GET</div></div>
<div class="abs" style="left:140px;top:200px;display:grid;grid-template-columns:780px 780px;gap:40px">
 <div class="card" id="a" style="padding:40px"><div style="font-size:30px;color:#9fb0d8;font-weight:700">LENGTH</div>
  <div class="nw" style="font-size:96px;font-weight:900;margin-top:8px"><span class="strike" id="ask" style="color:#9fb0d8;font-size:60px">5:00</span> <span id="got" class="amber">4:30</span></div></div>
 <div class="card" id="b" style="padding:40px"><div style="font-size:30px;color:#9fb0d8;font-weight:700">SCENES</div><div style="font-size:96px;font-weight:900;margin-top:8px" id="sc">0</div></div>
 <div class="card" id="c" style="padding:40px"><div style="font-size:30px;color:#9fb0d8;font-weight:700">EDITOR</div><div class="nw" style="font-size:44px;font-weight:900;margin-top:20px">Rewrite · swap · re-render</div></div>
 <div class="card" id="e" style="padding:40px"><div style="font-size:30px;color:#9fb0d8;font-weight:700">YOUTUBE PACK</div><div class="nw" style="font-size:44px;font-weight:900;margin-top:20px">Title · tags · <span class="amber" id="ch">0</span> chapters</div></div>
</div>""","""window.seek=t=>{show($('k'),t,.1);['a','b','c','e'].forEach((x,i)=>pop($(x),t,.3+i*.35,.45));
$('ask').style.setProperty('--sw',(eo((t-1.2)/.4)*108)+'%');$('got').style.opacity=cl((t-1.5)/.3);
$('sc').textContent=Math.round(eo((t-.7)/1.4)*25);$('ch').textContent=Math.round(eo((t-1.6)/1)*8)};""",d('stats',9))
# 7 fact check (Plori)
S['fact']=page("""
<div class="abs" style="left:140px;top:110px"><div class="kick" id="k" style="color:#f87171">FACT CHECK</div>
<div class="h1 nw" id="t" style="font-size:80px;margin-top:10px">What the AI wrote vs. reality</div></div>
<div class="abs card" id="r1" style="left:140px;top:360px;width:1640px;padding:34px 44px">
 <div style="font-size:28px;color:#9fb0d8;font-weight:700">SIGNAL TIME TO VOYAGER 1 · SCRIPT</div>
 <div style="display:flex;align-items:center;gap:40px;margin-top:14px">
  <div class="nw" style="font-size:64px;font-weight:900"><span class="strike" id="a1">≈ 23 hours</span></div>
  <div class="pill bad" id="x1">✗ out of date</div><div style="font-size:60px;color:#9fb0d8" id="ar1">→</div>
  <div class="nw" id="g1" style="font-size:64px;font-weight:900;color:#4ade80">24 h · 1 light-day</div></div>
 <div class="nw" id="src1" style="font-size:26px;color:#9fb0d8;margin-top:12px">NASA · reached on Nov 18, 2026 — a month before the test</div></div>
<div class="abs card" id="r2" style="left:140px;top:700px;width:1640px;padding:34px 44px">
 <div style="font-size:28px;color:#9fb0d8;font-weight:700">TIME FOR A REPLY · YOUTUBE DESCRIPTION</div>
 <div style="display:flex;align-items:center;gap:40px;margin-top:14px">
  <div class="nw" style="font-size:64px;font-weight:900"><span class="strike" id="a2">almost 2 more days</span></div>
  <div class="pill bad" id="x2">✗ wrong</div><div style="font-size:60px;color:#9fb0d8" id="ar2">→</div>
  <div class="nw" id="g2" style="font-size:64px;font-weight:900;color:#4ade80">1 day</div></div></div>
""","""const T2=15.0;window.seek=t=>{show($('k'),t,.1);show($('t'),t,.3,.45,40);
show($('r1'),t,.9,.45,40);$('a1').style.setProperty('--sw',(eo((t-2.2)/.4)*108)+'%');pop($('x1'),t,2.4);show($('ar1'),t,5.3,.3,0);pop($('g1'),t,5.6,.5);show($('src1'),t,6.4,.4,10);
show($('r2'),t,T2,.45,40);$('a2').style.setProperty('--sw',(eo((t-T2-2.2)/.4)*108)+'%');pop($('x2'),t,T2+2.4);show($('ar2'),t,T2+2.7,.3,0);pop($('g2'),t,T2+2.9,.5)};""",d('fact',18))
# 9 verdict (Plori)
S['verdict']=page("""
<div class="abs" style="left:140px;top:150px"><div class="kick" id="k">VERDICT</div>
<div class="h1 nw" id="t" style="margin-top:10px">Impressive first draft.</div></div>
<div class="abs" style="left:140px;top:420px;display:grid;grid-template-columns:800px 800px;gap:30px">
<div class="pill ok" id="p0" style="font-size:42px;padding:22px 36px">✓ Full video in ~10 min</div>
<div class="pill ok" id="p1" style="font-size:42px;padding:22px 36px">✓ Free to try, no card</div>
<div class="pill bad" id="p2" style="font-size:42px;padding:22px 36px">✗ Check every number</div>
<div class="pill bad" id="p3" style="font-size:42px;padding:22px 36px">✗ Replace generic shots</div></div>
<div class="abs nw" id="q" style="left:140px;top:800px;font-size:52px;font-weight:900">Would you post a video an AI wrote for you?</div>
""","""window.seek=t=>{show($('k'),t,.1);show($('t'),t,.3,.45,50);['p0','p1','p2','p3'].forEach((p,i)=>pop($(p),t,1.4+i*.6));show($('q'),t,window.DUR-4.5,.5,30)};""",d('verdict',11))
# warn overlay (alpha) on DM scene 3 caption
S['warn_ov']=page('''<div class="abs" id="b" style="left:420px;top:850px;width:1080px;height:140px;border:6px solid #ef4444;border-radius:22px;box-shadow:0 0 60px #ef444488"></div>
<div class="abs pill bad" id="p" style="left:700px;top:740px;background:#1a0b10ee;font-size:40px">⚠ Spot the mistake</div>''',
"window.seek=t=>{pop($('p'),t,.4);const p=eo((t-.2)/.4);$('b').style.opacity=cl((t-.2)/.3);$('b').style.transform=`scale(${1.15-.15*p})`}",d('warn_ov',8.5),transparent=True)
# stills grid (local render, images from DM)
imgs=['s40','s88','s120','s155','s200','s228']; labs=['ok · Voyager','sci-fi cockpit','retro console','glowing screen','generic waveform','sci-fi cockpit']; bad=[0,1,1,1,1,1]
cells=''.join(f'<div class="abs" id="g{i}" style="left:{140+(i%3)*560}px;top:{250+(i//3)*330}px;width:520px"><img src="../dm/stills/{im}.jpg" style="width:520px;height:244px;object-fit:cover;border-radius:18px;display:block"><div class="pill {'bad' if b else 'ok'}" style="font-size:24px;padding:6px 16px;margin-top:-26px;margin-left:16px;position:relative">{l}</div></div>' for i,(im,l,b) in enumerate(zip(imgs,labs,bad)))
S['grid']=page(f'''<div class="abs" style="left:140px;top:90px"><div class="kick" id="k">FREE PLAN = SHARED SCENE LIBRARY</div><div class="h1 nw" id="t" style="font-size:72px;margin-top:10px">Generic shots, not NASA's real dishes</div></div>{cells}''',
"window.seek=t=>{show($('k'),t,.1);show($('t'),t,.3,.45,40);for(let i=0;i<6;i++){pop($('g'+i),t,1.0+i*.45,.5)}}",d('grid',13.1))
for k,v in S.items(): open(f'scenes/{k}.html','w').write(v)
print({k:len(v) for k,v in S.items()})

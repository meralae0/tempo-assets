# EN12 v2 — ChopHub on a NASA podcast (main test) + mention of the EN11 test. Portrait recording 662x1080.
import sys, os, json, re, subprocess
sys.path.insert(0, '/home/claude/tempo-assets/episodes/briefai-24')
import build24 as V1
from build24 import *
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

EP = '/home/claude/tempo-assets/episodes/briefai-24'; B = '/home/claude/b24/n'; O = B + '/seg'; os.makedirs(O, exist_ok=True)
E.EP, E.B, E.O = EP, B, O
T = json.load(open(EP + '/timing.json')); E.VD[:] = [b - a for a, b in T['S']]; VD = E.VD
G.SCRIPT.clear()
for blk in re.split(r'\n\n(?=S\d+ \[)', open(EP + '/script_vids.md').read())[1:]:
    h, b = blk.split('\n', 1); G.SCRIPT[h.split()[0]] = ' '.join(b.split())
REC = B + '/rec.mp4'; SRCN = '/home/claude/b24/nasa/nasa_hwhap_artemis_8min.mp4'
NC = sorted(f'{EP}/nasa_clips/' + f for f in os.listdir(EP + '/nasa_clips') if f.endswith('.mp4'))
# clip index by our numbering: 0 Moscow(54) 1 ISS ops(48) 2 controller vs director(40) 3 know a little(44) 4 transition(33)
CW, CH = 552, 900

class RecV:
    """portrait recording stream, time-remapped a..b over d seconds, optional zoom crop (x,y,w,h in 662x1080)"""
    def __init__(s, a, b, d, crop=None, h=CH):
        sp = (b - a) / d; w = int(h * 662 / 1080) // 2 * 2; s.w, s.h = w, h; s.crop = crop
        vf = f'setpts=PTS/{sp:.5f},fps=30,' + (f'crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]},' if crop else '') + f'scale={w}:{h}'
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{b - a + 0.3:.3f}', '-i', REC, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); s.last = None
    def get(s):
        b = s.p.stdout.read(s.w * s.h * 3)
        if len(b) == s.w * s.h * 3:
            a = np.frombuffer(b, np.uint8).reshape(s.h, s.w, 3).copy()
            if not s.crop:
                k = s.h / 1080; y1 = int(46 * k); x0, x1 = int(190 * k), int(472 * k)
                a[:3] = a[3:4]; a[-3:] = a[-4:-3]; a[:, :3] = a[:, 3:4]; a[:, -3:] = a[:, -4:-3]   # orange tab outline
                ya, yb, xb = int(996 * k), int(1020 * k), int(120 * k)
                a[ya:yb, 0:xb] = cv2.blur(cv2.blur(a[ya:yb, 0:xb], (31, 31)), (31, 31))  # account e-mail
            s.last = Image.fromarray(a)
        return s.last
def blurmail(im):
    """hide the account e-mail at the bottom-left of the sidebar (portrait rec)"""
    return im
class Src:
    """16:9 NASA extract stream from time a (real time)"""
    def __init__(s, a, w=1280):
        s.w = w; s.h = w * 9 // 16
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', SRCN, '-vf', f'fps=30,scale={s.w}:{s.h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); s.last = None
    def get(s):
        b = s.p.stdout.read(s.w * s.h * 3)
        if len(b) == s.w * s.h * 3: s.last = Image.fromarray(np.frombuffer(b, np.uint8).reshape(s.h, s.w, 3).copy())
        return s.last
def side(im, items, x=1000, y0=260, gap=110, t=0.0):
    for k, (txt, col, ts, kind) in enumerate(items):
        a = fin(t, ts)
        if a <= 0: continue
        if kind == 'ok': verdict(im, (x, y0 + k * gap), txt, True, a, 42, anchor='lm')
        elif kind == 'no': verdict(im, (x, y0 + k * gap), txt, False, a, 42, anchor='lm')
        else: pill(im, (x, y0 + k * gap), txt, col, a, 42, tc=BLK if col in (AMB, OK, WHITE) else WHITE, anchor='lm')
L8 = 480.0
def tl8(im, a, x0, y, w, segs):
    if a <= 0: return
    d = ImageDraw.Draw(im); d.rounded_rectangle((x0, y - 14, x0 + w, y + 14), radius=14, fill=(60, 64, 84, int(255 * a)))
    for (t0, t1, col) in segs:
        d.rounded_rectangle((x0 + w * t0 / L8, y - 14, x0 + w * t1 / L8, y + 14), radius=8, fill=col + (int(255 * a),))
    d.text((x0, y + 40), '0:00', font=mono(26, 700), fill=GREY + (int(255 * a),), anchor='lm'); d.text((x0 + w, y + 40), '8:00', font=mono(26, 700), fill=GREY + (int(255 * a),), anchor='rm')
    d.text((x0 + w / 2, y + 40), 'NASA PODCAST EXTRACT', font=mono(26, 700), fill=GREY + (int(255 * a),), anchor='mm')
RANGES = [(119.05, 165.63), (165.65, 208.84), (343.05, 384.98), (384.99, 431.98), (433.05, 470.90)]
GOOD = [False, False, True, True, False]

# ===================== S1 hook =====================
def s1():
    K = 'S1'; tl = at(K, 'Less than'); tt = at(K, 'Two of them'); to = at(K, 'The other three'); th = at(K, "Here's what")
    src = Src(60.0); cl = [V1.Clip(p, 2.0) for p in NC]
    def f(t, d):
        im = background()
        if t < tl:
            fr = src.get(); card_on(im, fr, W / 2, H / 2 - 30, 680)
            pill(im, (W / 2, 120), '8 min · NASA video podcast', GEMB, fin(t, 0.3), 44)
        elif t < th:
            k = eio(min(1, (t - tl) / 0.8)); xs = [W / 2 + (i - 2) * 360 * k for i in range(5)]
            frames = [c.get() for c in cl]
            for i in (0, 4, 1, 3, 2): phone(im, frames[i], xs[i], H / 2 - 40, 600)
            badge(im, fin(t, tl), '< 10 min', AMB)
            if t < tt:
                for j, txt in enumerate(['Titles', 'Captions', 'Scores', 'YouTube chapters']):
                    pill(im, (W / 2 - 540 + j * 360, 1080 - 210), txt, GEMB, fin(t, tl + 0.8 + j * 0.45), 38)
            for i in range(5):
                if GOOD[i] and t > tt: verdict(im, (xs[i], H / 2 + 300), 'Clean', True, fin(t, tt + 0.2), 34)
                if not GOOD[i] and t > to: verdict(im, (xs[i], H / 2 + 300), 'Bad cut', False, fin(t, to + 0.2 + 0.15 * i), 34)
        else:
            glow_text(im, (W / 2, 380), 'I let an AI cut a podcast', sg(92), WHITE); glow_text(im, (W / 2, 490), 'into Shorts', sg(92), AMB)
            for j, (txt, col) in enumerate([('What it got right', OK), ('What it got wrong', RED2), ('What to check', GEMB)]):
                pill(im, (W / 2 - 560 + j * 560, 680), txt, col, fin(t, th + 0.2 + j * 0.45), 40, tc=DK if col == OK else WHITE)
        return im
    render_seg('s1', K, [dict(w=1, img=f)])

# ===================== S2 what it is =====================
def s2():
    K = 'S2'; D = VD[1]; tc = at(K, 'it cuts'); tg = at(K, 'I signed'); tcr = at(K, 'The trial')
    r = RecV(4, 40, D)
    def f(t, d):
        im = background(); phone(im, r.get(), 520, H / 2 - 20, 880)
        stepcard(im, fin(t, 0.1), 1, 'ChopHub')
        side(im, [('Launched 16 Dec 2026', GEMB, 0.6, ''), ('Long video in', WHITE, tc, ''), ('→ vertical clips + captions', AMB, tc + 0.5, ''), ('→ titles + auto-post', AMB, tc + 1.0, ''),
                  ('Google sign-in · no card', None, tg, 'ok'), ('1 credit = 1 minute of video', AMB, tcr, '')], x=960, y0=250, gap=105, t=t)
        return im
    render_seg('s2', K, [dict(w=1, img=f)])

# ===================== S3 setup =====================
def s3():
    K = 'S3'; D = VD[2]; tn = at(K, 'Eight minutes'); tp = at(K, 'NASA videos'); ty = at(K, 'YouTube Shorts')
    src = Src(200.0, 1280); r = None
    def f(t, d):
        nonlocal r
        im = background()
        if t < ty - 0.3:
            card_on(im, src.get(), W / 2 - 150, H / 2 - 40, 560)
            if t < tn: pill(im, (W / 2, 110), 'Built for: people talking to a camera', GEMB, fin(t, 0.3), 44)
            else: pill(im, (W / 2, 110), 'Houston We Have a Podcast · 2 Artemis flight directors', GEMB, fin(t, tn), 40)
            if t > tp: verdict(im, (W / 2 - 150, 900), 'NASA video = public domain', True, fin(t, tp), 42)
        else:
            if r is None: r = RecV(40, 68, d - t)
            phone(im, r.get(), 520, H / 2 - 20, 880)
            side(im, [('YouTube Shorts preset', AMB, ty, ''), ('9:16', AMB, ty + 0.5, ''), ('Automatic captions', AMB, ty + 1.0, ''), ('No instructions', RED2, at(K, 'no instructions'), '')], x=960, y0=330, gap=120, t=t)
        return im
    render_seg('s3', K, [dict(w=1, img=f)])

# ===================== S4 wait =====================
def s4():
    K = 'S4'; D = VD[3]; t9 = at(K, 'Nine minutes')
    r = RecV(70, 652, D - 0.4)
    def f(t, d):
        im = background(); phone(im, r.get(), 520, H / 2 - 20, 880)
        v = 582 * min(1, t / (d - 0.6)); m, s_ = divmod(int(v), 60)
        badge(im, 1.0, f'{m}:{s_:02d}' + ('  ×fast' if t < d - 0.6 else ''), AMB if t < d - 0.6 else GREEN)
        for k, txt in enumerate(['Download', 'Transcribe', 'Reframe', 'Score']):
            pill(im, (960, 330 + k * 110), txt, GEMB, fin(t, 0.3 + k * 1.0), 42, anchor='lm')
        if t > t9: pill(im, (960, 800), '9 min 42 s for 8 min of video', AMB, fin(t, t9), 42, tc=BLK, anchor='lm')
        return im
    render_seg('s4', K, [dict(w=1, img=f)])

# ===================== S5 result =====================
CHAP = ['00:00  Introduction to Artemis Flight Directors', '01:59  Working in the Moscow Control Center', '02:45  International Cooperation in Space Operations',
        '05:43  Transitioning from Controller to Director', '06:25  Broader Systems Focus for Flight Directors', '07:13  Moving from Space Station to Artemis']
def s5():
    K = 'S5'; D = VD[4]; tk = at(K, 'It keeps'); tw = at(K, 'It wrote'); tc = at(K, 'and it even')
    r = RecV(752, 800, tc); c3 = V1.Clip(NC[3], 0.0)
    def f(t, d):
        im = background()
        if t < tk:
            phone(im, r.get(), 520, H / 2 - 20, 880)
            side(im, [('5 clips', AMB, 0.3, ''), ('38 – 47 seconds each', AMB, 0.9, '')], x=960, y0=400, gap=120, t=t)
        elif t < tc:
            r.get(); phone(im, c3.get(), 520, H / 2 - 20, 880)
            side(im, [('Whole frame in the middle', GEMB, tk + 0.2, ''), ('Blurred zoom above & below', GEMB, tk + 0.9, ''), ('Word-by-word captions', GEMB, tk + 1.6, ''), ('A title for every clip', AMB, tw, '')], x=960, y0=300, gap=120, t=t)
        else:
            a = fin(t, tc); d0 = ImageDraw.Draw(im)
            d0.rounded_rectangle((330, 170, 1590, 860), radius=30, fill=(20, 22, 34, int(240 * a)), outline=(70, 74, 96, int(255 * a)), width=3)
            d0.text((380, 230), 'YOUTUBE CHAPTERS IT WROTE', font=mono(34, 700), fill=AMB + (int(255 * a),), anchor='lm')
            for k, ln in enumerate(CHAP):
                b = fin(t, tc + 0.3 + k * 0.35); d0.text((380, 320 + k * 82), ln, font=sg(44, 600), fill=WHITE + (int(255 * b),), anchor='lm')
            pill(im, (W / 2, 905), 'Copy for YouTube', GEMB, fin(t, tc + 2.5), 40)
        return im
    render_seg('s5', K, [dict(w=1, img=f)])

# ===================== S6 good =====================
def s6():
    K = 'S6'; D = VD[5]; tp = at(K, 'Two of them'); tk = at(K, '"Know'); te = at(K, 'and ends'); tpo = at(K, "That's a Short")
    c3 = V1.Clip(NC[3], 0.0); c3e = V1.Clip(NC[3], 47.0 - (D - te) - 0.2)
    def f(t, d):
        im = background()
        fr = c3.get() if t < te else c3e.get()
        phone(im, fr, 520, H / 2 - 20, 880)
        tl8(im, fin(t, 0.2), 960, 220, 820, [(a, b, OK if GOOD[i] else (90, 94, 116)) for i, (a, b) in enumerate(RANGES)])
        if t > tp: verdict(im, (960, 360), '2 of 5 clips: clean', True, fin(t, tp), 42, anchor='lm')
        if t > tk: pill(im, (960, 480), 'Starts: “So, for instance…”', (40, 44, 60), fin(t, tk), 40, anchor='lm')
        if t > te: pill(im, (960, 590), 'Ends: “…a little bit about a lot.”', (40, 44, 60), fin(t, te), 40, anchor='lm')
        if t > tpo: verdict(im, (960, 710), 'Post it as it is', True, fin(t, tpo), 42, anchor='lm')
        return im
    render_seg('s6', K, [dict(w=1, img=f)])

# ===================== S7 bad =====================
def s7():
    K = 'S7'; D = VD[6]; t1 = at(K, 'The top'); t2 = at(K, 'The second'); t3 = at(K, 'And the last')
    c0 = V1.Clip(NC[0], 0.0); c1e = V1.Clip(NC[1], 43.19 - (t3 - t2) - 0.1); c4e = V1.Clip(NC[4], 37.85 - (D - t3) - 0.1)
    def f(t, d):
        im = background()
        if t < t2:
            phone(im, c0.get(), 520, H / 2 - 20, 880); verdict(im, (960, 380), 'Starts mid-question', False, fin(t, t1 + 0.3), 42, anchor='lm')
            pill(im, (960, 500), '“…working with shuttle, what are…”', (40, 44, 60), fin(t, t1 + 0.8), 38, anchor='lm')
        elif t < t3:
            phone(im, c1e.get(), 520, H / 2 - 20, 880); verdict(im, (960, 380), 'Starts mid-sentence', False, fin(t, t2 + 0.2), 42, anchor='lm')
            pill(im, (960, 500), 'Ends: “…it was just great to”', (40, 44, 60), fin(t, t2 + 1.2), 38, anchor='lm')
        else:
            phone(im, c4e.get(), 520, H / 2 - 20, 880); verdict(im, (960, 380), 'Stops right after a name', False, fin(t, t3 + 0.3), 42, anchor='lm')
            pill(im, (960, 500), 'Captions: “Sakachi”', RED2, fin(t, at(K, 'which the') + 0.2), 40, anchor='lm')
            pill(im, (960, 610), 'Real name: Tony Ceccacci', OK, fin(t, at(K, 'Tony') ), 40, tc=DK, anchor='lm')
        return im
    render_seg('s7', K, [dict(w=1, img=f)])

# ===================== S8 scores =====================
def s8():
    K = 'S8'; D = VD[7]; ti = at(K, 'I also'); tr = at(K, 'It really')
    r = RecV(770, 798, ti); old = cstill(V1.C1, 4.0, 540)
    sc = [(54, 'WARM'), (48, 'WARM'), (44, 'WARM'), (40, 'LOW'), (33, 'LOW')]
    def f(t, d):
        im = background()
        if t < ti:
            phone(im, r.get(), 470, H / 2 - 20, 880)
            for k, (v, lab) in enumerate(sc):
                a = fin(t, 0.4 + k * 0.45)
                if a > 0:
                    col = AMB if lab == 'WARM' else RED2; x = 900 + k * 200
                    glow_text(im, (x, 470), str(v), sg(110, 800), col, r=8); ImageDraw.Draw(im).text((x, 560), lab, font=mono(30, 700), fill=col + (int(255 * a),), anchor='mm')
            ImageDraw.Draw(im).text((900, 330), 'ITS OWN SCORES /100', font=mono(32, 700), fill=GREY + (255,), anchor='lm')
        else:
            phone(im, old, 470, H / 2 - 20, 880)
            side(im, [('My screen tutorial (EN11)', GEMB, ti, ''), ('2 clips · scored 39 and 31', RED2, ti + 0.8, ''), ('Scene activity: 0/100', RED2, ti + 1.6, ''), ('Built for talking heads', AMB, tr, '')], x=900, y0=330, gap=120, t=t)
        return im
    render_seg('s8', K, [dict(w=1, img=f)])

# ===================== S9 verdict =====================
def s9():
    K = 'S9'; D = VD[8]; tfor = at(K, 'For screen'); tfree = at(K, 'The free trial'); tq = at(K, 'Would you')
    def f(t, d):
        im = background(); glow_text(im, (W / 2, 120), 'Verdict', sg(72), WHITE); d0 = ImageDraw.Draw(im)
        a = fin(t, 0.3)
        d0.rounded_rectangle((180, 230, 900, 760), radius=30, fill=(20, 40, 32, int(235 * a)), outline=OK + (int(255 * a),), width=4)
        d0.text((540, 300), 'Podcasts & interviews', font=sg(46, 700), fill=WHITE + (int(255 * a),), anchor='mm')
        for k, (ln, ts) in enumerate([('Usable Shorts in ~10 min', at(K, 'ChopHub gives')), ('Check the first second', at(K, 'but check')), ('Check the last second', at(K, 'but check') + 0.6)]):
            (verdict(im, (540, 420 + k * 105), ln, True, fin(t, ts), 36) if k == 0 else pill(im, (540, 420 + k * 105), ln, AMB, fin(t, ts), 36, tc=BLK))
        b = fin(t, tfor)
        d0.rounded_rectangle((1020, 230, 1740, 760), radius=30, fill=(40, 22, 26, int(235 * b)), outline=RED2 + (int(255 * b),), width=4)
        d0.text((1380, 300), 'Screen tutorials', font=sg(46, 700), fill=WHITE + (int(255 * b),), anchor='mm')
        verdict(im, (1380, 440), 'Skip it', False, fin(t, tfor + 0.4), 44)
        if t > tfree: pill(im, (W / 2 - 360, 880), 'Free trial: enough to test', OK, fin(t, tfree), 38, tc=DK)
        if t > tq: pill(im, (W / 2 + 380, 880), 'Would you let an AI pick your clips?', GEMB, fin(t, tq), 38)
        return im
    render_seg('s9', K, [dict(w=1, img=f)])

if __name__ == '__main__':
    for n in sys.argv[1:]: globals()[n]()

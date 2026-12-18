# EN12 "I let a new AI cut my video into Shorts" (ChopHub) — reuses the EN11 engine (build23) with a new recording + vertical clips.
import sys, os, json, re, subprocess
sys.path.insert(0, '/home/claude/tempo-assets/episodes/briefai-23')
import build23 as E
from build23 import *
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

EP = '/home/claude/tempo-assets/episodes/briefai-24'; B = '/home/claude/b24'; O = B + '/seg'; os.makedirs(O, exist_ok=True)
E.EP, E.B, E.O, E.REC, E.RW, E.RH = EP, B, O, B + '/rec.mp4', 1920, 918
T = json.load(open(EP + '/timing.json')); E.VD[:] = [b - a for a, b in T['S']]; VD = E.VD
G.SCRIPT.clear()
for blk in re.split(r'\n\n(?=S\d+ \[)', open(EP + '/script_vids.md').read())[1:]:
    h, b = blk.split('\n', 1); G.SCRIPT[h.split()[0]] = ' '.join(b.split())
def clean24(fr, blur=()):
    fr[0:58, 840:1100] = fr[116:58:-1, 840:1100]
    fr[:4] = fr[4:5]; fr[-4:] = fr[-5:-4]; fr[:, :4] = fr[:, 4:5]; fr[:, -4:] = fr[:, -5:-4]
    for (x0, y0, x1, y1) in ((0, 775, 240, 815),) + tuple(blur):
        r = fr[y0:y1, x0:x1]; fr[y0:y1, x0:x1] = cv2.blur(cv2.blur(r, (41, 41)), (41, 41))
    return fr
E.clean = clean24
WIDE = BX(960, 459, 1632)
C1 = EP + '/clips/001_How_To_Edit_Photos_For_Free_Using_Gemini.mp4'
C2 = EP + '/clips/002_Can_AI_Really_Generate_Perfect_Text_and_Transparent_PNGs.mp4'
R2 = EP + '/clips2/001_How_To_Edit_Photos_For_Free_Using_Gemini.mp4'
SRC = '/home/claude/tempo-assets/pub/b23/b23_long.mp4'
RED2 = (255, 80, 90); OK = (40, 220, 140); DK = (8, 30, 18)

class Clip:
    """streams a vertical clip (1080x1920) as 540x960 RGB frames, real time from a"""
    def __init__(s, path, a=0.0, speed=1.0):
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', path, '-vf', f'setpts=PTS/{speed},fps=30,scale=540:960', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); s.last = None
    def get(s):
        b = s.p.stdout.read(540 * 960 * 3)
        if len(b) == 540 * 960 * 3: s.last = Image.fromarray(np.frombuffer(b, np.uint8).reshape(960, 540, 3).copy())
        return s.last
_ST = {}
def cstill(path, t, w=540):
    k = (path, t, w)
    if k not in _ST:
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', path, '-frames:v', '1', '-vf', f'scale={w}:-1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        _ST[k] = Image.fromarray(np.frombuffer(b, np.uint8).reshape(-1, w, 3).copy())
    return _ST[k]
def phone(base, im, cx, cy, h, a=1.0):
    r = card_on(base, im, cx, cy, h, a=a, radius=34)
    if a > 0: ImageDraw.Draw(base).rounded_rectangle((r[0] - 6, r[1] - 6, r[2] + 6, r[3] + 6), radius=40, outline=(230, 232, 240, int(255 * a)), width=6)
    return r
def tline(im, a, x0, y, w, segs, label=True):
    """source timeline 0–2:46 with highlighted clip ranges [(t0,t1,col,text)]"""
    if a <= 0: return
    d = ImageDraw.Draw(im); L = 166.3
    d.rounded_rectangle((x0, y - 14, x0 + w, y + 14), radius=14, fill=(60, 64, 84, int(255 * a)))
    for (t0, t1, col, txt) in segs:
        xa = x0 + w * t0 / L; xb = x0 + w * t1 / L
        d.rounded_rectangle((xa, y - 14, xb, y + 14), radius=14, fill=col + (int(255 * a),))
        if txt: d.text(((xa + xb) / 2, y - 44), txt, font=mono(30, 700), fill=col + (int(255 * a),), anchor='mm')
    if label:
        d.text((x0, y + 44), '0:00', font=mono(28, 700), fill=GREY + (int(255 * a),), anchor='lm'); d.text((x0 + w, y + 44), '2:46', font=mono(28, 700), fill=GREY + (int(255 * a),), anchor='rm')
        d.text((x0 + w / 2, y + 44), 'MY VIDEO', font=mono(28, 700), fill=GREY + (int(255 * a),), anchor='mm')
def verdict(im, xy, txt, good, a, size=42, anchor='mm'):
    pill(im, xy, txt, OK if good else RED2, a, size, tc=DK if good else WHITE, icon='check' if good else 'x', anchor=anchor)

# ===================== S1 hook =====================
def s1():
    K = 'S1'; D = VD[0]; t6 = at(K, 'Six minutes'); th = at(K, 'One clip'); to = at(K, 'The other'); tw = at(K, "Here's what")
    c1 = Clip(C1, 0.0); c2 = Clip(C2, 0.0)
    def f(t, d):
        im = background()
        if t < th:
            fr = c1.get(); k = eio(min(1, t / 0.6)); phone(im, fr, W / 2, H / 2 - 20 + 60 * (1 - k), 880, a=k)
            pill(im, (W / 2 - 420, 300), 'My 2:46 video', (60, 64, 84), fin(t, 0.3), 40, anchor='rm')
            arrowline(im, (W / 2 - 400, 300), (W / 2 - 290, 380), AMB, fin(t, 0.5))
            if t > t6: pill(im, (W / 2 + 420, 300), 'AI-made Short', GEMB, fin(t, t6), 40, anchor='lm'); badge(im, fin(t, t6), '~6 min', AMB)
        elif t < tw:
            f1 = c1.get(); f2 = c2.get() if t > to - 0.4 else cstill(C2, 0.0)
            phone(im, f1, W / 2 - 330, H / 2 - 30, 820); phone(im, f2, W / 2 + 330, H / 2 - 30, 820, a=fin(t, to - 0.4))
            verdict(im, (W / 2 - 330, 1080 - 190), 'Starts on my hook', True, fin(t, th + 0.2))
            if t > to: verdict(im, (W / 2 + 330, 1080 - 190), 'Starts mid-sentence', False, fin(t, to + 0.2))
        else:
            glow_text(im, (W / 2, 380), 'I let an AI cut my video', sg(92), WHITE); glow_text(im, (W / 2, 490), 'into Shorts', sg(92), AMB)
            for k, (txt, col) in enumerate([('What it got right', OK), ('What it got wrong', RED2), ('What I would change', GEMB)]):
                pill(im, (W / 2 - 560 + k * 560, 680), txt, col, fin(t, tw + 0.2 + k * 0.45), 40, tc=DK if col == OK else WHITE)
        return im
    render_seg('s1', K, [dict(w=1, img=f)])

# ===================== S2 what it is =====================
def s2():
    K = 'S2'; D = VD[1]; tc = at(K, 'it cuts'); tg = at(K, 'I signed'); tcr = at(K, 'The trial')
    def ov_a(im, t, d, cx):
        stepcard(im, fin(t, 0.1), 1, 'ChopHub'); pill(im, (W / 2, 1080 - 210), 'Launched 16 Dec 2026', GEMB, fin(t, 0.8), 42)
        if t > tc - 0.1:
            for k, txt in enumerate(['Long video in', 'Vertical clips', 'Captions + titles', 'Auto-post']):
                pill(im, (330 + k * 420, 1080 - 320), txt, AMB if k else WHITE, fin(t, tc + k * 0.45), 36, tc=BLK)
    def ov_b(im, t, d, cx):
        ring(im, cx.R(130, 82, 1880, 152), OK, fin(t, 0.3)); verdict(im, (W / 2, 1080 - 330), 'Google sign-in · no credit card', True, fin(t, 0.5))
        if t > tcr - tg: pill(im, (W / 2, 1080 - 210), '1 credit = 1 minute of video', AMB, fin(t, tcr - tg), 42, tc=BLK)
    render_seg('s2', K, [dict(w=tg, rec=(0, 22), keys=[(0, BX(1000, 470, 1500)), (2.5, BX(1060, 560, 1150))], over=ov_a),
                         dict(w=D - tg, rec=(10, 21), keys=[(0, BX(1000, 300, 1300))], over=ov_b)])

# ===================== S3 setup =====================
def s3():
    K = 'S3'; D = VD[2]; tp = at(K, 'I picked'); tn = at(K, 'No instructions')
    def ov_link(im, t, d, cx):
        stepcard(im, fin(t, 0.1), 2, 'The test'); pill(im, (W / 2, 1080 - 330), 'My Gemini video · 2:46', GEMB, fin(t, 0.6), 42)
    def ov_pre(im, t, d, cx):
        tt = t + tp; ring(im, cx.R(815, 25, 975, 175), AMB, fin(tt, tp + 0.3)); ring(im, cx.R(650, 260, 775, 405), AMB, fin(tt, tp + 0.9)); ring(im, cx.R(1040, 240, 1490, 300), AMB, fin(tt, tp + 1.4))
        for k, txt in enumerate(['YouTube Shorts', '9:16', '30–58 s', 'Auto captions']):
            pill(im, (330 + k * 420, 1080 - 210), txt, AMB, fin(tt, tp + 0.3 + k * 0.5), 38, tc=BLK)
        if tt > tn: ring(im, cx.R(650, 470, 1480, 565), RED2, fin(tt, tn)); pill(im, (W / 2, 1080 - 330), 'No instructions', RED2, fin(tt, tn + 0.1), 42)
    render_seg('s3', K, [dict(w=tp, rec=(44, 56), keys=[(0, BX(1300, 420, 1400)), (1.5, BX(1100, 640, 1000))], over=ov_link, sfx=[(0.6, 'click', -12)]),
                         dict(w=D - tp, rec=(61, 65), keys=[(0, BX(1060, 320, 1150))], over=ov_pre, sfx=[(0.3, 'click', -12)])])

# ===================== S4 wait =====================
def s4():
    K = 'S4'; D = VD[3]; t553 = at(K, 'Five minutes')
    def ov_sub(im, t, d, cx):
        ring(im, cx.R(625, 745, 1505, 815), AMB, fin(t, 0.2))
    def ov_wait(im, t, d, cx):
        if t < d - 0.6:
            v = 353 * min(1, t / (d - 0.8)); m, s_ = divmod(int(v), 60)
            badge(im, 1.0, f'{m}:{s_:02d}  ×fast', AMB)
        else: badge(im, 1.0, '5:53', GREEN)
        for k, txt in enumerate(['Download', 'Transcribe', 'Reframe', 'Score']):
            pill(im, (360 + k * 400, 1080 - 210), txt, GEMB, fin(t, 0.3 + k * 1.2), 38)
    render_seg('s4', K, [dict(w=1.2, rec=(76, 81), keys=[(0, BX(1060, 600, 1250))], over=ov_sub, sfx=[(0.6, 'click', -12)]),
                         dict(w=D - 1.2, rec=(84, 436), keys=[(0, BX(800, 560, 1200)), (1.5, BX(620, 700, 760))], over=ov_wait)])

# ===================== S5 clip 1 =====================
def s5():
    K = 'S5'; D = VD[4]; tt_ = at(K, 'The title'); tbut = at(K, 'But it stops')
    c1 = Clip(C1, 0.0); cend = Clip(C1, 44.0)
    def f(t, d):
        im = background()
        if t < tbut:
            r = phone(im, c1.get(), 520, H / 2 - 20, 860)
            tline(im, fin(t, 0.2), 960, 260, 860, [(0, 48.9, OK, 'CLIP 1 · 0:00–0:49')])
            verdict(im, (1390, 420), 'Starts on my hook', True, fin(t, 0.8))
            if t > tt_:
                a = fin(t, tt_); d0 = ImageDraw.Draw(im); d0.text((960, 540), 'TITLE IT WROTE', font=mono(30, 700), fill=GREY + (int(255 * a),), anchor='lm')
                d0.text((960, 600), 'How To Edit Photos For', font=sg(50, 700), fill=WHITE + (int(255 * a),), anchor='lm'); d0.text((960, 660), 'Free Using Gemini', font=sg(50, 700), fill=WHITE + (int(255 * a),), anchor='lm')
                verdict(im, (960, 750), 'Good title', True, fin(t, tt_ + 0.5), 38, anchor='lm')
        else:
            fr = cend.get(); phone(im, fr, 520, H / 2 - 20, 860)
            tline(im, 1, 960, 260, 860, [(0, 48.9, RED2, 'ENDS AT 0:49')])
            pill(im, (1390, 460), '“…the plant, the lamp,”', (40, 44, 60), fin(t, tbut + 0.3), 40)
            verdict(im, (1390, 580), 'Cut mid-sentence', False, fin(t, tbut + 0.8))
        return im
    render_seg('s5', K, [dict(w=1, img=f)])

# ===================== S6 problems =====================
def s6():
    K = 'S6'; D = VD[5]; ttwo = at(K, 'And there are'); tcap = at(K, 'It added'); tedge = at(K, 'and the crop'); tui = at(K, 'Then my screen')
    c2 = Clip(C2, 0.0)
    dbl = cstill(C1, 3.4, 1080); edge = cstill(C1, 4.2, 1080); ui = cstill(C1, 32.0, 540); srcf = cstill(SRC, 2.0, 1920)
    def f(t, d):
        im = background()
        if t < tcap:
            phone(im, c2.get(), 520, H / 2 - 20, 860); tline(im, fin(t, 0.2), 960, 260, 860, [(86.2, 139.3, RED2, 'CLIP 2 · 1:26–2:19')])
            pill(im, (1390, 460), '“…confirm, and seventeen…”', (40, 44, 60), fin(t, 0.6), 40); verdict(im, (1390, 580), 'Starts mid-sentence', False, fin(t, 1.0))
        elif t < tedge:
            z = dbl.crop((0, 1400, 1080, 1860)).resize((1728, 736)); im.paste(z, ((W - 1728) // 2, 150)); ox = (W - 1728) // 2; oy = 150
            ring(im, (ox + 40, oy + 104, ox + 1688, oy + 264), AMB, fin(t, tcap + 0.4)); pill(im, (W / 2, oy + 60), 'ChopHub captions', AMB, fin(t, tcap + 0.5), 36, tc=BLK)
            ring(im, (ox + 40, oy + 490, ox + 1688, oy + 650), RED2, fin(t, tcap + 0.9)); pill(im, (W / 2, oy + 700), 'my captions', RED2, fin(t, tcap + 1.0), 36)
        elif t < tui:
            a = fin(t, tedge); im.alpha_composite(Image.fromarray(np.array(srcf.resize((W, H)))).convert('RGBA'))
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); cw = H * 9 / 16; xa = (W - cw) / 2
            dl.rectangle((0, 0, xa, H), fill=(0, 0, 0, int(170 * a))); dl.rectangle((xa + cw, 0, W, H), fill=(0, 0, 0, int(170 * a)))
            dl.rectangle((xa, 0, xa + cw, H), outline=AMB + (int(255 * a),), width=6); im.alpha_composite(lay)
            pill(im, (W / 2, 1080 - 330), 'The 9:16 crop cuts my own captions', RED2, fin(t, tedge + 0.3), 40)
        else:
            phone(im, ui, 600, H / 2 - 20, 860); r = (600 - 242, H / 2 - 20 - 430, 600 + 242, H / 2 - 20 + 430)
            verdict(im, (1180, 380), 'UI shrunk to a thin strip', False, fin(t, tui + 0.3), 42, anchor='lm')
            verdict(im, (1180, 500), 'Unreadable on a phone', False, fin(t, tui + 1.2), 42, anchor='lm')
        return im
    render_seg('s6', K, [dict(w=1, img=f)])

# ===================== S7 scores =====================
def s7():
    K = 'S7'; D = VD[6]; tl = at(K, 'And look'); tc_ = at(K, "It's clearly")
    def ov_sc(im, t, d, cx):
        stepcard(im, fin(t, 0.1), 3, 'Its own scores')
        ring(im, cx.R(425, 250, 485, 300), RED2, fin(t, 0.5)); ring(im, cx.R(762, 250, 822, 300), RED2, fin(t, 0.8))
        tt = t
        if tt > tl: ring(im, cx.R(410, 510, 705, 540), RED2, fin(tt, tl), w=6, pad=4); ring(im, cx.R(740, 510, 1040, 540), RED2, fin(tt, tl + 0.2), w=6, pad=4); pill(im, (W / 2, 1080 - 210), 'Scene activity & WOW: 0/100', RED2, fin(tt, tl + 0.3), 42)
    def tune(t, d):
        im = background()
        for k, (txt, col) in enumerate([('Podcasts', OK), ('Webinars', OK), ('Interviews', OK)]):
            pill(im, (W / 2 - 480 + k * 480, 520), txt, col, fin(t, 0.3 + k * 0.4), 54, tc=DK, icon='check')
        glow_text(im, (W / 2, 330), 'Tuned for people talking to a camera', sg(64), WHITE)
        return im
    render_seg('s7', K, [dict(w=tc_, rec=(500, 512), keys=[(0, BX(730, 400, 900)), (tl, BX(730, 470, 760))], over=ov_sc),
                         dict(w=D - tc_, img=tune)])

# ===================== S8 run 2 =====================
def s8():
    K = 'S8'; D = VD[7]; tr = at(K, 'Result'); tf = at(K, 'The captions'); trest = at(K, "The rest")
    r2 = Clip(R2, 0.0)
    def f(t, d):
        im = background()
        if t < tr:
            glow_text(im, (W / 2, 150), 'Run 2 · new settings', sg(70), WHITE)
            for k, (txt, ts) in enumerate([('Captions: OFF', at(K, 'captions off')), ('Keep full frame', at(K, 'keep full')), ('Fewer, better clips', at(K, 'fewer')), ('“Start and end on full sentences”', at(K, 'one line'))]):
                pill(im, (W / 2, 330 + k * 130), txt, GEMB if k < 3 else AMB, fin(t, ts), 48, tc=WHITE if k < 3 else BLK)
        else:
            phone(im, r2.get(), 520, H / 2 - 20, 860)
            tline(im, fin(t, tr), 960, 260, 860, [(0, 48.85, AMB, 'SAME 0:00–0:49')])
            pill(im, (1390, 400), '1 clip', (40, 44, 60), fin(t, tr + 0.3), 42)
            verdict(im, (1390, 520), 'Double captions fixed', True, fin(t, tf))
            verdict(im, (1390, 640), 'Still ends mid-sentence', False, fin(t, trest))
            verdict(im, (1390, 760), 'Same shrunk layout', False, fin(t, trest + 0.5))
        return im
    render_seg('s8', K, [dict(w=1, img=f)])

# ===================== S9 verdict =====================
def s9():
    K = 'S9'; D = VD[8]; tfor = at(K, 'For screen'); tset = at(K, 'My exact'); tq = at(K, 'Would you')
    th1 = cstill(C1, 1.0, 540)
    def f(t, d):
        im = background(); glow_text(im, (W / 2, 120), 'Verdict', sg(72), WHITE)
        a = fin(t, 0.4); d0 = ImageDraw.Draw(im)
        d0.rounded_rectangle((180, 230, 900, 760), radius=30, fill=(20, 40, 32, int(235 * a)), outline=OK + (int(255 * a),), width=4)
        d0.text((540, 300), 'You film yourself talking', font=sg(44, 700), fill=WHITE + (int(255 * a),), anchor='mm')
        for k, ln in enumerate(['One video → a week of Shorts', 'Almost no work', 'Free trial is enough to test']):
            verdict(im, (540, 420 + k * 105), ln, True, fin(t, 0.8 + k * 0.5), 36)
        b = fin(t, tfor)
        d0.rounded_rectangle((1020, 230, 1740, 760), radius=30, fill=(40, 30, 20, int(235 * b)), outline=AMB + (int(255 * b),), width=4)
        d0.text((1380, 300), 'Screen tutorials (like mine)', font=sg(44, 700), fill=WHITE + (int(255 * b),), anchor='mm')
        for k, ln in enumerate(['Turn its captions off', 'Fix the first second', 'Fix the last second']):
            pill(im, (1380, 420 + k * 105), ln, AMB, fin(t, tfor + 0.5 + k * 0.5), 36, tc=BLK)
        if t > tset: pill(im, (W / 2 - 360, 880), 'My exact settings in the description', ORANGE, fin(t, tset), 38)
        if t > tq: pill(im, (W / 2 + 420, 880), 'Would you let an AI pick your clips?', GEMB, fin(t, tq), 38)
        return im
    render_seg('s9', K, [dict(w=1, img=f)])

if __name__ == '__main__':
    for n in sys.argv[1:]: globals()[n]()

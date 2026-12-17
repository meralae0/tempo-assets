# EN11 "Nano Banana 3, free photo editor in Gemini" — dynamic edit from the real screen recording (rec.mp4, 1920x862)
# + clean result images. Sections S1..S10 timed in timing.json (Rami voice-over). Usage: python3 build23.py s1 s2 ...
import sys, os, json, re, subprocess, math
import numpy as np, cv2
sys.path.insert(0, '/home/claude/tempo-assets/episodes/briefai-21')
import gfx21 as G
from gfx21 import *
from PIL import Image, ImageDraw, ImageFilter

EP = '/home/claude/tempo-assets/episodes/briefai-23'; B = '/home/claude/b23'; O = B + '/seg'; os.makedirs(O, exist_ok=True)
REC = B + '/rec.mp4'; RW, RH = 1920, 862
T = json.load(open(EP + '/timing.json')); VD = [b - a for a, b in T['S']]
G.SCRIPT.clear()
for blk in re.split(r'\n\n(?=S\d+ \[)', open(EP + '/script_vids.md').read())[1:]:
    h, b = blk.split('\n', 1); G.SCRIPT[h.split()[0]] = ' '.join(b.split())
GEMB = (66, 133, 244); TEAL = (0, 190, 170); BLK = (12, 13, 20)
# ---------- auto sound design: every element that animates in gets its own sound, at the exact frame ----------
AUTO = []; NOW = [0.0]; SEEN = set(); ST = {'shot': 0, 'n': 0}
def _reg(key, name, g, at=None):
    if key in SEEN: return
    SEEN.add(key); AUTO.append((NOW[0] if at is None else at, name, g))
def _k(kind): ST['n'] += 1; return (kind, ST['shot'], ST['n'])
_pill, _ring, _tag0, _counter0, _typecard = pill, ring, None, None, typecard
def pill(im, xy, txt, col=ORANGE, a=1.0, *ar, **kw):
    if 0 < a < 1: _reg(('pill', txt), 'tap', -27)
    _pill(im, xy, txt, col, a, *ar, **kw)
def ring(im, r, col=ORANGE, a=1.0, *ar, **kw):
    k = _k('ring')
    if 0 < a < 1: _reg(k, 'tap', -30)
    _ring(im, r, col, a, *ar, **kw)
def typecard(im, t, txt, t0=0.2, cps=60, *ar, **kw):
    n = int(max(0, t - t0) * cps)
    if 0 < n < len(txt) and txt[n - 1] != ' ': _reg(('type', ST['shot'], n // 2), 'type', -33)
    _typecard(im, t, txt, t0, cps, *ar, **kw)


def at(key, phrase, lead=0.15, tail=0.35):
    """approx. time (s, inside the section) where `phrase` is spoken — same char-share model as the captions"""
    txt = G.SCRIPT[key]; i = txt.find(phrase); D = VD[int(key[1:]) - 1]
    return lead + i / len(txt) * (D - lead - tail)

# ---------------- sources ----------------
def clean(fr, blur=()):
    fr[0:58, 840:1100] = fr[116:58:-1, 840:1100]
    fr[:4] = fr[4:5]; fr[-4:] = fr[-5:-4]; fr[:, :4] = fr[:, 4:5]; fr[:, -4:] = fr[:, -5:-4]  # orange 'shared tab' outline  # hide the orange 'Claude' sharing pill (mirror the band below it)
    for (x0, y0, x1, y1) in ((0, 780, 48, 862),) + tuple(blur):
        r = fr[y0:y1, x0:x1]; fr[y0:y1, x0:x1] = cv2.blur(cv2.blur(r, (41, 41)), (41, 41))
    return fr
class Rec:
    def __init__(s, a, b, d, blur=()):
        sp = (b - a) / d; s.blur = blur; s.last = None
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{b - a + 0.2:.3f}', '-i', REC, '-vf', f'setpts=PTS/{sp:.5f},fps=30',
                                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    def get(s):
        buf = s.p.stdout.read(RW * RH * 3)
        if len(buf) == RW * RH * 3: s.last = clean(np.frombuffer(buf, np.uint8).reshape(RH, RW, 3).copy(), s.blur)
        return s.last
    def close(s): s.p.stdout.close(); s.p.kill()
_K = {}
def still(t):
    if t not in _K:
        p = f'{B}/fr/k{t}.png'
        if not os.path.exists(p): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', REC, '-frames:v', '1', p], check=True)
        _K[t] = clean(np.array(Image.open(p).convert('RGB')))
    return _K[t]
def crop(fr, box):
    x0, y0, x1, y1 = box; k = W / (x1 - x0)
    M = np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def BX(cx, cy, w):
    """16:9 box centred on (cx,cy), clamped to the recording"""
    w = min(w, RH * 16 / 9); h = w * 9 / 16; x0 = max(0, min(RW - w, cx - w / 2)); y0 = max(0, min(RH - h, cy - h / 2)); return (x0, y0, x0 + w, y0 + h)
WIDE_R = BX(960, 431, 1600)
class Cx:
    def __init__(s, box): s.box = box
    def P(s, x, y): x0, y0, x1, y1 = s.box; k = W / (x1 - x0); return ((x - x0) * k, (y - y0) * k)
    def R(s, x0, y0, x1, y1): a = s.P(x0, y0); b = s.P(x1, y1); return (a[0], a[1], b[0], b[1])
def keybox(t, keys, dur=0.7):
    box = keys[0][1]
    for i, (tk, b) in enumerate(keys):
        if t >= tk:
            prev = keys[i - 1][1] if i else b; k = eio((t - tk) / dur); box = tuple(lerp(p, q, k) for p, q in zip(prev, b))
    return box

# photos
_P = {}
def photo(path):
    if path not in _P: _P[path] = Image.open(path).convert('RGBA')
    return _P[path]
_BGB = {}
def blurbg(path):
    if path not in _BGB:
        im = photo(path).convert('RGB'); s = max(W / im.width, H / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1))
        im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H)).resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
        _BGB[path] = Image.blend(im, Image.new('RGB', (W, H), BLK), 0.62).convert('RGBA')
    return _BGB[path].copy()
def kb(path, t, d, z0=1.0, z1=1.06, c0=(0.5, 0.5), c1=(0.5, 0.5)):
    """full-bleed Ken Burns of a landscape photo"""
    im = photo(path); k = eio(t / max(d, 0.01)); z = lerp(z0, z1, k); cx, cy = lerp(c0[0], c1[0], k), lerp(c0[1], c1[1], k)
    s = max(W / im.width, H / im.height) * z; w, h = W / s, H / s
    x0 = max(0, min(im.width - w, cx * im.width - w / 2)); y0 = max(0, min(im.height - h, cy * im.height - h / 2))
    a = np.array(im.convert('RGB')); return Image.fromarray(crop_img(a, (x0, y0, x0 + w, y0 + h))).convert('RGBA'), (x0, y0, s)
def crop_img(a, box):
    x0, y0, x1, y1 = box; k = W / (x1 - x0); M = np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]])
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def card_on(base, path_or_im, cx, cy, h, a=1.0, radius=22, shadow=True, rot=0):
    im = photo(path_or_im) if isinstance(path_or_im, str) else path_or_im
    k_ = _k('card')
    if 0 < a < 1: _reg(k_, 'tap', -29)
    w = int(im.width * h / im.height); c = im.resize((w, int(h)), Image.LANCZOS)
    m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, int(h) - 1), radius=radius, fill=int(255 * a))
    if c.mode == 'RGBA': m = Image.fromarray(np.minimum(np.array(m), np.array(c.getchannel('A'))))
    c.putalpha(m)
    if rot: c = c.rotate(rot, expand=True, resample=Image.BICUBIC)
    x, y = int(cx - c.width / 2), int(cy - c.height / 2)
    if shadow and a > 0:
        sh = Image.new('RGBA', base.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x + 10, y + 18, x + c.width + 10, y + c.height + 18), radius=radius, fill=(0, 0, 0, int(150 * a)))
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    base.alpha_composite(c, (x, y)); return (x, y, x + c.width, y + c.height)
def checker(w, h, s=28):
    a = np.zeros((h, w, 3), np.uint8) + 235; yy, xx = np.mgrid[0:h, 0:w]; a[((xx // s + yy // s) % 2) == 1] = 200
    return Image.fromarray(a).convert('RGBA')

# ---------------- overlays ----------------
def timer(im, t, t0, t1, v1, real=True):
    """clock badge counting 0 → v1 seconds while the wait is sped up"""
    if t < t0 - 0.2: return
    v = v1 * min(1, max(0, (t - t0) / max(0.01, t1 - t0))); a = fin(t, t0 - 0.2, 0.25)
    if t0 <= t < t1: _reg(('tick', ST['shot'], int(v)), 'tick', -31)
    if t >= t1: _reg(('chime', ST['shot']), 'chime', -25)
    badge(im, a, f'{v:4.1f} s' + ('  ×fast' if (t < t1 and real) else ''), AMB if t < t1 else GREEN)
def badge(im, a, txt, col=AMB):
    if a <= 0: return
    d = ImageDraw.Draw(im); f = mono(40, 700); w = d.textlength(txt, font=f) + 120; x = W - w - 50; y = 46
    d.rounded_rectangle((x, y, x + w, y + 84), radius=42, fill=(12, 13, 20, int(235 * a)), outline=col + (int(255 * a),), width=3)
    cx, cy = x + 48, y + 42; d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), outline=col + (int(255 * a),), width=4); d.line((cx, cy, cx, cy - 11, cx, cy, cx + 9, cy + 5), fill=col + (int(255 * a),), width=4)
    d.text((x + 84, y + 42), txt, font=f, fill=WHITE + (int(255 * a),), anchor='lm')
def tag(im, a, txt, col=WHITE, tc=BLK, xy=(56, 56), size=34):
    """small corner label (BEFORE / AFTER / EDIT 1 …)"""
    if a <= 0: return
    if a < 1: _reg(('tag', ST['shot'], txt), 'tap', -30)
    d = ImageDraw.Draw(im); f = mono(size, 700); w = d.textlength(txt, font=f) + 48; x, y = xy
    d.rounded_rectangle((x, y, x + w, y + size + 30), radius=12, fill=col + (int(240 * a),)); d.text((x + 24, y + (size + 30) / 2), txt, font=f, fill=tc + (int(255 * a),), anchor='lm')
def stepcard(im, a, n, title, col=GEMB):
    """chapter label top-left: number chip + title"""
    if a <= 0: return
    if a < 1: _reg(('step', title), 'swish', -30)
    d = ImageDraw.Draw(im); x = 50 - int(30 * (1 - a)); f = sg(44, 700); w = d.textlength(title, font=f) + 150
    d.rounded_rectangle((x, 44, x + w, 132), radius=26, fill=(12, 13, 20, int(225 * a)))
    d.ellipse((x + 18, 58, x + 78, 118), fill=col + (int(255 * a),)); d.text((x + 48, 88), str(n), font=sg(36, 800), fill=WHITE + (int(255 * a),), anchor='mm')
    d.text((x + 100, 88), title, font=f, fill=WHITE + (int(255 * a),), anchor='lm')
def wipe2(im_a, im_b, k, vertical_line=True):
    """reveal im_b from the left up to k (0..1) with a white divider"""
    if 0 < k < 1: _reg(('wipe', ST['shot']), 'wipe', -27)
    x = int(W * k); out = im_a.copy(); out.paste(im_b.crop((0, 0, x, H)), (0, 0))
    if 0 < k < 1: ImageDraw.Draw(out).rectangle((x - 3, 0, x + 3, H), fill=(255, 255, 255, 255))
    return out
def arrowline(im, p0, p1, col=AMB, a=1.0, w=7):
    if a <= 0: return
    d = ImageDraw.Draw(im); x0, y0 = p0; x1, y1 = p1; x1 = lerp(x0, x1, a); y1 = lerp(y0, y1, a)
    d.line((x0, y0, x1, y1), fill=col + (255,), width=w); ang = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1): d.line((x1, y1, x1 - 26 * math.cos(ang + s * 0.5), y1 - 26 * math.sin(ang + s * 0.5)), fill=col + (255,), width=w)
def counter(im, cx, cy, a, val, fmt, size=150, col=WHITE, sub=None):
    if a <= 0: return
    if a < 1: _reg(_k('cnt'), 'tap', -28)
    glow_text(im, (cx, cy), fmt.format(val), sg(size, 800), col, r=10)
    if sub: ImageDraw.Draw(im).text((cx, cy + size * 0.72), sub, font=mono(32, 700), fill=GREY + (255,), anchor='mm')

# ---------------- renderer ----------------
EV = []
def enc_open(name):
    return subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f'{O}/{name}.mp4'], stdin=subprocess.PIPE)
def render_seg(name, key, shots):
    """shots: dict(w=weight, rec=(a,b)|None, keys=[(sec, box)], img=fn(t,d)->RGBA, over=fn(im,t,d,cx), blur=[...], sfx=[(sec,name,gain)], cut=bool)"""
    D = VD[int(key[1:]) - 1]; tot = sum(s['w'] for s in shots); N = int(round(D * 30)); enc = enc_open(name); done = 0; tseg = 0.0; ev = []
    AUTO.clear(); SEEN.clear()
    for i, s in enumerate(shots):
        n = int(round(N * sum(x['w'] for x in shots[:i + 1]) / tot)) - done; d = n / 30
        for (ts, nm, g) in s.get('sfx', []):
            if nm == 'click': ev.append((tseg + ts - 0.01, 'click', -21))  # real mouse clicks only; everything else is automatic
        if i and not s.get('soft'): ev.append((max(0, tseg - 0.06), 'cut', -31))
        if s.get('rec'):
            for tk, _b in s.get('keys', []):
                if tk > 0: ev.append((tseg + tk, 'swish', -31))
        ST['shot'] = i
        rec = Rec(s['rec'][0], s['rec'][1], d, s.get('blur', ())) if s.get('rec') else None
        for j in range(n):
            t = j / 30; NOW[0] = tseg + t; ST['n'] = 0
            if rec:
                fr = rec.get(); box = keybox(t, s.get('keys', [(0, WIDE_R)]))
                im = Image.fromarray(crop(fr, box)).convert('RGBA'); cx = Cx(box)
                if s.get('over'): s['over'](im, t, d, cx)
            else:
                im = s['img'](t, d)
            if i and t < 0.18 and not s.get('soft'):
                im.alpha_composite(Image.new('RGBA', im.size, (255, 255, 255, int(70 * (1 - t / 0.18)))))
            captions(im, tseg + t, D, key)
            enc.stdin.write(im.convert('RGB').tobytes())
        if rec: rec.close()
        done += n; tseg += d
    enc.stdin.close(); enc.wait(); json.dump(sorted(ev + AUTO), open(f'{B}/sfx_{name}.json', 'w')); print(name, round(D, 2), flush=True)

SOFA = EP + '/src/nb3_sofa.jpg'; GREENS = EP + '/out/t1_sofa_green.jpg'; V916 = EP + '/out/t4_final_916.jpg'
CUP = EP + '/out/t5_cup_cutout.png'; CUPS = EP + '/src/nb3_cups.jpg'; ALLEY = EP + '/src/nb3_alley.jpg'; SIGN = EP + '/out/t6_chefchaouen_sign.jpg'
IMG_ED = (584, 110, 1596, 750)  # image area in the editor (landscape)
def edcrop(t, box=None):
    return Image.fromarray(crop(still(t), box or BX(1090, 430, 1060))).convert('RGBA')

# ===================== S1 hook =====================
def s1():
    K = 'S1'; tg, tb, tc, tv, tf, ta = at(K, 'Green'), at(K, 'blanket'), at(K, 'that blurry'), at(K, 'and a vertical'), at(K, 'Four'), at(K, 'All in')
    after_blanket = edcrop(186, BX(1090, 425, 1000)); v_after = Image.fromarray(still(268)[122:738, 904:1224].copy())
    def f(t, d):
        if t < tb:
            a, _ = kb(SOFA, t, tb, 1.08, 1.0)
            if t >= tg:
                bb, _ = kb(GREENS, t, tb, 1.08, 1.0); a = wipe2(a, bb, eio((t - tg) / 0.6))
            im = a; tag(im, 1 - fin(t, tg, .3), 'BEFORE')
            pill(im, (W / 2, 150), 'Sofa → green velvet', GREEN, fin(t, tg + .3), 46, tc=(8, 30, 18), icon='check')
        elif t < tc:
            im = after_blanket.copy(); z = 1 + 0.05 * (t - tb); im = Image.fromarray(cv2.resize(np.array(im.convert('RGB')), None, fx=z, fy=z)[int((H * z - H) / 2):int((H * z - H) / 2) + H, int((W * z - W) / 2):int((W * z - W) / 2) + W]).convert('RGBA')
            pill(im, (W / 2, 150), 'Blanket removed', GREEN, fin(t, tb + .15), 46, tc=(8, 30, 18), icon='check')
        elif t < tv:
            im = background(); card_on(im, v_after, W / 2, H / 2 - 10, 860 + 30 * (t - tc))
            pill(im, (W / 2, 120), 'Blurry curtain erased', GREEN, fin(t, tc + .15), 46, tc=(8, 30, 18), icon='check')
        elif t < tf:
            im = blurbg(V916); k = eio((t - tv) / .5); card_on(im, V916, W / 2 + 500 * (1 - k), H / 2, 900, a=1)
            pill(im, (W / 2 - 520, H / 2), '9:16 for Reels', GREEN, fin(t, tv + .2), 50, tc=(8, 30, 18), icon='check')
        else:
            im = background()
            for k, (src, lab) in enumerate([(GREENS, 'Recolor'), (after_blanket, 'Remove'), (v_after, 'Erase'), (V916, 'Resize')]):
                a = fin(t, tf + k * 0.15)
                if a <= 0: continue
                img = photo(src) if isinstance(src, str) else src
                th = img.copy(); th.thumbnail((380, 300)); card_on(im, th, 300 + k * 440, 330 + 40 * (1 - a), th.height, a=a)
                ImageDraw.Draw(im).text((300 + k * 440, 520), lab, font=mono(30, 700), fill=GREY + (int(255 * a),), anchor='mm')
            for k, (big, sub) in enumerate([('4', 'EDITS'), ('~80 s', 'TOTAL'), ('$0', 'FREE PLAN')]):
                a = fin(t, tf + 0.7 + k * 0.35)
                if a > 0: counter(im, W / 2 - 520 + k * 520, 680, a, big, '{}', 110, AMB if k == 2 else WHITE, sub)
            if t > ta:
                a = fin(t, ta); im.alpha_composite(Image.new('RGBA', im.size, (8, 9, 14, int(200 * a))))
                glow_text(im, (W / 2, 420), 'Free Gemini account', sg(84), WHITE); pill(im, (W / 2, 560), 'Nano Banana 3 · here is exactly how', GEMB, fin(t, ta + .3), 44)
        return im
    sfx = [(tg, 'whoosh', -16), (tg + .3, 'ding', -18), (tb, 'pop', -14), (tc, 'pop', -14), (tv, 'whoosh', -16), (tf, 'pop', -14), (tf + .7, 'click', -14), (tf + 1.05, 'click', -14), (tf + 1.4, 'ding', -16), (ta, 'riser', -20)]
    render_seg('s1', K, [dict(w=1, img=f, sfx=sfx)])

# ===================== S2 where =====================
def s2():
    K = 'S2'; D = VD[1]; to = at(K, 'Open Gemini'); td = at(K, 'and drop'); tf = at(K, "I'm on")
    def title(t, d):
        im = blurbg(SOFA); a = fin(t, 0.1)
        glow_text(im, (W / 2, 330), 'Nano Banana 3', sg(130), WHITE); ImageDraw.Draw(im).text((W / 2, 440), "GOOGLE'S NEW IMAGE MODEL · INSIDE GEMINI", font=mono(34, 700), fill=GREY + (int(255 * a),), anchor='mm')
        for k, (txt, col) in enumerate([('Since 8 Dec 2026', GEMB), ('Free', GREEN), ('18+', AMB), ('Worldwide', TEAL)]):
            pill(im, (W / 2 - 600 + [0, 400, 690, 1000][k] + 60, 600), txt, col, fin(t, 0.6 + k * 0.5), 44, tc=BLK if col != GEMB else WHITE)
        return im
    gal = ((1130, 60, 1920, 500),)
    def ov_menu(im, t, d, cx):
        ring(im, cx.R(8, 166, 40, 198), AMB, fin(t, 0.5)); pill(im, (cx.P(60, 182)[0] + 150, cx.P(60, 182)[1]), 'Images', AMB, fin(t, 0.7), 40, tc=BLK, anchor='lm')
    def ov_drop(im, t, d, cx):
        pill(im, (W / 2, 120), 'Drop in a photo', GEMB, fin(t, 0.2), 44)
    def ov_free(im, t, d, cx):
        ring(im, cx.R(1716, 14, 1862, 52), GREEN, fin(t, 0.3)); pill(im, (W / 2, 640), 'Free account · no subscription', GREEN, fin(t, 0.5), 50, tc=(8, 30, 18), icon='check')
    render_seg('s2', K, [dict(w=to, img=title, sfx=[(0.6 + k * .5, 'pop', -16) for k in range(4)]),
                         dict(w=td - to, rec=(30, 40), blur=gal, keys=[(0, BX(500, 300, 1500)), (0.4, BX(300, 200, 820))], over=ov_menu, sfx=[(0.5, 'click', -12)]),
                         dict(w=tf - td, rec=(40, 50), blur=gal, keys=[(0, BX(986, 640, 1100)), (1.5, BX(986, 640, 900))], over=ov_drop),
                         dict(w=D - tf, rec=(50, 54), blur=gal, keys=[(0, BX(1650, 160, 800)), (0.6, BX(1700, 120, 620))], over=ov_free, sfx=[(0.5, 'ding', -18)])])

# ===================== S3 change one thing =====================
PROMPT1 = 'Change only the sofa to dark green velvet. Keep everything else exactly the same.'
def diffmap():
    a = np.array(Image.open(SOFA).convert('RGB').resize((1344, 756), Image.LANCZOS)).astype(np.int16); b = np.array(Image.open(GREENS).convert('RGB')).astype(np.int16)
    m = (np.abs(a - b).mean(2) > 40); left = m[:, :int(1344 * .35)].mean() * 100
    g = cv2.cvtColor(b.astype(np.uint8), cv2.COLOR_RGB2GRAY); base = np.stack([g * 0.35] * 3, 2).astype(np.uint8); base[m] = (255, 60, 80)
    return Image.fromarray(base).convert('RGBA'), left
def s3():
    K = 'S3'; D = VD[2]; tty = at(K, 'I typed'); t17 = at(K, 'Seventeen'); tcmp = at(K, 'Then I compared'); tleft = at(K, 'On the left'); tpl = at(K, 'The plant'); tso = at(K, 'So always')
    dm, left = diffmap(); print('left diff %', round(left, 2))
    def ov_type(im, t, d, cx):
        stepcard(im, fin(t, 0.1), 1, 'Change one thing'); typecard(im, t, PROMPT1, t0=max(0.2, tty - 0.0), cps=34, label='MY PROMPT', a=fin(t, tty - 0.3), y=560, col=GEMB, size=50)
    def ov_wait(im, t, d, cx):
        timer(im, t, 0.1, d - 1.6, 16.8)
    def compare(t, d):
        tt = t + tcmp
        im = background()
        if tt < tleft:
            card_on(im, SOFA, W / 2 - 470, H / 2 - 40, 480); card_on(im, GREENS, W / 2 + 470, H / 2 - 40, 480)
            ImageDraw.Draw(im).text((W / 2 - 470, 820), 'ORIGINAL', font=mono(32, 700), fill=GREY + (255,), anchor='mm'); ImageDraw.Draw(im).text((W / 2 + 470, 820), 'GEMINI', font=mono(32, 700), fill=GREY + (255,), anchor='mm')
            pill(im, (W / 2, 120), 'Pixel-by-pixel diff', AMB, fin(t, 0.2), 44, tc=BLK)
        else:
            k = fin(tt, tleft, .5); r = card_on(im, dm, W / 2, H / 2 - 30, 760)
            x0, y0, x1, y1 = r; xl = x0 + (x1 - x0) * .35
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle((x0, y0, xl, y1), fill=(40, 220, 140, int(50 * k)), outline=GREEN + (int(255 * k),), width=5); im.alpha_composite(lay)
            counter(im, (x0 + xl) / 2, y0 + 120, k, left * k, '{:.1f}%', 120, GREEN, 'CHANGED')
            pill(im, ((xl + x1) / 2, y0 + 70), 'red = changed pixels', RED, fin(tt, tleft + .4), 34)
        return im
    def untouched(t, d):
        im, (x0, y0, s) = kb(GREENS, t, d, 1.0, 1.04)
        def P(x, y): return ((x - x0) * s, (y - y0) * s)
        for k, (bx, lab) in enumerate([((150, 90, 400, 400), 'plant'), ((240, 40, 400, 330), 'lamp')]):
            a = fin(t, 0.2 + k * 0.5)
            if a > 0:
                pa = P(bx[0], bx[1]); pb = P(bx[2], bx[3]); ring(im, (pa[0], pa[1], pb[0], pb[1]), GREEN, a)
        pill(im, (W / 2 + 300, 160), 'Untouched', GREEN, fin(t, 0.3), 50, tc=(8, 30, 18), icon='check')
        if t > tso - tpl:
            a = fin(t, tso - tpl, .4); im.alpha_composite(Image.new('RGBA', im.size, (8, 9, 14, int(215 * a))))
            ImageDraw.Draw(im).text((W / 2, 330), 'ALWAYS END YOUR PROMPT WITH', font=mono(36, 700), fill=AMB + (int(255 * a),), anchor='mm')
            glow_text(im, (W / 2, 470), '“Keep everything else', sg(96), WHITE); glow_text(im, (W / 2, 590), 'exactly the same.”', sg(96), WHITE)
        return im
    render_seg('s3', K, [dict(w=t17, rec=(48, 62), keys=[(0, BX(986, 620, 1200)), (1.2, BX(986, 700, 760))], over=ov_type, blur=((1130, 60, 1920, 500),), sfx=[(tty, 'pop', -16)]),
                         dict(w=tcmp - t17, rec=(62, 90), keys=[(0, BX(986, 420, 1100)), (2.0, BX(986, 374, 760))], over=ov_wait, sfx=[(0.1, 'riser', -22), (tcmp - t17 - 1.6, 'ding', -14)]),
                         dict(w=tpl - tcmp, img=compare, sfx=[(tleft - tcmp, 'pop', -14)]),
                         dict(w=D - tpl, img=untouched, sfx=[(0.2, 'ding', -18), (tso - tpl, 'whoosh', -16)])])

# ===================== S4 select + delete =====================
def s4():
    K = 'S4'; D = VD[3]; tsel = at(K, 'The Select'); tlist = at(K, 'the sofa,'); tcl = at(K, 'I click'); tdel = at(K, 'I delete'); t31 = at(K, 'Thirty'); tgone = at(K, 'the blanket is gone')
    items = [('sofa', 222, at(K, 'the sofa,')), ('plant', 320, at(K, 'the plant')), ('blanket', 418, at(K, 'the blanket,')), ('lamp', 516, at(K, 'the lamp'))]
    def ov_mod(im, t, d, cx):
        stepcard(im, fin(t, 0.1), 2, 'Select & delete'); ring(im, cx.R(1192, 180, 1262, 216), AMB, fin(t, 0.4) * (1 - fin(t, 1.1, .2)))
    def ov_scan(im, t, d, cx):
        pill(im, (W / 2, 1080 - 210), 'Select = AI finds every object', GEMB, fin(t, 0.4), 42)
    def ov_list(im, t, d, cx):
        for nm, y, ts in items:
            a = fin(t, ts - tlist + 0.05)
            if a > 0:
                ring(im, cx.R(96, y - 42, 456, y + 42), AMB if nm == 'blanket' else WHITE, a, w=5, pad=6)
                pill(im, (cx.P(470, y)[0] + 20, cx.P(470, y)[1]), nm, AMB if nm == 'blanket' else (40, 44, 60), a, 38, tc=BLK if nm == 'blanket' else WHITE, anchor='lm')
    def ov_panel(im, t, d, cx):
        tt = t + tcl
        for k, (r, lab, ts) in enumerate([((96, 270, 260, 312), 'Recolor', at(K, 'recolor')), ((96, 366, 456, 486), 'Describe a change', at(K, 'describe')), ((414, 170, 462, 214), 'Delete', at(K, 'or delete'))]):
            a = fin(tt, ts)
            if a > 0: ring(im, cx.R(*r), RED if lab == 'Delete' else AMB, a, w=5, pad=8); pill(im, (cx.P(r[2], r[1])[0] + 40, cx.P(r[2], (r[1] + r[3]) / 2)[1]), lab, RED if lab == 'Delete' else AMB, a, 36, tc=WHITE if lab == 'Delete' else BLK, anchor='lm')
    def ov_wait(im, t, d, cx):
        timer(im, t, 0.1, d - 0.4, 31.3)
    bef = edcrop(128, BX(1380, 330, 700)); aft = edcrop(186, BX(1380, 330, 700))
    def ba(t, d):
        k = eio((t - 0.3) / 1.2); im = wipe2(bef, aft, k); tag(im, 1 - k, 'BEFORE'); tag(im, k, 'AFTER', GREEN, (8, 30, 18), (W - 250, 56))
        pill(im, (W / 2, 1080 - 210), 'Sofa back rebuilt · sunlight included', GREEN, fin(t, 1.8), 42, tc=(8, 30, 18), icon='check')
        return im
    render_seg('s4', K, [dict(w=tsel, rec=(84, 104), keys=[(0, BX(1230, 260, 900)), (1.8, BX(960, 431, 1532))], over=ov_mod, sfx=[(1.1, 'click', -12)]),
                         dict(w=tlist - tsel, rec=(106, 115), keys=[(0, WIDE_R)], over=ov_scan, sfx=[(0.3, 'riser', -22)]),
                         dict(w=tcl - tlist, rec=(116, 126), keys=[(0, BX(420, 420, 1000))], over=ov_list, sfx=[(ts - tlist, 'pop', -16) for _, _, ts in items]),
                         dict(w=t31 - tcl, rec=(127, 141), keys=[(0, BX(420, 330, 1000))], over=ov_panel, sfx=[(tdel - tcl, 'click', -12)]),
                         dict(w=tgone - t31, rec=(141, 176), keys=[(0, BX(1090, 430, 1200))], over=ov_wait, sfx=[(0.1, 'riser', -22)]),
                         dict(w=D - tgone, img=ba, sfx=[(0.3, 'whoosh', -14), (1.8, 'ding', -16)])])

# ===================== S5 erase =====================
def s5():
    K = 'S5'; D = VD[4]; ter = at(K, 'use Erase'); tpa = at(K, 'Paint'); tco = at(K, 'confirm'); t17 = at(K, 'seventeen')
    def ov_cur(im, t, d, cx):
        stepcard(im, fin(t, 0.1), 3, 'Erase brush'); ring(im, cx.R(900, 130, 968, 730), RED, fin(t, 0.5)); pill(im, (cx.P(990, 400)[0] + 20, cx.P(990, 400)[1]), 'blurry curtain', RED, fin(t, 0.7), 38, anchor='lm')
    def ov_tool(im, t, d, cx):
        ring(im, cx.R(30, 568, 70, 608), AMB, fin(t, 0.2)); pill(im, (cx.P(90, 588)[0] + 30, cx.P(90, 588)[1]), 'Erase', AMB, fin(t, 0.3), 40, tc=BLK, anchor='lm')
    def ov_paint(im, t, d, cx):
        tt = t + tpa
        if tt >= tco: ring(im, cx.R(96, 284, 140, 328), GREEN, fin(tt, tco)); pill(im, (cx.P(160, 306)[0] + 20, cx.P(160, 306)[1]), 'confirm', GREEN, fin(tt, tco + .1), 38, tc=(8, 30, 18), anchor='lm')
    def ov_wait(im, t, d, cx):
        timer(im, t, 0.1, d - 0.3, 16.8)
    BXE = BX(1000, 430, 720); bef = edcrop(226, BXE); aft = edcrop(268, BXE)
    def ba(t, d):
        k = eio((t - 0.2) / 1.0); im = wipe2(bef, aft, k); tag(im, 1 - k, 'BEFORE'); tag(im, k, 'AFTER', GREEN, (8, 30, 18), (W - 250, 56))
        pill(im, (W / 2, 1080 - 210), 'A wall where the curtain was', GREEN, fin(t, 1.0), 42, tc=(8, 30, 18), icon='check'); return im
    render_seg('s5', K, [dict(w=ter, rec=(218, 224), keys=[(0, BX(1060, 430, 1100))], over=ov_cur),
                         dict(w=tpa - ter, rec=(224, 228), keys=[(0, BX(300, 500, 900))], over=ov_tool, sfx=[(0.3, 'click', -12)]),
                         dict(w=t17 - tpa, rec=(228, 243), keys=[(0, BX(700, 430, 1300))], over=ov_paint, sfx=[(tco - tpa, 'click', -12)]),
                         dict(w=0.38 * (D - t17), rec=(243, 264), keys=[(0, BX(1060, 430, 1000))], over=ov_wait, sfx=[(0.1, 'riser', -22)]),
                         dict(w=0.62 * (D - t17), img=ba, sfx=[(0.2, 'whoosh', -14), (1.0, 'ding', -16)])])

# ===================== S6 resize =====================
def s6():
    K = 'S6'; D = VD[5]; t13 = at(K, 'Thirteen'); tinv = at(K, 'and it invented'); tcat = at(K, 'One catch')
    def ov_menu(im, t, d, cx):
        stepcard(im, fin(t, 0.1), 4, 'Resize to 9:16'); ring(im, cx.R(100, 536, 272, 586), AMB, fin(t, 0.8))
    def ov_wait(im, t, d, cx):
        timer(im, t, 0.1, d - 0.5, 13.1)
    def res(t, d):
        tt = t + tinv; im = blurbg(V916); r = card_on(im, V916, W / 2, H / 2 + 10, 980)
        x0, y0, x1, y1 = r; sy = (y1 - y0) / 1344
        a = fin(tt, tinv + 0.1) * (1 - fin(tt, tcat, .3))
        if a > 0:
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            dl.rectangle((x0, y0, x1, y0 + 300 * sy), fill=(66, 133, 244, int(70 * a)), outline=GEMB + (int(255 * a),), width=5)
            dl.rectangle((x0, y0 + 1120 * sy, x1, y1), fill=(66, 133, 244, int(70 * a)), outline=GEMB + (int(255 * a),), width=5); im.alpha_composite(lay)
            pill(im, (x0 - 40, y0 + 150 * sy), 'NEW ceiling', GEMB, a, 42, anchor='rm'); pill(im, (x0 - 40, y0 + 1230 * sy), 'NEW rug', GEMB, fin(tt, tinv + .8) * (1 - fin(tt, tcat, .3)), 42, anchor='rm')
        if tt > tcat:
            a = fin(tt, tcat); ring(im, (x1 - 90, y0 + 860 * sy, x1 + 10, y0 + 1180 * sy), RED, a)
            pill(im, (x1 + 50, y0 + 1020 * sy), 'arm cut off', RED, a, 42, anchor='lm')
            pill(im, (x1 + 50, y0 + 1020 * sy + 110), 'Check your edges', AMB, fin(tt, at(K, 'So always')), 40, tc=BLK, anchor='lm')
        return im
    render_seg('s6', K, [dict(w=t13, rec=(186, 197), keys=[(0, BX(960, 431, 1400)), (1.0, BX(330, 420, 900))], over=ov_menu, sfx=[(t13 - 1.0, 'click', -12)]),
                         dict(w=tinv - t13, rec=(197, 212), keys=[(0, BX(1000, 430, 1100))], over=ov_wait, sfx=[(0.1, 'riser', -22), (tinv - t13 - .4, 'ding', -16)]),
                         dict(w=D - tinv, img=res, sfx=[(tcat - tinv, 'buzz', -16)])])

# ===================== S7 transparent PNG =====================
PROMPT5 = 'Cut out the front cup with its saucer and put it on a transparent background, as a PNG for my online shop.'
def s7():
    K = 'S7'; D = VD[6]; t16 = at(K, 'Sixteen'); t82 = at(K, 'Eighty'); tdr = at(K, 'Drop it')
    cup = photo(CUP); ca = np.array(cup.getchannel('A')); transp = (ca == 0).mean() * 100; print('transparent %', round(transp, 1))
    def ask(t, d):
        im, _ = kb(CUPS, t, d, 1.0, 1.08, (0.5, 0.45), (0.5, 0.55))
        stepcard(im, fin(t, 0.1), 5, 'Transparent PNG'); typecard(im, t, PROMPT5, t0=0.5, cps=45, label='MY PROMPT', a=fin(t, 0.4), y=600, col=GEMB, size=46); return im
    def ov_wait(im, t, d, cx):
        timer(im, t, 0.1, d - 0.4, 15.8)
    cols = [(255, 214, 0), (66, 133, 244), (255, 90, 160), (40, 220, 140), (245, 245, 245)]
    def res(t, d):
        tt = t + t16
        if tt < tdr:
            im = checker(W, H, 32); card_on(im, cup, W / 2 - 200, H / 2 - 20, 820, shadow=False, radius=0)
            if tt > t82:
                a = fin(tt, t82); d0 = ImageDraw.Draw(im); d0.rounded_rectangle((W / 2 + 280, 300, W / 2 + 820, 640), radius=30, fill=(12, 13, 20, int(235 * a)))
                counter(im, W / 2 + 550, 440, a, transp * a, '{:.0f}%', 130, GREEN, 'FULLY TRANSPARENT')
            pill(im, (W / 2 - 200, 110), 'A real PNG', GREEN, fin(tt, t16 + .4), 46, tc=(8, 30, 18), icon='check')
        else:
            k = (tt - tdr) / 0.9; i = min(len(cols) - 1, int(k)); im = Image.new('RGBA', (W, H), cols[i] + (255,))
            card_on(im, cup, W / 2, H / 2 - 40, 760, shadow=False, radius=0)
        return im
    render_seg('s7', K, [dict(w=t16, img=ask, sfx=[(0.4, 'pop', -16)]),
                         dict(w=0.3 * (D - t16), rec=(349, 367), blur=((1130, 60, 1920, 500),), keys=[(0, BX(1260, 400, 1000))], over=ov_wait, sfx=[(0.1, 'riser', -22)]),
                         dict(w=0.7 * (D - t16), img=lambda t, d: res(t + 0.3 * (D - t16), d), sfx=[(0.2, 'ding', -16)] + [(tdr - t16 - .3 * (D - t16) + k * .9, 'pop', -18) for k in range(5)])])

# ===================== S8 text =====================
PROMPT6 = 'Add a small hand-painted wooden sign on the blue wall that says "Welcome to Chefchaouen" in white letters. Keep everything else the same.'
def s8():
    K = 'S8'; D = VD[7]; tsign = at(K, 'A hand'); t31 = at(K, 'Thirty'); tev = at(K, 'Even')
    def ask(t, d):
        im, _ = kb(ALLEY, t, d, 1.0, 1.06)
        stepcard(im, fin(t, 0.1), 6, 'Text (the hard one)')
        if t > tsign - 0.2: typecard(im, t, PROMPT6, t0=tsign, cps=48, label='MY PROMPT', a=fin(t, tsign - 0.2), y=600, col=GEMB, size=44)
        return im
    def ov_wait(im, t, d, cx):
        timer(im, t, 0.1, d - 0.3, 31.2)
    def res(t, d):
        im, (x0, y0, s) = kb(SIGN, t, d, 1.0, 2.6, (0.5, 0.5), (565 / 864, 450 / 1152))
        a = fin(t, 0.6); pa = ((512 - x0) * s, (408 - y0) * s); pb = ((620 - x0) * s, (490 - y0) * s)
        ring(im, (pa[0], pa[1], pb[0], pb[1]), GREEN, a, w=7)
        pill(im, (W / 2, 140), 'Spelling: perfect', GREEN, fin(t, 0.9), 48, tc=(8, 30, 18), icon='check')
        if t > tev - t31 - 0.3 - 0.35 * (D - t31): pass
        return im
    render_seg('s8', K, [dict(w=t31, img=ask, sfx=[(tsign, 'pop', -16)]),
                         dict(w=0.35 * (D - t31), rec=(450, 481), blur=((1130, 60, 1920, 500),), keys=[(0, BX(1300, 420, 1100))], over=ov_wait, sfx=[(0.1, 'riser', -22)]),
                         dict(w=0.65 * (D - t31), img=res, sfx=[(0.6, 'ding', -14)])])

# ===================== S9 limits =====================
def s9():
    K = 'S9'; D = VD[8]; tsz = at(K, 'Your downloads'); tgr = at(K, 'Great for'); tsy = at(K, 'And every')
    def f(t, d):
        im = background(); d0 = ImageDraw.Draw(im)
        glow_text(im, (W / 2, 120), '2 limits on the free plan', sg(70), WHITE)
        if t < tsy:
            a = fin(t, tsz); k = eio((t - tsz - 0.6) / 1.0)
            if a > 0:
                d0.text((W / 2, 230), 'LIMIT 1 · SMALLER DOWNLOADS', font=mono(34, 700), fill=AMB + (int(255 * a),), anchor='mm')
                bw0 = 1300; bw1 = bw0 * lerp(1, 1344 / 1920, k); bh0 = bw0 * 9 / 16 * 0.62
                x = W / 2 - bw0 / 2; y = 300
                d0.rectangle((x, y, x + bw0, y + bh0), outline=GREY + (int(255 * a),), width=4); d0.text((x + bw0 - 20, y + 20), '1920 px · my photo', font=mono(30, 700), fill=GREY + (int(255 * a),), anchor='ra')
                lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle((x, y + bh0 - bh0 * bw1 / bw0, x + bw1, y + bh0), fill=GEMB + (int(150 * a),)); im.alpha_composite(lay)
                if k > 0: d0.text((x + 24, y + bh0 - 24), f'{int(lerp(1920, 1344, k))} px · download', font=sg(44, 700), fill=WHITE + (255,), anchor='ld')
                if t > tgr:
                    pill(im, (W / 2 - 300, 900), 'Social media', GREEN, fin(t, tgr), 44, tc=(8, 30, 18), icon='check'); pill(im, (W / 2 + 300, 900), 'Big prints', RED, fin(t, tgr + .5), 44, icon='x')
        else:
            a = fin(t, tsy); r = card_on(im, SIGN, W / 2 - 330, H / 2 + 30, 640, a=a)
            sy = r[1] + (r[3] - r[1]) * ((t - tsy) / 2.0 % 1); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle((r[0], sy - 3, r[2], sy + 3), fill=GEMB + (200,))
            im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
            d0.text((W / 2 + 120, 360), 'LIMIT 2', font=mono(34, 700), fill=AMB + (255,), anchor='lm'); d0.text((W / 2 + 120, 440), 'SynthID watermark', font=sg(64, 700), fill=WHITE + (255,), anchor='lm')
            for k, ln in enumerate(['Invisible to the eye', 'On every image', 'Detectable as AI']): pill(im, (W / 2 + 120, 560 + k * 100), ln, GEMB if k < 2 else AMB, fin(t, tsy + 0.6 + k * 0.5), 38, tc=WHITE if k < 2 else BLK, anchor='lm')
        return im
    render_seg('s9', K, [dict(w=1, img=f, sfx=[(tsz, 'pop', -16), (tsz + .6, 'whoosh', -18), (tgr, 'ding', -18), (tgr + .5, 'buzz', -18), (tsy, 'whoosh', -16)])])

# ===================== S10 recap =====================
def s10():
    K = 'S10'; D = VD[9]; tall = at(K, 'All free'); tpr = at(K, 'My exact'); twh = at(K, 'Which photo')
    tiles = [(GREENS, 'Change one thing', at(K, 'Change one')), (edcrop(186, BX(1090, 425, 1000)), 'Select → delete', at(K, 'Select to')),
             (Image.fromarray(still(268)[122:738, 904:1224].copy()), 'Erase brush', at(K, 'Erase for')), (V916, 'Resize 9:16', at(K, 'Resize for')), (CUP, 'Transparent PNG', at(K, 'And transparent'))]
    def f(t, d):
        im = background(); glow_text(im, (W / 2, 110), '5 free moves in Gemini', sg(66), WHITE)
        for k, (src, lab, ts) in enumerate(tiles):
            a = fin(t, ts); x = 210 + k * 375
            if a <= 0: continue
            img = photo(src) if isinstance(src, str) else src; th = img.copy(); th.thumbnail((330, 300))
            if src == CUP: bg = checker(th.width, th.height, 14); bg.alpha_composite(th); th = bg
            card_on(im, th, x, 380 + 40 * (1 - a), th.height, a=a)
            d0 = ImageDraw.Draw(im); d0.ellipse((x - 26, 560, x + 26, 612), fill=GEMB + (int(255 * a),)); d0.text((x, 586), str(k + 1), font=sg(30, 800), fill=WHITE + (int(255 * a),), anchor='mm')
            d0.text((x, 650), lab, font=sg(34, 700), fill=WHITE + (int(255 * a),), anchor='mm')
        if t > tall: pill(im, (W / 2, 760), 'All free · all inside Gemini', GREEN, fin(t, tall), 44, tc=(8, 30, 18), icon='check')
        if t > tpr: pill(im, (W / 2 - 330, 880), 'Exact prompts in the description', ORANGE, fin(t, tpr), 40)
        if t > twh: pill(im, (W / 2 + 420, 880), 'Which photo would you fix first?', GEMB, fin(t, twh), 40)
        return im
    render_seg('s10', K, [dict(w=1, img=f, sfx=[(ts, 'pop', -15) for _, _, ts in tiles] + [(tall, 'ding', -16), (tpr, 'pop', -16), (twh, 'pop', -16)])])

if __name__ == '__main__':
    for n in sys.argv[1:]: globals()[n]()

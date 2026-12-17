# EN10 pilot — "100% Free" tools from There's An AI For That. 7 voice-over sections S1..S7, no presenter.
# Reuses the EN9 graphics engine (gfx21) with this episode's captures (1568x705) and script.
import sys, os, json, re
sys.path.insert(0, '/home/claude/tempo-assets/episodes/briefai-21')
import gfx21 as G
from gfx21 import *
from PIL import Image, ImageDraw, ImageFilter

EP = '/home/claude/tempo-assets/episodes/briefai-22'; B = '/home/claude/b22'; O = B + '/seg'; os.makedirs(O, exist_ok=True)
G.EP, G.B, G.O = EP, B, O
G.CH = 705; G.PAD = (G.PH - 705) // 2
T = json.load(open(EP + '/timing.json')); VD = [b - a for a, b in T['S']]
G.SCRIPT.clear()
for blk in re.split(r'\n\n(?=S\d+ \[)', open(EP + '/script_vids.md').read())[1:]:
    h, b = blk.split('\n', 1); G.SCRIPT[h.split()[0]] = ' '.join(b.split())
_load0 = G.load
def load(name):
    im = Image.open(f'{EP}/caps/{name}.jpg').convert('RGB')
    if name.startswith('taaft'):  # account name top-right
        reg = im.crop((1250, 0, 1568, 54)).filter(ImageFilter.GaussianBlur(14)); im.paste(reg, (1250, 0))
    bgi = im.resize((98, 44)).filter(ImageFilter.GaussianBlur(3)).resize((G.CW, G.PH), Image.BILINEAR)
    bgi = Image.blend(bgi, Image.new('RGB', (G.CW, G.PH), (6, 7, 12)), 0.6); bgi.paste(im, (0, G.PAD)); return bgi
G.load = load
SFX = G.SFX
TEAL = (0, 190, 170); PINK = (255, 90, 160); VIO = (150, 100, 255); BLUE = (66, 133, 244)
TOOLS = [('VideoPrompt', 'video prompts', VIO), ('ScamCheck Grok', 'scam detection', ORANGE), ('TaDaYoo', 'wishes', PINK),
         ('Coloromo', 'photo to art', TEAL), ('Nuz', 'news videos', BLUE)]

def head(im, t, kicker, title, col=ORANGE):
    d = ImageDraw.Draw(im); a = fin(t, 0.05)
    d.text((W / 2, 92), kicker, font=mono(32, 700), fill=col + (int(255 * a),), anchor='mm'); glow_text(im, (W / 2, 158), title, sg(62), WHITE)
def label_free(im, cx, cy, a, s=1.0):
    """the TAAFT-style '100% Free' label"""
    if a <= 0: return
    pill(im, (cx, cy), '100% Free', GREEN, a, int(34 * s), tc=(8, 30, 18))
def stamp(im, t0, t, txt, col=RED, xy=(W / 2, 560), size=96, rot=-8):
    if t < t0: return
    a = fin(t, t0, .25); f = sg(size, 800); d0 = ImageDraw.Draw(im); w = d0.textlength(txt, font=f) + 90; h = size + 70
    lay = Image.new('RGBA', (int(w) + 40, int(h) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((20, 20, w + 20, h + 20), radius=22, outline=col + (255,), width=12); d.text((w / 2 + 20, h / 2 + 20), txt, font=f, fill=col + (255,), anchor='mm')
    s = 1.8 - 0.8 * eio(a); lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC); lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.LANCZOS)
    lay.putalpha(lay.getchannel('A').point(lambda v: int(v * min(1, a * 1.5))))
    im.alpha_composite(lay, (int(xy[0] - lay.width / 2), int(xy[1] - lay.height / 2)))

# ---------------- S1 hook ----------------
def s1():
    D = VD[0]
    def f(t, d):
        im = background(); glow_text(im, (W / 2, 120), 'Labeled “100% Free”.', sg(72), WHITE)
        a0 = fin(t, 0.2); ImageDraw.Draw(im).text((W / 2, 205), "THERE'S AN AI FOR THAT · NEW & TRENDING · 17 DEC 2026", font=mono(30, 700), fill=GREY + (int(255 * a0),), anchor='mm')
        dd = ImageDraw.Draw(im)
        for k, (n, sub, col) in enumerate(TOOLS):
            x = 130 + k * 340; y = 300; a = fin(t, 0.8 + k * 0.45)
            if a <= 0: continue
            yy = y + 30 * (1 - a)
            dd.rounded_rectangle((x, yy, x + 310, yy + 330), radius=28, fill=(22, 24, 34, int(240 * a)), outline=col + (int(255 * a),), width=4)
            dd.ellipse((x + 105, yy + 40, x + 205, yy + 140), fill=col + (int(255 * a),)); dd.text((x + 155, yy + 90), n[0], font=sg(60, 800), fill=WHITE + (int(255 * a),), anchor='mm')
            f = sg(38, 800)
            while dd.textlength(n, font=f) > 280: f = sg(f.size - 2, 800)
            dd.text((x + 155, yy + 185), n, font=f, fill=WHITE + (int(255 * a),), anchor='mm'); dd.text((x + 155, yy + 232), sub, font=mono(24, 600), fill=GREY + (int(255 * a),), anchor='mm')
            label_free(im, x + 155, yy + 288, a, 0.8)
        if t > 0.45 * d:
            for k, txt in enumerate(['No account', 'No card', '1 real job each']):
                pill(im, (W / 2 - 430 + k * 430, 690), txt, AMB, fin(t, 0.45 * d + k * 0.35), 36, tc=(20, 20, 20))
        stamp(im, 0.72 * d, t, 'ONLY 1 DELIVERED', RED, (W / 2, 830), 66, -3)
        return im
    for k in range(5): SFX.append(('s1', 0.8 + k * 0.45, 'pop', -16))
    SFX.append(('s1', 0.72 * D, 'buzz', -14))
    render_seg('s1', 'S1', D, [dict(img=f, w=1)])

# ---------------- S2 rules ----------------
def s2():
    D = VD[1]
    def ov(im, t, d, ctx):
        ring(im, ctx.R(836, 528, 912, 552), GREEN, fin(t, 0.35 * d)); spotlight(im, ctx.R(826, 340, 1328, 562), fin(t, 0.3 * d))
        pill(im, (W / 2, 150), 'Filter: "100% Free"', GREEN, fin(t, 0.4 * d), 44, tc=(8, 30, 18))
    def rules(t, d):
        im = background(); head(im, t, 'THE RULES', 'Free means free', GREEN)
        for k, (txt, col, ic) in enumerate([('Open it in a browser', BLUE, None), ('No sign-up', GREEN, 'check'), ('No card', GREEN, 'check'),
                                             ('One real task', AMB, None), ('I check the result myself', ORANGE, None)]):
            pill(im, (W / 2, 300 + k * 118), txt, col, fin(t, 0.2 + k * 0.45), 46, tc=(20, 20, 20) if col in (GREEN, AMB) else WHITE, icon=ic)
        return im
    render_seg('s2', 'S2', D, [dict(img='taaft_videoprompt', w=0.45, cam=[(0, Z(300, 60, 1330, 700)), (0.25, Z(826, 340, 1328, 562))], over=ov, sfx=[(0.35, 'ding', -16)]),
                               dict(img=rules, w=0.55, sfx=[(0.1 + k * 0.08, 'pop', -18) for k in range(5)])],
               seg_over=lambda im, t, D: wipe(im, t, 'THE TEST', '5 tools · 0 dollars', GREEN))

# ---------------- S3 VideoPrompt ----------------
def s3():
    D = VD[2]
    def ov1(im, t, d, ctx):
        ring(im, ctx.R(282, 100, 600, 236), VIO, fin(t, 0.25 * d)); pill(im, (W / 2, 150), 'AI runs in your browser · model download first', VIO, fin(t, 0.15 * d), 38)
        if t > 0.5 * d:
            ring(im, ctx.R(330, 634, 738, 668), RED, fin(t, 0.55 * d)); pill(im, (W / 2, 865), 'Error · twice', RED, fin(t, 0.6 * d), 48, icon='x')
    def ov2(im, t, d, ctx):
        ring(im, ctx.R(812, 548, 1242, 676), RED, fin(t, 0.35 * d)); pill(im, (W / 2, 150), 'Builder: 6 menus → this prompt', VIO, fin(t, 0.1 * d), 40)
        if t > 0.55 * d: pill(im, (W / 2, 865), '20 words · 0 about my scene', RED, fin(t, 0.55 * d), 46, icon='x')
    def verdict(t, d):
        im = background(); head(im, t, 'TOOL 1 · VIDEOPROMPT · RELEASED 2 DAYS AGO', 'Free: yes. Useful: not here.', VIO)
        tags = [('Free', GREEN, 'check'), ('No sign-up', GREEN, 'check'), ('AI engine crashed', RED, 'x'), ('No scene in the prompt', RED, 'x')]
        for k, (txt, col, ic) in enumerate(tags):
            pill(im, (W / 2, 340 + k * 120), txt, col, fin(t, 0.15 + k * 0.3), 46, tc=(8, 30, 18) if col == GREEN else WHITE, icon=ic)
        return im
    render_seg('s3', 'S3', D, [dict(img='videoprompt_error', w=0.42, cam=[(0, WIDE), (0.12, Z(276, 96, 780, 680)), (0.5, Z(300, 560, 780, 680))], over=ov1, sfx=[(0.55, 'buzz', -15)]),
                               dict(img='videoprompt_builder', w=0.4, cam=[(0, Z(774, 240, 1282, 690)), (0.3, Z(800, 540, 1250, 690))], over=ov2, sfx=[(0.55, 'buzz', -16)]),
                               dict(img=verdict, w=0.18, sfx=[(0.1 + k * 0.1, 'pop', -18) for k in range(4)])],
               seg_over=lambda im, t, D: wipe(im, t, 'TOOL 1', 'VideoPrompt', VIO))

# ---------------- S4 ScamCheck Grok ----------------
def s4():
    D = VD[3]
    def ov(im, t, d, ctx):
        if t < 0.17 * d: pill(im, (W / 2, 120), 'On TAAFT: 100% Free', GREEN, fin(t, 0.02 * d), 40, tc=(8, 30, 18))
        ring(im, ctx.R(70, 78, 684, 100), RED, fin(t, 0.3 * d))
        if t > 0.55 * d: ring(im, ctx.R(70, 232, 372, 264), RED, fin(t, 0.55 * d)); pill(im, (W / 2, 865), 'Then your own key · ~2 cents a scan', RED, fin(t, 0.6 * d), 44)
    render_seg('s4', 'S4', D, [dict(img='scamcheck_home', w=0.8, cam=[(0, WIDE), (0.18, Z(60, 70, 700, 104)), (0.55, Z(60, 226, 700, 268))], over=ov, sfx=[(0.3, 'buzz', -15)]),
                               dict(img=lambda t, d: (lambda im: (head(im, t, 'TOOL 2 · SCAMCHECK GROK', 'Label vs website', ORANGE),
                                                                   pill(im, (W / 2 - 330, 450), 'TAAFT: 100% Free', GREEN, fin(t, 0.1), 48, tc=(8, 30, 18)),
                                                                   pill(im, (W / 2 + 330, 450), 'Site: sign up first', RED, fin(t, 0.4), 48),
                                                                   stamp(im, 0.8, t, "DON'T MATCH", RED, (W / 2, 720), 90, -5), im)[-1])(background()),
                                    w=0.2, sfx=[(0.3, 'buzz', -14)])],
               seg_over=lambda im, t, D: wipe(im, t, 'TOOL 2', 'ScamCheck Grok', ORANGE))

# ---------------- S5 TaDaYoo ----------------
V3 = 'Happy New Year, Sam! May this year bring endless glasses of Tangier mint tea, zero panicked sprints to the port, and at least one more adventure as unforgettable as the night we missed the last ferry. Best friend, partner in chaos, never change.'
def s5():
    D = VD[4]
    def ov1(im, t, d, ctx):
        if t < 0.62 * d: pill(im, (W / 2, 150), '“First wish without sign-up” · honest label', PINK, fin(t, 0.05 * d), 40)
        ring(im, ctx.R(313, 300, 757, 330), PINK, fin(t, 0.25 * d)); ring(im, ctx.R(313, 372, 757, 568), AMB, fin(t, 0.45 * d))
        if t > 0.7 * d: ring(im, ctx.R(802, 156, 1268, 368), GREEN, fin(t, 0.7 * d)); pill(im, (W / 2, 865), '3 versions in seconds', GREEN, fin(t, 0.75 * d), 44, tc=(8, 30, 18), icon='check')
    def v3(t, d):
        im = background(); typecard(im, t, V3, t0=0.3, cps=38, label='VERSION 3 · FUNNY · 43 WORDS', a=fin(t, 0), y=470, col=PINK, size=44)
        if t > 0.7 * d:
            for k, txt in enumerate(['Tangier', 'mint tea', 'the last ferry']): pill(im, (W / 2 - 420 + k * 420, 800), txt, GREEN, fin(t, 0.7 * d + k * 0.3), 38, tc=(8, 30, 18), icon='check')
        return im
    def ov2(im, t, d, ctx):
        ring(im, ctx.R(410, 528, 660, 548), RED, fin(t, 0.2 * d)); pill(im, (W / 2, 865), 'Wish #2 needs an account', RED, fin(t, 0.3 * d), 46, icon='x')
    render_seg('s5', 'S5', D, [dict(img='tadayoo_wish', w=0.45, cam=[(0, WIDE), (0.2, Z(300, 150, 1280, 600))], over=ov1, sfx=[(0.72, 'ding', -14)]),
                               dict(img=v3, w=0.38, sfx=[(0.75, 'pop', -16)]),
                               dict(img='tadayoo_signin', w=0.17, cam=[(0, Z(300, 380, 800, 570))], over=ov2, sfx=[(0.3, 'buzz', -16)])],
               seg_over=lambda im, t, D: wipe(im, t, 'TOOL 3', 'TaDaYoo', PINK))

# ---------------- S6 Coloromo + Nuz ----------------
def s6():
    D = VD[5]
    def ov(im, t, d, ctx):
        pill(im, (W / 2, 150), 'Upload → cropped to a square', TEAL, fin(t, 0.05 * d), 40)
        ring(im, ctx.R(1140, 40, 1224, 124), TEAL, fin(t, 0.15 * d)); ring(im, ctx.R(334, 184, 1222, 690), RED, fin(t, 0.4 * d))
        if t > 0.4 * d: badge(im, fin(t, 0.4 * d), f'{min(46.5, 46.5 * (t - 0.4 * d) / (0.45 * d)):.0f} s', RED)
        if t > 0.85 * d: pill(im, (W / 2, 865), '46 s → back to the start · try 2 froze', RED, fin(t, 0.85 * d), 42, icon='x')
    def nuz(t, d):
        im = background(); head(im, t, 'TOOL 5 · NUZ · TRENDING THIS WEEK', 'The website is a door to an app', BLUE)
        dd = ImageDraw.Draw(im); a = fin(t, 0.2)
        dd.rounded_rectangle((430, 270, 1490, 700), radius=30, fill=(16, 20, 40, int(245 * a)), outline=BLUE + (int(255 * a),), width=3)
        dd.text((W / 2, 360), 'getnuz.co', font=mono(34, 700), fill=GREY + (int(255 * a),), anchor='mm')
        pill(im, (W / 2, 470), 'Get the App', ORANGE, fin(t, 0.5), 50)
        dd.text((W / 2, 610), '“Nüz is joining Nourish…”', font=sg(46, 700), fill=WHITE + (int(255 * fin(t, 0.9)),), anchor='mm')
        if t > 0.6 * d: pill(im, (W / 2, 850), 'Nothing to test in a browser', RED, fin(t, 0.6 * d), 46, icon='x')
        return im
    render_seg('s6', 'S6', D, [dict(img='coloromo_loading', w=0.58, cam=[(0, WIDE), (0.3, Z(320, 30, 1240, 700))], over=ov, sfx=[(0.85, 'buzz', -15)]),
                               dict(img=nuz, w=0.42, sfx=[(0.1, 'whoosh', -18), (0.6, 'buzz', -16)])],
               seg_over=lambda im, t, D: wipe(im, t, 'TOOL 4', 'Coloromo', TEAL))

# ---------------- S7 scoreboard + advice ----------------
ROWS = [('VideoPrompt', VIO, 'yes', 'no · engine crashed'), ('ScamCheck Grok', ORANGE, 'no · sign-up', '—'),
        ('TaDaYoo', PINK, '1 wish', 'yes · 3 good wishes'), ('Coloromo', TEAL, 'yes', 'no · 46 s, nothing'), ('Nuz', BLUE, 'app only', '—')]
def s7():
    D = VD[6]
    def board(t, d):
        im = background(); head(im, t, 'THE SCOREBOARD', '“100% Free” · tested 17 Dec 2026', GREEN); dd = ImageDraw.Draw(im)
        cols = [170, 760, 1220]; a = fin(t, 0.2)
        for k, h in enumerate(['TOOL', 'FREE, NO ACCOUNT?', 'A REAL RESULT?']): dd.text((cols[k], 265), h, font=mono(28, 700), fill=GREY + (int(255 * a),), anchor='lm')
        for r, (n, col, fr, res) in enumerate(ROWS):
            b = fin(t, 0.4 + r * 0.35, .3)
            if b <= 0: continue
            y = 335 + r * 100; dd.rounded_rectangle((130, y - 40, W - 130, y + 40), radius=18, fill=(22, 24, 34, int(235 * b)))
            dd.rounded_rectangle((130, y - 40, 142, y + 40), radius=6, fill=col + (int(255 * b),))
            dd.text((cols[0], y), n, font=sg(40, 800), fill=WHITE + (int(255 * b),), anchor='lm')
            dd.text((cols[1], y), fr, font=mono(32, 700), fill=(GREEN if fr == 'yes' else AMB if fr == '1 wish' else RED) + (int(255 * b),), anchor='lm')
            dd.text((cols[2], y), res, font=mono(32, 700), fill=(GREEN if res.startswith('yes') else RED if res.startswith('no') else GREY) + (int(255 * b),), anchor='lm')
        stamp(im, 0.55 * d, t, '1 / 5', RED, (W - 330, 900), 90, -6)
        return im
    def advice(t, d):
        im = background(); head(im, t, 'MY ADVICE', '“100% Free” is a claim, not a fact', GREEN)
        dd = ImageDraw.Draw(im); dd.text((W / 2, 300), 'Before you start, look for 3 words on the tool\'s own page:', font=sg(40, 600), fill=WHITE + (int(255 * fin(t, 0.2)),), anchor='mm')
        for k, w in enumerate(['sign up', 'credits', 'API key']): pill(im, (W / 2 - 440 + k * 440, 450), w, RED, fin(t, 0.6 + k * 0.4), 54)
        if t > 0.5 * d: pill(im, (W / 2, 640), 'Links + my test inputs in the description', ORANGE, fin(t, 0.5 * d), 38)
        if t > 0.7 * d: dd.text((W / 2, 780), 'Which free tool should I test next?', font=sg(52, 800), fill=AMB + (int(255 * fin(t, 0.7 * d)),), anchor='mm')
        return im
    render_seg('s7', 'S7', D, [dict(img=board, w=0.45, sfx=[(0.4 / (0.45 * D) * 0 + 0.05 + k * 0.03, 'pop', -18) for k in range(5)] + [(0.55, 'buzz', -14)]),
                               dict(img=advice, w=0.55, sfx=[(0.1 + k * 0.05, 'pop', -16) for k in range(3)])],
               seg_over=lambda im, t, D: wipe(im, t, 'RESULTS', 'The scoreboard', GREEN))

if __name__ == '__main__':
    which = sys.argv[1:] or [f's{k}' for k in range(1, 8)]
    for w in which: globals()[w]()
    for w in which: json.dump([e for e in SFX if e[0] == w], open(f'{B}/sfx_{w}.json', 'w'))

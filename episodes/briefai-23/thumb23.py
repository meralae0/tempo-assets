# EN11 thumbnail — split before/after (grey sofa → green, blanket gone), dark navy, "FREE" big + "$0 · 4 EDITS"
import sys; sys.path.insert(0, '/home/claude/tempo-assets/tools')
from thumb_leap import *
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
EP = '/home/claude/tempo-assets/episodes/briefai-23'
W, H = 1280, 720
a = Image.open(EP + '/src/nb3_sofa.jpg').convert('RGB').resize((W, 720))
b = Image.open(EP + '/out/t1_sofa_green.jpg').convert('RGB').resize((W, 720))
m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(560, 0), (W, 0), (W, H), (440, H)], fill=255)
im = Image.composite(b, a, m).convert('RGBA')
d = ImageDraw.Draw(im); d.line((560, 0, 440, H), fill=(255, 255, 255, 255), width=12)
im.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 0)))
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((0, 0, 520, H), fill=(8, 12, 30, 150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40)))
place(im, word('BEFORE', 40, fill=(10, 10, 10), stroke=0, box=(240, 240, 240)), (30, 30))
place(im, word('AFTER', 40, fill=(10, 10, 10), stroke=0, box=(40, 220, 140)), (1080, 30))
place(im, word('FREE', 170, fill=WHITE, box=(66, 133, 244)), (30, 330), rot=-3)
place(im, word('PHOTOSHOP?', 84, fill=WHITE), (36, 250), rot=-3)
place(im, sticker('$0 · 4 EDITS', 44, col=(255, 190, 60), tc=(15, 15, 20)), (60, 560), rot=-4)
brand(im, xy=(1040, 664)); im.convert('RGB').save('/home/claude/tempo-assets/pub/b23/b23_thumb.jpg', quality=92); print('ok')

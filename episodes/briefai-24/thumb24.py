import sys; sys.path.insert(0, '/home/claude/tempo-assets/tools')
from thumb_leap import *
from PIL import Image, ImageDraw, ImageFilter
import subprocess, numpy as np
W, H = 1280, 720
def fr(path, t, w):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', path, '-frames:v', '1', '-vf', f'scale={w}:-1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(b, np.uint8).reshape(-1, w, 3).copy())
bg = fr('/home/claude/b24/nasa/nasa_hwhap_artemis_8min.mp4', 405.0, 1280).filter(ImageFilter.GaussianBlur(6))
im = Image.blend(bg, Image.new('RGB', (W, H), (10, 12, 24)), 0.55).convert('RGBA')
ph = fr('/home/claude/tempo-assets/episodes/briefai-24/nasa_clips/004_Flight_Director_Know_a_Little_About_Everything.mp4', 6.0, 360).convert('RGBA')
m = Image.new('L', ph.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ph.width - 1, ph.height - 1), 30, fill=255); ph.putalpha(m)
ph = ph.resize((int(ph.width * 660 / ph.height), 660)); x = 900; y = 30
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x + 12, y + 18, x + ph.width + 12, y + 678), 34, fill=(0, 0, 0, 170)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
im.alpha_composite(ph, (x, y)); ImageDraw.Draw(im).rounded_rectangle((x - 5, y - 5, x + ph.width + 5, y + 665), 36, outline=(240, 240, 245, 255), width=7)
place(im, word('AI CUT A', 120, fill=WHITE), (40, 120), rot=-2)
place(im, word('PODCAST', 112, fill=WHITE, box=(66, 133, 244)), (40, 290), rot=-2)
place(im, sticker('ONLY 2 OF 5 CLEAN', 46, col=(255, 80, 90), tc=(255, 255, 255)), (60, 500), rot=-4)
brand(im, xy=(60, 650)); im.convert('RGB').save('/home/claude/tempo-assets/pub/b24/b24_thumb.jpg', quality=92); print('ok')

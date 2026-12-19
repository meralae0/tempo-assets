import sys; sys.path.insert(0, '/home/claude/tempo-assets/tools')
from thumb_leap import *
from PIL import Image, ImageDraw, ImageFilter
import subprocess, numpy as np
W, H = 1280, 720
def fr(path, t, w):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', path, '-frames:v', '1', '-vf', f'scale={w}:-1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(b, np.uint8).reshape(-1, w, 3).copy())
DM='/home/claude/tempo-assets/episodes/briefai-25/dm/dm_video.mp4'
bg = fr(DM, 40.0, 1280).filter(ImageFilter.GaussianBlur(5))
im = Image.blend(bg, Image.new('RGB', (W, H), (10, 12, 24)), 0.5).convert('RGBA')
ph = fr(DM, 12.0, 640).crop((0,0,640,330)).convert('RGBA')
m = Image.new('L', ph.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ph.width - 1, ph.height - 1), 26, fill=255); ph.putalpha(m)
x, y = 600, 300
im.alpha_composite(ph, (x, y)); ImageDraw.Draw(im).rounded_rectangle((x - 5, y - 5, x + ph.width + 5, y + ph.height + 5), 30, outline=(240, 240, 245, 255), width=7)
place(im, word('1 SENTENCE', 110, fill=WHITE), (40, 60), rot=-2)
place(im, word('FULL VIDEO', 104, fill=WHITE, box=(66, 133, 244)), (40, 200), rot=-2)
place(im, sticker('BUT IT GOT THIS WRONG', 40, col=(255, 80, 90), tc=(255, 255, 255)), (40, 420), rot=-4)
brand(im, xy=(60, 650)); im.convert('RGB').save('/home/claude/tempo-assets/pub/b25/b25_thumb.jpg', quality=92); print('ok')

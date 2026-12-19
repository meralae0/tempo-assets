"""Render a seek()-based HTML scene to MP4 locally (same contract as Plori):
page sets window.DUR, window.FPS, window.READY (promise), window.seek(t).
usage: python3 tools/html2mp4.py scene.html out.mp4 [WxH] [--crf 18]"""
import sys,subprocess,asyncio,os,time
from playwright.async_api import async_playwright
src,out=sys.argv[1],sys.argv[2]
W,H=(int(x) for x in (sys.argv[3] if len(sys.argv)>3 and 'x' in sys.argv[3] else '1920x1080').split('x'))
ALPHA='--alpha' in sys.argv
async def main():
  t0=time.time()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--disable-gpu','--hide-scrollbars','--font-render-hinting=none'])
    pg=await b.new_page(viewport={'width':W,'height':H},device_scale_factor=1)
    await pg.goto('file://'+os.path.abspath(src)); await pg.evaluate('window.READY')
    dur,fps=await pg.evaluate('[window.DUR,window.FPS]'); n=round(dur*fps)
    enc=['-c:v','qtrle'] if ALPHA else ['-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart']
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(fps),'-c:v','png' if ALPHA else 'mjpeg','-i','-']+enc+[out],stdin=subprocess.PIPE)
    for i in range(n):
      await pg.evaluate(f'window.seek({i/fps})')
      ff.stdin.write(await pg.screenshot(type='png',omit_background=True) if ALPHA else await pg.screenshot(type='jpeg',quality=95))
    ff.stdin.close(); ff.wait(); await b.close()
  print(f'{n} frames {W}x{H}@{fps} in {time.time()-t0:.1f}s -> {out}')
asyncio.run(main())

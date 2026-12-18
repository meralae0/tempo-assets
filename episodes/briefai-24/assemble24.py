import subprocess, json, os, sys
sys.path.insert(0, '/home/claude/tempo-assets/tools')
from leap import sfx_track
EP = '/home/claude/tempo-assets/episodes/briefai-24'; B = '/home/claude/b24/n'; S = B + '/seg'; OUT = '/home/claude/tempo-assets/pub/b24'; os.makedirs(OUT, exist_ok=True)
T = json.load(open(EP + '/timing.json'))['S']
def run(a): subprocess.run(a, check=True)
segs = [f's{k}' for k in range(1, 10)]
open(B + '/list.txt', 'w').write(''.join(f"file '{S}/{s}.mp4'\n" for s in segs))
run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', B + '/list.txt', '-c', 'copy', B + '/video.mp4'])
total = T[-1][1]; off = {s: T[i][0] for i, s in enumerate(segs)}
ev = []
for s in segs:
    f = f'{B}/sfx_{s}.json'
    if os.path.exists(f): ev += [(off[s] + e[0], e[1], e[2]) for e in json.load(open(f))]
import numpy as np, wave
def rd(n):
    w = wave.open(f'/home/claude/tempo-assets/tools/sfx2/{n}.wav'); return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32767
mix = np.zeros((int(total * 48000) + 96000, 2), np.float32); last = {}
# Alae 18/12: no 'piw piw' — keep only real clicks, a very soft swish on chapter cards / camera moves, the before-after wipe, and the result chime
KEEP = {'click': -22, 'swish': -36, 'wipe': -32, 'chime': -28}
ev = [(t, n, KEEP[n]) for t, n, g in ev if n in KEEP] + [(max(0, off[x] - 0.12), 'swish', -36) for x in segs[1:]]  # one soft swish per scene change
for t, n, g in sorted(ev):
    if n in last and t - last[n] < (0.035 if n in ('tick', 'type') else 0.09): continue  # never machine-gun the same sound
    last[n] = t; x = rd(n) * 10 ** (g / 20); i = int(t * 48000); mix[i:i + len(x)] += x[:len(mix) - i]
mix = mix[:int(total * 48000)]
with wave.open(B + '/sfx.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
run(['ffmpeg', '-loglevel', 'error', '-y', '-i', EP + '/voice/vo.wav', '-i', B + '/sfx.wav', '-filter_complex',
     '[0:a]aresample=48000,aformat=channel_layouts=stereo[v];[v][1:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]',
     '-map', '[a]', '-c:a', 'aac', '-b:a', '192k', B + '/audio.m4a'])
run(['ffmpeg', '-loglevel', 'error', '-y', '-i', B + '/video.mp4', '-i', B + '/audio.m4a', '-map', '0:v', '-map', '1:a', '-c', 'copy', '-shortest', '-movflags', '+faststart', OUT + '/b24_long.mp4'])
json.dump(off, open(B + '/offsets.json', 'w')); print('ok', total, len(ev))

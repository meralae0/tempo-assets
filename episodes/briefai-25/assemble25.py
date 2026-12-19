import subprocess,json,os,wave,numpy as np
E='/home/claude/tempo-assets/episodes/briefai-25';os.chdir(E);OUT='/home/claude/tempo-assets/pub/b25';os.makedirs(OUT,exist_ok=True)
T=json.load(open('timing.json'));run=lambda a:subprocess.run(['ffmpeg','-v','error','-y']+a,check=True)
open('seg/list.txt','w').write(''.join(f"file '{E}/seg/s{i}.mp4'\n" for i in range(1,10)))
run(['-f','concat','-safe','0','-i','seg/list.txt','-c','copy','seg/video.mp4'])
def rd(n):
    w=wave.open(f'/home/claude/tempo-assets/tools/sfx2/{n}.wav');return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32767
total=T[-1][1];mix=np.zeros((int(total*48000)+96000,2),np.float32)
ev=[(max(0,T[i][0]-0.12),'swish',-36) for i in range(1,9)]+[(T[6][0]+5.6,'chime',-28)]
for t,n,g in ev: x=rd(n)*10**(g/20);i=int(t*48000);mix[i:i+len(x)]+=x[:len(mix)-i]
mix=mix[:int(total*48000)]
with wave.open('seg/sfx.wav','wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes())
run(['-i','voice/vo_trim.wav','-i','seg/sfx.wav','-filter_complex','[0:a]aresample=48000,aformat=channel_layouts=stereo[v];[v][1:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]','-map','[a]','-c:a','aac','-b:a','192k','seg/audio.m4a'])
run(['-i','seg/video.mp4','-i','seg/audio.m4a','-map','0:v','-map','1:a','-c','copy','-shortest','-movflags','+faststart',OUT+'/b25_long.mp4'])
print('ok',total)

import subprocess,json,os
E='/home/claude/tempo-assets/episodes/briefai-25'; os.chdir(E); os.makedirs('seg',exist_ok=True)
T=json.load(open('timing.json')); DM='dm/dm_video.mp4'; REC='dm/rec.mp4'
def run(a): subprocess.run(['ffmpeg','-v','error','-y']+a,check=True)
ENC=['-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r','30','-an']
def clip(out,src,ss,dur,speed=1.0,z=1.0,cx=0.5,cy=0.5,push=0.0,ov=None,ov_at=0.0):
    sd=dur*speed
    # scale so width=1920*z (rec 1920x918 -> pad first), crop 1920x1080 around (cx,cy); optional slow push-in
    zf=f"({z}+{push}*t/{dur})"
    v=(f"[0:v]setpts=(PTS-STARTPTS)/{speed},fps=30,pad=1920:max(ih\\,1080):(ow-iw)/2:(oh-ih)/2:color=0x0b1020,"
       f"scale=w='trunc(1920*{zf}/2)*2':h=-2:eval=frame,crop=1920:1080:'(iw-1920)*{cx}':'(ih-1080)*{cy}'[v]")
    inp=['-ss',str(ss),'-t',str(sd+0.5),'-i',src]
    if ov: inp+=['-itsoffset',str(ov_at),'-i',ov]; v+=f";[v][1:v]overlay=eof_action=pass[v]"
    run(inp+['-filter_complex',v,'-map','[v]','-t',str(dur)]+ENC+[out])
def still(out,f,dur): run(['-i',f,'-t',str(dur),'-vf','fps=30,scale=1920:1080']+ENC+[out])
def cat(out,parts):
    open('seg/l.txt','w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts)); run(['-f','concat','-safe','0','-i','seg/l.txt','-c','copy',out])
D=[round(b-a,3) for a,b in T]
# S1
clip('seg/1a.mp4',DM,38.0,11.5,z=1.0,push=0.08,ov='scenes/hook_ov.mov',ov_at=0.6)
clip('seg/1b.mp4',DM,26.0,D[0]-11.5,z=1.0,push=0.05,ov='scenes/warn_ov.mov',ov_at=0.0)
cat('seg/s1.mp4',['seg/1a.mp4','seg/1b.mp4'])
# S2
still('seg/2a.mp4','scenes/free.mp4',7.0)
clip('seg/2b.mp4',REC,38.0,D[1]-7.0,z=1.35,cx=0.42,cy=0.5,push=0.1)
cat('seg/s2.mp4',['seg/2a.mp4','seg/2b.mp4'])
# S3 settings sped up
clip('seg/s3.mp4',REC,65.0,D[2],speed=95/D[2],z=1.35,cx=0.42,cy=0.5)
# S4 wait x70 + timer
clip('seg/s4.mp4',REC,160.0,D[3],speed=570/D[3],z=1.2,cx=0.4,cy=0.75,ov='scenes/timer_ov.mov')
# S5
clip('seg/5a.mp4',REC,730.0,4.0,z=1.45,cx=0.45,cy=0.42,push=0.1)
still('seg/5b.mp4','scenes/stats.mp4',9.0)
clip('seg/5c.mp4',REC,812.0,D[4]-13.0,z=1.5,cx=0.45,cy=0.7)
cat('seg/s5.mp4',['seg/5a.mp4','seg/5b.mp4','seg/5c.mp4'])
# S6 DM clips
clip('seg/6a.mp4',DM,96.0,6.0,push=0.06); clip('seg/6b.mp4',DM,162.0,D[5]-6.0,push=0.06)
cat('seg/s6.mp4',['seg/6a.mp4','seg/6b.mp4'])
still('seg/s7.mp4','scenes/fact.mp4',D[6]); still('seg/s8.mp4','scenes/grid.mp4',D[7]); still('seg/s9.mp4','scenes/verdict.mp4',D[8])
for i in range(1,10):
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'seg/s{i}.mp4'],capture_output=True,text=True).stdout); print(i,round(d,2),D[i-1])

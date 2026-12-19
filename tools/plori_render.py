import json,sys,time,re,urllib.request,hashlib
exec(open('/home/claude/tempo-assets/tools/plori_mcp.py').read().split('if __name__')[0])
src,out=sys.argv[1],sys.argv[2]; W,H=(int(x) for x in (sys.argv[3] if len(sys.argv)>3 else '1920x1080').split('x'))
html=open(src).read(); t0=time.time()
r=call("tools/call",{"name":"render_video","arguments":{"width":W,"height":H,"scene":{"html":html}}})["result"]
jid=r.get("structuredContent",{}).get("job_id")
if not jid: print(r); sys.exit(1)
while True:
  time.sleep(8)
  g=call("tools/call",{"name":"get_media_result","arguments":{"job_id":jid}})["result"]; s=g.get("structuredContent",{})
  if s.get("state") in ("done","failed"): break
print('state',s.get("state"),round(time.time()-t0),'s'); 
if s.get("state")!="done": print(json.dumps(s)[:2000]); sys.exit(1)
print(json.dumps({k:v for k,v in s.items() if 'url' not in k})[:1500])
import subprocess
for f in s.get("files",[]):
  dst=out if f["media_type"]=="video/mp4" else out.replace('.mp4','_sheet.jpg')
  subprocess.run(['curl','-sS','-o',dst,f["download_url"]],check=True)
  assert hashlib.sha256(open(dst,'rb').read()).hexdigest()==f["sha256"]; print('->',dst)

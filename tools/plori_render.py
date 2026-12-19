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
def urls(o):
  if isinstance(o,dict):
    for k,v in o.items():
      if isinstance(v,str) and v.startswith('http'): yield k,v
      else: yield from urls(v)
  elif isinstance(o,list):
    for v in o: yield from urls(v)
for k,u in urls(s):
  ext='.mp4' if 'mp4' in u.split('?')[0] or 'video' in k else '.jpg'
  dst=out if ext=='.mp4' else out.replace('.mp4','_sheet.jpg')
  urllib.request.urlretrieve(u,dst); print(k,'->',dst)

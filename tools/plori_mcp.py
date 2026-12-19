import json,sys,urllib.request,os
K=open('/home/claude/.secrets/plori_key').read().strip()
URL='https://api.plori.ai/mcp'
sid=None
def call(method,params=None,id=1):
    global sid
    body={"jsonrpc":"2.0","method":method}
    if id is not None: body["id"]=id
    if params is not None: body["params"]=params
    h={"Authorization":"Bearer "+K,"Content-Type":"application/json","Accept":"application/json, text/event-stream"}
    if sid: h["Mcp-Session-Id"]=sid
    r=urllib.request.urlopen(urllib.request.Request(URL,json.dumps(body).encode(),h),timeout=120)
    sid=r.headers.get("Mcp-Session-Id") or sid
    t=r.read().decode()
    if not t: return None
    if t.startswith('event') or 'data:' in t[:20]:
        t=[l[5:] for l in t.splitlines() if l.startswith('data:')][-1]
    return json.loads(t)
call("initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"briefai","version":"1"}})
call("notifications/initialized",None,None)
if __name__=="__main__":
    a=sys.argv[1]
    if a=="list": print(json.dumps([t["name"] for t in call("tools/list")["result"]["tools"]]))
    else: print(json.dumps(call("tools/call",{"name":a,"arguments":json.loads(sys.argv[2] if len(sys.argv)>2 else "{}")}),indent=1)[:6000])

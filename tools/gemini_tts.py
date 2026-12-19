import json,sys,base64,urllib.request,wave
K=open('/home/claude/.secrets/gemini_key').read().strip()
model,voice,style,txtfile,out=sys.argv[1:6]
text=open(txtfile).read().strip()
body={"contents":[{"parts":[{"text":f"{style}\n\n{text}"}]}],
 "generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voice}}}}}
req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",json.dumps(body).encode(),{"Content-Type":"application/json","x-goog-api-key":K})
try: r=json.load(urllib.request.urlopen(req,timeout=600))
except urllib.error.HTTPError as e: print(e.code,e.read().decode()[:800]); sys.exit(1)
p=r["candidates"][0]["content"]["parts"][0]["inlineData"]; pcm=base64.b64decode(p["data"]); print(p["mimeType"],len(pcm))
if p["mimeType"]=="audio/wav": open(out,"wb").write(pcm); print(r.get("usageMetadata")); sys.exit(0)
rate=int(p["mimeType"].split("rate=")[1].split(";")[0]) if "rate=" in p["mimeType"] else 24000
w=wave.open(out,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(pcm);w.close()
print(r.get("usageMetadata"))

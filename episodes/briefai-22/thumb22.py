# EN10 thumbnail — RESULT ZOOM: the TAAFT "100% Free" label circled in red + "REALLY FREE?" on yellow
import sys; sys.path.insert(0,'/home/claude/tempo-assets/tools')
from thumb_leap import *
from PIL import Image, ImageDraw, ImageFilter
im=Image.new('RGBA',(W,H),(255,205,0,255)); d=ImageDraw.Draw(im)
for k in range(0,W+H,46): d.line((k,0,k-H,H),fill=(255,190,0,255),width=18)
cap=Image.open('/home/claude/tempo-assets/episodes/briefai-22/caps/taaft_videoprompt.jpg').convert('RGB').crop((826,338,1330,564))
c=card(cap.resize((int(cap.width*1.45),int(cap.height*1.45)),Image.LANCZOS),700,9)
place(im,c,(520,250),rot=-3)
ov=Image.new('RGBA',(W,H),(0,0,0,0)); o=ImageDraw.Draw(ov)
o.ellipse((520,470,800,600),outline=(230,30,40,255),width=14); im.alpha_composite(ov)
place(im,word('REALLY',112,fill=BLACK if 'BLACK' in dir() else (10,10,10),stroke=0),(40,60),rot=-3)
place(im,word('FREE?',150,fill=WHITE,box=(230,30,40)),(40,190),rot=-3)
place(im,word('5 TOOLS TESTED',52,fill=WHITE,box=(15,15,20)),(46,420),rot=0)
place(im,sticker('1 / 5 WORKED',46),(60,540),rot=-5)
arrow(im,(330,640),(560,560),bend=-0.3,col=(230,30,40))
brand(im,xy=(1040,664)); im.convert('RGB').save('/home/claude/tempo-assets/pub/b22/b22_thumb.jpg',quality=92); print('ok')

"""Layered original cartoon artwork. Coordinates are in a 360 x 640 camera."""
import math
import textwrap
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from pathlib import Path

INK="#141527"
SKIN="#db998a"
HAIR="#29243d"
TEAL="#278c91"
@lru_cache(None)
def font(size):
    return ImageFont.truetype("DejaVuSans-Bold.ttf",size)

def background():
    im=Image.new("RGB",(360,640))
    d=ImageDraw.Draw(im)
    for y in range(640):
        d.line((0,y,360,y),fill=(19+y//32,23+y//58,48+y//22))
    d.rectangle((0,444,360,640),fill="#24223d")
    for x in range(-400,750,75):
        d.line((180+(x-180)*.28,444,x,640),fill="#3d3453",width=2)
    d.rectangle((20,92,183,300),fill="#61567e",outline=INK,width=4)
    d.rectangle((28,100,175,292),fill="#222e58")
    d.ellipse((94,120,139,165),fill="#e6ddec")
    for x in range(30,171,13):
        y=238+(x*17)%38
        d.rectangle((x,y,x+12,290),fill="#151e38")
        d.rectangle((x+5,y+8,x+7,y+11),fill="#c9a880")
    d.line((98,100,98,292),fill="#514969",width=5)
    d.line((28,204,175,204),fill="#514969",width=5)
    d.polygon([(10,77),(56,80),(43,191),(27,210),(38,310),(7,318)],fill="#44345d")
    d.rectangle((226,112,343,448),fill="#181829",outline="#6f5d75",width=6)
    d.rectangle((236,123,335,441),fill="#49354a")
    for y in [142,294]:
        d.rectangle((247,y,322,y+116),outline="#64485b",width=3)
    d.ellipse((310,272,321,283),fill="#e8af83")
    d.polygon([(0,385),(117,370),(168,404),(0,424)],fill="#a593b1")
    d.polygon([(0,418),(169,400),(169,449),(0,473)],fill="#51405e",outline=INK)
    d.rounded_rectangle((-14,373,67,399),10,fill="#b8a9bf")
    return im
BG=background()

@lru_cache(maxsize=256)
def actor(face,pose,blink,phase):
    im=Image.new("RGBA",(188,268)); d=ImageDraw.Draw(im)
    leg="#39374f"
    for x in [76,107]:
        end=x+(17 if pose=="bed" else 0)
        d.line((x,190,end,225,end-3,252),fill=leg,width=16)
        d.rounded_rectangle((end-15,247,end+7,258),5,fill=INK)
    d.polygon([(64,120),(97,111),(121,125),(132,196),(53,196)],fill=TEAL,outline=INK,width=3)
    d.polygon([(63,126),(91,148),(118,123),(102,117),(81,115)],fill="#185c69",outline=INK)
    d.line((83,139,82,161),fill="#a8e1d7",width=2)
    d.line((99,138,101,157),fill="#a8e1d7",width=2)
    d.polygon([(73,174),(105,174),(112,188),(66,188)],fill="#207781")
    for x,dx in [(63,-1),(117,1)]:
        hand=(x+dx*22,139+phase) if pose=="phone" or face=="shocked" else (x+dx*15,185+phase)
        d.line((x,131,x+dx*20,158,*hand),fill=INK,width=15)
        d.line((x,131,x+dx*20,158,*hand),fill=TEAL,width=11)
        d.ellipse((hand[0]-5,hand[1]-5,hand[0]+5,hand[1]+5),fill=SKIN)
    if pose=="phone": d.rounded_rectangle((129,117+phase,143,143+phase),3,fill=INK,outline="#b0bcc8")
    d.rounded_rectangle((48,27,135,122),30,fill=HAIR,outline=INK,width=3)
    d.ellipse((56,43,128,118),fill=SKIN,outline=INK,width=2)
    d.polygon([(48,77),(52,48),(68,28),(98,26),(120,38),(132,69),(115,64),(107,50),(98,66),(96,55),(73,73),(62,72),(57,99)],fill=HAIR)
    d.arc((62,33,113,70),201,305,fill="#51425d",width=3)
    d.arc((114,48,126,61),40,282,fill="#e2e5ed",width=3)
    shift=-4 if face=="behind" else (2 if pose=="phone" else 0)
    for k,x in enumerate([77,106]):
        h=3 if blink else (11 if face in ("shocked","scared") else 8)
        d.ellipse((x-10,83-h,x+10,83+h),fill="#fff3e5",outline=INK,width=2)
        if not blink:
            d.ellipse((x-4+shift,77,x+4+shift,89),fill=INK)
            d.ellipse((x-2+shift,78,x+shift,80),fill="white")
        dy=(-4 if k==0 else 2) if face=="confused" else (-3 if face in ("scared","shocked") else 0)
        d.line((x-8,71+dy,x+6,68+dy),fill=INK,width=3)
    if face in ("shocked","scared"): d.ellipse((88,99,97,109),fill="#562e42")
    else: d.arc((83,94,102,105),5 if face=="happy" else 20,165,fill=INK,width=2)
    if face=="behind": im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return im

def frame(scene,t,p,index):
    im=BG.copy(); d=ImageDraw.Draw(im)
    shot=scene["shot"]; prop=scene["prop"]
    if shot=="reveal":
        x,y=96,216
        if prop=="eye":
            d.ellipse((40,186,159,234),fill="#e7a597",outline=INK,width=4)
            d.ellipse((87+int(6*p),188,110+int(6*p),232),fill=INK)
        elif prop=="bed": d.ellipse((33,380,70+int(28*p),396),fill="#383048")
        elif prop=="box":
            d.polygon([(52,357),(95,346),(120,360),(118,391),(72,400),(51,386)],fill="#ba816b",outline=INK,width=3)
            d.line((75,351,90,363,90,395),fill="#63465e",width=4)
        elif prop=="door":
            d.polygon([(236,123),(327-int(p*31),145),(327-int(p*31),426),(236,441)],fill="#624255",outline=INK,width=3)
            d.ellipse((311,232,319,236),fill="#ffe2a5")
        elif prop=="pulse":
            pts=[(x,250+int(11*math.sin(x*.13+t*4))) for x in range(22,175)]
            d.line(pts,fill="#f2aaa5",width=4)
        else:
            d.ellipse((44,205,91,257),fill="#111121")
            d.polygon([(56,250),(81,250),(108+int(12*p),382),(32,370)],fill="#111121")
    pose="phone" if shot in ("close","phone") else shot
    scale={"close":2.2,"phone":1.1,"bed":.95,"door":1.05,"reveal":.88}.get(shot,1.13)
    sprite=actor(scene["expression"],pose,int((t+.4*index)%3.3<.13),int(2*math.sin(t*2)))
    size=tuple(round(v*scale) for v in sprite.size)
    sprite=sprite.resize(size,Image.Resampling.BICUBIC)
    loc={"close":(-38,72),"bed":(35,192),"door":(146,191),"reveal":(150,233)}.get(shot,(67,168))
    im.paste(sprite,(loc[0]+int(4*math.sin(t)),loc[1]+int(2*math.sin(t*2))),sprite)
    inset=int(4+9*p); im=im.crop((inset,2*inset,360-inset,640-2*inset)).resize((360,640),Image.Resampling.BICUBIC)
    d=ImageDraw.Draw(im)
    if shot=="phone":
        y=116+int(25*max(0,1-t*3))
        d.rounded_rectangle((48,y,307,y+337),24,fill="#171929",outline="#97869e",width=4)
        d.rounded_rectangle((140,y+9,216,y+15),4,fill="#424357")
        d.text((177,y+60),"UNKNOWN",font=font(17),anchor="mm",fill="#dcd5e1")
        msg=scene["narration"] if index==3 else "Message received."
        lines=textwrap.wrap(msg[:int(len(msg)*min(1,t*1.7))+1],18)
        d.rounded_rectangle((67,y+119,282,y+144+24*len(lines)),12,fill="#3a404e")
        d.multiline_text((79,y+129),"\n".join(lines),font=font(16),fill="#e6e4f4",spacing=5)
        d.text((76,y+277),"●  ●  ●",font=font(14),fill="#7dc8ba")
    words=scene["caption"].upper().split()
    groups=[words[k:k+3] for k in range(0,len(words),3)]
    group=groups[min(len(groups)-1,int(max(0,t-.18)/scene["voice_seconds"]*len(groups)))]
    cap=" ".join(group)
    fs=24
    while d.textlength(cap,font=font(fs))>302: fs-=1
    d.text((170,490),cap,font=font(fs),fill="#ffdc8b" if p>.55 else "#fff4ea",stroke_width=3,stroke_fill=INK,anchor="mm")
    return Image.blend(Image.new("RGB",im.size,INK),im,min(1,.45+4*t))

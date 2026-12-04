"""Compositing adapter for the approved artwork and Synfig-rendered walk cycle."""
import math
from pathlib import Path
from functools import lru_cache
from PIL import Image
from rig.masks import opaque_character, PORTRAITS
ROOT=Path(__file__).resolve().parent/"rig"
@lru_cache(maxsize=80)
def asset(name):
    path=ROOT/"cycle"/name if name.startswith("walk.") else ROOT/"assets"/(name+".png")
    im=opaque_character(Image.open(path), name in PORTRAITS)
    return im.crop(im.getbbox())
def actor(scene,t,p,index):
    shot=scene["shot"];face=scene["expression"]
    if shot=="door":
        name=f"walk.{int(t*24)%48:04d}.png"
        h=320;x=75+105*p;y=177
    elif shot=="close":
        name={"confused":"neutral","scared":"scared","shocked":"shocked","behind":"neutral"}.get(face,"neutral")
        h=295;x=170;y=112
    elif shot=="reveal":
        name="fear";h=238;x=254;y=252
    elif shot=="phone":
        name="scared";h=220;x=170;y=225
    else:
        name="front" if face!="scared" else "fear";h=295;x=154;y=195
    sprite=asset(name);h+=round(math.sin(t*4)*2)
    w=round(sprite.width*h/sprite.height)
    sprite=sprite.resize((w,h),Image.Resampling.BICUBIC)
    if shot!="door":
        angle=math.sin(t*2)*.9+(2*math.sin(t*21) if face=="scared" else 0)
        sprite=sprite.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    return sprite,(int(x-sprite.width/2),int(y+math.sin(t*3)*2))

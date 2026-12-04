"""Render a prepared ten-frame pack: illustrated/<episode>/01.png ... 10.png
and story.json with title, description, keywords and ten narration strings in lines.
The existing workflow handles scheduling, validation, reservation and private upload.
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import textwrap

def next_pack(records):
    used = {row["variant"] for row in records}
    return next((p.parent for p in sorted(Path("illustrated").glob("*/story.json"))
                 if "illustrated:" + p.parent.name not in used), None)

def load_story(pack, key):
    data = json.loads((pack / "story.json").read_text())
    lines = data["lines"]
    if len(lines) != 10 or not all(isinstance(line,str) and line.strip() for line in lines):
        raise ValueError("Expected ten narration lines")
    for index in range(10):
        with Image.open(pack / f"{index+1:02}.png") as image:
            image.verify()
    return dict(key=key, variant="illustrated:"+pack.name, title=data["title"],
                description=data["description"], keywords=data["keywords"],
                scenes=[dict(narration=line, caption=line, effect="room") for line in lines])

@lru_cache(maxsize=10)
def panel(path):
    from PIL import ImageOps
    with Image.open(path) as image:
        return ImageOps.fit(image.convert("RGB"),(1080,1920))

@lru_cache(maxsize=1)
def lettering():
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",44)

def draw(pack,scene,t,progress,index):
    original=panel(pack / f"{index+1:02}.png")
    amount=progress if index%3 else 1-progress
    margin=int(34*amount)
    image=original.resize((1080,1920),Image.Resampling.BILINEAR,
                          box=(margin,margin*16/9,1080-margin,1920-margin*16/9))
    words=scene["caption"].split()
    groups=[words[i:i+5] for i in range(0,len(words),5)]
    if .18 <= t <= scene["voice_seconds"]+.4:
        group=groups[min(len(groups)-1,int((t-.18)*len(groups)/scene["voice_seconds"]))]
        ImageDraw.Draw(image).multiline_text((540,1450),"\n".join(textwrap.wrap(" ".join(group),32)),
             anchor="mm",align="center",font=lettering(),fill="white",stroke_fill="#191522",stroke_width=4)
    return image

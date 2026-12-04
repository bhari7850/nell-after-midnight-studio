import hashlib
import json
import random
from pathlib import Path

MOTIFS = json.loads(Path("assets/motifs.json").read_text())
CLUES = [
    ("The screen lit up before I touched it.", "The message had my fingerprint on it."),
    ("I switched on airplane mode.", "The reply came in one letter at a time."),
    ("I tried calling my sister.", "The call log said she was standing beside me."),
    ("I turned the screen toward the mirror.", "Only the reflection showed a reply."),
    ("I slid the phone under my blanket.", "The words shone straight through the cloth."),
    ("I took a screenshot for proof.", "In the screenshot the message was handwritten."),
    ("I pulled the battery from my old handset.", "The dead screen still had something to say."),
    ("I muted the speaker with my thumb.", "The next notification rang inside my teeth.")
]
SHOTS = ["room","bed","close","phone","phone","door","reveal","close"]
FACES = ["confused","normal","confused","scared","shocked","behind","shocked","scared"]

def generate(key, records):
    rng = random.Random(key)
    used = {r["variant"] for r in records}
    options = [(i,j) for i in range(len(MOTIFS)) for j in range(len(CLUES)) if f"{i}-{j}" not in used]
    if not options:
        raise RuntimeError("Story bank exhausted. Add new motifs or clues before running again.")
    rng.shuffle(options)
    last = [int(r["variant"].split("-")[0]) for r in records[-8:]]
    i,j = next((p for p in options if p[0] not in last), options[0])
    title,hook,intro,msg,reveal,twist,prop = MOTIFS[i]
    a,b = CLUES[j]
    lines = [hook,intro,a,msg,b,"I watched the room and waited for it to happen again.",reveal,twist]
    scenes = [dict(shot=s,expression=f,narration=n,caption=n,background="moonlit attic",effect=e,prop=prop)
              for s,f,n,e in zip(SHOTS,FACES,lines,["tone","room","steps","ping","ping","creak","sting","room"])]
    return dict(key=key,variant=f"{i}-{j}",title=title+" | Nell After Midnight",description=hook+" An original animated short from Nell After Midnight. #Shorts #CartoonHorror",keywords=["cartoon horror","animated short","English horror",title],hashtags=["#Shorts","#CartoonHorror"],scenes=scenes)

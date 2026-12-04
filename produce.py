import argparse
import json
import math
import os
import subprocess
import wave
from functools import lru_cache
from urllib.request import urlretrieve
from pathlib import Path
import numpy as np
from art import frame
from story import generate

RATE=24000
FPS=20
OUT=Path("out")
def ff(*args):
    subprocess.run(["ffmpeg","-loglevel","error","-y",*map(str,args)],check=True)

@lru_cache(None)
def neural_voice():
    from piper import PiperVoice
    folder=OUT/"models"
    folder.mkdir(exist_ok=True)
    name="en_US-kristin-medium.onnx"
    for asset in (name,name+".json"):
        dest=folder/asset
        if not dest.exists():
            urlretrieve("https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/kristin/medium/"+asset,dest)
    return PiperVoice.load(folder/name)

def speech(line,i,engine):
    wav=OUT/f"{i}.wav"
    if engine=="piper":
        raw=OUT/f"{i}-neural.wav"
        with wave.open(str(raw),"wb") as w:
            neural_voice().synthesize_wav(line,w)
        ff("-i",raw,"-ar",RATE,"-ac",1,wav)
    elif engine=="edge":
        mp3=OUT/f"{i}.mp3"
        subprocess.run(["edge-tts","--voice","en-US-AriaNeural","--rate=-5%","--text",line,"--write-media",str(mp3)],check=True,timeout=90)
        ff("-i",mp3,"-ar",RATE,"-ac",1,wav)
    else:
        txt=OUT/f"{i}.txt"; txt.write_text(line)
        ff("-f","lavfi","-i",f"flite=textfile={txt}:voice=slt","-ar",RATE,"-ac",1,wav)
    with wave.open(str(wav)) as w:
        return np.frombuffer(w.readframes(w.getnframes()),dtype="<i2").astype(float)/32768

def soundtrack(scene,voice,n,rng):
    t=np.arange(n)/RATE
    a=.013*np.sin(2*np.pi*58*t)+.009*np.sin(2*np.pi*61*t)+rng.normal(0,.002,n)
    effect=scene["effect"]
    if effect=="ping": a+=.08*np.exp(-5*t)*np.sin(2*np.pi*940*t)
    elif effect=="creak": a+=.05*np.exp(-2*t)*np.sin(2*np.pi*(210*t+58*t*t)+3*np.sin(39*t))
    elif effect=="steps":
        for delay in (.1,.55,1):
            u=np.maximum(0,t-delay)
            a+=.08*np.exp(-12*u)*np.sin(2*np.pi*65*u)
    elif effect=="sting": a+=.07*np.exp(-2*t)*np.sin(2*np.pi*153*t+3*np.sin(2*np.pi*42*t))
    a*=np.minimum(1,(t+.001)*25)*np.minimum(1,(n/RATE-t)*12)
    start=int(.18*RATE)
    a[start:start+len(voice)]+=voice*(.80/max(.05,np.max(abs(voice))))
    return (np.clip(a,-1,1)*32767).astype("<i2").tobytes()

def main(key,engine):
    OUT.mkdir(exist_ok=True)
    records=[json.loads(p.read_text()) for p in sorted(Path("history").glob("*.json"))]
    if any(r["key"]==key for r in records): raise SystemExit("Episode already reserved")
    from illustrated import next_pack, load_story, draw
    pack = next_pack(records)
    legacy = [r for r in records if not r["variant"].startswith("illustrated:")]
    story = load_story(pack,key) if pack else generate(key,legacy)
    try: voices=[speech(s["narration"],i,engine) for i,s in enumerate(story["scenes"])]
    except (OSError,subprocess.SubprocessError):
        if engine!="edge": raise
        engine="flite"
        voices=[speech(s["narration"],i,engine) for i,s in enumerate(story["scenes"])]
    frames=[math.ceil((len(v)/RATE+.75)*FPS) for v in voices]
    while sum(frames)<32*FPS:
        frames[frames.index(min(frames))]+=1
    if sum(frames)>60*FPS: raise ValueError("Narration exceeds duration limit")
    story["voice"]=engine; elapsed=0; rng=np.random.default_rng(127)
    with wave.open(str(OUT/"mix.wav"),"wb") as audio:
        audio.setparams((1,2,RATE,0,"NONE","not compressed"))
        for scene,voice,count in zip(story["scenes"],voices,frames):
            scene.update(start=elapsed/FPS,seconds=count/FPS,voice_seconds=len(voice)/RATE)
            audio.writeframes(soundtrack(scene,voice,count*RATE//FPS,rng)); elapsed+=count
    (OUT/"storyboard.json").write_text(json.dumps(story,indent=2))
    cmd=["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",("1080x1920" if pack else "360x640"),"-r",str(FPS),"-i","-","-i",str(OUT/"mix.wav"),"-vf","scale=1080:1920:flags=lanczos","-c:v","libx264","-threads","3","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","96k","-movflags","+faststart",str(OUT/"episode.mp4")]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i,(scene,count) in enumerate(zip(story["scenes"],frames)):
            for k in range(count):
                image = draw(pack,scene,k/FPS,k/count,i) if pack else frame(scene,k/FPS,k/count,i)
                proc.stdin.write(image.tobytes())
        proc.stdin.close()
        if proc.wait(): raise RuntimeError("Video encoding failed")
    print(f"Rendered {elapsed/FPS:.2f}s using {engine}",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("key"); parser.add_argument("--voice",choices=["piper","edge","flite"],default="flite")
    args=parser.parse_args()
    main(args.key,args.voice)

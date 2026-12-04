import json
import subprocess
from pathlib import Path
s=json.loads(Path("out/storyboard.json").read_text())
meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-show_streams","-of","json","out/episode.mp4"]))
v,a=meta["streams"]
assert (v["width"],v["height"],v["codec_name"],a["codec_name"])==(1080,1920,"h264","aac")
duration=float(meta["format"]["duration"])
assert 30<=duration<=60 and abs(duration-sum(i["seconds"] for i in s["scenes"]))<.15
assert 6<=len(s["scenes"])<=10
subprocess.run(["ffmpeg","-v","error","-xerror","-i","out/episode.mp4","-f","null","-"],check=True)
print("Decoded video and audio.",duration,"seconds.")

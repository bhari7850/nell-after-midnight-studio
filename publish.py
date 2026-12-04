"""Reserve first, then upload once. Uncertain network outcomes require reconciliation."""
import json
import os
import re
import sys
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def service():
    creds=Credentials(None,refresh_token=os.environ["YT_REFRESH_TOKEN"],
        client_id=os.environ["YT_CLIENT_ID"],client_secret=os.environ["YT_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token")
    yt=build("youtube","v3",credentials=creds,cache_discovery=False)
    channels=yt.channels().list(part="id",mine=True).execute()["items"]
    if [c["id"] for c in channels]!=[os.environ["YT_CHANNEL_ID"]]:
        raise ValueError("OAuth channel does not match YT_CHANNEL_ID")
    return yt

def main(action):
    s=json.loads(Path("out/storyboard.json").read_text()); key=s["key"]
    if not re.fullmatch(r"[A-Za-z0-9_-]+",key): raise ValueError("Unsafe key")
    p=Path("history")/(key+".json")
    if action=="reserve":
        with p.open("x") as f:
            json.dump(dict(key=key,variant=s["variant"],status="reserved"),f)
        return
    r=json.loads(p.read_text())
    if r["status"]!="reserved": raise ValueError("Already finalized")
    if action=="upload":
        yt=service()
        body=dict(snippet=dict(title=s["title"],description=s["description"]+"\nEpisode "+key,
                               tags=s["keywords"],categoryId="1",defaultLanguage="en"),
                  status=dict(privacyStatus="private",selfDeclaredMadeForKids=False))
        result=yt.videos().insert(part="snippet,status",notifySubscribers=False,body=body,
            media_body=MediaFileUpload("out/episode.mp4",mimetype="video/mp4",resumable=True)).execute(num_retries=0)
        if result["status"]["privacyStatus"]!="private": raise RuntimeError("Unexpected returned privacy")
        r["status"]="uploaded_private"
    elif action=="rendered": r["status"]="rendered"
    else: raise ValueError("Unknown operation")
    p.write_text(json.dumps(r,indent=2)+"\n")

if __name__=="__main__": main(sys.argv[1])

import json
import re
import sys
import time
from pathlib import Path

import pandas as pd
from ytmusicapi import YTMusic

STATE = Path("yt_state.json")

yt = YTMusic("browser.json")
state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
matches = state.setdefault("matches", {})    # song -> [video id, sure?]
lists = state.setdefault("playlists", {})    # name -> {"id": ..., "added": n}


def save():
    STATE.write_text(json.dumps(state), encoding="utf-8")


def clean(text):
    return re.sub(r"\W+", "", text.lower())


def find(track, artist):
    first = re.split(r"\s*[,&;]\s*", artist)[0]
    results = yt.search(f"{track} {first}", filter="songs", limit=5)
    results = [r for r in results if r.get("videoId")]
    for r in results:
        names = clean(" ".join(a["name"] for a in r.get("artists", [])))
        title, found = clean(track), clean(r.get("title", ""))
        if clean(first) in names and (title in found or found in title):
            return [r["videoId"], True]
    return [results[0]["videoId"] if results else None, False]


files = sorted(f for f in Path("new_playlists").glob("*.csv")
               if not f.stem.startswith("Review"))
if len(sys.argv) > 1:  # test a single playlist: python to_youtube.py Love
    files = [f for f in files if f.stem == sys.argv[1]]
    if not files:
        sys.exit("No playlist with that name in new_playlists")

problems = []
for file in files:
    df = pd.read_csv(file, encoding="utf-8-sig", dtype=str).fillna("")
    print(f"\n{file.stem}: {len(df)} songs")
    ids = []

    for n, (track, artist) in enumerate(zip(df["Track name"], df["Artist name"]), 1):
        key = f"{track}||{artist}"
        if key not in matches:
            try:
                matches[key] = find(track, artist)
            except Exception as e:
                save()
                sys.exit(f"Stopped while searching: {str(e)[:200]}\nRun again later.")
            time.sleep(0.3)
        if n % 25 == 0:
            save()
            print(f"  searched {n}/{len(df)}")
        video, sure = matches[key]
        if not sure:
            problems.append({"playlist": file.stem, "track": track, "artist": artist,
                             "issue": "check match" if video else "not found"})
        if video and video not in ids:
            ids.append(video)
    save()

    info = lists.get(file.stem)
    if not info:
        new_id = yt.create_playlist(file.stem.replace("&", "and"), "Imported from CSV")
        if not isinstance(new_id, str):
            sys.exit(f"Could not create the playlist: {str(new_id)[:200]}")
        info = lists[file.stem] = {"id": new_id, "added": 0}
        save()

    while info["added"] < len(ids):
        batch = ids[info["added"]:info["added"] + 50]
        reply = yt.add_playlist_items(info["id"], batch, duplicates=True)
        if "SUCCEEDED" not in str(reply.get("status", "") if isinstance(reply, dict) else reply):
            sys.exit(f"Could not add songs: {str(reply)[:200]}\nRun again later.")
        info["added"] += len(batch)
        save()
        time.sleep(2)
    print(f"  done: {info['added']} added")

pd.DataFrame(problems).to_csv("yt_check.csv", index=False, encoding="utf-8-sig")
print(f"\nFinished. Songs to check: {len(problems)} (see yt_check.csv)")
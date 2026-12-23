import json
import re
from difflib import SequenceMatcher
from pathlib import Path

import pandas as pd
from ytmusicapi import YTMusic

yt = YTMusic()  # no sign-in needed, this only reads public song details
state = json.loads(Path("yt_state.json").read_text(encoding="utf-8"))
cache_file = Path("yt_titles.json")
cache = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}
flagged = pd.read_csv("yt_check.csv", encoding="utf-8-sig", dtype=str).fillna("")


def simple(text):
    text = re.sub(r"[\(\[].*?[\)\]]", "", str(text).lower())      # drop (feat. ...)
    text = re.split(r"\s-\s|\bfeat\b|\bft\.", text)[0]           # drop suffixes
    return re.sub(r"\W+", "", text)


rows = []
for n, row in enumerate(flagged.itertuples(), 1):
    video = state["matches"].get(f"{row.track}||{row.artist}", [None])[0]
    title = author = ""
    if video:
        if video not in cache:
            try:
                info = yt.get_song(video).get("videoDetails", {})
                cache[video] = [info.get("title", ""), info.get("author", "")]
            except Exception as e:
                print(f"  could not read {row.track}: {str(e)[:80]}")
        title, author = cache.get(video, ["", ""])

    want, got = simple(row.track), simple(title)
    score = SequenceMatcher(None, want, got).ratio()
    first = simple(re.split(r"\s*[,&;]\s*", row.artist)[0])
    if score < 0.8 or first not in simple(author):
        rows.append({"playlist": row.playlist, "wanted": f"{row.track} - {row.artist}",
                     "got": f"{title} - {author}" if video else "NOT FOUND",
                     "title_match": round(score, 2),
                     "link": f"https://music.youtube.com/watch?v={video}" if video else ""})
    if n % 100 == 0:
        cache_file.write_text(json.dumps(cache), encoding="utf-8")
        print(f"  {n}/{len(flagged)}")

cache_file.write_text(json.dumps(cache), encoding="utf-8")
columns = ["playlist", "wanted", "got", "title_match", "link"]
result = pd.DataFrame(rows, columns=columns).sort_values("title_match")
result.to_csv("yt_suspicious.csv", index=False, encoding="utf-8-sig")
print(f"\nStill suspicious: {len(result)} of {len(flagged)}")
print("Likely the wrong song:", (result["title_match"] < 0.5).sum())
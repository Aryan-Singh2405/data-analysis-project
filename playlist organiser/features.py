import json
import time
from pathlib import Path

import pandas as pd
import requests

API = "https://api.reccobeats.com/v1"
BATCH = 40
CACHE = Path("recco_cache.json")


def get(path, ids):
    for _ in range(5):
        r = requests.get(f"{API}/{path}", params={"ids": ",".join(ids)}, timeout=30)
        if r.status_code == 429:  # asked to slow down
            time.sleep(int(r.headers.get("Retry-After", 5)) + 1)
            continue
        r.raise_for_status()
        return r.json()["content"]
    raise requests.RequestException("still rate limited")


def mood(row):
    e, v = row["energy"], row["valence"]
    if pd.isna(e) or pd.isna(v):
        return ""
    if e >= 0.6:
        return "Happy/Party" if v >= 0.5 else "Intense/Workout"
    return "Chill/Feel-good" if v >= 0.5 else "Sad/Reflective"


df = pd.read_csv("master_enriched.csv", encoding="utf-8-sig")
isrc = df["ISRC"].fillna("").astype(str).str.strip().str.upper()
cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
todo = sorted({i for i in isrc if i and i not in cache})
print("ISRCs to look up:", len(todo))

for start in range(0, len(todo), BATCH):
    batch = todo[start:start + BATCH]
    try:
        tracks = get("track", batch)
        by_id = {t["id"]: t["isrc"].upper() for t in tracks if t.get("isrc")}
        ids = list(by_id)
        features = []
        for k in range(0, len(ids), BATCH):  # max 40 IDs per request
            features += get("audio-features", ids[k:k + BATCH])
            time.sleep(0.3)
    except (requests.RequestException, ValueError, KeyError) as e:
        print(f"  Batch at {start} failed ({str(e)[:80]}). Run again later.")
        time.sleep(10)
        continue

    found = {by_id[f["id"]]: f for f in features if f.get("id") in by_id}
    for code in batch:
        f = found.get(code, {})
        cache[code] = {k: f.get(k) for k in ("tempo", "energy", "valence", "danceability")}

    CACHE.write_text(json.dumps(cache), encoding="utf-8")
    done = min(start + BATCH, len(todo))
    print(f"  {done}/{len(todo)} (found in this batch: {len(found)})")
    time.sleep(1)

for col in ("tempo", "energy", "valence", "danceability"):
    df[col] = pd.to_numeric(isrc.map(lambda i: cache.get(i, {}).get(col)), errors="coerce")

df["mood"] = df.apply(mood, axis=1)
df.to_csv("master_features.csv", index=False, encoding="utf-8-sig")

print(f"\nSongs with BPM: {df['tempo'].notna().sum()} / {len(df)}")
print(df["mood"].replace("", "(unknown)").value_counts().to_string())
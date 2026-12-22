import json
import time
from pathlib import Path

import pandas as pd
import requests

COUNTRIES = ["in", "us"]  # storefronts to try, in order
BATCH = 100
CACHE = Path("apple_cache.json")

df = pd.read_csv("master_deduped.csv", encoding="utf-8-sig", dtype={"Apple - id": str})

# Clean the IDs: strip spaces and any trailing ".0"; non-numbers become blank
ids = df["Apple - id"].fillna("").str.strip().str.replace(r"\.0$", "", regex=True)
df["Apple - id"] = ids.where(ids.str.fullmatch(r"\d+"), "")

cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}

for country in COUNTRIES:
    todo = sorted({i for i in df["Apple - id"] if i and i not in cache})
    print(f"[{country}] IDs to look up: {len(todo)}")

    for start in range(0, len(todo), BATCH):
        batch = todo[start:start + BATCH]
        try:
            r = requests.get(
                "https://itunes.apple.com/lookup",
                params={"id": ",".join(batch), "country": country},
                timeout=30,
            )
            r.raise_for_status()
            results = r.json()["results"]
        except (requests.RequestException, ValueError, KeyError) as e:
            print(f"  Batch at {start} failed ({e}). Run the script again later.")
            time.sleep(30)
            continue

        for item in results:
            if "trackId" in item:
                cache[str(item["trackId"])] = {
                    "genre": item.get("primaryGenreName", ""),
                    "release_year": item.get("releaseDate", "")[:4],
                }

        CACHE.write_text(json.dumps(cache), encoding="utf-8")
        print(f"  {min(start + BATCH, len(todo))}/{len(todo)}")
        time.sleep(3.5)  # stay under about 20 requests per minute

df["genre"] = df["Apple - id"].map(lambda i: cache.get(i, {}).get("genre", ""))
df["release_year"] = df["Apple - id"].map(lambda i: cache.get(i, {}).get("release_year", ""))

df.to_csv("master_enriched.csv", index=False, encoding="utf-8-sig")

missing = df[df["genre"] == ""]
missing.to_csv("missing_metadata.csv", index=False, encoding="utf-8-sig")

print(f"\nEnriched: {len(df) - len(missing)} / {len(df)} (missing: {len(missing)})")
print("\nGenres:")
print(df["genre"].replace("", "(missing)").value_counts().head(30).to_string())
print("\nDecades:")
years = pd.to_numeric(df["release_year"], errors="coerce").dropna().astype(int)
print((years // 10 * 10).value_counts().sort_index().to_string())
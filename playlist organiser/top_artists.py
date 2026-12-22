import pandas as pd

df = pd.read_csv("master_tagged.csv", encoding="utf-8-sig")
unknown = df[df["language"] == "Unknown"]
top = unknown.groupby("main_artist").agg(
    songs=("Track name", "size"), genre=("genre", "first"), example=("Track name", "first")
).sort_values("songs", ascending=False)

print(f"Top 200 artists cover {top['songs'].head(200).sum()} of {len(unknown)} unknown songs")
print(top.head(200).to_csv(sep="|"))
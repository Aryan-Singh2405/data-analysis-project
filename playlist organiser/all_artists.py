import pandas as pd

df = pd.read_csv("master_tagged.csv", encoding="utf-8-sig")
unknown = df[df["language"] == "Unknown"]
table = unknown.groupby("main_artist").agg(
    songs=("Track name", "size"), genre=("genre", "first"), example=("Track name", "first")
).sort_values("songs", ascending=False)

table.to_csv("all_artists.csv", encoding="utf-8-sig")
print("Artists to label:", len(table))
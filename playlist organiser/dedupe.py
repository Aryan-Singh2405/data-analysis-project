import pandas as pd

df = pd.read_csv("master_raw.csv", encoding="utf-8-sig")

# Normalize Track name and Artist name for reliable matching
df["_norm_track"] = df["Track name"].fillna("").astype(str).str.strip().str.lower()
df["_norm_artist"] = df["Artist name"].fillna("").astype(str).str.strip().str.lower()

# Drop completely blank rows if any
df = df[(df["_norm_track"] != "") | (df["_norm_artist"] != "")]

# Combine playlist names for duplicates, keep first value for other columns
agg_rules = {col: "first" for col in df.columns if not col.startswith("_norm_")}
agg_rules["source_playlist"] = lambda s: " | ".join(dict.fromkeys(s.dropna().astype(str)))
if "Playlist name" in df.columns:
    agg_rules["Playlist name"] = lambda s: " | ".join(dict.fromkeys(s.dropna().astype(str)))

deduped = df.groupby(["_norm_track", "_norm_artist"], as_index=False).agg(agg_rules)

# Track how many playlists each song appeared in (great for finding your all-time favorites)
deduped["playlist_count"] = deduped["source_playlist"].apply(lambda x: len(x.split(" | ")))
deduped = deduped.sort_values(by="playlist_count", ascending=False)

deduped.to_csv("master_deduped.csv", index=False, encoding="utf-8-sig")

print(f"Total rows: {len(df)}")
print(f"Unique songs: {len(deduped)}")
print(f"Duplicates removed: {len(df) - len(deduped)}")
print("\nTop 10 artists in your library:")
print(deduped["Artist name"].value_counts().head(10))
base = (deduped["_norm_track"]
        .str.replace(r"\s*[\(\[](?:feat|ft)\b.*?[\)\]]", "", regex=True)
        .str.replace(r"\s*-\s*[^-]*remaster.*$", "", regex=True))
first_artist = deduped["_norm_artist"].str.split(r"\s*[,&;]\s*", regex=True).str[0]
mask = pd.DataFrame({"t": base, "a": first_artist}).duplicated(keep=False)

review = deduped[mask].assign(base_title=base[mask]).sort_values("base_title")
review.to_csv("possible_duplicates.csv", index=False, encoding="utf-8-sig")
print(f"\nRows to review: {len(review)}")
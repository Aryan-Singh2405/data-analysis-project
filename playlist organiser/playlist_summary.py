import pandas as pd

raw = pd.read_csv("master_raw.csv", encoding="utf-8-sig")          # original order
tagged = pd.read_csv("master_tagged.csv", encoding="utf-8-sig")    # has language


def key(df):
    track = df["Track name"].fillna("").astype(str).str.strip().str.lower()
    artist = df["Artist name"].fillna("").astype(str).str.strip().str.lower()
    return track + "||" + artist


language_of = dict(zip(key(tagged), tagged["language"]))
raw["language"] = key(raw).map(language_of).fillna("Unknown")

rows = []
for name, songs in raw.groupby("source_playlist", sort=True):
    if len(songs) < 5:
        continue

    # Main languages of the whole playlist, with their share
    share = songs["language"].value_counts(normalize=True)
    languages = ", ".join(f"{lang} {pct:.0%}" for lang, pct in share.head(3).items())

    # 5 random songs out of the first 10, kept in playlist order
    first = songs.head(10)
    picked = first.sample(5, random_state=42).sort_index()

    row = {"playlist": name, "total_songs": len(songs), "language": languages}
    for i, (_, s) in enumerate(picked.iterrows(), start=1):
        row[f"song_{i}"] = f"{s['Track name']} - {s['Artist name']}"
    rows.append(row)

result = pd.DataFrame(rows)
result.to_csv("playlist_summary.csv", index=False, encoding="utf-8-sig")
print(f"Playlists listed: {len(result)} of {raw['source_playlist'].nunique()}")
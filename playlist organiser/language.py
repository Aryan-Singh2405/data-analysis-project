import re
from pathlib import Path

import pandas as pd

OVERRIDES = Path("artist_languages.csv")

GENRE_FIX = {"Hip-Hop": "Hip-Hop/Rap", "Rap": "Hip-Hop/Rap"}
GENRE_LANGUAGE = {
    "Bollywood": "Hindi", "Indian Pop": "Hindi", "Punjabi Pop": "Punjabi",
    "J-Pop": "Japanese", "Anime": "Japanese", "K-Pop": "Korean",
    "Latin": "Spanish", "Latin Urban": "Spanish", "Pop in Spanish": "Spanish",
}
SCRIPTS = {
    "Hindi": r"[\u0900-\u097F]", "Punjabi": r"[\u0A00-\u0A7F]",
    "Japanese": r"[\u3040-\u30FF]", "Korean": r"[\uAC00-\uD7AF]",
}
REGION = {
    "Hindi": "India", "Punjabi": "India/Punjabi", "Japanese": "Japan",
    "Korean": "Korea", "Spanish": "Latin/Spanish", "English": "Western",
}

source = "master_features.csv" if Path("master_features.csv").exists() else "master_enriched.csv"
df = pd.read_csv(source, encoding="utf-8-sig")
df["genre"] = df["genre"].fillna("").replace(GENRE_FIX)
df["main_artist"] = (
    df["Artist name"].fillna("").astype(str)
    .str.split(r"\s*[,&;]\s*", regex=True).str[0].str.strip()
)


def guess(row):
    text = f"{row['Track name']} {row['Artist name']}"
    for language, pattern in SCRIPTS.items():
        if re.search(pattern, text):
            return language
    return GENRE_LANGUAGE.get(row["genre"], "")


df["language"] = df.apply(guess, axis=1)

if OVERRIDES.exists():
    # Your own answers win over the guesses
    fixes = pd.read_csv(OVERRIDES, encoding="utf-8-sig").dropna(subset=["language"])
    mapping = dict(zip(fixes["main_artist"], fixes["language"].str.strip()))
    df["language"] = df["main_artist"].map(mapping).fillna(df["language"])
else:
    table = df.groupby("main_artist").agg(
        songs=("Track name", "size"),
        genre=("genre", "first"),
        example=("Track name", "first"),
        language=("language", "first"),
    ).sort_values("songs", ascending=False)
    table.to_csv(OVERRIDES, encoding="utf-8-sig")
    print(f"Created {OVERRIDES}: fill in the language column, then run again.")

df["language"] = df["language"].replace("", "Unknown")
df["region"] = df["language"].map(REGION).fillna("Other/Unknown")
df.to_csv("master_tagged.csv", index=False, encoding="utf-8-sig")

print(df["language"].value_counts().to_string())
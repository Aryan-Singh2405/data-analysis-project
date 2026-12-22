import pandas as pd

df = pd.read_csv("master_features.csv", encoding="utf-8-sig")
artist = df["Artist name"].fillna("").str.split(r"\s*[,&;]\s*", regex=True).str[0].str.lower()

measured = df["tempo"].notna() & df["energy"].notna() & df["valence"].notna()
df["mood_source"] = measured.map({True: "measured", False: ""})

known = pd.DataFrame({"artist": artist[measured], "mood": df.loc[measured, "mood"]})
guess = {}
for name, moods in known.groupby("artist")["mood"]:
    share = moods.value_counts(normalize=True)
    # only guess if 3+ songs are known and at least half share one mood
    if name and len(moods) >= 3 and share.iloc[0] >= 0.5:
        guess[name] = share.index[0]

empty = ~measured  # redo estimates on every run
estimate = artist[empty].map(guess)
df.loc[empty, "mood"] = estimate.fillna("Unsorted")
df.loc[estimate.dropna().index, "mood_source"] = "artist estimate"

df.to_csv("master_features.csv", index=False, encoding="utf-8-sig")
print(df["mood"].value_counts().to_string())
print("\nEstimated from artist:", estimate.notna().sum())
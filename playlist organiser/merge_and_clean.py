from pathlib import Path
import pandas as pd

folder = Path("playlists")  # Subfolder containing your 78 CSVs
all_dfs = []

for file in sorted(folder.glob("*.csv")):
    try:
        df = pd.read_csv(file, encoding="utf-8-sig")
    except UnicodeDecodeError:
        df = pd.read_csv(file, encoding="latin1")
    except pd.errors.EmptyDataError:
        print(f"Skipped empty file: {file.name}")
        continue

    df["source_playlist"] = file.stem
    all_dfs.append(df)

if not all_dfs:
    raise SystemExit("No CSV files found in the 'playlists' folder.")

# 1. Merge everything
master = pd.concat(all_dfs, ignore_index=True)
master.to_csv("master_raw.csv", index=False, encoding="utf-8-sig")

print(f"Merged {len(all_dfs)} files -> {len(master)} total rows")
print("Columns found:", list(master.columns))

# 2. Smart deduplication
cols_lower = {c.lower().strip(): c for c in master.columns}

if "track uri" in cols_lower:
    dedupe_key = [cols_lower["track uri"]]
elif "spotify id" in cols_lower:
    dedupe_key = [cols_lower["spotify id"]]
elif "track name" in cols_lower and "artist name(s)" in cols_lower:
    dedupe_key = [cols_lower["track name"], cols_lower["artist name(s)"]]
elif "title" in cols_lower and "artist" in cols_lower:
    dedupe_key = [cols_lower["title"], cols_lower["artist"]]
else:
    dedupe_key = None

if dedupe_key:
    norm_cols = []
    for col in dedupe_key:
        norm_col = f"_norm_{col}"
        master[norm_col] = master[col].astype(str).str.strip().str.lower()
        norm_cols.append(norm_col)

    agg_rules = {col: "first" for col in master.columns if col not in norm_cols}
    agg_rules["source_playlist"] = lambda s: " | ".join(dict.fromkeys(s.dropna()))

    deduped = master.groupby(norm_cols, as_index=False).agg(agg_rules)
    deduped.to_csv("master_deduped.csv", index=False, encoding="utf-8-sig")
    print(f"Deduplicated on {dedupe_key} -> {len(deduped)} unique songs saved to master_deduped.csv")
else:
    print("Could not auto-detect Track/Artist columns. Share the 'Columns found' list above.")
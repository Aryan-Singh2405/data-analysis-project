import re
from pathlib import Path

import pandas as pd

OUT = Path("new_playlists")

# new playlist -> original playlists it is made from
MAPPING = {
    "Hype Hip-Hop": ["hip_hop-english", "BASS-PHAR", "PARTY N SHII", "top g"],
    "Main Character": ["MOG", "I AM THE BEST", "I FEAL LIKE A VILLEN"],
    "Old-School & 2000s": ["OLD-SCHOOL", "2004"],
    "Bad Girl Rap": ["BB"],
    "Chill R&B": ["SOU_L", "CHILL V", "R&B"],
    "NIGHT": ["NIGHT_VIBES", "APONIA"],          # split by genre below
    "Dark Romance": ["SEX", "HER DARK MATTER", "SHE DON'T GIVE A F**"],
    "Love": ["LOVE??", "WITH HER"],
    "Heartbreak": ["PAIN", "WHY ARE YOU SAD GRL", "MOVE ON BBGL"],
    "Girly Pop": ["EXCUSE ME LADIES", "LET'S SHAKE GRL", "LET'S GO ON A DRIVE GIRL", "CHILL"],
    "MORNING": ["MORNING", "HAPPY", "TOP 50 ENGLISH"],   # split by energy below
    "Upbeat": ["UP_BEAT"],
    "Drive": ["111", "DRIVE", "DRIVEEEEEEE"],
    "Rock": ["ROCK", "ROCK & ROLL", "MAVRICK"],
    "Alt, Emo & Metal": ["SUITES AND BOOTS", "ALTERNATIVE", "BACKYARD-BOYS", "EMO", "METTLE"],
    "Nostalgia (Soul & R&B Mix)": ["NOSTALGICA", "YOUR VOICE ARE NOSTALIC"],
    "Upside Down": ["1983"],
    "Country": ["COW-BOY"],
    "Hindi Love": ["मेरे साथ", "BARISH", "MINT"],
    "Hindi Sad": ["अकेला", "मौत"],
    "Hindi Party": ["BANGERS"],
    "Bollywood & Jamming": ["OG", "JAMMING"],
    "Desi Hip-Hop": ["HINDI-hip-hop"],
    "Punjabi Hip-Hop": ["BOHIMIAN"],
    "Punjabi Love": ["PUNJABI-NIGHT-RIDES"],
    "Punjabi Night Drive": ["PUNJABI NIGHT DRIVE"],
    "Haryanvi": ["BADMOSI"],
    "Pahadi": ["pahadi"],
    "Devotional": ["OM"],
    "Japanese": ["JAPAN_WAVES"],
    "Latin": ["LATINO"],
    "Favourites": ["favrates"],
    "Underrated": ["UNDERRATED SHI"],
}
BUILD_UP = ["Hype Hip-Hop", "Drive", "Morning Pop", "Upbeat", "Hindi Party"]
WIND_DOWN = ["Late Night R&B", "Late Night Pop", "Chill R&B"]


def norm(name):
    name = str(name).replace("’", "'").replace('"', "")
    return re.sub(r"\s+", " ", name).strip().lower()


lookup = {norm(old): new for new, olds in MAPPING.items() for old in olds}

df = pd.read_csv("master_tagged.csv", encoding="utf-8-sig")
lists, review, seen = {}, {}, set()

for i, row in df.iterrows():
    sources = [norm(s) for s in str(row["source_playlist"]).split(" | ")]
    seen.update(sources)
    targets = set()

    for source in sources:
        if source == "car":
            if row["language"] == "Punjabi":
                targets.add("Punjabi Night Drive")
            elif row["language"] != "Hindi":
                targets.add("Drive")
        elif source in lookup:
            new = lookup[source]
            if new == "NIGHT":
                rnb = row["genre"] in ("R&B/Soul", "Hip-Hop/Rap")
                new = "Late Night R&B" if rnb else "Late Night Pop"
            elif new == "MORNING":
                new = "Upbeat" if row["energy"] >= 0.7 else "Morning Pop"
            targets.add(new)

    if "Punjabi Love" in targets:
        targets.discard("Punjabi Night Drive")
    if "Upbeat" in targets:
        targets.discard("Morning Pop")
    for new in targets:
        lists.setdefault(new, []).append(i)

    # Review: not in any vibe list (being in Favourites/Underrated only counts
    # as placed, unless the song also came from an unsorted playlist)
    in_vibe = targets - {"Favourites", "Underrated"}
    unsorted = [s for s in sources if s not in lookup]
    if not in_vibe and (unsorted or not targets):
        language = row["language"]
        mood = row["mood"] if pd.notna(row["mood"]) else "Unsorted"
        group = f"{language} {mood}" if language in ("English", "Unknown") else language
        review.setdefault(f"Review - {group}", []).append(i)

def space_artists(songs, gap=2):
    """Keep the order, but avoid an artist repeating within `gap` songs."""
    artists = [re.split(r"\s*[,&;]\s*", str(a))[0].strip().lower() for a in songs["Artist name"]]
    left, order, recent = list(range(len(songs))), [], []
    while left:
        for window in range(gap, -1, -1):  # relax the rule only if nothing fits
            blocked = recent[-window:] if window else []
            pick = next((i for i in left if artists[i] not in blocked), None)
            if pick is not None:
                break
        left.remove(pick)
        order.append(pick)
        recent.append(artists[pick])
    return songs.iloc[order]


OUT.mkdir(exist_ok=True)
columns = [c for c in ["Track name", "Artist name", "Album", "Playlist name",
                       "Type", "ISRC", "Apple - id"] if c in df.columns]

for name, ids in sorted({**lists, **review}.items()):
    songs = df.loc[ids]
    if name in BUILD_UP:
        songs = songs.sort_values(["energy", "tempo"], na_position="last")
    elif name in WIND_DOWN:
        songs = songs.sort_values(["energy", "tempo"], ascending=False, na_position="last")
    songs = space_artists(songs)[columns].copy()
    songs["Playlist name"] = name
    filename = re.sub(r'[\\/:*?"<>|]', "-", name) + ".csv"
    songs.to_csv(OUT / filename, index=False, encoding="utf-8-sig")
    print(f"{len(songs):5}  {name}")

print("\nIn your data but not mapped (go to Review):", sorted(seen - set(lookup) - {"car"}))
print("Mapped names not found (check spelling):", sorted(set(lookup) - seen))
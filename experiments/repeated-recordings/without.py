"""The list of hour files without the repeated ones, for the programs of T-2802 (../twilight).

    python3 names.py positions.csv files.csv                      in ../twilight: names and start times of the 72,901 hour files, from the public bucket
    python3 without.py files.csv files-without.csv                here: 1,547 fewer
    python3 deep.py trains.csv.gz files-without.csv positions.csv --real        in ../twilight, then places.py and slope.py with the same three files

trains.csv.gz and positions.csv are in ../deep-gulf. Outputs in twilight/."""
import csv
import sys
from pathlib import Path

bad = {"_".join(r["same_sound_as"].removesuffix(".flac").split("_")[-2:]) for r in csv.DictReader(open(Path(__file__).with_name("repeated.csv")))}
rows = list(csv.DictReader(open(sys.argv[1])))
keep = [r for r in rows if r["deployment"] != "dep04_s9" or r["name"] not in bad]
with open(sys.argv[2], "w", newline="") as f:
    w = csv.DictWriter(f, rows[0])
    w.writeheader()
    w.writerows(keep)
print(len(rows), "files,", len(rows) - len(keep), "taken out")

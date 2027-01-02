"""Ships within 150 m of the lander's place on two days, from the public AIS archive, without their names. ship.py FOLDER

Writes track.csv. Each archive has some 150 MB. Metres are counted from the place on the floor that the crew of June 2018 worked out (cruise report EN615, page 5, table 2), 18 m from the listed drop."""
import csv
import hashlib
import math
import subprocess
import sys
import zipfile
from pathlib import Path

FOLDER, HERE = Path(sys.argv[1]), Path(__file__).resolve().parent
PLACE = 37.24590, -74.51425
URL = "https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2018/"
DAYS = {"AIS_2018_06_26": ("f7fd07c98a616dd51a4d0caa991ee83e83a339bcaaddc28d7f1f7d47c16f28e8", "2018-06-26T21:00", "2018-06-26T22:10"),
        "AIS_2018_11_12": ("1cf81850882edbc99ed77938b2b535ea33cdf194399524e3ebc732b8cb0ff4fe", "2018-11-12T12:30", "2018-11-12T17:00")}


def metres(lat, lon):
    return (lon - PLACE[1]) * 111195 * math.cos(math.radians(PLACE[0])), (lat - PLACE[0]) * 111195


def near(name, sha, first, last):
    path = FOLDER / f"{name}.zip"
    if not path.exists():
        subprocess.run(["curl", "-qfsS", "--max-time", "600", "-o", path, f"{URL}{name}.zip"], check=True)
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == sha, path
    ships = {}
    with zipfile.ZipFile(path) as z, z.open(f"{name}.csv") as f:
        for number, line in enumerate(f, 1):
            cell = line.split(b",", 4)
            if cell[2][:3] == b"37." and cell[3][:4] == b"-74." and first <= cell[1].decode() <= last:
                east, north = metres(float(cell[2]), float(cell[3]))
                ships.setdefault(cell[0], []).append((cell[1].decode(), number, round(east), round(north), round(math.hypot(east, north))))
    close = [sorted(rows) for rows in ships.values() if min(row[4] for row in rows) < 150]
    print(f"{name}: {len(close)} ship came within 150 m")
    return [row for rows in close for row in rows if row[4] < 6000]


with (HERE / "track.csv").open("w", newline="") as out:
    table = csv.writer(out, lineterminator="\n")
    table.writerow(["utc", "line_in_archive", "east_m", "north_m", "distance_m"])
    for name, rest in DAYS.items():
        table.writerows(near(name, *rest))

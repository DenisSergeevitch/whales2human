"""How far the archive's place of each lander lies from the drop in the cruise report. places.py FOLDER

Needs pymupdf. Fetches four reports, 30 MB. Prints places.txt: distances only, the tables stay with their authors."""
import csv
import hashlib
import math
import re
import subprocess
import sys
from pathlib import Path

import pymupdf

FOLDER, HERE = Path(sys.argv[1]), Path(__file__).resolve().parent
URL = "https://adeon.unh.edu/sites/default/files/user-uploads/"
REPORTS = [("AR25.Cruise.Report.pdf", 4, "f9ed38cd71610df499cefcb378630f80869f1c3f81a88d3bed1ad7d7ded81e50", "201711 201712"),
           ("EN615.Cruise.Report_FINAL.pdf", 5, "00b43b66ad4745859bf408d77f0743bf9a8f96a4716398a4de6bd47fb360f6fc", "201806"),
           ("EN626.Cruise.Report.Final.pdf", 5, "7898a324544bee73178b794c35a83b132a44dd5f962074d171ff07e51e151e29", "201811"),
           ("AR040.Cruise.Report.Final.pdf", 6, "c0d1975405c129c4509dba5b21d8524d25b9e1406887fb533e12c5d01258aa87", "201910")]
NUMBER = r"(\d{2,3})(?:\s*°\s*|\s+)(\d{1,2}\.\d{2,4})"


def metres(a, b):
    return math.hypot(a[0] - b[0], (a[1] - b[1]) * math.cos(math.radians(a[0]))) * 111195


def table(name, page, sha):
    path = FOLDER / name
    if not path.exists():
        subprocess.run(["curl", "-qfsS", "--max-time", "600", "-o", path, URL + name], check=True)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == sha, path
    with pymupdf.open(path) as report:
        text = report[page - 1].get_text()
    sites = {}
    for found in re.finditer(r"\b([A-Z]{3})\b[ \t]*\n(?=((?:.*\n){1,10}))", text[max(text.find("Table 2"), 0):]):
        cells = [int(whole) + float(minutes) / 60 for whole, minutes in re.findall(NUMBER, found[2])[:4]]
        if len(cells) == 4:
            sites.setdefault(found[1], ((cells[0], -cells[1]), (cells[2], -cells[3])))
    return sites


lays = list(csv.DictReader((HERE.parent / "whale-minutes/lays.csv").open()))
seen, near = set(), 0
print("recorder     report page  archive to drop  drop to floor estimate")
for name, page, sha, months in REPORTS:
    sites = table(name, page, sha)
    for lay in lays:
        if lay["water_from"][:6] not in months.split() or lay["recorder"][:3] not in sites:
            continue
        drop, floor = sites[lay["recorder"][:3]]
        off = metres(drop, (float(lay["latitude"]), float(lay["longitude"])))
        seen.add(lay["recorder"])
        near += off < 10
        print(f"{lay['recorder']:12s} {name.split('.')[0]:6s} {page:4d}  {off:13.1f} m  {metres(drop, floor):20.1f} m")
print(f"{near} of {len(seen)} are listed within 10 m of the drop")
print("No place in these four tables:", ", ".join(lay["recorder"] for lay in lays if lay["recorder"] not in seen))

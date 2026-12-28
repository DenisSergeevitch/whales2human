"""Separate arithmetic and parser checks on the same inputs. Run after audit.py."""
import csv
from datetime import datetime
from io import TextIOWrapper
import math
from pathlib import Path
import sys
from zipfile import ZipFile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import ARCHIVES, DAYS, DAY, HZ, TABLES, verify


def seconds(cache, rec, shift):
    # Number of recorded samples in each UTC second. All starts are integral.
    seconds = [0] * (2 * DAY)
    for i, day in enumerate(DAYS):
        for path in cache.glob(f"AMAR{rec}.{day}T*.bin"):
            start = datetime.strptime(path.stem.split("T")[-1].rstrip("Z"), "%H%M%S")
            a = i * DAY + 3600 * start.hour + 60 * start.minute + start.second + shift
            header = path.read_bytes()
            count = int.from_bytes(header[21:26], "big") % (2 ** 36)
            for j in range(math.ceil(count / HZ)):
                if 0 <= a + j < len(seconds):
                    assert seconds[a + j] == 0
                    seconds[a + j] = min(HZ, count - j * HZ)
    return seconds


def check_clock(cache, shift):
    overlap = list(map(min, seconds(cache, "384", shift), seconds(cache, "705", 0)))
    assert all(overlap[i] == 0 or overlap[i-1] == HZ or overlap[i-1] == 0
               for i in range(1, len(overlap)))
    starts = [i for i in range(len(overlap) - 59) if min(overlap[i:i+60]) == HZ]
    disjoint = end = 0
    for t in starts:
        if t >= end:
            disjoint += 1
            end = t + 60
    print(shift, sum(overlap) / HZ, len(starts), disjoint)


def check_tracks(cache, folder):
    path = folder / "recorders.csv"
    verify(path, TABLES[path.name])
    with path.open(encoding="utf-8", newline="") as src:
        row, = (r for r in csv.DictReader(src) if r["recorder"] == "BLE2018-384")
    y, x = map(math.radians, map(float, [row["latitude"], row["longitude"]]))
    radius = 10000 / 6371000
    h = math.sin(radius/2)**2
    for day, (name, size, pin) in zip(DAYS, ARCHIVES):
        path = cache / name
        assert path.stat().st_size == size
        verify(path, pin)
        plane = great_circle = 0
        with ZipFile(path) as z, z.open(z.namelist()[0]) as f:
            rows = csv.reader(TextIOWrapper(f, encoding="latin1", newline=""))
            fields = next(rows)
            i, j = fields.index("LAT"), fields.index("LON")
            for total, record in enumerate(rows, 1):
                lat = math.radians(float(record[i]))
                if abs(lat - y) > radius:
                    continue
                dlon = math.radians(float(record[j])) - x
                plane += (lat-y)**2 + (math.cos(y) * dlon)**2 <= radius**2
                hav = math.sin((lat-y)/2)**2 + math.cos(lat)*math.cos(y)*math.sin(dlon/2)**2
                great_circle += hav <= h
        print(day, total, plane, great_circle, flush=True)


if __name__ == "__main__":
    cache, folder = map(Path, sys.argv[1:])
    print("A shift s | joint seconds | starts | disjoint via UTC-second array")
    for shift in (-51, -58, -44):
        check_clock(cache, shift)
    print("date | CSV rows | planar 10km | great-circle 10km")
    check_tracks(cache, folder)

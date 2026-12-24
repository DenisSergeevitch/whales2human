"""Find Pm-marked overlaps of two PASCAL drifters and validate array coverage."""
from bisect import bisect_left
from collections import defaultdict
import csv
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys
import urllib.parse
import urllib.request

from .drifter_audio import catalog

TABLE = "4722f87af5fb01470adfab5a3a988a8ac84a95f44df38029fee2d720b0698386"
# Stations 23–28 only, previous #285 sample.
SPENT = {"1544044581.160924235833.flac", "1677738025.160925002350.flac",
         "1544081436.160926032741.flac", "1544081436.160927061742.flac",
         "1544044581.160928033437.flac"}


def seconds(stamp):
    return (stamp-datetime(2016, 9, 1)).total_seconds()


def start(name):
    return int(seconds(datetime.strptime(name.split('.')[1], "%y%m%d%H%M%S")))


def markers(table):
    assert hashlib.sha256(table.read_bytes()).hexdigest() == TABLE
    times = defaultdict(list)
    with table.open() as stream:
        for row in csv.DictReader(stream):
            if row["species"] == 'Pm' and row["DriftName"].startswith("PASCAL_"):
                station = int(row["DriftName"].split('_')[1])
                times[station].append(seconds(datetime.fromisoformat(row['UTC'])))
    for ts in times.values():
        ts.sort()
    return times


def hits(times, lo, hi):
    return bisect_left(times, hi)-bisect_left(times, lo)


def select(files, times):
    by_time = sorted((start(name), site, name) for site, name in files if name not in SPENT)
    for i, (t, a, x) in enumerate(by_time):
        j = i+1
        while j < len(by_time) and by_time[j][0]-t <= 90:
            s, b, y = by_time[j]
            j += 1
            if a == b or (a < 26) != (b < 26):
                continue
            if hits(times[a], s, t+120) and hits(times[b], s, t+120):
                yield x, y


def inventory(folder):
    url = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o"
    for d in range(23, 29):
        f = folder/f"{d}.json"
        if not f.exists():
            items = []
            params = dict(prefix=f"swfsc/audio/pascal/swfsc-pascal_{d}/",
                          fields="items(name,size,generation),nextPageToken", maxResults=1000)
            while True:
                with urllib.request.urlopen(url+'?'+urllib.parse.urlencode(params), timeout=90) as fp:
                    page = json.load(fp)
                items.extend(page['items'])
                if 'nextPageToken' not in page:
                    break
                params['pageToken'] = page['nextPageToken']
            f.write_text(json.dumps(items))
        for obj in json.loads(f.read_text()):
            if obj['name'].endswith('.flac'):
                yield d, Path(obj['name']).name


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    times = markers(folder/'AllDetections_wGPS.csv')
    files = list(inventory(folder))
    pairs = list(select(files, times))
    print("listed", len(files), "intersections", len(pairs))
    assert {n for p in pairs for n in p} == {n for _, n, _, _ in catalog()}
    for x, y in pairs:
        print(x, y)

"""Paired ADEON minute audit. Python 3.12, NumPy, PyArrow. No waveforms."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path
import csv
import gzip
import hashlib
import math
import sys

import numpy as np
import pyarrow.parquet as pq

A, B = "BLE2018-384", "BLE2019-705"
US = 1_000_000
MINUTE = 60 * US


def verify(root):
    plan = Path(__file__).with_name("plan.md").read_text()
    table = plan.split("```text\n")[1].split("```")[0].strip().splitlines()
    if len(table) != 9:
        raise ValueError("Missing pins")
    for item in table:
        digest, filename = item.split()
        with (root / filename).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(filename)


def rows(path):
    reader = gzip.open if path.suffix == ".gz" else open
    with reader(path, "rt", encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def start(name, recorder):
    utc = datetime.strptime(name, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    return int(utc.timestamp()) - (51 if recorder == A else 0)


def load(root, device):
    folder = root / "experiments/whale-minutes"
    excluded = {r["day"] for r in rows(folder / "days.csv")
                if r["recorder"] == device and r["kind"] == "other"}
    coverage = {}
    for r in rows(folder / "recordings" / (device+".csv.gz")):
        name = r["recording"]
        if not ("20191028" <= name < "20191117") or name[:8] in excluded:
            continue
        if float(r["fit"] or "-inf") >= 70:
            begin = start(name, device)
            coverage[name] = (begin, begin+int(r["seconds"]))
    tracks = {(r["recording"], int(r["whale"]))
              for r in rows(folder / "whales" / (device+".csv.gz"))
              if r["recording"] in coverage and int(r["steady"] or "0") >= 60
              and .5 <= float(r["uneven"] or "nan") < 10}
    listed = defaultdict(list)
    if device == A:
        for r in rows(folder / "minutes" / (device+".csv.gz")):
            if (r["recording"], int(r["whale"])) in tracks:
                listed[r["recording"], int(r["minute"])].append(int(r["clicks"]))
    by_recording = defaultdict(lambda: defaultdict(dict))
    columns = ["recording", "whale", "second", "bearing"]
    filters = [("recording", ">=", "20191028"), ("recording", "<", "20191117"),
               ("whale", ">=", 0), ("echo", "=", False)]
    data = pq.read_table(root / "clicks" / (device+".parquet"), columns=columns, filters=filters)
    for name, whale, second, bearing in zip(*(data[c].to_pylist() for c in columns)):
        if (name, whale) in tracks and math.isfinite(bearing):
            by_recording[name][whale].setdefault(round(second*US), bearing)
    return coverage, listed, by_recording


def active(record, offset):
    lower = offset * US
    out = {}
    for whale, values in record.items():
        marks = [(t-lower, theta) for t, theta in values.items() if lower <= t < lower+MINUTE]
        if len(marks) < 12:
            continue
        direction = np.mean(np.exp(1j*np.radians([x[1] for x in marks])))
        if abs(direction) >= .5:
            out[whale] = (np.sort(np.array([x[0] for x in marks], dtype=np.int64)),
                          np.angle(direction, deg=True))
    return out


def separated(tracks, cut):
    return {frozenset((i,j)) for i,j in combinations(tracks, 2)
            if abs((tracks[i][1]-tracks[j][1]+180) % 360-180) >= cut}


def common_bins(a, b):
    # Reimplement T-2986 peak test in integer microseconds, then insist on distinct clicks.
    d = np.subtract.outer(a, b).ravel()
    d = np.sort(d[np.abs(d) < 2*US])
    if len(d) < 12:
        return None
    counts = np.searchsorted(d, d+30000, side="left")-np.arange(len(d))
    ix = counts.argmax()
    lo = d[ix]
    competitor = counts[np.abs(d-lo) > 100000].max(initial=0)
    if counts[ix] < max(12, 2*competitor):
        return None
    i = j = 0
    bins = []
    while i < len(a) and j < len(b):
        gap = a[i] - b[j]
        if gap < lo:
            i += 1
        elif gap >= lo + 30000:
            j += 1
        else:
            bins.append(int(a[i]//(10*US)))
            i += 1
            j += 1
    return set(bins) if len(bins) >= 12 else None


def links(left, right, rotation):
    accepted = []
    for j, (raw, _) in right.items():
        times = np.sort((raw + rotation*US) % MINUTE)
        for i, (other, _) in left.items():
            overlap = common_bins(other, times)
            if overlap is not None:
                accepted.append((i,j,overlap))
    na = Counter(x[0] for x in accepted)
    nb = Counter(x[1] for x in accepted)
    return [(i,j,s) for i,j,s in accepted if na[i] == nb[j] == 1]


def decisions(left, right, rotation, angle):
    pa, pb = separated(left, angle), separated(right, angle)
    spans = []
    if pa and pb:
        pairs = links(left, right, rotation)
        for (i,j,a), (k,m,b) in combinations(pairs, 2):
            if frozenset((i,k)) in pa and frozenset((j,m)) in pb:
                spans.append(len(a & b))
    return [int(bool(pa)), int(bool(pb)), int(bool(spans)), int(max(spans, default=0) >= 3)]


def main(root):
    verify(root)
    ca, listed, left = load(root, A)
    cb, _, right = load(root, B)
    print("Recordings passing date, day and fit screens", len(ca), len(cb))
    print("Columns: windows, two listed A, two listed A with >=12 each,",
          "A15 B15 paired15 confirm15 +20s -20s A10 B10 paired10 confirm10 A30 B30 paired30 confirm30")
    days = defaultdict(lambda: np.zeros(17, dtype=int))
    for name, (begin,end) in sorted(ca.items()):
        for t in range(begin, end-59, 60):
            matches = [key for key, (x,y) in cb.items() if x <= t and t+60 <= y]
            if len(matches) != 1:
                continue
            other, = matches
            data = listed[name,(t-begin)//60]
            a = active(left[name], t-begin)
            b = active(right[other], t-cb[other][0])
            record = [1, int(len(data) >= 2), int(sum(n >= 12 for n in data) >= 2)]
            record += decisions(a,b,0,15)
            record += [decisions(a,b,r,15)[-1] for r in (20,-20)]
            for angle in (10,30):
                record += decisions(a,b,0,angle)
            day = datetime.fromtimestamp(t, timezone.utc).date().isoformat()
            days[day] += record
    for day, v in sorted(days.items()):
        print(day, *v)
    total = sum(days.values(), start=np.zeros(17, dtype=int))
    print("total", *total)
    for angle, col in [(15,3),(10,9),(30,13)]:
        n, b, pairs, hits = total[col:col+4]
        confirmed_days = sum(int(v[col+3] > 0) for v in days.values())
        print(angle, "degrees", hits, "/", n, "A candidates, B candidates", b,
              "days", confirmed_days)
        if angle == 15:
            leaving = [(hits-v[6])/(n-v[3]) for v in days.values() if 0 < v[3] < n]
            if leaving:
                print("omit one candidate date, range %.4f to %.4f" % (min(leaving), max(leaving)))
            test = 2*hits >= n and hits > max(total[7],total[8]) and confirmed_days >= 3
            print("primary", ("pass" if test else "fail") if n else "inconclusive")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

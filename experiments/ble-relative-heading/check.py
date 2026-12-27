"""Fixed relative heading, two BLE recorders. No audio or delay-to-position fit."""
import csv
import gzip
import hashlib
import math
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median
from typing import NamedTuple

import numpy as np
import pyarrow.parquet as pq


A, B = "BLE2018-384", "BLE2019-705"
PINS = {
    A + ".parquet": "25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4",
    B + ".parquet": "52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8",
    "whales/" + A + ".csv.gz": "f06cf36c66e800dc89687bea73bab281bc5138633b2089e8c46201f1222369a4",
    "whales/" + B + ".csv.gz": "db316cbfee1c328bfce056ba338da943fc9de7219ef532c56378b2973bc53f6e",
    "minutes/" + A + ".csv.gz": "26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377",
    "windows.csv": "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49",
}
SECOND = 1_000_000
PIVOT = "20191105"
SHIFTS = (0, 20, -20)


def inputs(bins, tables):
    files = {}
    for name, digest in PINS.items():
        path = (tables if "/" in name else bins) / name
        if name == "windows.csv" and not path.exists():
            path = Path("experiments/two-track-minutes/audit/windows.csv")
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"wrong version of {name}")
        files[name] = path
    return files


def rows(path):
    with gzip.open(path, "rt", encoding="utf8", newline="") as f:
        yield from csv.DictReader(f)


def clicks(files, device, names):
    keep = {(r["recording"], int(r["whale"])) for r in rows(files["whales/" + device + ".csv.gz"])
            if r["recording"] in names and float(r["steady"] or 0) >= 60
            and .5 <= float(r["uneven"] or 0) < 10}
    table = pq.read_table(files[device + ".parquet"],
                          columns=["recording", "whale", "second", "bearing", "height", "x", "y", "up"],
                          filters=[("recording", "in", sorted(names)), ("echo", "=", False), ("whale", ">=", 0)])
    out = defaultdict(lambda: defaultdict(dict))
    for rec, whale, t, az, el, x, y, z in zip(*(c.to_pylist() for c in table.columns)):
        if (rec, whale) in keep and math.isfinite(az):
            out[rec][whale].setdefault(round(t * SECOND), (az, el, x, y, z))
    return out


def wrap(a):
    return (a + 180) % 360 - 180


def phasor(a):
    return np.exp(1j * np.deg2rad(a))


def angle(z):
    return wrap(np.angle(z, deg=True))


def local(v, lean, toward):
    l, h = np.deg2rad([lean, toward])
    u = np.array([np.sin(l)*np.cos(h), np.sin(l)*np.sin(h), np.cos(l)])
    x = np.array([1., 0., 0.]) - u[0]*u
    x /= np.linalg.norm(x)
    z = v @ x + 1j * (v @ np.cross(u, x))
    if not np.all(np.isfinite(z) & (abs(z) > 0)):
        raise ValueError("missing direction")
    return angle(z)


def active(tracks, begin):
    data = {}
    for key, clicks_here in tracks.items():
        t = sorted(i for i in clicks_here if begin <= i < begin + 60*SECOND)
        if len(t) >= 12:
            data[key] = ([i - begin for i in t], np.array([clicks_here[i] for i in t]))
    return data


def timing(a, b):
    d = sorted(x-y for x in a for y in b if abs(x-y) < 2*SECOND)
    if len(d) < 12:
        return False
    counts = {t: bisect_left(d, t+30_000) - bisect_left(d, t) for t in d}
    start = max(counts, key=counts.get)
    competitor = max((c for t, c in counts.items() if abs(t-start) > 100_000), default=0)
    if counts[start] < max(12, 2*competitor):
        return False
    i = j = matched = 0
    while i < len(a) and j < len(b):
        gap = a[i]-b[j]
        if gap < start:
            i += 1
        elif gap >= start + 30_000:
            j += 1
        else:
            matched += 1
            i += 1
            j += 1
    return matched >= 12


def mutual(edges):
    first, second = (Counter(x[k] for x in edges) for k in (0, 1))
    return [(i, j) for i, j in edges if first[i] == second[j] == 1]


class Link(NamedTuple):
    date: str
    files: tuple
    minute: int
    shift: int
    distance: float
    published: bool
    a: float
    b: float
    old: float


def collect(files):
    with files["windows.csv"].open(encoding="utf8", newline="") as f:
        panel = list(csv.DictReader(f))
    assert len(panel) == 570
    tracks = [clicks(files, dev, {r[key] for r in panel}) for dev, key in ((A, "A"), (B, "B"))]
    ranges = {(r["recording"], int(r["whale"]), int(r["minute"])): float(r["range"] or "nan")
              for r in rows(files["minutes/" + A + ".csv.gz"])}
    counts = defaultdict(Counter)
    links, discrepancy = [], []
    for r in panel:
        pair = r["A"], r["B"]
        m, day = int(r["minute"]), r["day"]
        ta, tb = (datetime.strptime(stamp, "%Y%m%dT%H%M%SZ") for stamp in pair)
        t = ta + timedelta(seconds=60*m - 51)
        assert t.strftime("%Y%m%d") == day and t.strftime("%Y-%m-%dT%H:%M:%SZ") == r["start_utc"]
        aa = active(tracks[0][pair[0]], 60*m*SECOND)
        bb = active(tracks[1][pair[1]], int((t-tb).total_seconds())*SECOND)
        ids = list(map(int, r["group"].strip("()").split(","))) if r["group"] else []
        published = set(zip(ids[::2], ids[1::2]))
        for shift in SHIFTS:
            ct = counts[shift]
            ct["windows"] += bool(aa and bb)
            shifted = {j: sorted((s+shift*SECOND) % (60*SECOND) for s in times)
                       for j, (times, _) in bb.items()}
            candidates = [(i, j) for i, (x, _) in aa.items() for j, y in shifted.items() if timing(x, y)]
            found = mutual(candidates)
            ct["tested"] += len(aa)*len(bb)
            ct["timing"] += len(candidates)
            ct["mutual"] += len(found)
            for i, j in found:
                x, y = aa[i][1], bb[j][1]
                u, v = [phasor(z[:, 0]).mean() for z in (x, y)]
                if min(abs(u), abs(v)) < .8:
                    ct["diffuse"] += 1
                    continue
                if any(not np.isfinite(z[:, 1]).all() or abs(np.median(z[:, 1])) > 45 for z in (x, y)):
                    ct["height"] += 1
                    continue
                distance = ranges.get((pair[0], i, m), math.nan)
                ct["missing"] += not math.isfinite(distance)
                old = math.nan
                if 2000 <= distance <= 4000:
                    prev = local(x[:, 2:], 18.2, 170)
                    z = phasor(prev).mean()
                    if abs(z) < 1e-14:
                        raise ValueError("undefined reconstructed direction")
                    old = angle(z)
                    if shift == 0:
                        dated = prev if day < PIVOT else local(x[:, 2:], 24.2, 178)
                        discrepancy.extend(abs(wrap(dated - x[:, 0])))
                links.append(Link(day, pair, m, shift, distance, (i,j) in published, angle(u), angle(v), old))
    print(len(panel), "minutes in", len({(r["A"], r["B"]) for r in panel}), "file pairs on",
          len({r["day"] for r in panel}), "dates. Track combinations counted separately in each.")
    print("input dates", *sorted({r["day"] for r in panel}))
    keys = "windows tested timing mutual diffuse height missing".split()
    print("shift", *keys, "kept_all_ranges")
    for shift in SHIFTS:
        print(shift, *(counts[shift][k] for k in keys), sum(q.shift == shift for q in links))
    if discrepancy:
        print("dated A reconstruction / clicks median_abs max_abs", len(discrepancy),
              "%.4f %.4f" % (median(discrepancy), max(discrepancy)))
    return links


def daily(data, offset, old):
    # Each observation receives one equal share of its own recording pair.
    n = Counter(r.files for r in data)
    w = np.array([1/(len(n)*n[r.files]) for r in data])
    a = np.array([r.old if old else r.a for r in data])
    b = np.array([r.b for r in data])
    err = wrap(a-b-offset)
    return dict(n=len(data), files=len(n), minutes=len({(r.files,r.minute) for r in data}),
                hits=int(np.sum(abs(err) <= 15)),
                z=w @ phasor(err), loss=w @ abs(err), within=w @ (abs(err) <= 15),
                rotated=w @ abs(wrap(err-90)), fit=w @ np.array([phasor(a), phasor(a+b)]).T,
                w=w, a=a, b=b)


def period(name, links, offset, old, verbose):
    grouped = defaultdict(list)
    plus, minus = (sum(q.shift == s for q in links) for s in (20,-20))
    for r in links:
        if r.shift == 0:
            grouped[r.date].append(r)
    dates = {d: daily(grouped[d], offset, old) for d in sorted(grouped)}
    if not dates:
        print(name, "no real links, decoys", plus, minus)
        return None
    ways = list(dates.values())
    n, f, m = [sum(r[k] for r in ways) for k in ("n","files","minutes")]
    z, loss, within, rotated = [np.mean([r[k] for r in ways]) for k in ("z","loss","within","rotated")]
    print(name, len(ways), f, m, n, plus, minus, sum(r["hits"] for r in ways),
          "%.3f %.3f %.4f %.4f" % (loss, angle(z), abs(z), within), end="")
    if name == "transition":
        print()
        return None
    gates = []
    if len(ways) < 2:
        gates.append("dates")
    if f < 3:
        gates.append("pairs")
    if abs(z) < .8:
        gates.append("concentration")
    if 5*max(plus, minus) >= n:
        gates.append("decoys")
    if len(ways) < 2:
        print(" unavailable gates=" + ",".join(gates))
        return None
    omission = []
    for day in ways:
        training = [r for r in ways if r is not day]
        omission.append(np.mean([r["loss"] for r in training]))
        fits = np.mean([r["fit"] for r in training], axis=0)
        defined = abs(fits) > 1e-8
        if not defined.all() and "rivals" not in gates:
            gates.append("rivals")
        constant, mirror = np.where(defined, angle(fits), 0)
        day["constant"] = day["w"] @ abs(wrap(day["a"]-constant))
        day["mirror"] = day["w"] @ abs(wrap(day["a"]+day["b"]-mirror))
    const, mir = [np.mean([r[k] for r in ways]) for k in ("constant", "mirror")]
    print(" %.3f %.3f %.3f %.3f..%.3f gates=%s" %
          (const, mir, rotated, min(omission), max(omission), ",".join(gates) or "ok"))
    if verbose:
        print("date pairs minutes links loss bias resultant within15 constant mirror rotate90")
        for d, r in dates.items():
            print(d, r["files"], r["minutes"], r["n"], "%.3f %.3f %.4f %.4f %.3f %.3f %.3f" %
                  (r["loss"], angle(r["z"]), abs(r["z"]), r["within"],
                   r["constant"], r["mirror"], r["rotated"]))
    return (angle(z), bool(gates), loss <= 15 and min(const,mir)-loss >= 10)


def run(links, mode):
    def keep(q):
        if mode == "all":
            return True
        if mode == "near":
            return 0 < q.distance < 2000
        if mode == "far":
            return math.isfinite(q.distance) and q.distance > 4000
        return 2000 <= q.distance <= 4000 and (mode != "group" or q.published)
    selected = list(filter(keep, links))
    options = (116.473 if mode == "ship" else 115.6, mode == "old", mode == "primary")
    print("\n" + mode)
    a = period("early", [r for r in selected if r.date < PIVOT], *options)
    if mode != "include5":
        period("transition", [r for r in selected if r.date == PIVOT], *options)
    b = period("late", [r for r in selected if r.date > PIVOT or
                         (mode == "include5" and r.date == PIVOT)], *options)
    if a is None or b is None:
        print("abstain")
        return
    change = abs(wrap(b[0]-a[0]))
    result = "abstain" if a[1] or b[1] else "pass" if a[2] and b[2] and change <= 10 else "fail"
    print("absolute bias change %.3f %s" % (change, result))


def verify():
    assert wrap(359) == -1 and wrap(180) == -180
    assert abs(wrap(-132.8-111.6)-115.6) < 1e-9
    assert np.allclose(local(np.eye(3)[:2], 0, 0), [0,90])
    a = [i*i*137000 for i in range(14)]
    assert timing(a, [t+250000 for t in a]) and not timing(a[:11],a)
    assert mutual([(0,1),(2,1),(3,4),(3,5),(6,7)]) == [(6,7)]
    sample = [Link("test", (i,i), 0, 0, 2000, True, wrap(b+115.6), b, 0)
              for i,b in enumerate([-170.,0.,150.])]
    r = daily(sample,115.6,False)
    assert r["loss"] < 1e-10 and abs(r["rotated"]-90) < 1e-10


if __name__ == "__main__":
    verify()
    data = collect(inputs(*map(Path, sys.argv[1:])))
    print("period dates pairs minutes links +20 -20 raw_hits15 loss bias resultant within15 "
          "[constant mirror rotate90 leave_one_date_out gates]")
    for variant in ("primary","all","near","far","group","include5","ship","old"):
        run(data, variant)

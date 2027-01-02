"""Conditional calendar and space joins, no animal identification."""
import csv
from datetime import datetime, timedelta
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys
from xml.etree import ElementTree
import zipfile

import numpy as np
from scipy.sparse.csgraph import connected_components

SHA = {
    "wv.json": "1cb3bc678841710a25b4d530ac271f6aa0282eb7f1240abbf60e9d7985869414",
    "sv.json": "e47dbeff1d06b1babe7be165cc316c721c8b2fffe814dc2654d7ff8e52f059fa",
    "wa.json": "371942c261b0de47315609c7c7522563a23731cf4cd291efb32dff95a80d37cd",
    "sa.json": "86867f643e61eeb379940a58b54111974c21dfc283b824777c68328a6c0adcb5",
    "hours.zip": "468ddafe40ceea8dbdb20c94afcf1bf998b71e360183671fa82860efe82f6e59",
    "cohen.xml": "5c4cf9998ab501cf3ee813dddc2e27a33a172d7f2c8ec14f653f3ded5e56d146",
    "SpermWhale_5minBin.csv": "b21add8d0d98d1f9cd00e453a188bb0a32eeb8faf6b4f330037fd206a8e71cfd"
}

# EN626 Table 2 estimated bottom positions, degrees and decimal minutes.
BOX = dict(BLE=(29, 15.0546, 78, 21.0701), JAX=(30, 29.6121, 80, .1623),
           CHB=(32, 4.2936, 78, 22.2768), SAV=(32, 2.6370, 77, 20.8237),
           WIL=(33, 35.2429, 76, 26.9207), HAT=(35, 12.0834, 75, 1.0969),
           VAC=(37, 14.7618, 74, 30.8698))

def time(s):
    return ((datetime.strptime(s, "%Y-%m-%d %H:%M") if " " in s else datetime.fromisoformat(s)) - datetime(2019, 1, 1)).total_seconds()

def cruise(d, code):
    a = json.loads((d/(code+".json")).read_bytes())
    rows = []
    for key, species, at, utc, lat, lon, status in a:
        if species != "Physeter macrocephalus" or status != "DETECTED":
            continue
        dt = datetime.fromisoformat(at)
        if code.endswith("v"):
            dt += timedelta(hours=5 if code[0] == "w" else 4)
        assert dt.strftime("%H:%M:%S") == utc.rstrip("Z")
        rows.append([time(dt.isoformat()), float(lat), float(lon)])
    assert np.isfinite(rows).all()
    print(code, "raw eligible unique times dates", len(a), len(rows),
          len(set(t for t, *_ in rows)), len(set(t//86400 for t, *_ in rows)))
    return np.array(sorted(rows))

def stations(home, aux):
    def stream(label, kind, geo, width, entries):
        arr = np.array(sorted(entries))
        if len(arr) == 0:
            return
        print("station", label, kind, "bins positives", len(arr), int((arr[:, 1] > 0).sum()))
        return (kind, geo, width, arr[:, 0], arr[arr[:, 1] > 0, 0])

    data = []
    with zipfile.ZipFile(home/"hours.zip") as z:
        for name in sorted(z.namelist()):
            if not name.endswith(".csv") or "ADEON3_2018-11" not in name:
                continue
            site = name[-7:-4]
            x, m, y, n = BOX[site]
            rows = csv.DictReader(io.StringIO(z.read(name).decode("utf-8-sig")))
            bins = [(time(r["Time(UTC)"]), int(r["ValidatedSpermWhale"]))
                    for r in rows if r["ValidatedSpermWhale"] in ("0", "1")]
            data.append(stream(site, "A", [x+m/60, -y-n/60], 3600, bins))

    def deg(a):
        x, m = re.findall(r"\d+(?:\.\d+)?", a)
        return int(x)+float(m)/60

    def date(a):
        return (datetime.strptime(a, "%m/%d/%Y") - datetime(2019, 1, 1)).total_seconds()

    with (aux/"SpermWhale_5minBin.csv").open() as f:
        rows = csv.reader(f)
        sites = [name.removeprefix("WAT_") for name in next(rows)]
        times, vals = [], []
        for row in rows:
            if "2019" not in row[0]:
                continue
            stamp = datetime.strptime(row[0], "%d-%b-%Y %H:%M:%S")
            if stamp >= datetime(2019, 5, 1):
                continue
            times.append(time(stamp.isoformat()))
            vals.append([float(s) if s and s != "NA" else np.nan for s in row[1:]])
    times, vals = np.asarray(times), np.asarray(vals)
    assert np.all(np.diff(times) > 0)
    table = ElementTree.parse(aux/"cohen.xml").find(".//table-wrap")
    for row in table.findall(".//tr")[1:]:
        cells = [" ".join(t.itertext()).strip() for t in row.findall("td")]
        if len(cells) == 9:
            site = re.search(r"\(([A-Z]+)\)", cells[0])[1]
        num, lat, lon, _, lo, _, hi, _ = cells[-8:]
        if site not in sites[1:]:
            continue
        v = vals[:, sites.index(site)-1]
        select = (times >= date(lo)) & (times < date(hi)+86400) & np.isfinite(v)
        if select.any():
            data.append(stream(site+num, "C", [deg(lat), -deg(lon)], 300,
                               list(zip(times[select], v[select]))))
    return data

def distance(a, b):
    x, y = map(np.radians, (a, b))
    dx, dy = np.moveaxis(x-y, -1, 0)
    h = np.sin(dx/2)**2 + np.cos(x[..., 0])*np.cos(y[..., 0])*np.sin(dy/2)**2
    return 12742*np.arcsin(np.sqrt(h))


def groups(rows, km, seconds):
    space = distance(rows[:, None, 1:], rows[None, :, 1:])
    edges = (space <= km) & (np.abs(rows[:, None, 0]-rows[None, :, 0]) <= seconds)
    _, label = connected_components(edges, directed=False)
    # Independent reachability via iterative frontier.
    left = set(range(len(rows)))
    out = []
    while left:
        start = min(left)
        done, todo = set(), {start}
        while todo:
            i = todo.pop()
            done.add(i)
            todo |= set(np.flatnonzero(edges[i]))-done
        assert set(np.flatnonzero(label == label[start])) == done
        left -= done
        out.append(sorted(done))
    return out


def anchored(a, km, seconds):
    active = np.ones(len(a), bool)
    n = 0
    while active.any():
        i = np.flatnonzero(active)[0]
        near = distance(a[i, 1:], a[:, 1:]) <= km
        active &= ~(near & (np.abs(a[:, 0]-a[i, 0]) <= seconds))
        n += 1
    return n


def station_flags(data, a, seconds, km, shift):
    flags = np.zeros((len(a), 4), dtype=bool)
    for kind, xy, width, cover, positive in data:
        near = np.flatnonzero(distance(a[:, 1:], xy) <= km)
        if not len(near):
            continue
        t = a[near, 0]+shift
        for i, stamps in enumerate([cover, positive]):
            lo, hi = t-seconds-width, t+seconds
            count = np.searchsorted(stamps, hi, side="right")-np.searchsorted(stamps, lo, side="right")
            expect = np.array([np.any((stamps > l) & (stamps <= h)) for l, h in zip(lo, hi)])
            np.testing.assert_array_equal(count > 0, expect)
            flags[near, (0 if kind == "A" else 2)+i] |= expect
    return flags


def tally(a, v, data, minutes, km, offset, day, station_km=None, together=False):
    acoustic = a.copy()
    acoustic[:, 0] += offset*3600
    visual = v.copy()
    visual[:, 0] += 0 if together else day*86400
    av = groups(np.vstack([acoustic, visual]), km, minutes*60)
    both = np.zeros(9, int)
    # With fixed linkage (together), move both vessel streams relative to stations.
    # Moving visual by day is equivalent to shifting the whole vessel acoustic
    # stream by minus day against both other systems in a joint placebo.
    f = station_flags(data, acoustic, minutes*60, station_km or km, -day*86400)
    for members in av:
        ii = [j for j in members if j < len(a)]
        if not ii:
            continue
        view = len(members) > len(ii)
        ac, ap, cc, cp = f[ii].any(axis=0)
        both += [1, view, ac, ap, cc, cp, ac or cc, ap or cp, view and (ap or cp)]
    return both


def main(home, aux):
    for name, digest in SHA.items():
        path = (aux if name.endswith((".xml", ".csv")) else home)/name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    data = stations(home, aux)
    for season in ("w", "s"):
        a, v = cruise(home, season+"a"), cruise(home, season+"v")
        print("min km station-km clock-hours day-shift | components visual ADEON-cover pos Cohen-cover pos any-cover pos joint")
        for mins, km in [(15, 5), (30, 10), (60, 20)]:
            print("acoustic chained anchored", mins, km, len(groups(a, km, mins*60)), anchored(a, km, mins*60))
            for skm in ([km, 50] if mins == 60 else [km]):
                for offset in (0, 4, 5):
                    for day in (0, -7, -1, 1, 7):
                        counts = tally(a, v, data, mins, km, offset, day, skm)
                        print(mins, km, skm, offset, day, *counts)
                        if day and not offset:
                            fixed = tally(a, v, data, mins, km, offset, day, skm, True)
                            print("vessel-shift", mins, km, skm, -day, *fixed)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else Path(sys.argv[1]))

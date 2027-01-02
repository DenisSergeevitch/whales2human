"""Read verified detection tables, reconstruct the four estimates and count coverage before scoring."""
import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SITES = dict(ble501="BLE2017-501", ble508="BLE2018-508", ble705="BLE2019-705", sav509="SAV2018-509")
for line in (HERE / "inputs.sha256").read_text().splitlines():
    sha, name = line.split()
    if hashlib.sha256((BASE / name).read_bytes()).hexdigest() != sha:
        raise ValueError(name)

sys.path[:0] = [str(HERE), *(str(BASE / x) for x in ("adeon", "newcomer-course", "newcomer-depth"))]
from tracking import tracks
from positions import estimate
from neighbours import sperm, separation, copy_share
from newcomer import steps, way_down
from newcomer_course import move


def rows(name):
    with (BASE / name).open() as f:
        return list(csv.DictReader(f))


def targets():
    starts = {(r["deployment"], r["day"], r["hour"]) for r in rows("newcomer-course/whales.csv")
              if r["role"] == "new" and r["deployment"] != "ble384"}
    assert len(starts) == 77 and set(x[0] for x in starts) == set(SITES)
    runs, last = {}, {}
    for site, day in sorted({(dep[:3], day) for dep, day, _ in starts}):
        d = datetime.strptime(day, "%Y%m%d")
        if site not in last or (d - last[site]).days > 2:
            label = site + day
        runs[site, day] = label
        last[site] = d
    lookup = {}
    for r in rows("dive-starts/recordings.csv"):
        place, amar = r["recorder"].split("_")
        rec, stamp, _ = r["recording"].split(".")
        assert rec == amar.upper()
        d = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
        h = (d - datetime(2018, 1, 1)).total_seconds() / 3600
        key = place + amar[4:], stamp[:8], f"{h:.4f}"
        if key in starts:
            assert key not in lookup
            lookup[key] = stamp
    assert starts == set(lookup)
    return {(dep, stamp): runs[dep[:3], day] for (dep, day, _), stamp in lookup.items()}


def files(folder):
    specs = {r["recorder"]: r for r in rows("whale-minutes/recorders.csv")}
    pins = {r["file"]: r["sha256"] for r in rows("coda-hunters/inputs.csv")}
    todo = targets()
    db = duckdb.connect(":memory:", config={"threads": 1, "memory_limit": "1GB"})
    for dep, site in SITES.items():
        f = folder / (site + ".parquet")
        with f.open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != pins[f.name]:
                raise ValueError(f.name)
        assert not any(r["recorder"] == site for r in rows("whale-minutes/moved.csv"))
        r = specs[site]
        lean, toward = np.radians([float(r[k]) for k in ("lean", "toward")])
        up = np.array([np.sin(lean)*np.cos(toward), np.sin(lean)*np.sin(toward), np.cos(lean)])
        low = r["samples_per_s"] == "8000"
        with gzip.open(BASE / f"whale-minutes/recordings/{site}.csv.gz", "rt") as table:
            recs = list(csv.DictReader(table))
        info = {r["recording"]: r for r in recs}
        assert len(info) == len(recs)
        keep = sorted(stamp for code, stamp in todo if code == dep)
        data = db.execute('''SELECT recording, "second", loud, x, y, "up", alike
                            FROM read_parquet(?) WHERE recording IN (SELECT unnest(?))
                            ORDER BY recording, "second"''', [str(f), keep]).fetchnumpy()
        stamps, offsets, sizes = np.unique(data["recording"], return_index=True, return_counts=True)
        index = dict(zip(stamps, zip(offsets, sizes)))
        for stamp in keep:
            if stamp not in info:
                print("absent", dep, stamp)
                continue
            count = int(info[stamp]["clicks"])
            i, n = index.get(stamp, (0, 0))
            if n != count:
                raise ValueError((dep, stamp, n, count))
            if not 100 <= n <= 75 * max(int(info[stamp]["seconds"]) + 1, 540):
                print("size exclusion", dep, stamp, n)
                continue
            d = np.zeros((n, 10), dtype="f4")
            for j, key in zip((0, 1, 2, 3, 4, 7), ("second", "loud", "x", "y", "up", "alike")):
                d[:, j] = data[key][i:i+n]
            assert np.isfinite(d).all()
            yield dep, stamp, todo[dep, stamp], d, up, float(r["depth_m"]), low
    db.close()


def admissions(raw, depth, count):
    keep = []
    for w in raw:
        h = estimate(w, depth)
        if h is None:
            count["echo loss"] += 1
        elif not sperm(h):
            count["pace loss"] += 1
        else:
            keep.append((w, h))
    return keep


def movement(x, t, k):
    return move(x, t, t+150) if k == -1 else move(x, t-(k+1)*120, t-k*120)


def cohort(full, count):
    for i, (_, b) in enumerate(full):
        times, z = steps(b)
        if len(times) < 4 or not way_down(times, z)[0]:
            count["no descent"] += 1
            continue
        t = b["t"][0]
        y = movement(b, t, -1)
        if y is None:
            count["B invalid fit"] += 1
            continue
        slots = {}
        for j, (_, a) in enumerate(full):
            if i == j or a["t"][-1] < t+30 or separation(a, b) < 5:
                continue
            if max(copy_share(a["t"], b["t"]), copy_share(b["t"], a["t"])) >= .25:
                continue
            for k in (0, 1):
                v = movement(a, t, k)
                if v is not None and abs((v[4]-y[4]+180) % 360-180) >= 12:
                    slots[j, k] = v
        if slots:
            yield i, t, y, slots
        else:
            count["no eligible hunter"] += 1


def rematch(full, ids, t, prefix):
    """Return only reciprocal unique 80% matches, by exact direct times."""
    links = defaultdict(list)
    for j in ids:
        times = full[j][1]["t"]
        times = times[times < t]
        for i, (_, w) in enumerate(prefix):
            other = w["t"]
            n = len(np.intersect1d(times, other, assume_unique=True))
            if 5*n >= 4*max(len(times), len(other)):
                links[j].append(i)
    mult = Counter(i for jj in links.values() for i in jj)
    return {j: prefix[m[0]][1] for j, m in links.items() if len(m) == 1 and mult[m[0]] == 1}


def cuts(full, t, slots, d, up, depth, low, count):
    ids = sorted({j for j, k in slots})
    for arm in "FMR":
        if arm == "R":
            pref = admissions(tracks(d[d[:, 0].astype(float) < t], up, depth, low), depth, Counter())
            new = rematch(full, ids, t, pref)
            if len(new) != len(ids):
                count[arm + " assignment loss"] += 1
                continue
        else:
            new = {j: estimate(full[j][0], depth, t, fixed=arm == "F") for j in ids}
            if any(x is None for x in new.values()):
                count[arm + " pair loss"] += 1
                continue
        values = {key: movement(new[key[0]], t, key[1]) for key in slots}
        if any(v is None for v in values.values()):
            count[arm + " fit loss"] += 1
            continue
        yield arm, values


def main(folder):
    count = Counter()
    groups = defaultdict(set)
    sep = {"20180909", "20180910", "20180911"}
    ledger, timing = [], []
    for dep, stamp, run, d, up, depth, low in files(folder):
        count["recordings"] += 1
        count["detections"] += len(d)
        raw = tracks(d, up, depth, low)
        count["initial tracks"] += len(raw)
        full = admissions(raw, depth, count)
        count["regular tracks"] += len(full)
        for i, t, y, slots in cohort(full, count):
            key = dep, stamp[:8], stamp, run, i
            ledger.append((*key, "B", i, -1, *y))
            for j, k in [(i, -1), *slots]:
                timing.append((dep, stamp[:8], stamp, i, "new" if k == -1 else "hunter",
                               j, k, round(t), round(full[j][1]["t"][-1]-t)))
            for arm, values in [("H", slots), *cuts(full, t, slots, d, up, depth, low, count)]:
                count[arm + " cases"] += 1
                count[arm + " outside Sep run"] += int(stamp[:8] not in sep)
                count[arm + " hunters"] += len({j for j, k in values})
                count[arm + " slots"] += len(values)
                groups[arm].add(run)
                ledger.extend((*key, arm, j, k, *v) for (j, k), v in values.items())
    for k, n in sorted(count.items()):
        print(k, n)
    for k in "HFMR":
        print(k, "runs", len(groups[k]))
    with (folder / "times.csv").open("w", newline="") as f:
        csv.writer(f).writerows([["deployment","day","stamp","newcomer","role","whale","k","start","heard_on"], *timing])
    if count["recordings"] < 60 or count["F cases"] < 40 or len(groups["F"]) < 8 or count["F outside Sep run"] < 15:
        raise SystemExit("Stop before scoring")
    with (folder / "estimates.csv").open("w", newline="") as f:
        header = "deployment day stamp run newcomer arm whale k along across error_along error_across bearing range depth"
        csv.writer(f).writerows([header.split(), *ledger])
    print("Coverage passed")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

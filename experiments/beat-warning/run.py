"""Forward prediction of a receiver-specific gap. See plan.md for definitions."""
import argparse
import csv
import gzip
import hashlib
from collections import Counter
from datetime import datetime, timedelta
from itertools import combinations, product
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pyarrow.parquet as pq


S = 16_000
MS = S // 1000
# Treat roundoff at an angular boundary consistently in counting and membership.
CONE, EXCLUDE = np.cos(np.deg2rad([3, 6])) + 1e-14
SIDES = ("384", "705")
LISTS = Path(__file__).resolve().parents[1] / "whale-minutes" / "recordings"
PINS = {
    "BLE2018-384": ("25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4",
                    "ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a"),
    "BLE2019-705": ("52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8",
                    "3639180914dc70eec823d85b09b988f617b3ec14ba8476a4aa2d50190af40627"),
}


class Marks(NamedTuple):
    time: np.ndarray
    direction: np.ndarray
    level: np.ndarray

    def cut(self, start, end):
        a, b = self.time.searchsorted([start, end])
        return Marks(self.time[a:b], self.direction[a:b], self.level[a:b])


def inventory(folder):
    lists = []
    for name, (single, table) in PINS.items():
        path, index = folder / (name + ".parquet"), LISTS / (name + ".csv.gz")
        for file, digest in ((path, single), (index, table)):
            with file.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                    raise ValueError(f"Wrong version of {file.name}")
        rows = []
        with gzip.open(index, "rt") as f:
            for r in csv.DictReader(f):
                stamp = r["recording"]
                if "20191028" <= stamp < "20191117":
                    date = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
                    date -= timedelta(seconds=51 if name.endswith("384") else 0)
                    rows.append((stamp, date, date + timedelta(seconds=int(r["seconds"]))))
        lists.append(rows)
    views = []
    for (i, a, b), (j, u, v) in product(*lists):
        start, end = max(a, u), min(b, v)
        if end - start >= timedelta(seconds=37) and start.date() == end.date():
            views.append(dict(day=start.date().isoformat(), file384=i, file705=j,
                              offset384=(start-a).seconds, offset705=(start-u).seconds,
                              seconds=(end-start).seconds))
    print("files in period", *map(len, lists), "paired", len(views),
          "days", len({x["day"] for x in views}))
    return views


def read(path, names):
    cols = "recording second bearing height loud khz alike x y up".split()
    table = pq.read_table(path, columns=cols, filters=[("recording", "in", sorted(names))])
    data = {k: table[k].to_numpy().astype(float) for k in cols[1:]}
    norm = np.sqrt(sum(data[k] ** 2 for k in ("x", "y", "up")))
    good = ((data["loud"] > 11.8) & (data["alike"] > 0.4)
            & (data["khz"] < 4.6) & (abs(norm - 1) < .12))
    b, e = (np.deg2rad(data[k][good]) for k in ("bearing", "height"))
    d = np.column_stack((np.cos(b)*np.cos(e), np.sin(b)*np.cos(e), np.sin(e)))
    times = np.rint(data["second"][good] * S).astype(np.int64)
    levels = data["loud"][good]
    result = {}
    rec = table["recording"].combine_chunks()
    ids = rec.indices.to_numpy()[good]
    for i, name in enumerate(rec.dictionary.to_pylist()):
        if name in names:
            where = np.flatnonzero(ids == i)
            k = where[times[where].argsort()]
            if np.any(np.diff(times[k]) == 0):
                raise ValueError(f"Duplicate times in {name}")
            result[name] = Marks(times[k], d[k], levels[k])
    return result


class Track(NamedTuple):
    index: int
    center: np.ndarray
    time: np.ndarray
    level: float


def tracks(marks, h):
    prefix = marks.cut((h-30)*S, h*S - 10*MS)
    left = np.arange(len(prefix.time))
    number = 0
    while len(left) >= 12:
        d = prefix.direction[left]
        counts = (np.einsum("ij,kj->ik", d, d) > CONE).sum(axis=1)
        seed = counts.argmax()
        if counts[seed] < 12:
            break
        number += 1
        center = np.median(d[d @ d[seed] > CONE], axis=0)
        center /= np.linalg.norm(center)
        cos = d @ center
        own = left[cos > CONE]
        if len(own):
            kept = own[np.r_[True, np.diff(prefix.time[own]) > 120*MS]]
            if len(kept) >= 12:
                yield Track(number, center, prefix.time[kept], np.median(prefix.level[kept]))
        left = left[(cos <= EXCLUDE) & (left != left[seed])]


class Link(NamedTuple):
    pair: tuple[Track, Track]
    m: int
    lag: int  # 705 minus 384


def connect(x, y):
    diff = y.time[None, :] - x.time[:, None]
    candidates = diff[abs(diff) < 2*S]  # still ordered by 384 time
    if len(candidates) < 9:
        return
    ds = np.sort(candidates)
    counts = ds.searchsorted(ds + 16*MS) - ds.searchsorted(ds)
    k = counts.argmax()
    m, low = int(counts[k]), ds[k]
    if m < 9 or 2*m < 3*counts[abs(ds-low) > 100*MS].max(initial=0):
        return
    matches = candidates[(candidates >= low) & (candidates < low + 16*MS)]
    return Link((x, y), m, int(np.median(matches[-5:])))


def links(groups, counts):
    proposed = [z for x, y in product(*groups) if (z := connect(x, y))]
    counts["before_uniqueness"] += len(proposed)
    use = Counter(id(c) for z in proposed for c in z.pair)
    return [z for z in proposed if all(use[id(c)] == 1 for c in z.pair)]


def separation(x, y):
    bearings = np.array([np.arctan2(v[1], v[0]) for v in (x.center, y.center)])
    circular = abs((np.rad2deg(bearings[0]-bearings[1]) + 180) % 360 - 180)
    angle = np.rad2deg(np.arccos(np.clip(x.center @ y.center, -1., 1.)))
    return min(circular, angle)


def project(data, track, h, t):
    history = data.cut((h-30)*S, t*S - 10*MS)
    last = history.time[history.direction @ track.center > CONE][-4:]
    if len(last) != 4:
        return None
    lo, median, hi = sorted(np.diff(last))
    if lo < 350*MS or hi >= 2*S or 5*hi > 6*lo:
        return None
    return int(last[-1] + median)


def issues(data, h, end, counts):
    groups = [list(tracks(m, h)) for m in data]
    counts["cones"] += sum(map(len, groups))
    paired = links(groups, counts)
    counts["unique_links"] += len(paired)
    for pair in combinations(paired, 2):
        counts["link_pairs"] += 1
        angle = min(separation(x, y) for x, y in zip(pair[0].pair, pair[1].pair))
        if angle < 15:
            continue
        counts["separated"] += 1
        for i in (0, 1):
            B, A = sorted(pair, key=lambda z: (z.pair[i].level, z.pair[i].index))
            u, v = ((1-2*i)*z.lag for z in (A, B))
            local, witness = B.pair[i], B.pair[1-i]
            n, r = len(local.time), len(witness.time)
            prior = (r-n) / (n+r-B.m)
            strict = int(angle >= 30 and abs(u-v) >= 100*MS and min(A.m, B.m) >= 12)
            for t in range(h+3, min(h+13, end-3)):
                counts["trials"] += 1
                a, b = (project(data[i], z.pair[i], h, t) for z in (A, B))
                if a is None or b is None:
                    continue
                counts["regular"] += 1
                if not all(100*MS <= z-t*S < 1100*MS for z in (a, b)):
                    continue
                counts["both_due"] += 1
                info = dict(h=h, side=SIDES[i], trackA=A.pair[i].index, trackB=local.index,
                            wA=A.pair[1-i].index, wB=witness.index, t=t,
                            a=a, b=b, u=u, v=v, local_n=n, witness_n=r,
                            m=B.m, prior=prior, strict=strict)
                yield info, local, witness, A.pair[i]


def nearby(data, track, when):
    part = data.cut(when - 80*MS, when + 80*MS + 1)
    return part.time[part.direction @ track.center > CONE]


def classify(row, delay=0):
    distance = row["a"] + delay*MS - row["b"]
    if abs(distance + row["u"] - row["v"]) < 80*MS:
        return "blocked"
    if abs(distance) < 24*MS:
        return "warn"
    return "clear" if abs(distance) >= 80*MS else "middle"

def score_one(data, info, local, witness, caller):
    i = SIDES.index(info["side"])
    b, v = info["b"], info["v"]
    # Post-score diagnostic only. No condition on a later A or B.
    a_hits = nearby(data[i], caller, info["a"])
    w_hits = nearby(data[1-i], witness, b+v)
    distance = min((abs(x-y+v) for x, y in product(a_hits, w_hits)), default="")
    return dict(info, kind=classify(info), earlier=classify(info, -120),
                later=classify(info, 120), L=int(nearby(data[i], local, b).size > 0),
                W=int(w_hits.size > 0),
                Wminus=int(nearby(data[1-i], witness, b+v - 16*MS).size > 0),
                Wplus=int(nearby(data[1-i], witness, b+v + 16*MS).size > 0),
                nA=len(a_hits), nW=len(w_hits), separation=distance)


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        if rows:
            out = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            out.writeheader()
            out.writerows(rows)


def describe(label, rows, key="W"):
    if not rows:
        print(label, "n=0")
        return
    hist = Counter((x["L"], x[key]) for x in rows)
    d = np.array([x[key]-x["L"] for x in rows])
    p = np.array([x["prior"] for x in rows])
    q = np.minimum(1., p + .1)
    nums = [d.mean(), p.mean(), (d-p).mean(), ((d-p)**2).mean(), ((d-q)**2).mean()]
    print(label, len(rows), *(hist[a] for a in product((0, 1), repeat=2)),
          *(f"{z:.6f}" for z in nums))


def report(rows):
    print("classes", dict(sorted(Counter(x["kind"] for x in rows).items())))
    warnings = [x for x in rows if x["kind"] == "warn"]
    dates = sorted({x["day"] for x in warnings})
    print("label n neither W-only L-only both D P excess MSE-P MSE-warning")
    describe("primary", warnings)
    for key, values in (("side", SIDES), ("day", dates)):
        for value in values:
            describe(value, [x for x in warnings if x[key] == value])
    if len(dates) >= 2:
        totals, sizes = [], []
        for day in dates:
            ds = [x["W"] - x["L"] - x["prior"] for x in warnings if x["day"] == day]
            totals.append(sum(ds))
            sizes.append(len(ds))
            describe("omit-" + day, [x for x in warnings if x["day"] != day])
        rng = np.random.default_rng(384705)
        pick = rng.integers(len(dates), size=(9999, len(dates)))
        sample = np.array(totals)[pick].sum(1) / np.array(sizes)[pick].sum(1)
        print("day interval", *(f"{x:.6f}" for x in np.quantile(sample, [.025, .975])))
    partners = []
    for x in warnings:
        possible = [z for z in rows if z["kind"] == "clear"
                    and all(x[k] == z[k] for k in ("pair", "h", "trackA", "trackB", "side"))]
        if possible:
            y = min(possible, key=lambda z: (abs(z["t"] - x["t"]), z["t"]))
            partners.append((x, y))
    if partners:
        describe("matched", [x for x, y in partners])
        describe("controls", [y for x, y in partners])
        gain = [x["W"] - x["L"] - y["W"] + y["L"] for x, y in partners]
        print("matched difference", f"{np.mean(gain):.6f}",
              "distinct controls", len({id(y) for _, y in partners}))
    else:
        print("no matched controls")
    for field in ("earlier", "later"):
        describe(field, [x for x in rows if x[field] == "warn"])
    for field in ("Wminus", "Wplus"):
        describe(field, warnings, field)
        print("flips", sum(x["W"] != x[field] for x in warnings))
    describe("strict", [x for x in warnings if x["strict"]])


def altered(data, t, center):
    past = data.cut(0, t*S)
    return Marks(np.r_[past.time, t*S, t*S + 1], np.vstack([past.direction, center, center]),
                 np.r_[past.level, 20., 20.])


def run(folder, out):
    views = inventory(folder)
    device = [read(folder / (name + ".parquet"), {x["file"+s] for x in views})
              for name, s in zip(PINS, SIDES)]
    rows, counts = [], Counter()
    empty = Marks(np.empty(0, dtype=np.int64), np.empty((0, 3)), np.empty(0))
    for p, view in enumerate(views, 1):
        end, data = view["seconds"], []
        for i, s in enumerate(SIDES):
            full = device[i].get(view["file"+s], empty)
            start = view["offset"+s]*S
            part = full.cut(start, start + end*S)
            data.append(part._replace(time=part.time-start))
            view["marks"+s] = len(part.time)
        begin = len(rows)
        for h in range(30, end-6, 10):
            counts["blocks"] += 1
            # Make decisions without the later outcomes.
            found = list(issues(data, h, end, counts))
            for info, local, witness, caller in found:
                if classify(info) == "warn":
                    t = info["t"]
                    i = SIDES.index(info["side"])
                    centers = (local.center, witness.center)[::1-2*i]
                    test = [altered(m, t, c) for m, c in zip(data, centers)]
                    before = [x for x, *_ in found if x["t"] == t]
                    after = [x for x, *_ in issues(test, h, t+4, Counter()) if x["t"] == t]
                    if after != before:
                        raise AssertionError("Future marks changed an issue")
                    counts["cutoff_checks"] += 1
                score = score_one(data, info, local, witness, caller)
                rows.append(dict(pair=p, day=view["day"], **score))
        view.update(pair=p, projected=len(rows)-begin,
                    warnings=sum(x["kind"] == "warn" for x in rows[begin:]))
    out.mkdir(exist_ok=True, parents=True)
    write(out / "views.csv", views)
    write(out / "issues.csv", rows)
    print("funnel", dict(sorted(counts.items())))
    report(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--inclusive", action="store_true", help="include angular ties")
    args = parser.parse_args()
    if args.inclusive:
        CONE, EXCLUDE = np.cos(np.deg2rad([3, 6])) - 1e-14
    run(args.folder, args.out)

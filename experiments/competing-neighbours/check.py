import argparse
import csv
import gzip
import hashlib
import itertools
import math
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name, instrument):
    path = HERE.parent / "whale-minutes" / name / (instrument + ".csv.gz")
    with gzip.open(path, "rt") as f:
        return list(csv.DictReader(f))


def position(r, scale=1):
    a = math.radians(float(r["bearing"]))
    d = float(r["range"]) * scale
    return d*math.cos(a), d*math.sin(a), float(r["depth"])


def separation(r, s):
    def unit(row):
        h, a = map(math.radians, map(float, (row["height"], row["bearing"])))
        return math.cos(h)*math.cos(a), math.cos(h)*math.sin(a), math.sin(h)

    u, v = unit(r), unit(s)
    theta = 2*math.atan2(math.dist(u, v), math.dist(u, [-x for x in v]))
    return round(math.dist(position(r), position(s))), round(math.degrees(theta), 1)


def robust(b, a, c):
    low, high = position(c, .85), position(c, 1.15)
    delta = [y-x for x, y in zip(low, high)]
    for k in (.85, 1.15):
        p = position(b, k)
        t = sum((x-y)*d for x, y, d in zip(p, low, delta)) / sum(d*d for d in delta)
        q = [x + min(max(t, 0), 1)*d for x, d in zip(low, delta)]
        if any(math.dist(p, q) <= math.dist(p, position(a, factor)) for factor in (.85, 1.15)):
            return False
    return True


def reconstruct():
    with (HERE.parent / "whale-minutes/days.csv").open() as f:
        kind = {(r["recorder"], r["day"]): r["kind"] for r in csv.DictReader(f)}
    for rec in ("BLE2017-501", "BLE2018-508", "BLE2018-384", "BLE2019-705"):
        minutes = read("minutes", rec)
        tracked = {r["recording"] for r in minutes}
        assert all((rec, f[:8]) in kind for f in tracked)
        end = {r["recording"]: int(r["seconds"]) for r in read("recordings", rec)
               if r["recording"] in tracked and r["fit"] and Q(r["fit"]) >= 70 and kind[rec, r["recording"][:8]] != "other"}
        ready = {(r["recording"], int(r["whale"])): int(r["first"]) + 4*30 + 30
                 for r in read("whales", rec) if r["uneven"] and Q(1, 2) <= Q(r["uneven"]) < 10
                 and int(r["steady"]) >= 60}
        gaps, groups = {}, defaultdict(dict)
        for r in minutes:
            f, m, i = r["recording"], int(r["minute"]), int(r["whale"])
            if not r["interval"] or int(r["clicks"]) < 15 or end.get(f, 0) < (m+1)*60:
                continue
            gaps[f, m, i] = Q(r["interval"]) * 1000
            if (f, i) in ready and ready[f, i] <= (m+1)*60 and end[f] >= (m+2)*60:
                if all(r[x] != "" for x in ("depth", "range", "height", "bearing")):
                    groups[f, m][i] = r
        for (f, m), g in groups.items():
            if len(g) < 3:
                continue
            edges = defaultdict(list)
            for i, j in itertools.combinations(g, 2):
                distance, angle = separation(g[i], g[j])
                if angle >= 15:
                    edges[i].append((distance, angle, j))
                    edges[j].append((distance, angle, i))
            for b, links in edges.items():
                if len(links) < 2 or (f, m-1, b) not in gaps:
                    continue
                da, aa, a = min(links, key=lambda x: (x[0], x[2]))
                dc, ac, c = min(links, key=lambda x: x[1:])
                if not (da < dc and ac < aa and c in [i for _, _, i in edges[a]]):
                    continue
                old, now, near, aligned = (gaps[f, t, i] for t, i in ((m-1, b), (m, b), (m, a), (m, c)))
                h = now + (old-now)/4
                pool = h + (near + aligned - 2*h)/20
                delta = (near-aligned)/20
                y = gaps.get((f, m+1, b))
                late = gaps.get((f, m+2, b))
                assert int(f[9:11])*3600 + int(f[11:13])*60 + int(f[13:15]) + (m+2)*60 <= 86400
                yield dict(rec=rec, file=f, kind=kind[rec, f[:8]], m=m, B=b, A=a, C=c,
                           choices=len(links), BA_m=da, BC_m=dc, BA_deg=aa, BC_deg=ac,
                           old=old, now=now, near=near, aligned=aligned, history=h,
                           last=now, pool=pool, space=pool+delta, angle=pool-delta,
                           y=y, late=late, gain=None if y is None else abs(y-pool)-abs(y-pool-delta),
                           stable=robust(g[b], g[a], g[c]))


def verify(path):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        sha, name = line.split()
        with (HERE.parent.parent / name).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == sha
    with path.open() as f:
        exported = list(csv.DictReader(f))
    lookup = {(r["rec"], r["file"], int(r["m"]), int(r["B"])): r for r in exported}
    assert len(lookup) == len(exported)
    rows = list(reconstruct())
    days = sorted({r["file"][:8] for r in rows})
    groups = {}
    for _, dates in itertools.groupby(enumerate(days), lambda p: datetime.strptime(p[1], "%Y%m%d").toordinal()-p[0]):
        group = [d for _, d in dates]
        groups.update(dict.fromkeys(group, group[0]))
    for r in rows:
        k = r["rec"], r["file"], r["m"], r["B"]
        other = lookup.pop(k)
        r["block"] = groups[r["file"][:8]]
        for field, value in r.items():
            if field == "stable":
                assert (float(other["margin"]) > 0) == value
            elif isinstance(value, str) or value is None:
                assert other[field] == ("" if value is None else value)
            else:
                assert Q(other[field]) == Q(str(value)), (k, field)
    assert not lookup
    return rows


def weights(rows, equal=False):
    if equal:
        return [Q(1, len(rows))] * len(rows)
    counts = Counter(r["file"][:8] for r in rows)
    days = defaultdict(set)
    for r in rows:
        days[r["block"]].add(r["file"][:8])
    return [Q(1, len(days)*len(days[r["block"]])*counts[r["file"][:8]]) for r in rows]


def curve(rows, equal=False):
    terms = []
    points = {Q(0), Q(1)}
    for r, w in zip(rows, weights(rows, equal)):
        d = r["space"] - r["pool"]
        e = d if r["y"] is None else r["y"] - r["pool"]
        terms.append((w, d, e))
        if d and 0 < e/d < 1:
            points.add(e/d)
    slope = sum(w*(d if e > 0 else -d if e < 0 else -abs(d)) for w, d, e in terms)
    gains = {t: sum(w*(abs(e)-abs(e-t*d)) for w, d, e in terms) for t in sorted(points)}
    best = max(gains, key=gains.get)
    assert (slope > 0) == (gains[best] > 0)
    return slope, gains[1], best, gains[best], len(points)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    rows = verify(parser.parse_args().rows)
    scored = [r for r in rows if r["y"] is not None]
    by_block = defaultdict(Q)
    for r, w in zip(scored, weights(scored)):
        by_block[r["block"]] += r["gain"]*w
    n = len(by_block)
    wins = sum(v > 0 for v in by_block.values())
    tail = Q(sum(sum(bits) >= wins for bits in itertools.product((0, 1), repeat=n)), 2**n)
    print("issued scored blocks wins gain tail", len(rows), len(scored), n, wins, sum(by_block.values()), tail)
    print("stable issued, scored", sum(r["stable"] for r in rows), sum(r["stable"] for r in scored))
    print("contributions", {k: round(float(v), 6) for k, v in sorted(by_block.items())})
    print("curve: slope gain_at_1 best_t best_gain points")
    for mode, sample in (("observed", scored), ("favourable", rows)):
        for equal in (False, True):
            values = curve(sample, equal)
            print(mode, "rows" if equal else "blocks", *values, *[float(x) for x in values[:4]])
    rescued = {b: curve([r for r in rows if r["block"] != b]) for b in sorted(by_block)}
    print("omissions allowing improvement", [b for b, v in rescued.items() if v[3] > 0])
    instruments = defaultdict(set)
    for r in rows:
        instruments[r["block"]].add(r["rec"])
    shared = {b for b, names in instruments.items() if len(names) > 1}
    separate = [r for r in scored if r["block"] not in shared]
    print("exclude all shared blocks", sorted(shared), len(separate), curve(separate)[1])


if __name__ == "__main__":
    main()

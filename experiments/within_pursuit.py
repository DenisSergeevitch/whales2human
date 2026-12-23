"""T-900. A one-detection step during concurrent feeding buzzes."""
import argparse
import csv
import hashlib
import io
import math
import zipfile
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import NamedTuple

# UTC seconds from #119 and #236, preserving the overnight deployments.
START = {"sw05_199a": 39947, "sw05_199b": 45795, "sw05_199c": 53832,
         "sw17_182a": 60953, "sw17_182b": 62236, "sw17_186a": 61431, "sw17_186b": 83338}
SPAN = {"199": (53832, 94395), "182": (62236, 108052), "186": (83333, 128792)}
S101B = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
S299R = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"


def check(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Input hash mismatch for {path.name}")


def ms(value):
    return round(1000 * float(value))


def read(path, locations):
    check(path, S101B)
    check(locations, S299R)
    positions = defaultdict(set)
    with locations.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["ind"] in START and r["label"] == "BUZZ":
                point = r["Lat_whale"], r["Lon_whale"]
                if "NA" not in point and "" not in point:
                    positions[r["ind"], ms(r["sfromtot"])].add(tuple(map(float, point)))
    bins = defaultdict(dict)
    marks = []
    with zipfile.ZipFile(path) as z:
        for table in ("ltab", "btab"):
            with z.open("IsojunnoMiller_2018_" + table + ".csv") as f:
                for r in csv.DictReader(io.TextIOWrapper(f)):
                    tag = r["ind"]
                    if tag not in START:
                        continue
                    offset, width = ms(r["sfromtot"]), ms(r["duration"])
                    t = 1000 * START[tag] + offset
                    if table == "btab":
                        pts = positions[tag, offset]
                        point = next(iter(pts)) if len(pts) == 1 else None
                        marks.append((tag, r[""], t, t + width, point))
                    elif width == 500 and r["clickrate"] != "NA":
                        n = float(r["clickrate"]) / 2
                        assert abs(n - round(n)) < 1e-6 and n >= 0
                        assert t + 500 not in bins[tag]
                        bins[tag][t + 500] = round(n), r[""]
    return marks, bins


class History(NamedTuple):
    tag: str
    key: str
    start: int
    time: int
    row: str
    current: int
    trend: int
    point: tuple | None


def histories(data, day, offset):
    marks, bins = data
    lo, hi = SPAN[day]
    for tag, key, start, end, point in marks:
        if tag[5:8] != day:
            continue
        series = bins[tag]
        valid = []
        for t in sorted(series):
            if t - 2000 < start or t > end or not lo*1000 + 2000 <= t + offset <= hi*1000:
                continue
            times = [t - dt for dt in (1500, 1000, 500, 0)]
            if all(k in series for k in times):
                a, b, c, d = (series[k][0] for k in times)
                trend = (c+d > a+b) - (c+d < a+b)
                valid.append(History(tag, key, start+offset, t+offset, series[t][1],
                                     c+d, trend, point))
        yield tag, end, valid


class Case(NamedTuple):
    b: History
    a: History
    target: int | None
    last: str

    def loss(self, step):
        return abs(self.target - max(0, self.b.current + step))

    def gain(self):
        return self.loss(0) - self.loss(self.a.trend)

    def km(self):
        if self.a.point is None or self.b.point is None:
            return None
        x, y = map(math.radians, self.a.point)
        u, v = map(math.radians, self.b.point)
        h = math.sin((x-u)/2)**2 + math.cos(x)*math.cos(u)*math.sin((y-v)/2)**2
        return 12742 * math.asin(math.sqrt(h))


def select(data, day, shift):
    sources = defaultdict(lambda: defaultdict(list))
    for _, _, seq in histories(data, day, shift):
        for a in seq:
            for tag in START:
                if tag != a.tag and tag[5:8] == day:
                    sources[tag][a.time].append(a)
    clocks = {k: sorted(v) for k, v in sources.items()}
    counts, rows = Counter(), []
    for tag, end, seq in histories(data, day, 0):
        ticks = clocks.get(tag, [])
        for b in seq:
            i = bisect_right(ticks, b.time-2000) - 1
            if i < 0 or ticks[i] <= max(b.start, b.time-2500):
                continue
            options = sources[tag][ticks[i]]
            if len(options) != 1:
                counts["tie"] += 1
                break
            t = b.time
            f = data[1][tag]
            ok = (t+1000 <= min(end, SPAN[day][1]*1000)
                  and t+500 in f and t+1000 in f)
            rows.append(Case(b, options[0], f[t+500][0]+f[t+1000][0] if ok else None,
                             f[t+1000][1] if ok else "-"))
            counts["scored" if ok else "no follow-up"] += 1
            break
        else:
            counts["no A" if seq else "no B history"] += 1
    return sorted(rows, key=lambda r: (r.b.time, r.b.key)), counts


def rotation(rows, stratify):
    groups = defaultdict(list)
    for r in rows:
        groups[r.b.tag, r.b.trend if stratify else None].append(r)
    # Every other sign visits this row once over all nonidentity cyclic shifts.
    return mean(mean(r.loss(a.a.trend) for a in group if a != r) if len(group) > 1
                else r.loss(r.a.trend) for group in groups.values() for r in group)


def linked(rows):
    groups = []
    for r in rows:
        ids = {r.b.key, r.a.key}
        hits = [g for g in groups if ids & g]
        groups = [g for g in groups if g not in hits] + [ids.union(*hits)]
    return groups


def score(label, rows):
    if rows:
        print(label, len(rows), "repeat follow reverse own shift conditional",
              *(round(x, 6) for x in (
                  mean(r.loss(0) for r in rows), mean(r.loss(r.a.trend) for r in rows),
                  mean(r.loss(-r.a.trend) for r in rows), mean(r.loss(r.b.trend) for r in rows),
                  rotation(rows, False), rotation(rows, True))))
    else:
        print(label, 0)


def report(day, data, show):
    all_rows, counts = select(data, day, 0)
    rows = [r for r in all_rows if r.target is not None]
    print(day, sum(counts.values()), dict(counts))
    if show:
        print("B A B_end A_end B_next lead_ms B_now B_sign A_sign next saved reach1500")
        for r in all_rows:
            b, a = r.b, r.a
            km = r.km()
            print(b.key, a.key, b.row, a.row, r.last, b.time-a.time, b.current,
                  b.trend, a.trend, r.target, r.gain() if r.target is not None else "-",
                  "?" if km is None else int(km <= .0015*(b.time-a.time)))
    score("main", rows)
    print("B counts", dict(Counter(r.b.tag for r in rows)),
          "A signs", dict(Counter(r.a.trend for r in rows)),
          "savings", dict(Counter(r.gain() for r in rows)))
    groups = linked(rows)
    if len(groups) > 1:
        leave = [mean(r.gain() for r in rows if r.b.key not in g) for g in groups]
        print("groups", len(groups), "leave one", min(leave), max(leave))
    width = sum(abs(r.b.current - max(0, r.b.current+r.a.trend))
                for r in all_rows if r.target is None)
    total = sum(r.gain() for r in rows)
    if all_rows:
        print("missing bounds", (total-width)/len(all_rows), (total+width)/len(all_rows))
    score("no prior matching trend", [r for r in rows if r.a.trend*r.b.trend <= 0])
    if day != "199":
        known = [r for r in rows if r.km() is not None]
        print("missing positions", len(rows)-len(known))
        if known:
            print("minimum km, minimum modeled deficit at 1.55 km/s (s)",
                  min(r.km() for r in known),
                  min(r.km()/1.55-(r.b.time-r.a.time)/1000 for r in known))
        for speed in (1.40, 1.50, 1.55):
            score(f"reach {speed}", [r for r in known if
                                    r.km() <= speed*(r.b.time-r.a.time)/1000])
    for shift in (-1000, 1000):
        changed, counts = select(data, day, shift)
        print("clock", shift, dict(counts))
        score("shifted A", [r for r in changed if r.target is not None])


def bounds(pairs, horizon):
    # Retrospective stress test, most generous speed and +1 s for clock error.
    print("onset proxies", len(pairs))
    if not pairs:
        return
    shortfall, onset = [], []
    for b, a in pairs:
        km = Case(b, a, None, "-").km()
        if km is None:
            raise ValueError("Missing onset proxy")
        latest = b.time/1000 + horizon + 1
        shortfall.append(km - 1.55*(latest - a.time/1000 + 2))
        onset.append(km - 1.55*(latest - a.start/1000))
    for label, gaps in (("first bin", shortfall), ("buzz onset", onset)):
        print(label, "within reach", sum(x <= 0 for x in gaps), "minimum deficit km", min(gaps))


def disjoint(rows):
    # Optimize separately in each component, retaining both orders as distinct choices.
    from itertools import combinations, product
    choices = []
    for ids in linked(rows):
        group = [r for r in rows if r.b.key in ids]
        for n in range(len(group), 0, -1):
            opts = [s for s in combinations(group, n)
                    if len({k for r in s for k in (r.b.key, r.a.key)}) == 2*n]
            if opts:
                choices.append(opts)
                break
    deltas = Counter()
    for choice in product(*choices):
        subset = [r for g in choice for r in g]
        saving = sum(r.loss(r.b.trend)-r.loss(r.a.trend) for r in subset)
        deltas[len(subset), saving] += 1
    print("max subsets (size, total saved vs own)", sorted(deltas.items()))


def stress(data, day, path):
    rows = [r for r in select(data, day, 0)[0] if r.target is not None]
    if day == "199":
        score("already matching", [r for r in rows if r.b.trend*r.a.trend > 0])
        disjoint(rows)
        return
    print("T-900")
    bounds([(r.b, r.a) for r in rows], 1)
    if path:
        ends = {(h.key, h.row): h for _, _, seq in histories(data, day, 0) for h in seq}
        old = []
        for line in path.read_text().splitlines():
            if not line.startswith("case sw17_" + day):
                continue
            _, b, a, ar, br, _, lead, *rest = line.split()
            x, y = ends[b, br], ends[a, ar]
            assert x.time-y.time == int(lead)
            old.append((x, y))
        assert len(old) == {"182": 8, "186": 15}[day]
        print("T-236", "same buzz pairs",
              len({(r.b.key, r.a.key) for r in rows} & {(x.key, y.key) for x, y in old}),
              "same endpoints", len({(r.b, r.a) for r in rows} & set(old)))
        bounds(old, 2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("positions", type=Path)
    parser.add_argument("--rows", action="store_true")
    parser.add_argument("--depth-rows", type=Path, help="optional T-236 --rows output")
    args = parser.parse_args()
    data = read(args.sheet, args.positions)
    for day in SPAN:
        report(day, data, args.rows)
        stress(data, day, args.depth_rows)

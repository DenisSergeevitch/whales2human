"""Equipment coverage on seven spent tag views. All times local."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from math import isfinite
from pathlib import Path
from statistics import mean
import struct
import sys

HERE = Path(__file__).resolve().parent
SKIPS = {"078c": 16346, "091a": 6432}


def table(path, digest):
    data = (HERE.parent / path).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(path)
    return list(csv.DictReader(data.decode().splitlines()))


WEAR = table("behaviour-labels/deployments.csv",
             "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
FAULT = table("pressure-faults/faults.csv",
              "2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2")
ROWS = table("galapagos-ocean/extensions/dominica/retag_context.csv",
             "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda")


def read(folder):
    for line in (HERE / "pressure.sha256").read_text().splitlines():
        digest, size, tag = line.split()
        raw = (folder / (tag + ".bin")).read_bytes()
        if sha256(raw).hexdigest() != digest or len(raw) != int(size):
            raise ValueError(tag)
        yield tag, struct.unpack_from(f"<{(len(raw)-184)//8}d", raw, 184)


def anchor(tag, p):
    rows = [r for r in ROWS if r["tag"] == "sw"+tag]
    keys = [(float(r["depth_m"]), float(r["vertical_ms"])) for r in rows if r["motion"] == "ok"]
    hits = {key: [] for key in keys}
    z = [None]*4 + [sorted(p[i-4:i+1])[2] for i in range(4, len(p))]
    for i in range(65, len(p)):
        key = round(z[i], 5), round((z[i-10] - z[i-60])/5, 5)
        if key in hits:
            hits[key].append(i)
    located = [hits[k][0]//10 + 1 for k in keys if len(hits[k]) == 1]
    marks = set(located)
    print(tag, "rows excluded absent ambiguous duplicate ticks", len(rows), len(rows)-len(keys),
          sum(not hits[k] for k in keys), sum(len(hits[k]) > 1 for k in keys),
          len(located)-len(marks), len(marks))
    return marks


def history(z, t, skip, ceiling):
    if t < 30 or t-30 < skip <= t:
        return None
    if all(x is not None and x < ceiling for x in z[t-30:t+1]) and z[t]-z[t-30] < 3:
        return z[t], z[t]-z[t-30]


def endpoint(z, t, skip):
    gap = None
    for s in range(t+1, t+151):
        if s >= len(z) or s == skip or z[s] is None:
            gap = (s-t, "end" if s >= len(z) else "skip" if s == skip else "pressure")
            break
    last = t+150 if not gap else t+gap[0]-1
    for j in range(t+1, last-29):
        if z[j-1] < 30 <= z[j] and z[j+30]-z[j] >= 10 and min(z[j:j+31]) >= 30:
            return 1, gap
    return (None if gap else 0), gap


def roster(tag, p, marks, ceiling, trim):
    wear, = [r for r in WEAR if r["tag"].endswith(tag)]
    start, stop = int(wear["on_whale_s"]), int(wear["off_whale_s"])-trim
    z = [None if t < start or not isfinite(x) else x for t, x in enumerate(p[:10*stop:10])]
    for row in FAULT:
        if row["tag"].endswith(tag):
            for t in range(int(float(row["start_s"])), int(float(row["end_s"]))+1):
                if float(row["start_s"]) <= t < len(z):
                    z[t] = None
    skip = SKIPS.get(tag, -1)
    cues, controls = {}, {}
    recent = excluded = 0
    last = -1000
    for t in range(start, stop):
        if t in marks:
            last = t
        h = history(z, t, skip, ceiling)
        if h is None:
            excluded += 1
        elif t in marks:
            cues[t] = h
        elif t-last > 120:
            controls[t] = h
        else:
            recent += 1
    print(tag, "wear excluded recent unmatchedMarks", stop-start, excluded, recent, len(marks)-len(cues))
    outcomes = {t: endpoint(z, t, skip) for t in cues.keys() | controls.keys()}
    for name, ticks in [("mark", cues), ("comparison", controls)]:
        losses = Counter(g[1] for t in ticks if (g := outcomes[t][1]))
        unknown = [t for t in ticks if outcomes[t][0] is None]
        print(tag, name, len(ticks), "departures", sum(outcomes[t][0] == 1 for t in ticks),
              "gaps", dict(sorted(losses.items())), "unresolved", len(unknown))
        for kind in sorted(losses):
            offsets = sorted(outcomes[t][1][0] for t in unknown if outcomes[t][1][1] == kind)
            if offsets:
                print("  seconds before", kind, ranges(offsets))
    # Rebuild earlier decisions with all later samples and marks absent.
    prefix = []
    prior = {}
    last = -1000
    for t in range(stop):
        prefix.append(z[t])
        if t in marks:
            last = t
        h = history(prefix, t, skip, ceiling)
        if h and t-last > 120:
            prior[t] = h
        if t in cues:
            assert h == cues[t]
            assert match(t, h, prior, -1) == match(t, cues[t], controls, -1)
    assert prior == controls
    return cues, controls, outcomes


def ranges(values):
    runs = []
    for value in values:
        if not runs or value != runs[-1][1]+1:
            runs.append([value, value])
        else:
            runs[-1][1] = value
    return ",".join(f"{a}-{b}" for a, b in runs)


def match(t, h, controls, direction):
    options = []
    for u, (depth, change) in controls.items():
        if direction*(u-t) >= 151:
            a, b = abs(depth-h[0]), abs(change-h[1])
            if a <= 5 and b <= 1:
                options.append((a+b, -u))
    return -min(options)[1] if options else None


def summary(pairs):
    complete = [b-a for _, _, _, (a, _), (b, _) in pairs if None not in (a, b)]
    weights = Counter()
    known = 0
    for tag, t, u, (a, _), (b, _) in pairs:
        for tick, sign, y in [(t, -1, a), (u, 1, b)]:
            if y is None:
                weights[tag, tick] += sign
            else:
                known += sign*y
    n = len(pairs)
    return (mean(complete) if complete else None,
            (known+sum(min(w, 0) for w in weights.values()))/n,
            (known+sum(max(w, 0) for w in weights.values()))/n)


def show(label, pairs):
    if not pairs:
        print(label, "no pairs")
        return
    print(label, "pairs controls", len(pairs), len({(tag, u) for tag, _, u, _, _ in pairs}),
          "mark/control gaps, unknown, dives",
          *(sum(test(r[j]) for r in pairs) for test in
            (lambda x: bool(x[1]), lambda x: x[0] is None, lambda x: x[0] == 1) for j in (3, 4)),
          "D complete, low, high", fmt(summary(pairs)))


def fmt(row):
    return " ".join("NA" if x is None else f"{x:+.6f}" for x in row)


def report(rosters, direction):
    groups = defaultdict(list)
    strata = defaultdict(list)
    print("earlier" if direction < 0 else "later")
    for tag, (cues, controls, outcomes) in rosters.items():
        pairs = []
        for t, h in cues.items():
            u = match(t, h, controls, direction)
            if u is not None:
                row = tag, t, u, outcomes[t], outcomes[u]
                pairs.append(row)
                strata[h[1] > 0].append(row)
                groups["090+091" if tag.startswith("09") else tag[:3]].append(row)
        show(tag, pairs)
    for k in [False, True]:
        show(f"deepening={k}", strata[k])
    for key, pairs in groups.items():
        show(key, pairs)
    for drop in [None, *groups]:
        rows = [summary(ps) for k, ps in groups.items() if k != drop]
        print("omit", drop, fmt(mean(v) if None not in v else None for v in zip(*rows)) if rows else "NA")


if __name__ == "__main__":
    records = {tag: (p, anchor(tag, p)) for tag, p in read(Path(sys.argv[1]))}
    for cutoff, shorten in [(30, 0), (2, 0), (30, 150)]:
        print("ceiling", cutoff, "trim", shorten)
        frozen = {tag: roster(tag, p, marks, cutoff, shorten) for tag, (p, marks) in records.items()}
        for direction in [-1, 1]:
            report(frozen, direction)

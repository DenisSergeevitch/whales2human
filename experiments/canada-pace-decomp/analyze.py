"""Factorial audit of T-5150 and T-5600. Run from any directory."""
import argparse
import csv
import gzip
import hashlib
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
INPUTS = {
    "L": ("pace-hours-canada/clear-trains.csv.gz",
          "a0cbb036d43407d423218cb950f0feb8206fab4b03dd94fc28235656ee8a4fee"),
    "R": ("two-at-once/our-clear-trains.csv.gz",
          "300a9c9eacd0b891de907bc090e221d463d182210b240585db434cbdd8ace64c"),
}
SITES = (4, 5, 6, 13, 15, 16, 17, 19)
DEPLOY = {"fit": (373, 374, 370, 386, 377, 384, 383, 385),
          "test": (511, 501, 508, 507, 506, 510, 505, 509)}
DAY, LIMIT = 86400, 11160
ZERO = datetime(2015, 1, 1)
START = (datetime(2016, 8, 1) - ZERO).days
FACTORS = "FIXAB"
# Least significant bit first. A set bit takes that input from L.
CELLS = ["".join("L" if m & (1 << i) else "R" for i in range(5)) for m in range(32)]


@dataclass(frozen=True)
class Train:
    rec: str
    file: str
    u: int
    site: int
    start: int
    end: int
    us: int
    level: float
    noise: float
    pace: float

    @property
    def key(self):
        return self.rec, self.file


@dataclass
class Case:
    a: Train
    b: Train
    clock: tuple
    history: tuple
    acoustic: tuple
    group: str = ""
    loss: tuple = ()

    @property
    def week(self):
        return ((self.a.u + 64) // DAY - START) // 7

    def features(self):
        return self.clock + self.history + self.acoustic + (self.a.pace,)


def read(side, lines):
    path, digest = INPUTS[side]
    path = HERE.parent / path
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    events = defaultdict(dict)
    counts = Counter()
    with gzip.open(path, "rt") as stream:
        for r in csv.DictReader(stream):
            stamp = datetime.strptime(r["file"].split(".")[-2], "%Y%m%dT%H%M%SZ")
            u = int((stamp - ZERO).total_seconds())
            counts["rows"] += 1
            if (stamp.year, stamp.month) == (2016, 7):
                counts["july"] += 1
                continue
            if u % DAY + 64 > DAY:
                counts["midnight"] += 1
                continue
            part = "fit" if stamp < datetime(2016, 7, 1) else "test"
            assert datetime(2015, 8, 9) <= stamp < datetime(2017, 7, 23)
            counts[part] += 1
            rec = r["recorder"]
            site = int(rec.split("_stn")[1])
            assert rec == f"AMAR{DEPLOY[part][SITES.index(site)]}_stn{site}"
            start, end, us = (int(r[k].replace(".", "")) for k in ("start", "end", "spacing"))
            by_time = events[part, rec]
            if u in by_time:
                assert by_time[u].file == r["file"]
                if by_time[u].start <= start:
                    continue
            by_time[u] = Train(rec, r["file"], u, site, start, end, us,
                               float(r["level"]), float(r["noise"]), math.log(float(r["pace"])))
    lines.append(f"input {side} {counts['rows']} {counts['july']} {counts['midnight']}")
    parts = {}
    for part in DEPLOY:
        cases = {}
        n = Counter()
        for (label, rec), mapping in sorted(events.items()):
            if label != part:
                continue
            reps = sorted(mapping.values(), key=lambda t: t.u)
            n["files"] += len(reps)
            left = 0
            for i, a in enumerate(reps):
                if a.u % DAY + LIMIT >= DAY:
                    n["late"] += 1
                    continue
                while reps[left].u <= a.u - DAY:
                    left += 1
                old = [x.pace for x in reps[left:i] if a.u - x.u >= LIMIT]
                hist = math.log1p(len(old)), fmean(old) if old else 0., int(bool(old))
                angles = [math.tau * a.u / (DAY * d) for d in (1, 365.25)]
                clock = tuple(int(a.site == s) for s in SITES) + tuple(
                    v for t in angles for v in (math.sin(t), math.cos(t)))
                p = a.us / 1000
                reason = "empty"
                for j in range(i + 1, len(reps)):
                    b = reps[j]
                    if b.u >= a.u + LIMIT:
                        break
                    if b.u < a.u + 1800:
                        continue
                    reason = "spacing"
                    if abs(a.us - b.us) >= 1000:
                        cases[a.key] = Case(a, b, clock, hist, (p, p*p, a.level, a.noise))
                        break
                if a.key not in cases:
                    n[reason] += 1
        issued = n["files"] - n["late"]
        assert issued == n["empty"] + n["spacing"] + len(cases)
        lines.append(f"flow {side} {part} {counts[part]} {n['files']} {n['late']} "
                     f"{issued} {n['empty']} {n['spacing']} {len(cases)}")
        parts[part] = cases
        if part == "test":
            parts["available"] = {t.key for (p, _), m in events.items() if p == part for t in m.values()}
    return parts


def dot(a, b):
    return math.fsum(x*y for x, y in zip(a, b))


def fit(cases, size):
    """Standardized ridge, Cholesky solution, then return to raw units."""
    cols = list(zip(*(r.features()[:size] for r in cases)))
    means = list(map(fmean, cols))
    centered = [[x - m for x in c] for c, m in zip(cols, means)]
    sd = [math.sqrt(dot(c, c) / len(c)) or 1 for c in centered]
    z = [[x/s for x in c] for c, s in zip(centered, sd)]
    avg = fmean(r.b.pace for r in cases)
    y = [r.b.pace - avg for r in cases]
    lower, w = [], []
    for i, col in enumerate(z):
        row = []
        for j in range(i):
            row.append((dot(col, z[j]) - dot(row, lower[j])) / lower[j][j])
        diag = math.sqrt(dot(col, col) + .05 * len(y) - dot(row, row))
        w.append((dot(col, y) - dot(row, w)) / diag)
        lower.append(row + [diag])
    for i in reversed(range(size)):
        w[i] = (w[i] - sum(lower[j][i]*w[j] for j in range(i+1, size))) / lower[i][i]
    slopes = [x/s for x, s in zip(w, sd)]
    return avg - dot(slopes, means), slopes


def losses(models, features, y):
    return tuple((intercept + dot(coeff, features) - y)**2 for intercept, coeff in models)


def overlap(x, y):
    both = max(0, min(x.end, y.end) - max(x.start, y.start))
    return 3 * both >= x.end - x.start + y.end - y.start


def score(h, p):
    return 100 * (1 - p/h)


def describe(label, rows):
    h, p = map(math.fsum, zip(*(r.loss for r in rows)))
    n = len(rows)
    return (f"{label} {n} {len({r.a.u // DAY for r in rows})} {len({r.week for r in rows})} "
            f"{len({r.b.key for r in rows})} {h/n:.8f} {p/n:.8f} {score(h,p):.5f}")


def join(data, lines):
    tests = {s: d["test"] for s, d in data.items()}
    for s, other in ("LR", "RL"):
        unscored = absent = 0
        # If A is a representative in the other table it is also timely.
        for key, r in tests[s].items():
            z = tests[other].get(key)
            if z is None:
                r.group = "E"
                if key in data[other]["available"]:
                    unscored += 1
                else:
                    absent += 1
            elif r.b.key != z.b.key:
                r.group = "M"
            else:
                r.group = "D" if overlap(r.a, z.a) and overlap(r.b, z.b) else "W"
        lines.append(f"exclusive {s} {absent} {unscored}")
        rows = list(tests[s].values())
        for name, groups in (("all", "EMDW"), ("E", "E"), ("M", "M"),
                             ("C", "DW"), ("D", "D"), ("W", "W")):
            lines.append(describe(f"group {s} {name}", [r for r in rows if r.group in groups]))
        shared = [r for r in rows if r.group in "DW"]
        for name, sign in (("help", -1), ("harm", 1)):
            r = min(shared, key=lambda x: (sign*(x.loss[0]-x.loss[1]), x.a.u, x.a.rec))
            lines.append(f"case {s} {name} {r.a.rec} {r.a.file} {r.b.file} "
                         f"{r.loss[0]:.8f} {r.loss[1]:.8f}")
    for name, keyfn in (("site", lambda r: r.a.site), ("week", lambda r: r.week)):
        groups = defaultdict(Counter)
        for side, cases in tests.items():
            for r in cases.values():
                groups[keyfn(r)][side + r.group] += 1
        for key, n in sorted(groups.items()):
            assert all(n["L"+g] == n["R"+g] for g in "MDW")
            lines.append(f"{name} {key} {n['LE']} {n['RE']} {n['LM']} {n['LD']+n['LW']} {n['LD']}")
    return tests


def cube(l, r, models):
    reads = {"L": l, "R": r}
    result = []
    for f, i, x, a, b in CELLS:
        v = l.clock + reads[i].history + reads[x].acoustic + (reads[a].a.pace,)
        result.extend(losses(models[f], v, reads[b].b.pace))
    return result


# Rows contain the 32 paired losses, then E, M, W native losses per side.
def block_table(tests, cubes, anchor, omit):
    blocks = defaultdict(lambda: [0.] * 76)
    shared = []
    for side, cases in tests.items():
        for k, r in cases.items():
            if r.a.site in omit:
                continue
            row = blocks[r.week]
            if r.group == "D" or (anchor == "C" and r.group == "W"):
                if side == "L":
                    shared.append(r)
                    for j, val in enumerate(cubes[k]):
                        row[j] += val
            else:
                offset = 64 + 6 * "LR".index(side) + 2 * "EMW".index(r.group)
                row[offset] += r.loss[0]
                row[offset+1] += r.loss[1]
    return shared, [blocks[k] for k in sorted(blocks)]


EDGES = {
    factor: [(m, m+bit, 1/(5*math.comb(4, m.bit_count()))) for m in range(32) if not m & bit]
    for bit, factor in zip((1, 2, 4, 8, 16), FACTORS)
}


def compute(v):
    cells = [score(v[j], v[j+1]) for j in range(0, 64, 2)]
    out = dict(zip(CELLS, cells))
    for s, m, start in (("L", 31, 64), ("R", 0, 70)):
        h = v[2*m] + sum(v[start:start+6:2])
        p = v[2*m+1] + sum(v[start+1:start+6:2])
        out["full"+s] = score(h, p)
        for j, g in enumerate("EMW"):
            a, b = v[start+2*j:start+2*j+2]
            out[g] = out.get(g, 0.) + (1 if s == "L" else -1) * (
                (100*(a-b) - a*cells[m])/h)
        for bit, name in ((8, "A"), (16, "B")):
            out[name+s] = cells[m | bit] - cells[m & ~bit]
    out["gap"] = out["fullL"] - out["fullR"]
    out["selection"] = out["E"] + out["M"] + out["W"]
    out["paired"] = cells[31] - cells[0]
    for name, edges in EDGES.items():
        out[name] = sum(w*(cells[j]-cells[i]) for i, j, w in edges)
    out["FI"] = out["F"] + out["I"]
    assert abs(out["paired"] - sum(out[k] for k in FACTORS)) < 1e-8
    assert abs(out["gap"] - out["selection"] - out["paired"]) < 1e-8
    return out


def panel(tests, cubes, anchor, omit, lines):
    shared, blocks = block_table(tests, cubes, anchor, omit)
    name = anchor + "-" + ("+".join(map(str, omit)) or "all")
    lines.append(f"panel {name} {len(shared)} {len({r.a.u // DAY for r in shared})} "
                 f"{len({r.week for r in shared})} {len(blocks)}")
    point = compute(list(map(sum, zip(*blocks))))
    rng = random.Random(4020)
    draws = defaultdict(list)
    for _ in range(5000):
        sample = rng.choices(blocks, k=len(blocks))
        values = compute(list(map(sum, zip(*sample))))
        for key, value in values.items():
            draws[key].append(value)
    low = {}
    for key in sorted(point):
        if key == "W" and anchor == "C":
            continue
        ordered = sorted(draws[key])
        low[key] = ordered[124]
        lines.append(f"estimate {name} {key} {point[key]:.5f} {low[key]:.5f} {ordered[4874]:.5f}")
    return point, low


def verdict(panels):
    main, lower = panels[0]
    if lower["gap"] <= 0:
        return "unresolved"
    candidates = ("selection", "FI", "X", "A", "B")
    best = max(candidates, key=main.get)
    if (sum(main[k] == main[best] for k in candidates) == 1
            and main[best] >= main["gap"]/2 and lower[best] > 0
            and all(p[best] > 0 for p, _ in panels)
            and (best not in ("A", "B") or min(main[best+s] for s in "LR") > 0)):
        return "dominant-" + best
    return "mixed"


def run():
    assert score(1, 0) - score(1, 1) == 100
    lines, data, models = [], {}, {}
    for s in INPUTS:
        data[s] = read(s, lines)
        train = list(data[s]["fit"].values())
        models[s] = [fit(train, n) for n in (19, 20)]
        lines.append(f"slope {s} {models[s][1][1][-1]:.8f}")
        for r in data[s]["test"].values():
            r.loss = losses(models[s], r.features(), r.b.pace)
    tests = join(data, lines)
    common = [r for r in tests["L"].values() if r.group in "DW"]
    assert len(common) == 2091 and len({r.a.u // DAY for r in common}) == 280
    remaining = sum(r.a.site not in (5, 17) for r in common)
    lines.append(f"support outside-5-17 expected=908 observed={remaining}")
    assert len({r.week for r in common}) >= 25
    cubes = {r.a.key: cube(r, tests["R"][r.a.key], models) for r in common}
    same = compute(cube(common[0], common[0], models) + [0.]*12)
    assert same["A"] == same["B"] == 0
    panels = [panel(tests, cubes, k, drop, lines)
              for k in "CD" for drop in ((), (5,), (17,), (5, 17))]
    for s, n, expected in (("L", 4139, 5.72), ("R", 3298, 1.46)):
        assert len(tests[s]) == n and round(panels[0][0]["full"+s], 2) == expected
    lines.append("components " + verdict(panels))
    lines.append("verdict " + (verdict(panels) if remaining == 908 else "unresolved-support"))
    return ("\n".join(lines) + "\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-write", action="store_true")
    args = parser.parse_args()
    target = HERE / "summary.txt"
    payload = run()
    if args.no_write:
        if payload != target.read_bytes():
            raise SystemExit("summary differs")
        print("Replay PASS, 0 byte differences")
    else:
        target.write_bytes(payload)
        print("Wrote", len(payload.splitlines()), "lines")

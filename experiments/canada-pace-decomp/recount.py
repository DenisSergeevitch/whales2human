"""Rebuild each summary record from the two source tables, without scorer code."""
import calendar
import csv
import gzip
import hashlib
import itertools
import math
import random
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
FILES = [
    ("pace-hours-canada/clear-trains.csv.gz",
     "a0cbb036d43407d423218cb950f0feb8206fab4b03dd94fc28235656ee8a4fee"),
    ("two-at-once/our-clear-trains.csv.gz",
     "300a9c9eacd0b891de907bc090e221d463d182210b240585db434cbdd8ace64c"),
]
STATIONS = [4, 5, 6, 13, 15, 16, 17, 19]
AUGUST = (date(2016, 8, 1) - date(2015, 1, 1)).days
LABELS = ["".join(c) for c in itertools.product("LR", repeat=5)]


def load_table(side, source, report):
    name, expected = source
    file = ROOT.parent / name
    with file.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(name)
    totals = Counter()
    recordings = defaultdict(list)
    with gzip.open(file, "rt") as stream:
        for row in csv.DictReader(stream):
            totals["total"] += 1
            d, t = row["file"].split(".")[-2].rstrip("Z").split("T")
            if d.startswith("201607"):
                totals["gap"] += 1
                continue
            seconds = 3600*int(t[:2]) + 60*int(t[2:4]) + int(t[4:])
            if seconds > 86336:
                totals["split"] += 1
                continue
            role = "fit" if d <= "20160630" else "test"
            assert "20150809" <= d <= "20170722"
            totals[role] += 1
            row["time"] = (calendar.timegm((int(d[:4]), int(d[4:6]), int(d[6:]), 0, 0, 0))
                           - calendar.timegm((2015, 1, 1, 0, 0, 0)) + seconds)
            row["site"] = int(row["recorder"].partition("stn")[2])
            row["day"] = d
            row["log"] = math.log(float(row["pace"]))
            row["pulse"] = Decimal(row["spacing"])
            row["span"] = (Decimal(row["start"]), Decimal(row["end"]))
            recordings[role, row["recorder"], row["file"]].append(row)
    report.append(f"input {side} {totals['total']} {totals['gap']} {totals['split']}")
    series = defaultdict(list)
    all_test = set()
    for (role, rec, name), trains in recordings.items():
        series[role, rec].append(min(trains, key=lambda x: x["span"][0]))
        if role == "test":
            all_test.add((rec, name))
    by_role = {}
    for role in ["fit", "test"]:
        stats = Counter()
        pairs = {}
        for (kind, rec), trains in series.items():
            if kind != role:
                continue
            trains.sort(key=lambda x: x["time"])
            times = [t["time"] for t in trains]
            stats["total"] += len(times)
            for a in trains:
                u = a["time"]
                if u % 86400 >= 75240:
                    stats["late"] += 1
                    continue
                candidates = trains[bisect_left(times, u+1800):bisect_left(times, u+11160)]
                allowed = [x for x in candidates if abs(a["pulse"] - x["pulse"]) >= 1]
                if not allowed:
                    stats["miss" if candidates else "empty"] += 1
                    continue
                prior = trains[bisect_right(times, u-86400):bisect_right(times, u-11160)]
                older = [math.log(1+len(prior)), mean(t["log"] for t in prior) if prior else 0,
                         float(bool(prior))]
                cycle = [float(a["site"] == k) for k in STATIONS]
                for period in (86400, 31557600):
                    angle = (u / period) * 2 * math.pi
                    cycle.extend([math.cos(angle), math.sin(angle)])
                sp = float(a["pulse"])
                sound = [float(a["noise"]), float(a["level"]), sp, sp**2]
                pairs[rec, a["file"]] = dict(a=a, b=allowed[0], h=older, x=sound, t=cycle,
                                             week=(u//86400-AUGUST)//7)
        issued = len(pairs) + stats["empty"] + stats["miss"]
        report.append(f"flow {side} {role} {totals[role]} {stats['total']} {stats['late']} "
                      f"{issued} {stats['empty']} {stats['miss']} {len(pairs)}")
        by_role[role] = pairs
    return by_role["fit"].values(), by_role["test"], all_test


def raw_fit(rows, augmented):
    """Raw centered cross-products with diagonal variance penalty, pivot and eliminate."""
    design = [r["x"] + r["t"] + r["h"] + ([r["a"]["log"]] if augmented else []) for r in rows]
    y = [r["b"]["log"] for r in rows]
    design_mean = [mean(c) for c in zip(*design)]
    ymean = mean(y)
    z = [[v - m for v in column] for m, column in zip(design_mean, zip(*design))]
    targets = [v - ymean for v in y]
    matrix = []
    for i, column in enumerate(z):
        line = [math.fsum(map(float.__mul__, column, other)) for other in z + [targets]]
        line[i] *= 1.05
        if not line[i]:
            line[i] = 1
        matrix.append(line)
    for i in range(len(z)):
        best = max(range(i, len(z)), key=lambda j: abs(matrix[j][i]))
        matrix[i], matrix[best] = matrix[best], matrix[i]
        pivot = matrix[i][i]
        matrix[i] = [v / pivot for v in matrix[i]]
        for j, line in enumerate(matrix):
            if j != i:
                matrix[j] = [a - line[i]*b for a, b in zip(line, matrix[i])]
    return ymean, design_mean, [line[-1] for line in matrix]


def loss(model, x, target):
    center, mu, w = model
    prediction = center + math.fsum(b*(v-m) for b, v, m in zip(w, x, mu))
    return (prediction-target)**2


def agree(a, b):
    lo, hi = a["span"]
    start, stop = b["span"]
    return (min(hi, stop) - max(lo, start)) / (max(hi, stop) - min(lo, start)) >= Decimal("0.5")


def saving(base, plus):
    return (base-plus)*100/base


def detail(report, s, label, rows):
    total = len(rows)
    dates = len({r["a"]["day"] for r in rows})
    weeks = len({r["week"] for r in rows})
    targets = len({r["b"]["file"] for r in rows})
    h, p = (mean(col) for col in zip(*(r["errors"] for r in rows)))
    report.append(f"group {s} {label} {total} {dates} {weeks} {targets} "
                  f"{h:.8f} {p:.8f} {saving(h,p):.5f}")


def classify(tables, available, report):
    l, r = tables["L"], tables["R"]
    both = l.keys() & r.keys()
    common = {k for k in both if l[k]["b"]["file"] == r[k]["b"]["file"]}
    strict = {k for k in common if all(agree(l[k][x], r[k][x]) for x in ("a", "b"))}
    groups = {"LE": l.keys()-both, "RE": r.keys()-both, "M": both-common,
              "C": common, "D": strict, "W": common-strict}
    for s, other in [("L", "R"), ("R", "L")]:
        table = tables[s]
        only = groups[s+"E"]
        report.append(f"exclusive {s} {len(only-available[other])} {len(only & available[other])}")
        detail(report, s, "all", list(table.values()))
        for label in ["E", "M", "C", "D", "W"]:
            detail(report, s, label, [table[k] for k in (only if label == "E" else groups[label])])
        for label, sign in (("help", 1), ("harm", -1)):
            def rank(k):
                h, p = table[k]["errors"]
                return sign*(p-h), table[k]["a"]["time"], k
            k = min(common, key=rank)
            row = table[k]
            h, p = row["errors"]
            report.append(f"case {s} {label} {k[0]} {k[1]} {row['b']['file']} {h:.8f} {p:.8f}")
    union = l | r
    for column in ("site", "week"):
        counts = defaultdict(list)
        for k, v in union.items():
            counts[v["week"] if column == "week" else v["a"]["site"]].append(k)
        for key in sorted(counts):
            nums = [len(groups[g].intersection(counts[key])) for g in ("LE", "RE", "M", "C", "D")]
            report.append(" ".join(map(str, [column, key] + nums)))
    return groups


def interactions():
    """Count each edge traversed over explicit orders of the five switches."""
    weights = {k: Counter() for k in "FIXAB"}
    for order in itertools.permutations(range(5)):
        state = list("RRRRR")
        for j in order:
            values = weights["FIXAB"[j]]
            values["".join(state)] -= 1
            state[j] = "L"
            values["".join(state)] += 1
    return weights


WEIGHTS = interactions()


def all_losses(k, tables, models):
    rows = {s: tables[s][k] for s in tables}
    result = []
    for fit, history, sound, a, b in LABELS:
        features = rows[sound]["x"] + rows[a]["t"] + rows[history]["h"] + [rows[a]["a"]["log"]]
        result.extend(loss(m, features, rows[b]["b"]["log"]) for m in models[fit])
    return result


def aggregate(vector):
    rates = {key: saving(h, p) for key, h, p in zip(LABELS, vector[::2], vector[1::2])}
    for factor, mult in WEIGHTS.items():
        rates[factor] = sum(rates[cell]*count for cell, count in mult.items())/120
    rates["FI"] = rates["I"] + rates["F"]
    rates["paired"] = rates["LLLLL"] - rates["RRRRR"]
    rates.update(E=0., M=0., W=0.)
    for side, sign, offset in (("R", -1, 64), ("L", 1, 72)):
        base, plus = vector[offset:offset+2]
        rates["full"+side] = saving(base, plus)
        rates["A"+side] = rates[side*3+"L"+side] - rates[side*3+"R"+side]
        rates["B"+side] = rates[side*4+"L"] - rates[side*4+"R"]
        for i, key in enumerate("EMW", 1):
            h, p = vector[offset+2*i:offset+2*i+2]
            if h:
                rates[key] += sign*(saving(h, p)-rates[side*5])*(h/base)
    rates["gap"] = rates["fullL"] - rates["fullR"]
    rates["selection"] = rates["gap"] - rates["paired"]
    assert abs(rates["E"]+rates["M"]+rates["W"]-rates["selection"]) < 1e-8
    assert abs(sum(rates[k] for k in "FIXAB")-rates["paired"]) < 1e-8
    return rates


def add_columns(rows):
    return list(map(sum, zip(*rows)))


def check_panel(name, keys, tables, groups, factorial, report):
    focus = keys & groups[name[0]]
    union = tables["R"] | tables["L"]
    by_week = defaultdict(set)
    for k in keys:
        by_week[union[k]["week"]].add(k)
    n_dates = len({union[k]["a"]["day"] for k in focus})
    n_weeks = len({union[k]["week"] for k in focus})
    report.append(f"panel {name} {len(focus)} {n_dates} {n_weeks} {len(by_week)}")
    blocks = []
    for _, week in sorted(by_week.items()):
        anchors = sorted(week & focus)
        row = add_columns(factorial[k] for k in anchors) if anchors else [0.]*64
        for side in "RL":
            native = tables[side]
            for pool in (native.keys(), groups[side+"E"], groups["M"], groups["W"] - focus):
                take = sorted(week.intersection(pool))
                row.extend(add_columns(native[k]["errors"] for k in take) if take else [0., 0.])
        blocks.append(row)
    original = aggregate(add_columns(blocks))
    if name.startswith("C"):
        del original["W"]
    simulated = {key: [] for key in original}
    generator = random.Random(4020)
    for _ in range(5000):
        # Uniform choices in CPython are floor(random() * number of weeks).
        sample = [blocks[int(generator.random()*len(blocks))] for _ in blocks]
        draw = aggregate(add_columns(sample))
        for key, output in simulated.items():
            output.append(draw[key])
    bounds = {}
    for key in sorted(original):
        simulated[key].sort()
        low, high = simulated[key][124], simulated[key][-126]
        bounds[key] = low
        report.append(f"estimate {name} {key} {original[key]:.5f} {low:.5f} {high:.5f}")
    return original, bounds


def rebuild():
    report = []
    tables, models, available = {}, {}, {}
    for side, file in zip("LR", FILES):
        training, test, available[side] = load_table(side, file, report)
        models[side] = [raw_fit(training, plus) for plus in (False, True)]
        report.append(f"slope {side} {models[side][1][2][-1]:.8f}")
        for row in test.values():
            x = row["x"] + row["t"] + row["h"] + [row["a"]["log"]]
            row["errors"] = [loss(m, x, row["b"]["log"]) for m in models[side]]
        tables[side] = test
    groups = classify(tables, available, report)
    union = tables["L"] | tables["R"]
    keep = {tag: {k for k, v in union.items() if v["a"]["site"] not in drop}
            for tag, drop in [("all", []), ("5", [5]), ("17", [17]), ("5+17", [5, 17])]}
    n = len(groups["C"] & keep["5+17"])
    report.append(f"support outside-5-17 expected=908 observed={n}")
    factorial = {k: all_losses(k, tables, models) for k in groups["C"]}
    panels = [check_panel(anchor+"-"+tag, keys, tables, groups, factorial, report)
              for anchor in ("C", "D") for tag, keys in keep.items()]
    point, lo = panels[0]
    assert [len(tables[s]) for s in "LR"] == [4139, 3298]
    assert [round(point["full"+s], 2) for s in "LR"] == [5.72, 1.46]
    assert len(groups["C"]) == 2091
    assert len({union[k]["a"]["day"] for k in groups["C"]}) == 280
    assert len({union[k]["week"] for k in groups["C"]}) >= 25
    result = "unresolved" if lo["gap"] <= 0 else "mixed"
    contenders = ["A", "B", "selection", "X", "FI"]
    for term in contenders:
        if lo["gap"] <= 0 or lo[term] <= 0 or 2*point[term] < point["gap"]:
            continue
        if any(point[term] <= point[other] for other in contenders if term != other):
            continue
        if term in ("A", "B") and any(point[term+s] <= 0 for s in "LR"):
            continue
        if all(est[term] > 0 for est, _ in panels[1:]):
            result = "dominant-" + term
    report.append("components " + result)
    report.append("verdict " + ("unresolved-support" if n != 908 else result))
    return report


if __name__ == "__main__":
    expected = [line+"\n" for line in rebuild()]
    actual = (ROOT / "summary.txt").read_bytes().decode("utf-8").splitlines(keepends=True)
    errors = 0
    for i, (source, computed) in enumerate(itertools.zip_longest(actual, expected), 1):
        if source != computed:
            print(f"Line {i}: file {source!r}, rebuilt {computed!r}")
            errors += 1
    print(f"Checked {len(actual)}/{len(actual)} lines (100%), 0 skipped, {errors} mismatches")
    if errors:
        raise SystemExit(1)

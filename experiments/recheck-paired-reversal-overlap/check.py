"""Cross-check with rational links, scalar medians, tick sets and decimal losses."""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal, getcontext
from fractions import Fraction
from hashlib import sha256
from json import loads
from math import floor, isclose, isfinite
from pathlib import Path
from runpy import run_path
from statistics import mean, median
from subprocess import check_output
from sys import argv, executable

getcontext().prec = 40
HERE = Path(__file__).resolve().parent
GROUPS = (("078a", "078c", "-2466.838"), ("090a", "090b", "-1449.715"),
          ("091a", "091b", "-2000.202"))
DATES = ("078", "090", "091")
WINDOW = {"078a": (0, 355380), "078c": (0, 361430), "090a": (0, 368510),
          "090b": (0, 324230), "091a": (0, 315040), "091b": (53730, 295000)}
CUT = {"078c": 163460, "091a": 64320}
MASKS = (set(range(-99, 51)), set(range(-99, 1)), set(range(1, 51)),
         set(range(-99, -89)) | set(range(-59, -39)) | set(range(-9, 11)) | set(range(41, 51)))


def read(table, directory):
    manifests = {parts[1].strip(): parts[2].strip()
                 for line in (HERE / "plan.md").read_text(encoding="utf-8").splitlines()
                 if (parts := line.split("|"))[0] == "" and len(parts) == 4}
    assert sha256(table.read_bytes()).hexdigest() == manifests["retagged table"]
    reader = run_path(str(HERE.parents[1] / "tools" / "s06.py"))["loadmat"]
    pressure = {}
    for tag in WINDOW:
        name = f"sw15_{tag}prh10.mat"
        path = directory / name
        assert sha256(path.read_bytes()).hexdigest() == manifests[name]
        data = reader(path, repair=("faults", "end"), squeeze_me=True, variable_names=["p", "fs"])
        assert data["fs"] == 10
        pressure[tag] = data["p"].tolist()
    labels = defaultdict(list)
    with table.open(newline="", encoding="utf-8") as source:
        for i, row in enumerate(DictReader(source), start=2):
            tag = row["Tag"][2:]
            n = int(row["nClicks"])
            if tag in WINDOW and 3 <= n <= 41:
                gaps = tuple(Fraction(row[f"ICI{k}"]) for k in range(1, n))
                if min(gaps) <= 0:
                    continue
                start = Fraction(row["TsTo"])
                role = {("1.0", "1"): "A"}.get((row["Focal"], row["Whale"]), "?")
                if row["Focal"] == "0.0" and row["Whale"] and row["Whale"] != "1":
                    role = "B"
                labels[tag].append((i, start, start + sum(gaps), gaps, role))
    return pressure, labels


def reconstruct(pressure, labels):
    by_tag = defaultdict(list)
    attrition = {}
    for x, y, lag in GROUPS:
        delta = Fraction(lag)
        edges, rejected = [], set()
        for ix, mx in enumerate(labels[x]):
            for iy, my in enumerate(labels[y]):
                if len(mx[3]) != len(my[3]):
                    continue
                if max(abs(i - j) for i, j in zip(mx[3], my[3])) > Fraction("0.002000000001"):
                    continue
                if mx[4] == my[4] == "A":
                    rejected |= {(x, ix), (y, iy)}
                if all(abs(my[p] - mx[p] - delta) <= Fraction(1, 2) for p in (1, 2)):
                    edges.append((ix, iy))
        nx = Counter(i for i, _ in edges)
        ny = Counter(i for _, i in edges)
        counted = Counter(edges=len(edges))
        two_credits = all("A" in {mark[4] for mark in labels[tag]} for tag in (x, y))
        for ix, iy in edges:
            mx, my = labels[x][ix], labels[y][iy]
            if nx[ix] != 1 or ny[iy] != 1:
                counted["ambiguous"] += 1
                continue
            if not two_credits or sorted((mx[4], my[4])) != ["A", "B"]:
                counted["roles"] += 1
                continue
            if {(x, ix), (y, iy)} & rejected:
                counted["disputed"] += 1
                continue
            if len(mx[3]) != 4:
                counted["other_clicks"] += 1
                continue
            tag, a, b = (y, mx, my) if my[4] == "B" else (x, my, mx)
            flag = b[3][3] > b[3][2]
            if flag != (a[3][3] > a[3][2]):
                counted["flag_disagreement"] += 1
                continue
            t = floor((b[2] + 1) * 10)
            depth = pressure[tag]
            lo, hi = WINDOW[tag]

            def movement(tick):
                start, end = tick - 49, tick + 1
                if not (lo <= start and end <= min(hi, len(depth))):
                    return None
                if start <= CUT.get(tag, -1) < end:
                    return None
                values = depth[start:end]
                if all(map(isfinite, values)):
                    return median(values[-10:]) - median(values[:10])
                return None

            w, previous, current, follow = (movement(t + offset) for offset in (-100, -50, 0, 50))
            if None in (w, previous, current):
                counted["history"] += 1
            elif 0 in (previous, current):
                counted["zero_history"] += 1
            elif follow is None:
                counted["followup"] += 1
            else:
                high = abs(current) < .5 or previous * current < 0
                event = current * follow < 0
                by_tag[tag].append((b[1], b[0], t, flag, high, event))
        attrition[x[:3]] = dict(counted)
    return by_tag, attrition


def shifted(groups, k, separate):
    for tag, cases in groups.items():
        for i, row in enumerate(cases):
            previous = i - k
            donor = cases[previous % len(cases)]
            offset = donor[2] - row[2]
            overlap = tuple(len(mask.intersection({t + offset for t in mask})) for mask in MASKS)
            if not separate or overlap[0] == 0:
                yield tag, row, donor, overlap


def estimate(cases, tag, row, donor):
    d = tag[:3]
    training = [(r, s) for t, r, s, _ in cases if t[:3] != d]
    if not training:
        return None
    restricted = [(r, s) for r, s in training if r[4] == row[4]]

    def rate(events, n):
        return (Decimal(sum(events)) + Decimal(".5")) / (n + 1)

    p = rate((r[-1] for r, _ in restricted), len(restricted))
    pooled = rate((r[-1] for r, _ in training), len(training))
    a = [r for r, _ in restricted if r[3] == row[3]]
    b = [r for r, s in restricted if s[3] == donor[3]]
    q = (sum(r[-1] for r in a) + 10 * p) / (len(a) + 10)
    rotated = (sum(r[-1] for r in b) + 10 * p) / (len(b) + 10)
    return tuple((val - int(row[-1])) ** 2 for val in (p, q, pooled, rotated))


def compare(a, b):
    assert len(a) == len(b) and all(isclose(float(x), float(y), abs_tol=1e-12, rel_tol=0)
                                    for x, y in zip(a, b)), (a, b)


def check(table, data):
    reported = loads(check_output([executable, "-I", str(HERE / "score.py"), str(table), str(data)]))
    groups, attrition = reconstruct(*read(table, data))
    assert attrition == reported["exclusions"]
    for cases in groups.values():
        cases.sort()
    original = list(shifted(groups, 1, False))
    by_day, subsets, composition, span_groups = defaultdict(list), defaultdict(list), defaultdict(Counter), Counter()
    for tag, row, donor, spans in original:
        d = tag[:3]
        shared = "shared" if spans[0] else "disjoint"
        errors = estimate(original, tag, row, donor)
        by_day[d].append(errors)
        subsets[shared, d].append(errors)
        same = row == donor
        composition[shared][str((tag, row[3], donor[3], row[-1], same))] += 1
        span_groups[str((d, row[-1], donor[:2] > row[:2], same, *(i > 0 for i in spans)))] += 1
    assert span_groups == reported["overlap_counts"]
    for label in ("shared", "disjoint"):
        assert composition[label] == reported["overlap_groups"][label]["composition"]
    for d, rows in by_day.items():
        compare([mean(c) for c in zip(*rows)], reported["parent_dates"][d])
    for (label, d), rows in subsets.items():
        compare([mean(c) for c in zip(*rows)], reported["overlap_groups"][label]["scores"][d])

    supported = []
    for k in range(1, max(map(len, groups.values()))):
        cases = list(shifted(groups, k, True))
        record = reported["rotations"][str(k)]
        per_date = {}
        day_scores = []
        for d in DATES:
            subset = [(t, r, s) for t, r, s, _ in cases if t.startswith(d)]
            per_date[d] = [len(subset), sum(r[3] for _, r, _ in subset),
                           sum(s[3] for _, _, s in subset), sum(r[-1] for _, r, _ in subset)]
            values = [loss for t, r, s in subset if (loss := estimate(cases, t, r, s)) is not None]
            if values:
                score = [mean(c) for c in zip(*values)]
                compare(score, record["scores"][d])
                day_scores.append(score[1] - score[3])
            else:
                assert d not in record["scores"]
        assert per_date == record["coverage"]
        n, t, s, _ = [sum(col) for col in zip(*per_date.values())]
        valid = (len(day_scores) == 3 and min(t, s, n - t, n - s) >= 20 and
                 all(0 < t < size and 0 < s < size for size, t, s, _ in per_date.values()))
        assert valid == record["supported"]
        if valid:
            supported.append(mean(day_scores))
    summary = reported["rotation_summary"]
    assert len(supported) == summary["n"]
    assert (sum(v > 0 for v in supported), sum(v == 0 for v in supported), sum(v < 0 for v in supported)) == (
        summary["positive"], summary["tied"], summary["negative"])
    if supported:
        compare((min(supported), median(supported), max(supported)), summary["range_gains"])
    print(f"Independent raw replay agrees on {len(original)} rows and every rotation; {len(supported)} supported.")


if __name__ == "__main__":
    if len(argv) != 3:
        raise SystemExit(f"Usage: {argv[0]} RETAG_CSV S06_DIR")
    check(Path(argv[1]), Path(argv[2]))

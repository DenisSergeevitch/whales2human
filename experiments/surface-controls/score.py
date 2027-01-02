"""Run from this directory. No audio, downloads, fitting or random seeds."""
import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path


@dataclass(frozen=True)
class Moment:
    age: int | None
    log_rate: float
    count: int


def rows(folder, name):
    with (folder / (name + ".csv")).open() as f:
        yield from (r for r in csv.DictReader(f) if not r.get("turned"))


def windows(name, path):
    folder = Path("..") / path
    times, ups, ages = defaultdict(list), defaultdict(list), {}
    for r in rows(folder, "departures"):
        times[r["call"]].append(float(r["s_after_call"]))
    if name == "Gulf":
        for r in rows(folder, "arrivals"):
            ups[r["call"]].append(int(r["s_after_call"]))
    if name == "Pacific":
        for r in rows(folder, "since"):
            key = r["call"], int(r["moment"])
            assert key not in ages
            ages[key] = r["s_since_up"]

    table = defaultdict(dict)
    for r in rows(folder, "moments" if name == "Both" else "after"):
        group = table[r["call"]]
        m = int(r["moment"])
        assert m not in group
        group[m] = r
    panel = {}
    for c, group in table.items():
        assert sorted(group) == list(range(-2160, 3061, 180))
        if group[0]["whole"] != "1":
            continue
        key = group[0]["deployment"], group[0]["encounter"]
        assert key not in panel
        result = panel[key] = {}
        for m, r in sorted(group.items()):
            assert (r["deployment"], r["encounter"]) == key
            if r["whole"] != "1":
                continue
            if name == "Gulf":
                age = min((m - u for u in ups[c] if u <= m - 30), default=None)
            else:
                value = ages[c, m] if name == "Pacific" else r["s_since_up"]
                age = int(value) if value else None
            assert age is None or age >= 30
            count = sum(m + 360 < t <= m + 720 for t in times[c])
            quarter = sum(m < t <= m + 900 for t in times[c])
            assert quarter == int(r["leave_0_15" if name == "Both" else "leave"]), (c, m)
            if name == "Both":
                assert count == int(r["leave_6_12"])
            rate = -8.40 + 1.63 * math.log1p(int(r["pieces"])) + 1.02 * float(r["rising"])
            result[m] = Moment(age, rate, count)
    print(f"\n{name}: {len(table)} anchors, {len(table)-len(panel)} incomplete at zero,"
          f" {len(panel)} retained, {len(set(d for d, e in panel))} deployments,"
          f" {sum(map(len, panel.values()))} whole moments")
    for known in (True, False):
        group = [r[0] for r in panel.values() if (r[0].age is not None) == known]
        print("measured" if known else "missing", len(group), "targets,",
              sum(r.count for r in group), "starts in", sum(r.count > 0 for r in group), "encounters")
    return panel


def match(a, b, tol):
    if a is None or b is None:
        return a is b
    return abs(a - b) <= tol


def select(panel, when=lambda m: True, tol=None, known=None, activity=False):
    for (dep, enc), row in panel.items():
        zero = row[0]
        if known is not None and (zero.age is not None) != known:
            continue
        other = {m: q.count for m, q in row.items()
                 if m and when(m)
                 and (tol is None or match(zero.age, q.age, tol))
                 and (not activity or abs(zero.log_rate - q.log_rate) <= math.log(1.5))}
        if other:
            yield dep, enc, zero.count, other


def exact(groups):
    ways = {0: 1}
    mean = Fraction()
    for vals in groups:
        mean += Fraction(sum(vals), len(vals))
        nxt = Counter()
        for v, count in Counter(vals).items():
            for n, weight in ways.items():
                nxt[n + v] += weight * count
        ways = nxt
    obs = sum(g[0] for g in groups)
    return obs, mean, Fraction(sum(w for n, w in ways.items() if n >= obs), sum(ways.values()))


def report(label, chosen, binary=False, detail=False):
    groups, excess = [], defaultdict(Fraction)
    lines = []
    for dep, enc, value, other in chosen:
        g = [value, *other.values()]
        if binary:
            g = [int(x > 0) for x in g]
        groups.append(g)
        excess[dep] += g[0] - Fraction(sum(g[1:]), len(g)-1)
        lines.append(f"{dep}/{enc} {value} vs " + " ".join(f"{m}={x}" for m, x in other.items()))
    if not groups:
        print(f"{label:<19}  0   abstain")
        return
    obs, mean, tail = exact(groups)
    n = len(groups)
    alts = sum(map(len, groups)) - n
    var = sum(len(set(g)) > 1 for g in groups)
    ref = obs - sum(excess.values())
    print(f"{label:<19}{n:3} {alts:5} {obs:4} {var:4} {float(ref):8.3f} {float(mean):8.3f} {float(tail):10.7f}")
    if detail:
        print("  exact upper tail", tail)
        if len(excess) > 1:
            left = [float(sum(excess.values()) - x) for x in excess.values()]
            print(f"  omit one of {len(left)} deployments, excess range {min(left):.4f} to {max(left):.4f}")
        else:
            print("  single deployment, no deletion possible")
        for line in sorted(lines):
            print(" ", line)


def early(m):
    return m <= -960


def audit(panel):
    pairs = [(m, row[0].age, q.age) for row in panel.values() for m, q in row.items()
             if m and match(row[0].age, q.age, 180)]
    print("age alternatives, adjacent, same measured center:", len(pairs),
          sum(abs(m) == 180 for m, a, b in pairs),
          sum(a is not None and -a == m - b for m, a, b in pairs))
    print("comparison           N   alt  obs  var  altMean drawMean       tail")
    report("all", select(panel))
    report("pre", select(panel, lambda m: m <= -720))
    report("age", select(panel, tol=180))
    report("age disjoint", select(panel, lambda m: abs(m) >= 360, 180))
    report("age pre", select(panel, lambda m: m <= -720, 180))
    report("age early", select(panel, early, 180))
    report("missing", select(panel, early, 180, False))
    report("missing activity", select(panel, early, 180, False, True))
    report("measured 120", select(panel, early, 120, True))
    report("measured 300", select(panel, early, 300, True))
    report("measured activity", select(panel, early, 180, True, True))
    report("measured binary", select(panel, early, 180, True), binary=True)
    report("measured main", select(panel, early, 180, True), detail=True)


if __name__ == "__main__":
    for line in Path("input.sha256").read_text().splitlines():
        digest, filename = line.split()
        assert hashlib.sha256(Path(filename).read_bytes()).hexdigest() == digest, filename
    seen = set()
    for name, path in [("Gulf", "gulf-mended/after-a-call"), ("Pacific", "deep-callers/mended"),
                       ("Both", "postcoda-departures")]:
        data = windows(name, path)
        deployments = {d for d, e in data}
        assert not seen.intersection(deployments)
        seen.update(deployments)
        audit(data)

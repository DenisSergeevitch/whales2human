"""T-156. Can changing the amount of shrinkage rescue the warning?
Run with the pinned S01 dialogue CSV. Optional second argument is the checkout root.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean, median
import runpy
import sys


def issue(cases, reference=None):
    """Refit #156 on each test case's fifteen other-date peers."""
    pool = cases if reference is None else reference
    output = {}
    groups = defaultdict(list)
    for q in cases:
        weights = (1500, 600, 600, 600, 15, 6, 10000000)
        def distance(r):
            return sum(abs(x-y)*k for x,y,k in zip(q.features(),r.features(),weights)), r.b.row
        peers = sorted((r for r in pool if r.day != q.day), key=distance)[:15]
        assert len(peers) == 15
        centre = median(r.a.gaps[1] for r in peers)
        band = median(abs(r.a.gaps[1]-centre) for r in peers)
        target = median(r.b.gaps[1] for r in peers)
        def flag(r):
            return int(abs(r.a.gaps[1]-centre) > band)
        def miss(r):
            return int(abs(r.b.gaps[1]-target) > 30000)
        p = F(sum(map(miss, peers)), 15)
        z, y = flag(q), miss(q)
        risks = []
        for k in (0, 1):
            cell = [r for r in peers if flag(r) == k]
            count, hits = len(cell), sum(map(miss, cell))
            risks.append((hits+5*p)/(count+5))
            if k == z:
                n = count
                d = F(hits, n)-p if n else F(0)
        row = dict(day=q.day, z=z, n=n, d=d, y=y, p=p, losses=[(u-y)**2 for u in risks])
        output[q.b.row] = row
        groups[q.b.rec, q.a.role, q.b.role].append(row)
    for group in groups.values():
        for r in group:
            r["real"] = r["losses"][r["z"]]
            r["shift"] = mean([r["losses"][s["z"]] for s in group if s is not r] or [r["real"]])
    assert len(output) == len(cases)
    return output


def bound(rows, keys):
    """Maximize a separate concave quadratic for every group, including endpoints."""
    dates = Counter(r["day"] for r in rows)
    coefficients = defaultdict(lambda: [F(0), F(0)])
    for r in rows:
        k = tuple(r[name] for name in keys)
        weight = F(1, len(dates)*dates[r["day"]])
        coefficients[k][0] += weight*r["d"]*(r["y"]-r["p"])
        coefficients[k][1] += weight*r["d"]**2
    gain = F(0)
    for b, c in coefficients.values():
        w = min(F(1), max(F(0), b/c)) if c else F(0)
        gain += 2*b*w-c*w*w
    return gain


def report(label, rows):
    groups = defaultdict(list)
    for r in rows:
        base = (r["p"]-r["y"])**2
        raw = (r["p"]+r["d"]-r["y"])**2
        groups[r["day"]].append((base, r["real"], r["shift"], raw))
    daily = [list(map(mean, zip(*g))) for g in groups.values()]
    losses = list(map(mean, zip(*daily)))
    wins = sum(a>b for a,b,*_ in daily)
    numbers = losses+[losses[0]-losses[1], bound(rows, ("z", "n"))]
    print(label, len(rows), sum(r["y"] for r in rows), wins,
          *("%.9f" % v for v in numbers))


def later(helper, data, reference, constant, alternate):
    # The original reader prints a hard-coded "seven tags" message.
    # Here the six-date reading keeps its exact rounding and eligibility.
    from contextlib import redirect_stdout
    from io import StringIO
    suffix = "a" if alternate else "b"
    tags = {f"sw{k}{s}": d for k, s, d in [
        ("091", suffix, "2015-04-01"), ("097", "a", "2015-04-07"),
        ("100", suffix, "2015-04-10"), ("115", "b", "2016-04-24"),
        ("133", suffix, "2016-05-12"), ("134", "a", "2016-05-13")]}
    print("alternate" if alternate else "later", sorted(tags))
    helper["DAYS"].update(tags)
    for tag in list(helper["DAYS"]):
        if tag not in tags and helper["DAYS"][tag] >= "2015-04-01":
            del helper["DAYS"][tag]
    # Keep earlier dates defined for case.day, but never as test rows.
    with redirect_stdout(StringIO()):
        recs = helper["read"](data)
    subset = {k: v for k, v in recs.items() if k[:6] in tags}
    print("selected rows, REC, clicks", sum(map(len, subset.values())), len(subset),
          sum(1+len(c.gaps) for v in subset.values() for c in v))
    tests = helper["opportunities"](subset)
    assert all(q.day > r.day for q in tests for r in reference)
    result = issue(tests, reference)
    rows = list(result.values())
    if not rows:
        print("no later cases")
        return
    report("whole", rows)
    dates = sorted({r["day"] for r in rows})
    rates = []
    for d in dates:
        group = [r for r in rows if r["day"] == d]
        report(d, group)
        rates.append(mean((r["y"]-constant)**2 for r in group))
        if len(dates) > 1:
            report("omit-"+d, [r for r in rows if r["day"] != d])
    print("constant, Brier", constant, float(mean(rates)))
    print("absent dates", sorted(set(tags.values())-set(dates)))
    print("miss rows", [i for i, r in result.items() if r["y"]])
    groups = defaultdict(list)
    for q in tests:
        groups[q.b.rec, q.a.role, q.b.role].append(result[q.b.row]["z"])
    print("groups and cases in mixed groups", len(groups),
          sum(len(z) for z in groups.values() if len(set(z)) == 2))
    print("with hindsight by date", float(bound(rows, ("day", "z", "n"))))
    for line, r in result.items():
        if r["real"] > (r["y"]-r["p"])**2:
            print("worse at row", line, "event, base, warning",
                  r["y"], r["p"], r["p"] + r["d"]*F(r["n"], r["n"]+5))
            break
    if len(dates) < 4 or len({r["y"] for r in rows}) < 2:
        print("insufficient support")


def main(data, root):
    source = root/"experiments"/"third_click.py"
    if sha256(source.read_bytes()).hexdigest() != "5c79b0ff88474fdea353650484e468c001230f153dc04029af4e3641ea5256cd":
        raise ValueError("Expected the #156 version of the #88 helper")
    helper = runpy.run_path(str(source))
    cases = helper["opportunities"](helper["read"](data))
    original = issue(cases)
    assert len(original) == 509 and sum(r["y"] for r in original.values()) == 159
    rows = list(original.values())
    print("sample n misses winning_dates baseline warning rotated raw gain upper_bound")
    report("all", rows)
    for day in sorted({q.day for q in cases}):
        report(day, [r for r in rows if r["day"] == day])
    print("development miss rows", [i for i, r in original.items() if r["y"]])
    print("exact ceiling", bound(rows, ("z", "n")))
    print("with hindsight by date", float(bound(rows, ("day", "z", "n"))))
    for day in sorted({q.day for q in cases}):
        kept = [q for q in cases if q.day != day]
        revised = issue(kept)
        report("fixed-"+day, [original[i] for i in revised])
        report("refit-"+day, list(revised.values()))
        flips = Counter((original[i]["y"], r["y"]) for i, r in revised.items())
        print("new misses, lost misses, flag changes", flips[0,1], flips[1,0],
              sum(original[i]["z"] != r["z"] for i, r in revised.items()))
    # Post hoc. Two earlier dates share the same wearer name in S82R.
    kept = [q for q in cases if q.b.rec[:6] not in ("sw078a", "sw085a")]
    report("omit both repeated-tag dates, refit", list(issue(kept).values()))
    for alt in (False, True):
        later(helper, data, cases, F(159, 509), alt)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).resolve().parents[1])

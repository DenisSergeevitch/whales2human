"""Independent table check, adapting the T-3008 checker to within-unit contrasts."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, groupby
from math import comb
from pathlib import Path
import csv
import sys

EXP = Path("experiments").resolve()
for script, pin in [
    ("lead_placebo.py", "a15873890d4d11588d5b2f38499c1ccecc32c08920fcf6fd76f5e1b656cb533c"),
    ("lead_placebo_may.py", "cd6cf16cc94828861b08ef7ad83262b9a848a5bdcc0ba7dc2073e9fca93608b8")
]:
    assert sha256((EXP/script).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == pin
sys.path.insert(0, str(EXP))
import lead_placebo as L
import lead_placebo_may as M


def sources(root, may):
    if may:
        rows, dates = M.load(root), M.DATES
    else:
        L.U = L.SEC = 10**22
        rows, dates = L.load(root)
    groups, units = defaultdict(list), defaultdict(list)
    for r in rows:
        groups[dates[r.tag], r.n, len(r.clicks)].append(r)
        units[r.unit].append(r)
    for group in groups.values():
        for r, s in combinations(group, 2):
            if r.tag == s.tag or 1 not in (r.focal, s.focal):
                continue
            if all(500 * abs(a-b) <= L.SEC for a, b in zip(r.gaps, s.gaps)):
                r.flag = s.flag = True
    for name in sorted(units):
        events = sorted(units[name], key=lambda r: (r.start, r.line))
        if any(r.focal == 1 for r in events):
            yield dates[events[0].tag], events, L.SEC


def origins(events, u):
    """Apply archival masks on the prefix through E."""
    ends = Counter(r.end for r in events if r.focal == 1 and r.complete)
    for i, w in enumerate(events):
        if w.focal != 1 or not w.complete or ends[w.end] != 1:
            continue
        e = w.end
        prefix = [r for r in events if r.start <= e]
        if any(r.focal == 1 for r in prefix[i+1:]):
            continue
        if any(r.flag and r.reach >= e-60*u for r in prefix):
            continue
        if any(r.block is not None and r.block <= e <= r.reach+7*u for r in prefix):
            continue
        yield w, prefix


def outcome(w, prefix, events, u):
    """Direct follow-up to the next B or the four-second deadline."""
    e = w.end
    reach = max(r.reach for r in prefix)
    later = events[len(prefix):]
    for r in later:
        if reach >= e+4*u or r.start > reach+30*u:
            break
        reach = max(reach, r.reach)
    limit = min(reach, e+4*u)
    for r in events:
        if r.flag and e < r.start < limit:
            limit = r.start
        if r.block is not None and e < r.block < limit:
            limit = r.block
    next_b = next((r for r in later if r.focal == 1), None)
    if next_b is not None and next_b.start <= limit and not next_b.flag:
        return 1
    return 0 if limit == e+4*u else -1


def deployment_limits(root):
    bounds = EXP/"behaviour-labels/deployments.csv"
    assert sha256(bounds.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == (
        "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    limits, labels = {}, defaultdict(set)
    with bounds.open() as f:
        for r in csv.DictReader(f):
            assert r["tag"] not in limits
            limits[r["tag"]] = int(r["on_whale_s"]), int(r["off_whale_s"])
    with (root/"S19A/dswp-2014-2016-retagged-maor-2025.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Focal"].strip() and float(r["Focal"]) == 1:
                labels[r["Tag"]].add(r["IDN"].strip())
    assert all(len(v) == 1 for v in labels.values())
    return limits, {k: int(next(iter(v))) for k, v in labels.items()}


def collect(root, may):
    inputs = list(sources(root, may))
    if not may:
        limits, ids = deployment_limits(root)
    result, sparse = [], []
    parent, last = Counter(), {}
    for date, rows, u in inputs:
        tag = rows[0].tag
        if not may:
            on, off = limits["sw"+date[-2:]+"_"+tag[2:]]
        for w, prefix in origins(rows, u):
            y = outcome(w, prefix, rows, u)
            parent[y] += 1
            b, e = w.start, w.end
            if not may and (ids[tag] <= 0 or ids[tag] == 9999 or
                            b-7*u < on*u or e+4*u >= off*u):
                continue
            start = reach = None
            for r in prefix:
                if r.start > b:
                    break
                if reach is None or r.start > reach+30*u:
                    start = r.start
                reach = r.reach if reach is None else max(reach, r.reach)
            if start > b-7*u:
                continue
            others = [r for r in prefix if r.focal == 0]
            g = any(b-7*u < r.start <= b-u for r in others)
            x = any(b-u < r.start <= b and any(b <= t <= e for t in r.clicks) for r in others)
            row = (w.unit, start, g, x, y)
            result.append(row)
            key = w.unit, start
            if key not in last or b-7*u > last[key]:
                sparse.append(row)
                last[key] = e+4*u
    assert [parent[k] for k in (-1, 0, 1)] == ([16, 110, 146] if may else [61, 367, 624])
    return result, sparse


def chances(n0, n1, k):
    """Exact chances negative/zero/positive at fixed counts under exchangeability."""
    n = n0+n1
    masses = [0, 0, 0]
    for j in range(max(0, k-n0), min(k, n1)+1):
        d = j*n-k*n1
        masses[1+(d > 0)-(d < 0)] += comb(n1, j) * comb(n0, k-j)
    assert sum(masses) == comb(n, k)
    return [F(x, sum(masses)) for x in masses]


def rate_delta(block):
    a = [v[-1] for v in block if v[-1] >= 0 and v[-2] == 0]
    b = [v[-1] for v in block if v[-1] >= 0 and v[-2] == 1]
    if not a or not b:
        return None
    d = F(sum(y-x for x in a for y in b), len(a)*len(b))
    return d, F(len(a)*len(b), len(a)+len(b)), chances(len(a), len(b), sum(a)+sum(b))


def range_by_g(block, g):
    """Bounds at full cell sizes if every unknown Y can take either value."""
    a, b = [[v[-1] for v in block if v[2] == g and v[3] == x] for x in (0, 1)]
    return (F(b.count(1), len(b))-F(len(a)-a.count(0), len(a)),
            F(len(b)-b.count(0), len(b))-F(a.count(1), len(a)))


def scores(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r[0]].append(r)
    cells = Counter(r[2:] for r in rows)
    print("classes G X total known hits")
    for g in (0, 1):
        for x in (0, 1):
            n = cells[g, x, 0]+cells[g, x, 1]
            print(g, x, n+cells[g, x, -1], n, cells[g, x, 1])
    total = q = h = F()
    exp = rev = F()
    cases = units = pos = neg = ties = 0
    strong, could = set(), set()
    total_all, sums = F(), [F()]*4
    for name, block in groups.items():
        full = Counter(v[2:4] for v in block)
        known = Counter(v[2:4] for v in block if v[-1] >= 0)
        if len(full) < 4:
            continue
        w = 1/sum(F(1, n) for n in full.values())
        limits = range_by_g(block, 0)+range_by_g(block, 1)
        total_all += w
        sums = [a+w*b for a, b in zip(sums, limits)]
        if min(full.values()) >= 3:
            could.add(name)
        if len(known) < 4:
            continue
        dl, wl, pl = rate_delta([v for v in block if not v[2]])
        dh, wh, ph = rate_delta([v for v in block if v[2]])
        weight = wl*wh/(wl+wh)
        assert weight == 1/sum(F(1, n) for n in known.values())
        total += weight
        q += weight*dl
        h += weight*dh
        exp += pl[0]*ph[2]
        rev += pl[2]*ph[0]
        pos += dl < 0 < dh
        neg += dl > 0 > dh
        cases += sum(v[-1] >= 0 for v in block)
        units += 1
        ties += dl == 0 or dh == 0
        if min(known.values()) >= 3:
            strong.add(name)
        print(name, "known", *(known[g, x] for g in (0, 1) for x in (0, 1)),
              "low high", dl, dh, "bounds", *(f"{float(v):+.6f}" for v in limits))
    print("three per cell known/all", len(strong), len(could))
    print("eligible units, known", units, cases)
    if total:
        print("mean low high difference", *(f"{float(a/total):+.8f}" for a in (q, h, h-q)))
    if total_all:
        a, b, c, d = sums
        print("all bounds low high difference", *(f"{float(v/total_all):+.8f}"
                                                 for v in (a, b, c, d, c-b, d-a)))
    print("ordered reverse tied, ordered/reverse expected by exchange", pos, neg, ties,
          f"{float(exp):.8f}", f"{float(rev):.8f}")
    return strong, could


def recurrence(rows, strong, could):
    full_units, known_units = set(), set()
    runs = clusters = triples = possible = complete = ordered = reverse = 0
    for (name, _), block in groupby(rows, key=lambda r: r[:2]):
        clusters += 1
        spells = []
        for g, part in groupby(block, key=lambda r: r[2]):
            raw = list(part)
            spells.append((g, rate_delta(raw), len({v[3] for v in raw}) == 2))
        runs += len(spells)
        for triple in zip(spells, spells[1:], spells[2:]):
            triples += 1
            if all(ok for _, _, ok in triple):
                possible += 1
                full_units.add(name)
            if all(d for g, d, _ in triple):
                complete += 1
                known_units.add(name)
                print(name, "spell order and differences", *((int(g), str(d[0])) for g, d, _ in triple))
                ordered += all((2*g-1)*d[0] > 0 for g, d, _ in triple)
                reverse += all((2*g-1)*d[0] < 0 for g, d, _ in triple)
    print("clusters runs triples possible complete ordered reverse",
          clusters, runs, triples, possible, complete, ordered, reverse)
    print("units with triple and three per cell known/all",
          len(known_units & strong), len(full_units & could))


if __name__ == "__main__":
    for may in (False, True):
        data, disjoint = collect(Path(sys.argv[1]), may)
        for label, rows in [("main", data), ("disjoint", disjoint)]:
            print("May" if may else "early", label, len(rows))
            recurrence(rows, *scores(rows))

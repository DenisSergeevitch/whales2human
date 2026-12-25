"""#2887. Row-level sensitivity of the T-2357 near-start excess. See plan.md."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate, combinations, product
from math import fsum
from pathlib import Path
import sys

import numpy as np

EXP = Path(__file__).resolve().parents[1]
TAGS = "061b 078a 085a 090a 091a 097a 100b 103a 106a 114b 115b 119a 133a 134a".split()
FILE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
LIMIT = 1.33
NEAR = .150


@dataclass(frozen=True)
class Call:
    tag: str
    rec: str
    line: int
    own: bool
    n: int
    clicks: tuple

    @property
    def t(self):
        return self.clicks[0]

    @property
    def end(self):
        return self.clicks[-1]


def verified(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    return path


def archive(root, rounded=False, review_limit=39):
    records, by_tag = defaultdict(list), defaultdict(list)
    with verified(root / FILE, PIN).open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            t = float(r["TsTo"])
            n = int(float(r["nClicks"]))
            gaps = [float(r[f"ICI{k}"] or 0) for k in range(1, min(n, 41))]
            tag, rec = r["Tag"][2:], r["REC"]
            role = r["Focal"].strip()
            assert not role or float(role) in (0, 1)
            fields = (tag, rec, i, bool(role and float(role)), n)
            records[rec].append(Call(*fields, tuple(accumulate(gaps[:review_limit], initial=t))))
            if tag not in TAGS or not role:
                continue
            times = [t]
            for g in gaps:
                if g <= 0:
                    break
                times.append(times[-1] + g)
            if rounded:
                times = [round(s*1e6)/1e6 for s in times]
            by_tag[tag].append(Call(*fields, tuple(times)))
    return records, by_tag


def may(root):
    import xlrd
    clips = {}
    for line in (EXP / "inputs.sha256").read_text().splitlines():
        if not line.strip():
            continue
        sha, name = line.split()
        if not (name.startswith("S04/") and name.endswith(".xls")):
            continue
        path = verified(root / name, sha)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if (set(sheet.col_values(1)[1:]) - {0, 1}
                or path.stem in ("sw140b_Coda_27", "sw143a_Coda_8")):
            continue
        rows = []
        for j in range(1, sheet.nrows):
            times = tuple(float(x) for x in sheet.row_values(j)[4:] if x != "")
            rows.append(Call(path.stem[2:5], path.stem, j+1, sheet.cell_value(j, 1) == 1,
                             len(times), times))
        clips[path.stem] = rows
    assert len(clips) == 17
    return clips


def broad(records):
    overlapping = []
    for rows in records.values():
        for a, b in combinations(sorted(rows, key=lambda r: (r.t, r.line)), 2):
            if b.t <= a.end:
                overlapping.append((a, b))
    return len(overlapping), [(a, b) for a, b in overlapping if b.t-a.t < NEAR]


def copied(a, b):
    return (a.n == b.n and len(a.clicks) == len(b.clicks) and abs(a.t-b.t) <= 2
            and all(abs((v-u)-(z-y)) <= .010
                    for u, v, y, z in zip(a.clicks, a.clicks[1:], b.clicks, b.clicks[1:])))


def select(streams, shared=True, rhythm=True):
    out = []
    for rows in streams.values():
        wear = [c for c in rows if c.own]
        groups = []
        for c in sorted(rows, key=lambda r: (r.t, r.line)):
            if not c.own:
                others = [w for w in wear if min(c.end, w.end)+.001 >= max(c.t, w.t)]
                if shared and any(abs(x-y) <= .001 for w in others
                                  for x in c.clicks for y in w.clicks):
                    continue
                if rhythm and any(copied(c, w) for w in wear):
                    continue
            if not groups or c.t > groups[-1][1]+30:
                groups.append(([c], c.end))
            else:
                seq, end = groups[-1]
                seq.append(c)
                groups[-1] = (seq, max(end, c.end))
        for seq, end in groups:
            if 2 <= sum(c.own for c in seq) <= len(seq)-2 and end-seq[0].t >= 25:
                out.append((seq, end))
    return out


def ordered(a, b):
    return (a, b) if (a.t, a.line) <= (b.t, b.line) else (b, a)


def witness(a, b, lo=.001, hi=.020, mode="nearest", shift=0.):
    """Move b relative to a. Use the review's directional nearest-mark rule."""
    edges = []
    for j, y in enumerate(b.clicks):
        dist = [abs(x-y-shift) for x in a.clicks]
        if mode == "nearest":
            if lo <= min(dist) < hi:
                return True
            continue
        for i, d in enumerate(dist):
            if lo <= d < hi:
                if mode == "later" and (not i or not j):
                    continue
                if mode == "omit00" and not (i or j):
                    continue
                edges.append((i, j))
    if mode == "two":
        return any(i != k and j != h for (i, j), (k, h) in combinations(edges, 2))
    return bool(edges)


def expected(w, o, start, end):
    """Lebesgue length of allowed shifts for this near pair, including wrap."""
    span = end-start
    left, right = max(start, w.t-NEAR), min(end, w.t+NEAR)
    return fsum(max(0., min(right-o.t+j*span, hi) - max(left-o.t+j*span, lo))
                for j in (-1, 0, 1) for lo, hi in [(-10., -2.), (2., 10.)])/16


@dataclass(frozen=True)
class Row:
    other: Call
    partners: tuple
    e: float

    @property
    def n(self):
        return len(self.partners)


def score(groups):
    rows = []
    for seq, end in groups:
        wear = [c for c in seq if c.own]
        for o in seq:
            if not o.own:
                rows.append(Row(o, tuple(w for w in wear if abs(w.t-o.t) < NEAR),
                                fsum(expected(w, o, seq[0].t, end) for w in wear)))
    return rows


def pairs(rows):
    return [ordered(w, r.other) for r in rows for w in r.partners]


def totals(rows):
    rows = list(rows)
    return sum(r.n for r in rows), fsum(r.e for r in rows)


def summary(rows):
    n, e = totals(rows)
    return f"{n}/{e:.6f}={n/e:.6f}" if e > 0 else "unsupported"


def advantage(r, level):
    return r.n-level*r.e


def allowed(r):
    return not any(witness(*ordered(w, r.other)) for w in r.partners)


def minimum(rows, can_drop=allowed):
    """Fractional optimization. At fixed d, n-d*e separates across rows."""
    free = [r for r in rows if r.n and can_drop(r)]
    n, e = totals(rows)
    if not e or e <= fsum(r.e for r in free):
        raise ValueError("no guaranteed positive denominator")
    level = n/e
    for _ in range(len(free)+2):
        removed = {r for r in free if advantage(r, level) > 0}
        a, b = totals(r for r in rows if r not in removed)
        if abs(a-b*level) < 1e-10:
            return removed, a/b
        level = a/b
    raise ArithmeticError("unsettled minimum")


def crossing(rows, level, free=allowed):
    """Rows needed to cross using only free rows, and with paid releases."""
    n, e = totals(rows)
    margin = n-level*e
    useful = sorted((r for r in rows if r.n and advantage(r, level) > 0),
                    key=lambda r: -advantage(r, level))

    def prefix(pool, debt):
        if debt <= 0:
            return 0
        for i, r in enumerate(pool, 1):
            debt -= advantage(r, level)
            if debt <= 1e-10:
                return i
        return None

    candidates = [r for r in useful if free(r)]
    rest = [r for r in useful if not free(r)]
    extra = prefix(rest, margin - fsum(advantage(r, level) for r in candidates))
    return prefix(candidates, margin), prefix(useful, margin), extra


def report(name, rows, permit=allowed, verbose=False):
    n, e = totals(rows)
    if not e:
        print(name, "unsupported")
        return
    p = pairs(rows)
    chosen, value = minimum(rows, permit)
    left = [r for r in rows if r not in chosen]
    print(name, summary(rows), "baseline-mark", sum(witness(a, b) for a, b in p),
          "removed", len(chosen), "minimum", summary(left),
          "needed free/any/paid", *crossing(rows, LIMIT, permit))
    assert abs(value - totals(left)[0]/totals(left)[1]) < 1e-10
    if verbose:
        print("removed pairs and expected", summary(chosen))
        for level in [1., LIMIT, 1.94]:
            print("threshold", level, "free/any/paid", *crossing(rows, level, permit))
    return chosen


def shift_probabilities(a, b):
    """Partition shifts at every change to overlap, proximity or nearest status."""
    edges = {-.30, -.03, .03, .30, a.t-b.end, a.end-b.t,
             a.t-b.t-NEAR, a.t-b.t+NEAR}
    for x, y in product(a.clicks, b.clicks):
        edges.update(x-y+d for d in (-.020, -.001, .001, .020))
    edges = sorted(q for q in edges if -.30 <= q <= .30)
    numerator, weight = np.zeros(3), np.zeros(3)
    for u, v in zip(edges, edges[1:]):
        s = (u+v)/2
        if abs(s) < .03 or b.t+s > a.end or b.end+s < a.t:
            continue
        free = all(abs(x-y-s) > .001 for x in a.clicks for y in b.clicks)
        count = 1 if abs(b.t+s-a.t) >= NEAR else (3 if free else 2)
        weight[:count] += v-u
        if witness(a, b, shift=s):
            numerator[:count] += v-u
    return np.divide(numerator, weight, out=np.full(3, np.nan), where=weight > 1e-12)


def shift_panel(name, ps, by_tag):
    print(name, "witness observed/shift expectation, ratio and group-resampling interval")
    proba = np.array([shift_probabilities(a, b) for a, b in ps])
    for j, label in enumerate(("overlap", "also-near", "also-no-shared")):
        groups = defaultdict(lambda: np.zeros(2))
        for (a, b), p in zip(ps, proba[:, j]):
            if np.isfinite(p):
                groups[a.tag if by_tag else a.rec] += (int(witness(a, b)), p)
        data = np.array(list(groups.values()))
        seen, exp = data.sum(0)
        ids = np.random.default_rng(2524).integers(0, len(data), (10000, len(data)))
        num, den = data[ids].sum(1).T
        ok = den > 0
        lo, hi = np.quantile(num[ok]/den[ok], [.025, .975])
        print(label, "groups", len(groups), "unsupported", sum(~np.isfinite(proba[:, j])),
              "empty draws", sum(~ok), f"{int(seen)}/{exp:.4f}={seen/exp:.4f}",
              f"[{lo:.4f},{hi:.4f}]")


def merge(streams, rows, remove, wearer_first=False):
    """Use the earlier onset, later end and full union of the two series."""
    degree = Counter(w for r in rows for w in r.partners)
    merged, dropped = {}, set()
    for r in remove:
        if len(r.partners) != 1:
            continue
        w, o = r.partners[0], r.other
        if degree[w] != 1 or (wearer_first and w.t > o.t):
            continue
        dropped.add(o)
        times = tuple(sorted(w.clicks + o.clicks))
        merged[w] = Call(w.tag, w.rec, w.line, True, len(times), times)
    altered = {k: [merged.get(c, c) for c in seq if c not in dropped]
               for k, seq in streams.items()}
    groups = select(altered)
    print("merge", "wearer-first" if wearer_first else "either-first", len(dropped),
          "onsets moved", sum(m.t != w.t for w, m in merged.items()),
          "clusters", len(groups), "rows", sum(len(c) for c, _ in groups), summary(score(groups)))


def curve(rows):
    useful = sorted((r for r in rows if r.n and allowed(r)),
                    key=lambda r: (-round(advantage(r, LIMIT), 10), r.other.line))
    # Every near edge in this sample is one-to-one. Lowest expectation first
    # then solves every fixed budget, including where there are ties.
    assert all(r.n == 1 for r in useful)
    print("drop budget, retained observed/expected, last removed line")
    for k in [0, 10, 25, 26, 52, 54, 55, 56, 60, len(useful)]:
        if k <= len(useful):
            gone = set(useful[:k])
            print(k, summary([r for r in rows if r not in gone]), useful[k-1].other.line if k else "-")
    print("one removal order, CSV lines", *(r.other.line for r in useful))
    for k in [1, 2, 5, 10]:
        paid = sorted((r for r in rows if r.n and not allowed(r)),
                      key=lambda r: -advantage(r, LIMIT))[:k]
        gone = set(useful + paid)
        print("release", k, summary([r for r in rows if r not in gone]))


def review_budget(rows, two, labels):
    """Original protections may fail. Further verifications count as certain."""
    free = sorted([r for r in rows if r.n and allowed(r) and r not in two],
                  key=lambda r: (round(r.e, 10), r.other.line))
    fixed = [r for r in rows if r.n and r not in free]
    for level in [1.33, 1.35, 1.36, 1.50]:
        price = lambda r: advantage(r, level)
        assert all(price(r) > 0 for r in free + fixed)
        weakest = sorted(fixed, key=price, reverse=True)
        for errors in [0, 1, 2, 5]:
            adverse = set(free+weakest[:errors])
            start = fsum(price(r) for r in rows if r not in adverse)
            need = []
            for order in [free, free[::-1]]:
                need.append(next(i for i, z in enumerate(accumulate(
                    map(price, order), initial=start)) if z > 1e-10))
            print("level", level, "failures", errors, "targeted / any", *need)
    print("audit: tag wearer_line other_line mark stereo shift_mass review_priority")
    for r in sorted(free + fixed, key=lambda z: z.other.line):
        w, = r.partners
        print(r.other.tag, w.line, r.other.line, int(not allowed(r)),
              labels.get(r, "unavailable"), f"{r.e:.10f}",
              free.index(r)+1 if r in free else "-")


def donor_capacity(graph):
    """Maximum bipartite matching via augmenting paths."""
    owner = {}

    def add(row, seen):
        for c in graph[row]:
            if c in seen:
                continue
            seen.add(c)
            if c not in owner or add(owner[c], seen):
                owner[c] = row
                return True
        return False

    for row in graph:
        add(row, set())
    return len(owner)


def match_shape(records, streams, chosen, rows, may_rows):
    """An illustration of support, not an estimator for a real cut rate."""
    from statistics import median
    from math import log

    lone = defaultdict(list)
    for seq in records.values():
        for a in seq:
            if (a.tag in TAGS and a.n == len(a.clicks)
                    and not any(b != a and min(a.end, b.end) >= max(a.t, b.t) for b in seq)):
                lone[a.n].append(a)

    def rough(q):
        g = [y-x for x, y in zip(q, q[1:])][1:]
        return median(abs(log(a/b)) for a, b in zip(g, g[1:]))

    def match(template, length, c):
        if not length/1.5 <= c.end-c.t <= length*1.5:
            return False
        if any(b <= a for a, b in zip(c.clicks, c.clicks[1:])):
            return False
        w, o = [tuple(t for t, role in zip(c.clicks, template) if role == k)
                for k in (1, 0)]
        if abs(w[0]-o[0]) >= NEAR or any(abs(t-s) <= .001 for t in w for s in o):
            return False
        a = Call(c.tag, c.rec, 1, True, len(w), w)
        b = Call(c.tag, c.rec, 2, False, len(o), o)
        return not copied(a, b) and not witness(*ordered(a, b))

    conflicts = 0
    choices = sorted(chosen, key=lambda r: r.other.line)
    for r in choices:
        w, = r.partners
        conflicts += any(z.own and z != w and max(z.t, min(w.t, r.other.t))
                         <= min(z.end, max(w.end, r.other.end)) for z in streams[w.tag])
    print("merged spans overlapping another wearer row", conflicts)
    for same in [True, False]:
        matched, donors, unavailable = [], set(), 0
        for r in choices:
            w, = r.partners
            q, side = zip(*sorted([(t, 1) for t in w.clicks]+[(t, 0) for t in r.other.clicks]))
            if len(q) < 4 or len(q) != w.n+r.other.n or min(np.diff(q)) <= 0:
                unavailable += 1
                continue
            ok = [c for c in lone[len(q)] if (c.tag == w.tag) == same
                  and match(side, q[-1]-q[0], c)]
            if ok:
                donors.update(ok)
                matched.append((rough(q), median(rough(c.clicks) for c in ok)))
        print("shape", "same tag" if same else "other dates", "incomplete", unavailable,
              "matched", len(matched), "donors", len(donors),
              "rougher", sum(a > b for a, b in matched),
              "medians", *(f"{median(x):.5f}" for x in zip(*matched)))


    # Does a count-specific maximum sometimes reject ordinary isolated strings?
    sizes = {r.other.n+r.partners[0].n for r in choices}
    for short in (False, True):
        maps = []
        for n in sorted(sizes):
            ok = [c for c in lone[n] if min(np.diff(c.clicks)) > 0]
            for c in ok:
                if short and c.clicks[1]-c.t >= NEAR:
                    continue
                others = [d for d in ok if d.tag != c.tag]
                maps.append(None if not others else
                            rough(c.clicks) > max(rough(d.clicks) for d in others))
        print("isolated above other-date maximum, early only", short, "total", len(maps),
              "unsupported", maps.count(None), "outside", maps.count(True))
    for label, target in [("S19A", rows), ("May", may_rows)]:
        free = minimum(target)[0]
        for relax in range(3):
            outside, support, donors, sites, interior = set(), 0, set(), set(), []
            graph = {}
            for r in free:
                w, = r.partners
                q, side = zip(*sorted([(t, 1) for t in w.clicks]+[(t, 0) for t in r.other.clicks]))
                if len(q) != w.n+r.other.n or min(np.diff(q)) <= 0:
                    continue
                length = q[-1]-q[0]
                controls = [a for a in lone[len(q)] if a.tag != w.tag
                            and min(np.diff(a.clicks)) > 0
                            and (relax >= 2 or length/1.5 <= a.end-a.t <= length*1.5)
                            and (relax >= 1 or match(side, length, a))]
                if controls:
                    graph[r] = controls
                    support += 1
                    donors.update(controls)
                    sites.add(w.tag)
                    if rough(q) > max(rough(c.clicks) for c in controls):
                        outside.add(r)
                if min(len(w.clicks), len(r.other.clicks)) >= 4:
                    interior.append(rough(q) > max(rough(w.clicks), rough(r.other.clicks)))
            if label == "S19A" and relax == 0:
                print("strict match counts by target tag",
                      sorted(Counter(r.other.tag for r in graph).items()))
                print("strict match other lines", sorted(r.other.line for r in graph))
                reduced = {r: [c for c in v if c.tag != "061b"]
                           for r, v in graph.items() if r.other.tag != "061b"}
                print("exclude 061b on both sides, supported and disjoint",
                      sum(bool(v) for v in reduced.values()), donor_capacity(reduced))
            print("maximum disjoint matches", donor_capacity(graph),
                  "one control", sum(len(v) == 1 for v in graph.values()),
                  "largest reuse", max(Counter(c for v in graph.values() for c in v).values(), default=0))
            print(label, "relaxation", relax, "support", support, "tags", len(sites),
                  "donors", len(donors), "above largest", len(outside),
                  "rougher than both parts", sum(interior), "of", len(interior))
            # Allow every unmatched row. The paid rows here are only the
            # above-range cases. Original witnesses stay ineligible throughout.
            possible = sorted((r for r in free if r not in outside),
                              key=lambda r: -advantage(r, LIMIT))
            debt = fsum(advantage(r, LIMIT) for r in target if r not in possible)
            cost = 0
            for r in sorted(outside, key=lambda r: -advantage(r, LIMIT)):
                if debt <= 0:
                    break
                debt -= advantage(r, LIMIT)
                cost += 1
            print("required outside", cost if debt <= 0 else "unattainable",
                  "delete all inside and unmatched", summary([r for r in target if r not in possible]))


def protect(rows, blocked=frozenset()):
    """Print receipt for fixed-clock independent review. Use row order to break ties."""
    candidates = sorted([r for r in rows if r.n and allowed(r) and r not in blocked],
                        key=lambda r: (round(r.e, 10), r.other.line))
    assert all(r.n == 1 and advantage(r, LIMIT) > 0 for r in candidates)
    for label, seq in [("targeted", candidates), ("any", candidates[::-1])]:
        for k in range(len(seq)+1):
            removed = set(seq[k:])
            left = [r for r in rows if r not in removed]
            a, b = totals(left)
            if a > LIMIT*b:
                print("new checks", label, k, summary(left))
                if label == "targeted":
                    print("one set of pairs to check (wearer,other) by S19A line")
                    for r in seq[:k]:
                        print(r.other.tag, r.partners[0].line, r.other.line, f"{r.e:.6f}")
                break


def stereo(root, rows):
    import importlib.util
    f = EXP / "stereo_caller_label.py"
    assert sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == (
        "6a23ae40261df1416f4505115b59b20ef56d7f2b719966d8f25501ace8d8d95e")
    spec = importlib.util.spec_from_file_location("stereo", f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.verify(root)
    codas = mod.load_rows(root / FILE)
    mod.measure(codas, root / "S07", Counter())
    lookup = {q["line"]: q for q in codas if q["line"] in mod.STEREO_LINES}
    status = Counter()
    two, labels = set(), {}
    for r in rows:
        for w in r.partners:
            a, b = ordered(w, r.other)
            if a.line in lookup and b.line in lookup:
                label = mod.pair_class(lookup[a.line], lookup[b.line])
                labels[r] = label
                status[label, witness(a, b)] += 1
                if label == "two":
                    two.add(r)
                print("stereo", a.line, b.line, label, int(witness(a, b)))
    print("direction, mark", sorted(status.items()))
    report("protect two directions too", rows, lambda r: allowed(r) and r not in two)
    protect(rows, two)
    review_budget(rows, two, labels)


def controls():
    a = Call("T", "r", 1, True, 2, (0., .25))
    b = Call("T", "r", 2, False, 2, (0., .25))
    c = Call("T", "r", 3, False, 2, (.01, .26))
    assert not witness(a, b) and witness(a, c) and witness(a, c, mode="two")
    assert abs(expected(a, b, 0., 30.)) < 1e-12
    assert abs(expected(a, Call("T", "r", 4, False, 1, (5.,)), 0., 30.)-.15/16) < 1e-12
    assert np.allclose(shift_probabilities(a, b), [.038/.44, 0, 0])
    pool = [Row(a, (), 4.), Row(b, (a,), .02), Row(c, (a,), 3.), Row(c, (a, a), 1.)]
    for n in range(1, 5):
        x = pool + [Row(Call("T", "r", j+5, False, 1, (j+1.,)), (a,), j/3) for j in range(n)]
        remove, low = minimum(x, lambda r: r != pool[3])
        brute = []
        for keep in product([0, 1], repeat=len(x)-1):
            if not keep[2]:
                continue
            y, e = totals([x[0]]+[r for r, f in zip(x[1:], keep) if f])
            brute.append(y/e)
        assert abs(min(brute)-low) < 1e-12
    print("synthetic boundary and optimization checks passed")


def main(root):
    controls()
    records, streams = archive(root)
    overlaps, wide = broad(records)
    nmark = sum(witness(*p) for p in wide)
    groups = select(streams)
    rows = score(groups)
    ticks = pairs(rows)
    checks = overlaps, len(wide), nmark, len(groups), sum(len(c) for c, _ in groups)
    print("gates", checks, summary(rows))
    assert checks == (965, 262, 130, 65, 2559)
    assert len(ticks) == 116 and round(totals(rows)[1], 1) == 48.4

    def key(p):
        return frozenset(c.line for c in p)

    def shared(p):
        return any(abs(x-y) < .001 for x in p[0].clicks for y in p[1].clicks)

    kept = set(map(key, ticks))
    n41, p41 = broad(archive(root, review_limit=40)[0])
    assert n41 == overlaps and {key(p): witness(*p) for p in p41} == {
        key(p): witness(*p) for p in wide}
    print("40 vs 41 mark ceiling on the wide table: same near pairs and flags")
    assert len(kept) == len(ticks) == len({r.other for r in rows if r.n})
    assert len({w for r in rows for w in r.partners}) == len(ticks)
    print("broad split: in target, pairs, witnesses, shared")
    for selected in (True, False):
        sub = [p for p in wide if (key(p) in kept) == selected]
        print(selected, len(sub), sum(witness(*p) for p in sub), sum(map(shared, sub)))
    print("target near edges, distinct wearer and other", len(ticks),
          len({w for r in rows for w in r.partners}), sum(r.n > 0 for r in rows))
    print("exact boundaries by panel (nearest distances)")
    for ps in [wide, ticks]:
        q = [min(abs(y-x) for x in a.clicks) for a, b in ps for y in b.clicks]
        print(len(ps), *(sum(abs(d-k) < 1e-10 for d in q) for k in (.001, .020)),
              "starts at zero", sum(a.t == b.t for a, b in ps))
    chosen = report("primary", rows, verbose=True)
    curve(rows)
    for t in TAGS:
        single = [r for r in rows if r.other.tag == t]
        print(t, summary(single), "marked", sum(witness(*p) for p in pairs(single)))
        report("omit-"+t, [r for r in rows if r.other.tag != t])
    report("omit-090a-091a", [r for r in rows if r.other.tag not in {"090a", "091a"}])
    for lo, hi in [(1, 10), (1, 15), (1, 25), (2, 20), (5, 20)]:
        report(f"band-{lo}-{hi}", rows, lambda r: not any(witness(
            *ordered(w, r.other), lo/1000, hi/1000) for w in r.partners))
    for mode in ["all", "omit00", "later", "two"]:
        report(mode, rows, lambda r: not any(witness(
            *ordered(w, r.other), mode=mode) for w in r.partners))
    for cap in (10, 15, 20):
        report("max-"+str(cap), rows, lambda r: allowed(r) and all(
            w.n+r.other.n <= cap for w in r.partners))
    for i, j in [(True, False), (False, True), (False, False)]:
        report(f"screens-{i}-{j}", score(select(streams, i, j)))
    report("round-us", score(select(archive(root, True)[1])))
    removed = {r.other for r in chosen}
    kept_streams = {k: [c for c in v if c not in removed] for k, v in streams.items()}
    new = select(kept_streams)
    print("recluster", len(new), sum(len(c) for c, _ in new), summary(score(new)))
    merge(streams, rows, chosen)
    merge(streams, rows, chosen, True)
    shift_panel("broad", wide, False)
    shift_panel("target", ticks, True)
    m = may(root)
    for tag in ("140", "143", "both"):
        files = {k: v for k, v in m.items() if tag == "both" or k[2:5] == tag}
        g = select(files)
        print("May", tag, len(files), "files", len(g), "clusters", sum(len(c) for c, _ in g), "calls")
        report(tag, score(g))
    match_shape(records, streams, chosen, rows, score(select(m)))
    protect(rows)
    if (root / "S07").is_dir():
        stereo(root, rows)
    else:
        print("S07 absent, stereo check skipped")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

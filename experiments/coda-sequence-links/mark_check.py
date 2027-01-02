"""Independently recount the four-mark graph and certify every single row loss."""
import csv
from fractions import Fraction
from itertools import accumulate, combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import inputs, grid

UNIT = 10**10  # integer steps per second, including below one microsecond


def scaled(value):
    exact = Fraction(value)*UNIT
    assert exact.denominator == 1
    return int(exact)


def graph(rows, starts):
    times = {}
    for i, s in starts.items():
        gaps = [scaled(rows[i]["ICI"+str(k)]) for k in range(1, 5)]
        times[i] = tuple(accumulate(gaps, initial=scaled(s)))
    left = [i for i in times if rows[i]["REC"].strip()[5] == "a"]
    right = set(times)-set(left)
    edges = set()
    for a, b in product(left, right):
        shifts = sorted(x-y for x, y in zip(times[a], times[b]))
        if min(shifts[3]-shifts[0], shifts[4]-shifts[1]) <= UNIT//1000:
            edges.add((a, b))
    return edges, times


def best(edges, t):
    """Maximum size and the rows present in every maximum, even with ties."""
    states = []
    for i, j in sorted(edges, key=lambda e:(t[e[0]], t[e[1]])):
        n, common = 0, set()
        for a, b, m, used in states:
            if a < t[i] and b < t[j] and m >= n:
                common = common & used if m == n else used
                n = m
        states.append((t[i], t[j], n+1, common | {i, j}))
    if not states:
        return 0, set()
    longest = max(q[2] for q in states)
    return longest, set.intersection(*(u for _, _, k, u in states if k == longest))


def margins(edges, t, e):
    """Maximum size through e minus maximum avoiding e, before and after loss."""
    a, b = e
    agree = {(i, j) for i, j in edges if (t[i]-t[a])*(t[j]-t[b]) > 0}
    left, need = best(agree, t)
    right, other = best(edges-{e}, t)
    gap = left+1-right
    return gap, {v: gap-(v in need)+(v in other) for v in t if v not in e}


def small():
    available = list(product(range(3), range(3, 6)))
    checks = 0
    for bits in range(512):
        edges = {e for j, e in enumerate(available) if bits>>j & 1}
        for t in (dict(enumerate(range(6))), dict(enumerate([0, 0, 1, 2, 3, 3]))):
            brute = {v: grid({e for e in edges if v not in e}, t) for v in t}
            for e in edges:
                _, after = margins(edges, t, e)
                for v, diff in after.items():
                    _, forced, possible = brute[v]
                    assert (e in forced) == (diff > 0) and (e in possible) == (diff >= 0)
                    checks += 1
    print("Synthetic edge/loss checks", checks)


def count(edges, ref, t, second):
    _, fixed, possible = grid(edges, t)
    possible_rows, forced_rows, possible_edges, forced_edges = set(), set(), set(), set()
    owners = {u: v for a, b in ref for u, v in ((a, b), (b, a))}
    once = [[set(), set()] for _ in range(2)]
    twice = [[set(), set()] for _ in range(2)]
    for e in edges-ref:
        raw, after = margins(edges, t, e)
        assert (raw > 0) == (e in fixed) and (raw >= 0) == (e in possible)
        for v, diff in after.items():
            if diff >= 0:
                possible_rows.add(v)
                possible_edges.add(e)
            if diff > 0:
                forced_rows.add(v)
                forced_edges.add(e)
        for side, query in enumerate(e):
            if query not in owners:
                continue
            hidden = owners[query]
            diff = after[hidden]
            for j in (0, 1):
                if diff >= j:
                    once[side][j].add(query)
            if second:
                reduced = {z for z in edges if hidden not in z}
                clock = {k: v for k, v in t.items() if k != hidden}
                old, more = margins(reduced, clock, e)
                assert old == diff
                for j in (0, 1):
                    if max(more.values()) >= j:
                        twice[side][j].add(query)
    data = [len(ref & fixed), len(possible-ref), len(fixed-ref),
            len(possible_rows), len(forced_rows), len(possible_edges), len(forced_edges)]
    for pairs in ([once, twice] if second else [once]):
        data.extend(len(s) for row in pairs for s in row)
    return ref & fixed, data


def omissions(times, edge):
    """Return all admissible omitted positions, numbered from one."""
    u, v = edge
    offsets = [x - y for x, y in zip(times[u], times[v], strict=True)]
    accepted = []
    for j in range(5):
        kept = offsets[:j] + offsets[j+1:]
        if max(kept) - min(kept) <= UNIT // 1000:
            accepted.append(j + 1)
    return accepted


def explain(days):
    print("Clock four: inter-row separations in ms, by date (first A/B, fourth A/B)")
    for name, ref, edges, times in days:
        shift = {}

        def at(k):
            return {i: marks[k] for i, marks in times.items()}
        assert all(v%(UNIT//10000) == 0 for v in at(0).values())
        before = grid(edges, at(0))[1] & ref
        after = grid(edges, at(3))[1] & ref
        lost, conflicts = before-after, set()
        passed = sorted(edges & ref, key=lambda e:(times[e[0]][0], e[0]))
        for e, f in combinations(passed, 2):
            shifts = [(times[y][k]-times[x][k]) for k in (0, 3) for x, y in zip(e, f)]
            a, b, c, d = shifts
            if a*b > 0 and c*d > 0:
                continue
            print(name, *(f"{v*1000/UNIT:+.6f}" for v in shifts),
                  "first conflict" if a*b <= 0 else "first OK",
                  "tie" if c*d == 0 else "reversal" if c*d < 0 else "fourth OK")
            if c*d <= 0:
                conflicts.update((e, f))
                assert a > 0 and b > 0 and c > 0 and d < 0
                shift[f[1]] = -2*d
                assert shift[f[1]] <= UNIT//20000

                print("Omissions for each pair, B shift in microseconds:",
                      omissions(times, e), omissions(times, f), shift[f[1]]*1e6/UNIT)
        alone = grid(set(passed), at(3))[1]
        print(name, "lost, gained, lost touching conflict, lost still required without rivals:",
              len(lost), len(after-before), len(lost & conflicts), len(lost & alone))
        if shift:
            adjusted = {i: v[3]+shift.get(i, 0) for i, v in times.items()}
            starts = at(0)
            perturbed = {i: s+shift.get(i, 0) for i, s in starts.items()}
            assert all((x < y) == (perturbed[i] < perturbed[j])
                       for i, x in starts.items() for j, y in starts.items())
            changed = grid(edges, adjusted)[1] & ref
            print(name, "adjusted compulsory count, equals first-clock set",
                  len(changed), changed == before)


def main(path):
    small()
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    # inputs checks both SHA-256 digests and supplies the exact same exclusions.
    days = [(day, ref, *graph(rows, starts)) for day, ref, starts, _ in inputs(path)]
    print("Rows and edges are distinct within each column, P includes F.")
    print("clock/date refF intactP intactF lostRowsP lostRowsF edgesP edgesF",
          "queryAP AF BP BF [twoAP AF BP BF for first clock]")
    initial = None
    for k in range(5):
        retained, counts = set(), []
        for name, ref, edges, times in days:
            t = {v: marks[k] for v, marks in times.items()}
            saved, values = count(edges, ref, t, k == 0)
            counts.append(values)
            retained.update(saved)
            if k == 0:
                print("1/"+name, *values)
        total = list(map(sum, zip(*counts)))
        print(str(k+1)+"/all", *total)
        if k == 0:
            assert total[:3] == [330, 2, 0] and total[7:] == [4, 0, 4, 0, 6, 4, 4, 4]
            initial = retained, total[7:11]
        print("Same required references and one-loss query counts as click one:",
              initial == (retained, total[7:11]))
    explain(days)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main(Path(sys.argv[1]))

"""Independently enumerate the decisive pair and reference counts from source."""
from collections import Counter
import csv
from fractions import Fraction as F
import hashlib
import io
from itertools import combinations, product
from pathlib import Path
import subprocess
import sys


BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
BLOB = "ae798904cb481f66eba65af4ebf4f6c482e9cdde"
PAIRS = (("119a", "119b"), ("078a", "078c"), ("090a", "090b"), ("091a", "091b"))
MS = F(1, 1000)


def parse(path):
    profiles = {}
    payload = path.read_bytes()
    assert hashlib.sha256(payload).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    for k, row in enumerate(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))), 2):
        suffix = row["Tag"][2:]
        if not any(suffix in pair for pair in PAIRS):
            continue
        try:
            start = F(row["TsTo"])
        except (ValueError, ZeroDivisionError):
            continue
        try:
            n = F(row["nClicks"])
            if n <= 0 or n.denominator != 1:
                n = 41
                count_known = False
            else:
                count_known = True
        except (ValueError, ZeroDivisionError):
            n, count_known = 41, False
        times = [start]
        for j in range(1, min(41, int(n))):
            try:
                gap = F(row[f"ICI{j}"])
                if gap <= 0:
                    break
            except (ValueError, ZeroDivisionError):
                break
            times.append(times[-1]+gap)
        pulses = 0
        for j in range(2, len(times)+1):
            try:
                pulses += 0 < F(row[f"IPI{j}"]) < 20
            except (KeyError, ValueError, ZeroDivisionError):
                continue
        complete = count_known and len(times) == n and 5 <= n <= 40 and row["Focal"] in {"0.0", "1.0"}
        profiles.setdefault(suffix, {})[k] = (times, row["REC"].strip(), row["Focal"] == "1.0", complete, pulses)
    return profiles


def metadata():
    target = f"{BASE}:experiments/behaviour-labels/deployments.csv"
    assert subprocess.check_output(["git", "rev-parse", target], text=True).strip() == BLOB
    text = subprocess.check_output(["git", "cat-file", "blob", BLOB], text=True)
    return {r["tag"][5:]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
            for r in csv.DictReader(io.StringIO(text)) if r["on_whale_s"] and r["off_whale_s"]}


def worn(bounds, tag, left, right):
    low, high = bounds[tag]
    if not low+30 <= left <= right < high-30:
        return False
    invalid = {"078c": (16346, 16346), "091a": (6432, 6432), "119b": (F("1019.2"), F("1023.2"))}
    if tag in invalid:
        a, b = invalid[tag]
        if a <= right and left <= b:
            return False
    return True


def evaluate(profile, bounds, tags):
    all_rows = profile[tags[0]] | profile[tags[1]]
    times = {i: r[0] for i, r in all_rows.items()}
    first = {i: t[0] for i, t in times.items()}
    second = {i: t[1] for i, t in times.items() if len(t) >= 2}
    final = {i: t[-1] for i, t in times.items()}
    complete = [{i for i, r in profile[t].items() if r[3]} for t in tags]
    side = {i: j for j, group in enumerate(complete) for i in group}
    present = {i for i in side if worn(bounds, tags[side[i]], first[i], final[i])}
    tail_edges = set()
    full_edges = set()

    def residuals(u, v):
        a, b = times[u], times[v]
        return [abs((a[i]-a[i-1])-(b[i]-b[i-1])) for i in range(1, len(a))]

    for u, v in product(*complete):
        if len(times[u]) == len(times[v]):
            delta = residuals(u, v)
            if max(delta[1:]) <= 2*MS:
                tail_edges.add((u, v))
                if delta[0] <= 2*MS:
                    full_edges.add((u, v))

    def anchors(pool):
        hist = Counter(round(first[v]-first[u]) for u, v in pool)
        if not hist:
            return []
        mode, count = hist.most_common(1)[0]
        if count < 5 or sum(value == count for value in hist.values()) != 1:
            return []
        modal = [(u, v) for u, v in pool if round(first[v]-first[u]) == mode]
        degrees = Counter(i for edge in modal for i in edge)
        return [(u, v) for u, v in modal if degrees[u] == degrees[v] == 1 and {u, v} <= present]

    def project(i, fit):
        before = [edge for edge in fit if 1 < second[i]-final[edge[0]] <= 180]
        after = [edge for edge in fit if 1 < first[edge[0]]-second[i] <= 180]
        if not before or not after:
            return None
        x = [edge for edge in before if final[edge[0]] == max(final[e[0]] for e in before)]
        y = [edge for edge in after if first[edge[0]] == min(first[e[0]] for e in after)]
        if len(x) != 1 or len(y) != 1:
            return None
        o1, o2 = (first[v]-first[u] for u, v in (x[0], y[0]))
        span = [(min(first[u], first[v]), max(final[u], final[v])) for u, v in zip(x[0], y[0])]
        if abs(o1-o2) > F(".15") or not all(worn(bounds, tag, *ab) for tag, ab in zip(tags, span)):
            return None
        return (o1+o2)/2, span

    def in_span(row, span, event):
        a, b = span
        return a <= min(first[row], event) and max(final[row], event) <= b

    def adjacent(u, v, limit=F(".50")):
        return all_rows[u][1] and all_rows[u][1] == all_rows[v][1] and abs(first[u]-first[v]) <= limit

    choices = [[(u, v) if all_rows[u][2] else (v, u) for u, v in combinations(rows & present, 2)
                if all_rows[u][2] != all_rows[v][2] and adjacent(u, v)]
               for rows in complete]
    nominations = set()
    bracketed = set()
    quartets = set()
    for (a, b), (y, x) in product(*choices):
        edges = ((a, x), (b, y))
        if not set(edges) <= tail_edges:
            continue
        ids = (a, x, b, y)
        nominations.add(ids)
        fit = anchors([(u, v) for u, v in full_edges if u not in ids and v not in ids])
        proj = [project(u, fit) for u, _ in edges]
        if any(p is None for p in proj):
            continue
        bracketed.add(ids)
        for (u, v), (offset, span) in zip(edges, proj):
            matches = {(u0, v0) for u0, v0 in tail_edges if u0 == u
                       and in_span(v0, span[1], second[u]+offset)
                       and abs(second[v0]-second[u]-offset) <= F(".25")}
            reverse = {(u0, v0) for u0, v0 in tail_edges if v0 == v
                       and in_span(u0, span[0], second[v]-offset)
                       and abs(second[v]-second[u0]-offset) <= F(".25")}
            if matches != {(u, v)} or reverse != {(u, v)}:
                break
        else:
            quartets.add(ids)
    near = sum(abs(first[a]-first[b]) <= F(".15") and abs(first[x]-first[y]) <= F(".15")
               for a, x, b, y in quartets)
    collisions = set()
    for j, tag in enumerate(tags):
        marks = sorted((t, k) for k, row in profile[tag].items() for t in row[0])
        for i, (t, k) in enumerate(marks):
            for l in range(i+1, len(marks)):
                other_time, other_k = marks[l]
                if other_time-t > 2*MS:
                    break
                if k != other_k:
                    collisions.update((k, other_k))
    failure = Counter()
    for a, x, b, y in quartets:
        if {a, x, b, y} & collisions:
            failure["collision"] += 1
            continue
        for u, v in ((a, b), (x, y)):
            g, h = sorted(([q-p for p, q in zip(times[i], times[i][1:])] for i in (u, v)), key=len)
            assert not any(max(abs(p-q) for p, q in zip(g, h[j:])) <= 2*MS for j in range(len(h)-len(g)+1))
        refs = []
        shared = {i for edge in tail_edges for i in edge}
        for j, (u, v) in enumerate(((a, b), (x, y))):
            t = min(first[u], first[v])
            refs.append(sum(all_rows[i][2] and all_rows[i][4] >= 3 and t-3600 <= first[i] and final[i] < t
                            for i in (complete[j] & present)-shared-collisions))
        assert min(refs) < 5
        failure["missing_reference"] += 1

    old = Counter()
    old_quartets = {"parity": set(), "ignore": set()}
    for parity in (0, 1):
        fit = anchors([(u, v) for u, v in full_edges if u % 2 == v % 2 == parity])
        used = {i for edge in fit for i in edge}
        for mode in old_quartets:
            candidates = set()
            for u in (complete[0] & present)-used:
                if mode == "parity" and u % 2 == parity:
                    continue
                p = project(u, fit)
                if p is None:
                    continue
                offset, span = p
                for v in complete[1]-used:
                    if (mode == "parity" and v % 2 == parity) or (u, v) not in tail_edges:
                        continue
                    if in_span(v, span[1], second[u]+offset) and abs(second[v]-second[u]-offset) <= F(".25"):
                        candidates.add((u, v))
            degree = Counter(i for edge in candidates for i in edge)
            unique = [(u, v) for u, v in candidates if degree[u] == degree[v] == 1]
            old[mode] += len(unique)
            for (a, x), (b, y) in combinations(unique, 2):
                if all_rows[a][2] == all_rows[y][2] != all_rows[b][2] == all_rows[x][2] and adjacent(a, b) and adjacent(x, y):
                    old_quartets[mode].add(tuple(sorted((a, x, b, y))))

    mixed = sum(len({i % 2 for i in quartet}) > 1 for quartet in quartets)
    return (len(nominations), len(bracketed), len(quartets), near, mixed,
            failure["collision"], failure["missing_reference"], old["parity"], old["ignore"],
            len(old_quartets["parity"]), len(old_quartets["ignore"]))


if __name__ == "__main__":
    data = parse(Path(sys.argv[1]))
    wear = metadata()
    expected = ((0, 0, 0, 0, 0, 0, 0, 32, 35, 0, 0),
                (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
                (0, 0, 0, 0, 0, 0, 0, 14, 15, 0, 0),
                (5, 5, 5, 2, 5, 1, 4, 33, 35, 0, 0))
    actual = tuple(evaluate(data, wear, pair) for pair in PAIRS)
    for pair, result in zip(PAIRS, actual):
        print("/".join(pair), result)
    assert actual == expected, actual
    print("PASS: both rosters, near subset, mixed parity and five abstentions agree.")

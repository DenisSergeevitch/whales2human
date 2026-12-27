#!/usr/bin/env python3
"""Count codas again with a second program, written from the text of plan.md and not from codas.py.

  recount.py FILE.parquet --use LIST [--jobs N] [--out OUT.csv]

FILE is a click table of #2986. LIST names the recordings to use, one per line. Prints the number of codas forwards and in
reversed time, and writes one row per coda: way, recording, second of its first click in true time, clicks.
"""
import argparse, csv, math, sys
from bisect import bisect_left, bisect_right
from concurrent.futures import ProcessPoolExecutor

COS6, COS3 = math.cos(math.radians(6)), math.cos(math.radians(3))


def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def norm(a):
    n = math.sqrt(dot(a, a)); return (a[0] / n, a[1] / n, a[2] / n)


def angle(a, b): return math.degrees(math.acos(max(-1.0, min(1.0, dot(a, b)))))


def median(v):
    s = sorted(v); n = len(s); return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def sd(v):
    m = sum(v) / len(v); return math.sqrt(sum((x - m) ** 2 for x in v) / len(v))


def runs(t, u, l):
    """Every run that ends with 5 to 14 clicks, from every pair that may start one."""
    found = []
    for i in range(len(t)):
        if l[i] < 6: continue
        for j in range(bisect_left(t, t[i] + 0.06), bisect_right(t, t[i] + 0.24)):
            if dot(u[i], u[j]) < COS6 or abs(l[i] - l[j]) > 8: continue
            run = [i, j]; total = [u[i][k] + u[j][k] for k in range(3)]
            while len(run) < 15:
                last = run[-1]; gap = t[last] - t[run[-2]]; mean = norm(total); best = None
                for n in range(bisect_left(t, t[last] + max(0.05, 0.75 * gap)), bisect_right(t, t[last] + min(0.45, 1.8 * gap))):
                    if dot(mean, u[n]) < COS6 or abs(l[n] - l[last]) > 8: continue
                    cost = angle(mean, u[n]) / 3 + abs(l[n] - l[last]) / 6 + abs(math.log((t[n] - t[last]) / gap)) / 0.2
                    if best is None or cost < best[0]: best = (cost, n)
                if best is None: break
                run.append(best[1]); total = [total[k] + u[best[1]][k] for k in range(3)]
            if 5 <= len(run) <= 14: found.append(run)
    return found


def rhythm(t, run):
    g = [t[b] - t[a] for a, b in zip(run, run[1:])]; even = g[:max(len(g) - 2, 3)]; m = median(even)
    return sd(even) <= 0.13 * sum(even) / len(even) and 0.075 <= m <= 0.190 and g[-1] == max(g) and g[-1] >= 1.05 * g[-2] and 1.2 * m <= g[-1] <= 3.2 * m


def codas(t, u, l, echo):
    first = []
    for run in runs(t, u, l):
        level = median([l[k] for k in run]); n = len(run)
        if level < (14 if n >= 8 else 16 if n == 7 else 20) or not rhythm(t, run): continue
        mean = norm([sum(u[k][c] for k in run) for c in range(3)]); spread = sd([l[k] for k in run])
        if min(dot(mean, u[k]) for k in run) < COS3 or spread > 4 or sum(echo[k] for k in run) >= 0.35 * n: continue
        a, z = t[run[0]], t[run[-1]]
        if a - 0.30 < t[0] or z + 0.50 > t[-1]: continue
        mine = set(run); like = [k for k in range(bisect_left(t, a - 3), bisect_right(t, z + 3)) if k not in mine and l[k] >= level - 8 and dot(mean, u[k]) >= COS6]
        if any(a - 0.30 <= t[k] < a or z < t[k] <= z + 0.50 for k in like): continue
        first.append((run, level, spread, like))
    first.sort(key=lambda c: (-len(c[0]), c[2])); used, kept = set(), []
    for c in first:
        if not used & set(c[0]): kept.append(c); used |= set(c[0])
    return [c[0] for c in kept if len([k for k in c[3] if k not in used]) <= (16 if c[1] >= 20 else 8)]


def one(job):
    rec, t, b, h, l, e = job; out = []
    u = [(math.cos(math.radians(y)) * math.cos(math.radians(x)), math.cos(math.radians(y)) * math.sin(math.radians(x)), math.sin(math.radians(y))) for x, y in zip(b, h)]
    for run in codas(t, u, l, e): out.append(("forward", rec, round(t[run[0]], 3), len(run)))
    end = t[-1]; back = [end - x for x in reversed(t)]
    for run in codas(back, u[::-1], l[::-1], e[::-1]): out.append(("reversed", rec, round(end - back[run[-1]], 3), len(run)))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file"); p.add_argument("--use", required=True); p.add_argument("--jobs", type=int, default=8); p.add_argument("--out"); a = p.parse_args()
    import duckdb, numpy as np
    use = {x.strip() for x in open(a.use)}; d = duckdb.sql(f"select recording, second::double s, bearing::double b, height::double h, loud::double l, echo::int e from '{a.file}' order by recording, second").fetchnumpy()
    names = d["recording"].astype(str); cut = np.r_[0, np.flatnonzero(names[1:] != names[:-1]) + 1, len(names)]
    jobs = ((names[x], *(d[c][x:y].tolist() for c in "sbhle")) for x, y in zip(cut, cut[1:]) if names[x] in use and y - x >= 5)
    with ProcessPoolExecutor(a.jobs) as pool: rows = [r for q in pool.map(one, jobs, chunksize=4) for r in q]
    print(a.file.split("/")[-1], "forward", sum(r[0] == "forward" for r in rows), "reversed", sum(r[0] == "reversed" for r in rows))
    if a.out:
        with open(a.out, "w", newline="") as f: csv.writer(f, lineterminator="\n").writerows([("way", "recording", "second", "clicks"), *rows])


if __name__ == "__main__": main()

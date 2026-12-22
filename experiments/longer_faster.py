"""Are codas with more clicks faster within a day, in every clan? See longer-faster-plan.md.

  python -I longer_faster.py DominicaCodas.csv pacific_coda_data.csv data_MedSpermWhales_RawCodas.csv --control
  (same three files) --score
"""
import collections
import csv
import re
import sys

import numpy as np

SEED = 20261222


def load(paths):
    """Return lists (group, place, date, intervals). Second value: rows for the published correlation."""
    out, dominica = [], []
    names = (("Clan", None, "Date", "nClicks"), ("clan_name", "loc", "date", "nclicks"), ("loc", None, "date", "nclicks"))
    for path, (group, place, date, count) in zip(paths, names):
        with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
            for r in csv.DictReader(f):
                gaps = [float(v) for k, v in r.items() if re.fullmatch(r"ICI\d+", k or "") and v not in ("", "NA", "#N/A")]
                gaps = [g for g in gaps if g > 0]
                n = int(r[count])
                if group == "Clan" and gaps:
                    dominica.append((n, np.mean(gaps)))
                if r[group] in ("#N/A", "NA", "") or len(re.findall(r"\d+", r[date])) != 3:
                    continue
                if 3 <= n <= 10 and len(gaps) == n - 1:
                    out.append((r[group], r[place] if place else None, tuple(map(int, re.findall(r"\d+", r[date]))), gaps))
    return out, dominica


def rank(x):
    _, inverse, count = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(count) - (count - 1) / 2)[inverse]


def slope(x, y):
    x = x - x.mean()
    return float(x @ (y - y.mean()) / (x @ x))


def spearman(x, y):
    return float(np.corrcoef(rank(x), rank(y))[0, 1])


def by_day(rows, group=0, last=True, skip=None):
    """{group: [(ln(clicks - 1), ln(mean gap)) for each counted date]}"""
    days = collections.defaultdict(list)
    for r in rows:
        if r[group] and len(r[3]) + 1 != skip:
            g = r[3] if last else r[3][:-1]
            days[r[group], r[2]].append((len(r[3]), np.mean(g)))
    out = collections.defaultdict(list)
    for (name, _), v in sorted(days.items()):
        n, m = np.array(v).T
        if len(n) >= 20 and len(n) - collections.Counter(n).most_common(1)[0][1] >= 5:
            out[name].append((np.log(n), np.log(m)))
    return {k: v for k, v in out.items() if len(v) >= 8}


def test(groups, rng, measure=slope, draws=20000):
    result = {}
    for name, days in groups.items():
        b = np.array([measure(x, y) for x, y in days])
        flips = np.abs((rng.integers(0, 2, (draws, len(b))) * 2 - 1) @ b) >= abs(b.sum()) - 1e-9
        result[name] = [b.mean(), (1 + flips.sum()) / (draws + 1), b]
    worst = 0
    for i, name in enumerate(sorted(result, key=lambda k: result[k][1])):
        worst = max(worst, min(1, result[name][1] * (len(result) - i)))
        result[name].append(worst)
    return result


def verdict(result):
    down = sum(r[3] <= .05 and r[0] < 0 for r in result.values())
    up = sum(r[3] <= .05 and r[0] > 0 for r in result.values())
    if down >= .8 * len(result) and not up:
        return "general rule", down, up
    return ("dialect" if down >= 2 and up >= 2 else "unresolved"), down, up


def show(title, result):
    v, down, up = verdict(result)
    print(f"\n{title}: {down} faster, {up} slower, {len(result)} groups -> {v}")
    for name, (mean, p, b, holm) in result.items():
        agree = np.mean(np.sign(b) == np.sign(mean))
        print(f"  {name:6s} {len(b):3d} dates  {mean:+.3f}  p {p:.5f}  adjusted {holm:.5f}  dates that agree {agree:.0%}", flush=True)


def main():
    rows, dominica = load(sys.argv[1:4])
    rng = np.random.default_rng(SEED)
    groups = by_day(rows)
    if "--control" in sys.argv:
        print({k: len(v) for k, v in groups.items()})
        for b in (0, -.1, -.2):
            seen, down, up = collections.Counter(), [], []
            for _ in range(40):
                world = {k: [(x, rng.permutation(y) + b * x) for x, y in v] for k, v in groups.items()}
                v, d, u = verdict(test(world, rng, draws=2000))
                seen[v] += 1
                down.append(d)
                up.append(u)
            print(f"planted {b:+.1f}: {dict(seen)}, groups found faster {np.mean(down):.1f}, slower {np.mean(up):.1f} of {len(groups)}", flush=True)
    if "--score" not in sys.argv:
        return
    n, m = np.array(dominica).T
    print(f"published correlation, Dominica pooled: {spearman(n, m):+.3f} on {len(n)} codas")
    pooled = collections.defaultdict(list)
    for r in rows:
        pooled[r[0]].append((len(r[3]) + 1, np.mean(r[3])))
    print("the same for each group: " + ", ".join(f"{k} {spearman(*np.array(v).T):+.2f} (n={len(v)})" for k, v in sorted(pooled.items())))
    show("MAIN, slope within the date", test(groups, rng))
    show("rank correlation within the date", test(groups, rng, spearman))
    show("without five-click codas", test(by_day(rows, skip=5), rng))
    show("without the last gap", test(by_day(rows, last=False), rng))
    show("Pacific places instead of clans", test(by_day(rows, group=1), rng))


if __name__ == "__main__":
    main()

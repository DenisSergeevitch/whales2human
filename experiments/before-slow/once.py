"""Use B from the first decision even when it would fail at the second."""
from collections import Counter, defaultdict
from pathlib import Path
import runpy
import sys
import numpy as np

e = runpy.run_path(str(Path(__file__).with_name("edges.py")))
s, b = e["s"], e["b"]


def collect(root, names, v):
    singles = defaultdict(list)
    for k, (name, row) in enumerate(zip(names, v)):
        if not row[4]:
            singles[name, row[1]].append(k)
    flow = Counter()
    rows = []
    for year in s["YEARS"]:
        for name, duration, slow, raw, data in b["files"](root, year):
            t, az, loud, low = data
            if len(t) == 0:
                continue
            targets = np.flatnonzero((low > .55) & (t >= 90) & (t+23.1 <= duration))
            for j in targets:
                start = b["event"](t, az, low, j)
                if start is None or start == j:
                    continue
                u = t[start]
                flow["pair"] += 1
                indices = singles[name, u]
                if len(indices) != 1:
                    flow["absent" if not indices else "ambiguous"] += 1
                    continue
                i = indices[0]
                center = v[i, 3]
                if b["angle"](center, az[j]) < 30:
                    flow["near"] += 1
                    continue
                orig = b["choose"](t, az, j)
                flow["not_issued" if orig is None else "same" if orig == center else "different"] += 1
                both = az[[int(v[i, 0]), start]]
                common = any(abs(first-u) <= .7 and max(b["angle"](both, c)) <= 10
                             for first, c in slow)
                times = t[b["angle"](az, center) < 6]
                for part, offset in enumerate((3.1, -30)):
                    left, right = u+offset, t[j]+offset
                    first, shared, last = np.diff(times.searchsorted([left, right, left+20, right+20]))
                    x, y = b["features"](data, duration, j, center, right)
                    assert first+shared == v[i, 6+part] and last+shared == y
                    rows.append((part, i, common, x, y, right-left, first, shared, last))
    print(*sorted(flow.items()))
    return rows


def contrast(years, weeks, ids, vals):
    rng = np.random.default_rng(3274)
    draws = np.zeros((10000, 4))
    for k in s["YEARS"]:
        ww = np.unique(weeks[years == k])
        agg = np.zeros((len(ww), 4))
        keep = years[ids] == k
        np.add.at(agg, ww.searchsorted(weeks[ids[keep]]), vals[keep])
        draws += agg[rng.integers(len(ww), size=(10000, len(ww)))].sum(1)
    def delta(m):
        a, b, c, d = m.T
        return a/b-c/d
    print("first_vs_pre", s["fmt"](delta(vals.sum(0)), *np.percentile(delta(draws), [2.5, 97.5])))


def main(root):
    years, files, weeks, v = s["load"](root)
    rows = collect(root, files, v)
    original = s["forecasts"](years, v)
    for group in ("all", "shared", "rest"):
        print(group, "n weeks y1 y2 p1 p2 bias1 bias2 diff first_hz shared_hz last_hz rate_diff")
        selections = []
        for j in (0, 1):
            sub = [r for r in rows if r[0] == j and (group == "all" or r[2] == (group == "shared"))]
            ids = np.array([r[1] for r in sub])
            x = np.vstack([v[:, 8+j*32:40+j*32], [r[3] for r in sub]])
            y = np.r_[v[:, 6+j], [r[4] for r in sub]]
            pred = np.zeros(len(sub))
            for k in s["YEARS"]:
                train = np.r_[(years != k) & (v[:, 4] == 0), np.zeros(len(ids), bool)]
                test = years[ids] == k
                pred[test] = s["predict"](x, y, train, np.r_[np.zeros(len(v), bool), test])
            totals = np.array([[1, v[i, 6+j], z, original[j][i], p, d, first, mid, last]
                               for (_, i, _, _, z, d, first, mid, last), p in zip(sub, pred)])
            print(("after", "before")[j], end=" ")
            e["report"](years, weeks, ids, totals)
            selections.append(totals[:, [1, 3]])
        contrast(years, weeks, ids, np.column_stack(selections))


if __name__ == "__main__":
    main(Path(sys.argv[1]))

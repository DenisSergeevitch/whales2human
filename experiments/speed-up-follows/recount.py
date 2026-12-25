"""Independent recount of the rules in speed-up-follows/plan.md. usage: recount.py <tables_folder> <site>"""
import collections
import itertools
import re
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "adeon"))
import lander  # noqa: E402


def speedups(t):
    g = np.diff(t)
    out = []
    for i in range(6, len(g) - 2):  # g[i] is the first short gap, t[i] the click before it
        reg, short = g[i - 6 : i], g[i : i + 3]
        m = np.median(reg)
        if not (0.40 <= m <= 1.50 and np.all(np.abs(reg - m) <= 0.30 * m)):
            continue
        if not (short.mean() <= 0.72 * m and np.all(short >= 0.06) and np.all(short <= 0.85 * m)):
            continue
        if out and t[i] - out[-1] <= 15:
            continue
        out.append(t[i])
    return np.array(out)


def span(a, b):
    """Common span of two trains if they qualify as a pair, else None."""
    if not all(0.3 <= np.median(np.diff(x["t"])) <= 2.0 for x in (a, b)):
        return None
    lo, hi = max(a["t"][0], b["t"][0]), min(a["t"][-1], b["t"][-1])
    if hi - lo < 180:
        return None
    s = np.arange(lo, hi + 1e-9, 1.0)  # every second from the start of the span
    ang = []
    for x in (a, b):
        az = np.interp(s, x["t"], np.unwrap(np.radians(x["az"])))
        el = np.interp(s, x["t"], np.radians(x["el"]))
        ang.append((az, el))
    (a1, e1), (a2, e2) = ang
    cos = np.sin(e1) * np.sin(e2) + np.cos(e1) * np.cos(e2) * np.cos(a1 - a2)
    space = np.degrees(np.arccos(np.clip(cos, -1, 1)))
    daz = np.abs((np.degrees(a1 - a2) + 180) % 360 - 180)
    return (lo, hi) if space.min() >= 15 and daz.min() >= 10 else None


def main(folder, site):
    paths = sorted(Path(folder).glob("*.npz"), key=lambda p: p.name)
    loud = []
    for p in paths:
        with np.load(p) as z:
            d = z["d"].astype(float)
        loud.append(d[d[:, 1] >= 11.8])
    fit = [d for d in loud if 30 <= len(d) <= 40000]
    depth = lander.DEPTH[site]
    cal = lander.fit_up(fit, lander.fit_array(fit))
    for _ in range(2):
        cal = lander.refine_up(fit, cal, depth)

    n_in = n_trains = n_sp = n_pairs = n_span_sp = 0
    rec_days = []
    cues, follow = [0, 0], [0, 0]
    day_cues = collections.Counter()
    for p, d in zip(paths, loud):
        if not 100 <= len(d) <= 40000:
            continue
        n_in += 1
        trains, _ = lander.whales(d, cal, depth)
        sp = [speedups(x["t"]) for x in trains]
        n_trains += len(trains)
        n_sp += sum(map(len, sp))
        day = re.search(r"AMAR\d+\.(\d{8})", p.name).group(1)
        found = False
        for i, j in itertools.combinations(range(len(trains)), 2):
            c = span(trains[i], trains[j])
            if c is None:
                continue
            found = True
            n_pairs += 1
            lo, hi = c
            for caller, other in ((sp[i], sp[j]), (sp[j], sp[i])):
                inside = caller[(caller >= lo) & (caller <= hi)]
                n_span_sp += len(inside)
                for w, (start, end) in enumerate(((3, 30), (63, 90))):
                    for t in inside[inside + end <= hi]:
                        cues[w] += 1
                        follow[w] += bool(np.any((other >= t + start) & (other <= t + end)))
                        if w == 0:
                            day_cues[day] += 1
        if found:
            rec_days.append(day)

    print(f"calibration on_ellipsoid {cal['on_ellipsoid']:.3f}; fit tables {len(fit)}; recordings with 100..40000 loud {n_in}")
    print(f"1. recordings read {len(paths)}; trains {n_trains}; speed-ups {n_sp}")
    print(f"2. recordings with a pair {len(rec_days)}; pairs {n_pairs}; days {len(set(rec_days))}")
    print(f"3. speed-ups in common spans {n_span_sp}")
    print(f"4. 3-30 s: cues {cues[0]}; followed {follow[0]}")
    print(f"5. 63-90 s: cues {cues[1]}; followed {follow[1]}")
    print("cues per day (3-30 s):", " ".join(f"{k}:{v}" for k, v in sorted(day_cues.items())))


if __name__ == "__main__":
    assert list(speedups(np.cumsum([0] + [1.0] * 6 + [0.5] * 3))) == [6.0]
    main(sys.argv[1], sys.argv[2])

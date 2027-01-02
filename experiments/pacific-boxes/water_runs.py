"""The check of the current at Clayoquot Slope run by run, asked for by Codex (note C54): does the verdict of water.py hang on one run of dates? After the score, no vote.

    python3 water_runs.py TABLE.csv.gz CURRENT HEADING [KM]"""
import sys

import numpy as np

import together as T
import water


def main(table, folder, heading, km="3"):
    files = {k: v for k, v in T.read(table).items() if k[1].startswith("CQSH")}
    runs = [r for r in water.whales(files, water.current(folder), float(heading)) if len(r) >= 2]
    first = []                                                               # first date of each run, in the order of water.whales
    for (rec, day), w in sorted(files.items(), key=lambda f: f[0][0]):
        if len(water.far.pairs({(rec, day): w})[0]):
            d = int(water.begin(rec) // 86400)
            if not first or d > last + 1:
                first.append(day[-8:])
            last = d
    rows = []
    for r in runs:
        j = water.judge([r], float(km))
        a = np.radians(r[:, 0])
        by = np.degrees((r[:, 3] * np.cos(a) - r[:, 4] * np.sin(a)) * 60 / (float(km) * 1e3))
        rows.append((j["near"] > 0.5, len(r) * np.linalg.norm(water.way(r, r[:, 1])), len(r) * np.median(abs(by)), len(r) * np.median(abs(r[:, 2])), j["off"], len(r)))
    near, w, by, heard, off, n = np.array(rows, float).T

    def both(k):
        return (w * near)[k].sum() / w[k].sum(), by[k].sum() / heard[k].sum()

    print("first date, tracks, degrees between the two ways, near, direction weight, drift by the current x tracks, drift heard x tracks, then without this run: near share, size, verdict")
    every = np.ones(len(w), bool)
    names = first if len(first) == len(w) else [str(k) for k in range(len(w))]
    named = 0
    for k in range(len(w)):
        m = every.copy()
        m[k] = False
        p, q = both(m)
        cause = p > 0.5 and q >= 0.5
        named += cause
        print(f"{names[k]} {n[k]:3.0f} {off[k]:4.0f} {'near' if near[k] else '-':5s} {w[k]:7.3f} {by[k]:7.3f} {heard[k]:7.3f}   {p:.1%} {q:.0%} {'current named' if cause else ''}")
    p, q = both(every)
    print(f"all {len(w)} runs: near {p:.1%} of the weight, size {q:.0%}. Near in {near.sum():.0f} of {len(w)} runs. Without one run the current is named in {named} of {len(w)} cases")
    b = np.random.default_rng(1).integers(len(w), size=(10000, len(w)))
    P, Q = (w * near)[b].sum(1) / w[b].sum(1), by[b].sum(1) / heard[b].sum(1)
    print(f"runs drawn again: near {np.percentile(P, 2.5):.0%} to {np.percentile(P, 97.5):.0%} of the weight, the current named in {((P > 0.5) & (Q >= 0.5)).mean():.0%} of the draws")
    rng = np.random.default_rng(2)
    chance = np.array([(w * (rng.uniform(size=len(w)) < 0.25)).sum() / w.sum() for _ in range(10000)])
    print(f"ways that have nothing to do with the current come as near by chance in {(chance >= p - 1e-9).mean():.1%}")


if __name__ == "__main__":
    main(*sys.argv[1:])

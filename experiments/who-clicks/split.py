"""split.py TABLE.csv DELAYS.csv                                  counts from the two tables, no sound
split.py CLICKS_DIR META.yaml FILES.txt PROCESSES DELAYS.csv    makes the second one: one row for each row of TABLE.csv

Is one male in the table twice in a minute, and does that help the score? His click can reach a hydrophone twice, the second time by a longer way.
Within 30 ms clicks.py keeps only the stronger arrival. If that is now one, now the other, his clicks fall into two trains with two directions.
The other hydrophones still put both at one place. Found by @mussolene, added after the score."""
import contextlib
import io
import sys
from functools import partial
from multiprocessing import Pool
from pathlib import Path

import numpy as np

NAMES, SAME, heard = ["A1", "A2", "A3", "C", "B1", "B2", "B3"], 1.5, []      # ms


def delays(name, clicks, meta):
    """time, group, direction and delays to the seven hydrophones in ms of every train, in the order of voices.py"""
    import voices

    def tapped(*a, trains=voices.trains):
        heard[:] = trains(*a)
        return iter(heard)

    if voices.trains.__name__ != "tapped":
        voices.trains, voices.spacing = tapped, lambda cuts: (np.nan, 0.0)
    return [(f"{r[0]:.0f}", r[1], f"{r[6]:.3f}", *(f"{1e3 * t[3][c]:.2f}" if c in t[3] else "" for c in range(7))) for r, t in zip(voices.rows(name, clicks, meta), heard)]


def make(clicks, meta, files, jobs, out):
    with Pool(int(jobs)) as p, open(out, "w") as f:
        print("time", "site", "way", *NAMES, sep=",", file=f)
        for x in p.imap(partial(delays, clicks=clicks, meta=meta), Path(files).read_text().split(), chunksize=4):
            for r in x:
                print(*r, sep=",", file=f)


def count(table, late_table):
    sys.argv[1:] = [table]
    with contextlib.redirect_stdout(io.StringIO()):
        import parts
    q, R, D = parts.q, parts.R, np.genfromtxt(late_table, delimiter=",", names=True, dtype=None, encoding=None)
    assert len(D) == len(R) and all(np.array_equal(D[k], R[k]) for k in ("time", "site", "way"))
    D = np.array([D[h] for h in NAMES], float).T

    def one_place(i, j):
        """on how many hydrophones the two trains differ by the same time, and on how many both are heard"""
        d = D[i] - D[j]
        d = np.sort(d[np.isfinite(d)])
        return int((np.searchsorted(d, d + SAME, "right") - np.arange(len(d))).max()), len(d)

    pairs = [(i, j) for _, _, i, j in q.two if i < j and q.clear[""][i] and q.clear[""][j]]
    x = np.array([(q.turn(i, j), q.gap(q.v[i], q.v[j]), *one_place(i, j)) for i, j in pairs])
    twice, close, four = x[:, 2] >= 4, x[:, 1] < .1, x[:, 3] >= 4
    print(f"{len(R)} trains; {len(pairs)} pairs of one minute and group, no echoes, both voices clear; {four.sum()} heard together on four hydrophones or more")
    for name, k in (("one male twice, four or more hydrophones agree", twice), ("perhaps, three agree", four & (x[:, 2] == 3)), ("two places, at most two agree", four & (x[:, 2] < 3))):
        print(f"  {name} within {SAME} ms: {k.sum()} pairs; voices less than .1 ms apart in {np.sum(k & close)}")
    late, pulse = {}, []
    for i, j in np.array(pairs)[twice]:
        d = D[i] - D[j]
        k = d[np.argmax([np.sum((d >= e) & (d <= e + SAME)) for e in d])]
        off = abs(d - np.median(d[(d >= k) & (d <= k + SAME)]))
        c = np.flatnonzero(off > SAME)
        late.setdefault(NAMES[c[0]] if len(c) == 1 else "more than one", []).append(off[c].max())
        pulse += [(len(c) == 1, abs(e - (q.v[i] + q.v[j]) / 2) <= .3) for e in off[c]]
    print(f"of the {twice.sum()} pairs: the hydrophone that does not agree, how deep it lies, how many pairs, its delay in ms: middle, least, most")
    for h in sorted(q.DEPTH, key=q.DEPTH.get):
        if h in late:
            print(f"  {h} {q.DEPTH[h]:.0f} m: {len(late[h])}, {np.median(late[h]):.1f}, {min(late[h]):.1f}, {max(late[h]):.1f}")
    print("  more than one:", len(late.get("more than one", [])))
    alone, near = np.array(pulse).T
    print(f"  the next pulse of the same click? Within .3 ms of the spacing of the pulses: {np.sum(alone & near)} of {alone.sum()} delays of one hydrophone alone, {near.sum()} of all {len(near)}")
    for lo, hi in ((0, 3), (3, 5), (5, 181)):
        k = (x[:, 0] >= lo) & (x[:, 0] < hi)
        print(f"  {lo} to {hi} degrees apart: {np.sum(k & twice)} of {k.sum()} pairs, voices .1 ms or more apart in {np.sum(k & twice & ~close)}")
    double = {k for _, _, i, j in q.two for same, both in [one_place(i, j)] if both >= 4 and same >= 3 for k in (i, j)}
    print(f"trains that may be one of two of one male, three or more hydrophones agree: {len(double)}")
    for title, cases in (("1. far ears", parts.far), ("2. found again", parts.again)):
        right = np.array([c[3] for c in cases])
        same, both = np.array([one_place(c[0], c[1]) for c in cases]).T
        two = (same < 3) & ((both >= 4) | (same < 2))
        whole = np.array([not double & set(c[:3]) for c in cases])
        print(title)
        for name, k in (("all", right >= 0), ("one male twice, four or more hydrophones agree", same >= 4), ("perhaps, three agree", (both >= 4) & (same == 3)),
                        ("perhaps, only three hydrophones heard both and two agree", (both < 4) & (same >= 2)), ("the rest", two), ("no train that may be one of two of one male", whole)):
            print(f"  {name}: right in {right[k].sum()} of {k.sum()}" + (f", {right[k].mean():.1%}" if k.any() else ""))
    print("5. falling silent together: may the two be one male, in the minutes that have both?")
    for name, after in (("either order", 0), ("in order", q.CLOSE)):
        rows = []
        for x, y, near, one in q.couples(True, False, after):
            if one:
                a, b = q.A[x][5], q.A[y][5]
                at = [(*one_place(a[k], b[k]), q.gap(q.v[a[k]], q.v[b[k]])) for k in a.keys() & b.keys()]
                rows.append((near, any(n >= 4 for _, n, _ in at), any(n >= 4 and same >= 3 for same, n, _ in at), min([d for same, n, d in at if n < 4 and same >= 2], default=np.nan)))
        near, judged, may, d = np.array(rows, float).T
        dark = ~np.isnan(d)
        print(f"  {name}: {near.sum():.0f} of {len(near)} pairs close. Four hydrophones or more heard both in some minute in {judged.sum():.0f} pairs; three or more of them agree in {may.sum():.0f}")
        print(f"    cannot be told, only three hydrophones heard both in some minute and two agree: {dark.sum()} pairs, voices {np.nanmin(d):.2f} ms or more apart there; without these pairs {near[~dark].sum():.0f} of {np.sum(~dark)}")

if __name__ == "__main__":
    (count if len(sys.argv) == 3 else make)(*sys.argv[1:])

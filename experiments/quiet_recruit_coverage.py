"""Post-hoc coverage checks on sw061b for the quiet-wearer recruitment test.

Descriptive only, added after the PR #417 review (checks proposed by
@vezmenov). Section D of experiments/quiet-recruit-posthoc.md. Cannot change
the frozen primary or its verdict (evidence gap). Needs NumPy, SciPy and the
scorer in the same folder.
    python -I experiments/quiet_recruit_coverage.py "$D" [--as-released]
    python -I experiments/quiet_recruit_coverage.py --self-test
D1 compares the raw-label grid with the grid split into S01 sections. D2 and
D3 use the corrected grid (sw061b00 split into its S01 sections, now the
scorer's default); --as-released runs them on the raw-label grid (earlier
version).
"""
import argparse
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quiet_recruit as q  # noqa: E402

TAG, LONG = "sw061b", "sw061b00"
DIALOGUES = "S01/sperm-whale-dialogues.csv"
PRH = "S06/sw15_061bprh10.mat"
SHA = {DIALOGUES: "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
       PRH: "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861"}
WINDOWS = (30, 10, 5)   # post hoc
DEEP = 500.0            # post hoc, metres, |p|


def checked(root, rel):
    p = Path(root) / rel
    if hashlib.sha256(p.read_bytes()).hexdigest() != SHA[rel]:
        sys.exit(f"checksum mismatch: {rel}")
    return p


def counts(ps):
    """(fresh starts, fresh n, control starts, control n)."""
    return (sum(p["y"] for p in ps if p["fresh"]), sum(1 for p in ps if p["fresh"]),
            sum(p["y"] for p in ps if not p["fresh"]), sum(1 for p in ps if not p["fresh"]))


def fmt(c):
    a, n, b, m = c
    diff = 100 * (a / n - b / m) if n and m else float("nan")
    return f"fresh {a}/{n}, controls {b}/{m}, raw difference {diff:+.2f} percentage points"


def label_map(s01_rows, s19a_rows):
    """Map S19A rows (row, tag, TsTo string) to S01 REC labels on the same tag
    by exact decimal TsTo. Returns row -> label, plus the rows with no or an
    ambiguous match."""
    by_time = defaultdict(set)
    for rec, ts in s01_rows:
        by_time[rec[:6], Fraction(ts)].add(rec)
    out, bad = {}, []
    for row, tag, ts in s19a_rows:
        m = by_time.get((tag, Fraction(ts)), set())
        if len(m) == 1:
            out[row] = next(iter(m))
        else:
            bad.append((row, sorted(m)))
    return out, bad


def recent_start(p, starts, w):
    """A start on the same (tag, REC) stream in [t - w, t]. Past only."""
    return any(p["t"] - w <= s <= p["t"] for s in starts)


def far_from_both(p, starts):
    prev = max((s for s in starts if s <= p["t"]), default=None)
    nxt = min((s for s in starts if s > p["t"]), default=None)
    return prev is not None and nxt is not None and p["t"] - prev > 30 and nxt - p["t"] > 30


def depth_at(p, t):
    """Pressure sample on the nominal tag clock, 10 Hz, zero-based."""
    return float(p[math.floor(10 * t)])


def self_test():
    s01 = [("sw061b002", "10.5"), ("sw061b003", "20.25"), ("sw061b003", "20.250"),
           ("sw061b004", "30.1"), ("sw061b004", "40.0"), ("sw099a001", "40")]
    s19 = [(2, "sw061b", "10.50"), (3, "sw061b", "20.25"), (4, "sw061b", "30.1"),
           (5, "sw061b", "40"), (6, "sw061b", "99")]
    m, bad = label_map(s01, s19)
    assert m == {2: "sw061b002", 3: "sw061b003", 4: "sw061b004",
                 5: "sw061b004"}, m
    assert bad == [(6, [])], bad
    s01b = s01 + [("sw061b002", "30.1")]
    m, bad = label_map(s01b, s19)
    assert (4, ["sw061b002", "sw061b004"]) in bad and 4 not in m
    starts = [0.0, 50.0, 100.0]
    assert recent_start(dict(t=75.0), starts, 30) and not recent_start(dict(t=85.0), starts, 30)
    assert not recent_start(dict(t=49.9), starts, 5)       # a future start never counts
    assert recent_start(dict(t=55.0), starts, 5)           # edge t - w included
    assert far_from_both(dict(t=31.0), [0.0, 62.0]) and not far_from_both(dict(t=31.0), [0.0, 61.0])
    assert depth_at([0, 1, 2, 3], 0.29) == 2.0 and depth_at([0, 1, 2, 3], 0.3) == 3.0
    pts = [dict(fresh=1, y=1), dict(fresh=1, y=0), dict(fresh=0, y=1), dict(fresh=0, y=0)]
    assert counts(pts) == (1, 2, 1, 2)
    print("self-test passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--as-released", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    import numpy as np
    from scipy.io import loadmat

    raw_codas, tagdate = q.load(a.root, True)
    q.flag_duplicates(raw_codas, tagdate)
    raw = [p for p in q.build(raw_codas, tagdate) if p["reason"] is None and p["tag"] == TAG]
    if a.as_released:
        codas, pts = raw_codas, raw
    else:
        codas, _ = q.load(a.root, False)
        q.flag_duplicates(codas, tagdate)
        pts = [p for p in q.build(codas, tagdate) if p["reason"] is None and p["tag"] == TAG]
    grid = "raw-label grid (earlier version)" if a.as_released else "corrected grid"
    print(f"# Post-hoc coverage checks on {TAG} (descriptive; frozen verdict unchanged)")
    print(f"Raw-label grid: {len(raw)} retained points; {fmt(counts(raw))}")

    # D1. S01 labels inside the long S19A stream
    with checked(a.root, DIALOGUES).open(encoding="utf-8-sig", newline="") as f:
        s01 = [(r["REC"], r["TsTo"]) for r in csv.DictReader(f) if r["REC"].startswith(TAG)]
    s19 = [(c.row, c.tag, c.ts) for c in raw_codas if c.tag == TAG and c.label == LONG]
    m, bad = label_map(s01, s19)
    print(f"\n## D1. S01 REC labels for the {len(s19)} S19A rows of {LONG} "
          f"(tag + exact decimal TsTo)")
    print(f"unmatched or ambiguous: {len(bad)}")
    spans = defaultdict(list)
    for row, lab in m.items():
        spans[lab].append(row)
    for lab in sorted(spans):
        v = spans[lab]
        print(f"{lab}: S19A lines {min(v)}-{max(v)} (header = 1), {len(v)} rows, "
              f"contiguous {max(v) - min(v) + 1 == len(v)}")
    for c in raw_codas:
        if c.row in m:
            c.rec = m[c.row]
    p2 = [p for p in q.build(raw_codas, tagdate) if p["reason"] is None and p["tag"] == TAG]
    for c in raw_codas:        # back to the S19A labels
        c.rec = c.label
    by = Counter(p["rec"] for p in p2)
    for lab in sorted(spans):
        print(f"grid restarted at first + 30 s inside {lab}: {by.get(lab, 0)} retained")
    other = sum(v for k, v in by.items() if k not in spans)
    print(f"other {TAG} labels: {other} retained; tag total {len(p2)}; {fmt(counts(p2))}")
    sec = {lab: (min(c.start for c in raw_codas if c.row in v),
                 max(c.start for c in raw_codas if c.row in v))
           for lab, v in ((lab, set(v)) for lab, v in spans.items())}
    gap = [p for p in raw if p["rec"] == LONG
           and not any(lo <= p["t"] <= hi for lo, hi in sec.values())]
    print(f"raw-label points between S01 sections: {len(gap)} "
          f"(y=0 {sum(p['y'] == 0 for p in gap)}, y=1 {sum(p['y'] == 1 for p in gap)})")
    print(f"\nD2 and D3 below use the {grid}: {len(pts)} points; {fmt(counts(pts))}")

    # D2. Recent annotation activity on the original grid
    starts = defaultdict(list)
    for c in codas:
        starts[c.tag, c.rec].append(c.start)
    far = sum(far_from_both(p, starts[p["tag"], p["rec"]]) for p in pts)
    print(f"\n## D2. Recent annotation activity ({grid})")
    print(f"points more than 30 s from both adjacent annotated starts: {far}/{len(pts)}")
    for w in WINDOWS:
        k = [p for p in pts if recent_start(p, starts[p["tag"], p["rec"]], w)]
        print(f"keep points with an annotated start on the same REC in [t-{w}, t]: "
              f"{len(k)} points; {fmt(counts(k))}")

    # D3. Pre-cue depth on the nominal tag clock
    d = loadmat(checked(a.root, PRH), squeeze_me=True, variable_names=["p", "fs"])
    if d["fs"] != 10:
        sys.exit("expected 10 Hz pressure")
    pr = np.asarray(d["p"], float)
    if max(p["t"] for p in pts) * 10 >= len(pr):
        sys.exit("grid runs past the pressure record")
    deep = [p for p in pts if abs(depth_at(pr, p["t"])) > DEEP]
    shallow = [p for p in pts if abs(depth_at(pr, p["t"])) <= DEEP]
    print(f"\n## D3. Depth at t (|p| > {DEEP:.0f} m, p[floor(10 t)], nominal tag clock, {grid})")
    print(f"deep points: {len(deep)}/{len(pts)}; {fmt(counts(deep))}")
    print(f"points at or above {DEEP:.0f} m: {len(shallow)}; {fmt(counts(shallow))}")


if __name__ == "__main__":
    main()

"""Post-hoc checks on 2015-03-02 for the quiet-wearer recruitment test.

Implements experiments/quiet-recruit-posthoc.md. Exploratory; cannot change
the frozen verdict. Needs NumPy and the scorer in the same folder.
    python -I experiments/quiet_recruit_posthoc.py "$D" [--rotations 1000] [--as-released]
By default the S19A label sw061b00 is split into its S01 sections first (post
hoc correction, see quiet_recruit.py); --as-released keeps the raw label
(earlier version).
"""
import argparse
import csv
import random
import statistics
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quiet_recruit as q  # noqa: E402

DATE = "2015-03-02"
BAND = Fraction(1, 10)


def file_scores(pts, key, lab=None):
    """Leave one REC out. Returns dict rec -> (n, starts, brier)."""
    recs = sorted({p["rec"] for p in pts})
    out = {}
    for r in recs:
        tr = [i for i, p in enumerate(pts) if p["rec"] != r]
        te = [i for i, p in enumerate(pts) if p["rec"] == r]
        def mat(idx):
            X = np.array([pts[i]["x"] for i in idx], float)
            if key is not None:
                v = [pts[i][key] if lab is None else lab[i] for i in idx]
                X = np.column_stack([X, np.array(v, float)])
            return X, np.array([pts[i]["y"] for i in idx], float)
        X, y = mat(tr)
        T, yt = mat(te)
        m = q.fit(X, y)
        out[r] = (len(te), int(yt.sum()), float(np.mean((q.predict(m, T) - yt) ** 2)))
    return out


def summary(b0, b1):
    with_start = [r for r in b0 if b0[r][1] > 0]
    fm = statistics.mean(b0[r][2] - b1[r][2] for r in with_start)
    n = sum(b0[r][0] for r in b0)
    pw = sum(b0[r][0] * (b0[r][2] - b1[r][2]) for r in b0) / n
    return fm, pw, len(with_start)


def ipi_median(row):
    vals = []
    for k in range(1, 41):
        s = (row.get(f"IPI{k}") or "").strip()
        if not s:
            continue
        try:
            v = Fraction(s)
        except (ValueError, ZeroDivisionError):
            continue
        if v > 0 and v != 65535:
            vals.append(v)
    if len(vals) < 3:
        return None
    vals.sort()
    m = len(vals)
    return vals[m // 2] if m % 2 else (vals[m // 2 - 1] + vals[m // 2]) / 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--rotations", type=int, default=1000)
    ap.add_argument("--as-released", action="store_true")
    a = ap.parse_args()
    codas, tagdate = q.load(a.root, a.as_released)
    q.flag_duplicates(codas, tagdate)
    pts = [p for p in q.build(codas, tagdate) if p["reason"] is None and p["date"] == DATE]
    pts.sort(key=lambda p: (p["tag"], p["rec"], p["k"]))
    print(f"# Post-hoc, {DATE} only (exploratory; frozen verdict unchanged)")
    print("tag views:", sorted({p["tag"] for p in pts}), "| points", len(pts),
          "| files", len({p["rec"] for p in pts}),
          "| starts (Y=1 points)", sum(p["y"] for p in pts))

    for (tag, rec) in sorted({(p["tag"], p["rec"]) for p in pts}):
        ts = sorted(c.start for c in codas if c.tag == tag and c.rec == rec)
        gap = max((b - a for a, b in zip(ts, ts[1:])), default=0.0)
        print(f"stream {tag} {rec}: {len(ts)} rows, starts {ts[0]:.1f}-{ts[-1]:.1f} s "
              f"(span {ts[-1] - ts[0]:.1f} s, longest gap between starts {gap:.1f} s), "
              f"{sum(1 for p in pts if p['rec'] == rec)} retained points")
    spans = defaultdict(list)
    for c in codas:
        spans[c.tag, c.rec].append(c.start)
    long_ = sorted(f"{t}/{r}" for (t, r), v in spans.items() if max(v) - min(v) > 600)
    print(f"REC labels on all tags: {len(spans)}; spanning more than 600 s: {long_}")
    allkept = [p for p in q.build(codas, tagdate) if p["reason"] is None]
    from_long = {c.rec for c in codas if c.label == "sw061b00"}
    print(f"share of all retained points (every date) in S19A label sw061b00 "
          f"(streams {sorted(from_long)}): "
          f"{sum(p['rec'] in from_long for p in allkept)}/{len(allkept)}")

    # A. leave-one-REC-out
    b0 = file_scores(pts, None)
    b1 = file_scores(pts, "fresh")
    bp = file_scores(pts, "old")
    print("\n## A. Leave one REC out")
    print("REC | points | Y=1 points | fresh points | Brier base | fresh | placebo")
    for r in sorted(b0):
        nf = sum(p["fresh"] for p in pts if p["rec"] == r)
        print(f"{r} | {b0[r][0]} | {b0[r][1]} | {nf} | {b0[r][2]:.6f} | {b1[r][2]:.6f} | {bp[r][2]:.6f}")
    fm, pw, nw = summary(b0, b1)
    pfm, ppw, _ = summary(b0, bp)
    wins = sum(b0[r][2] - b1[r][2] > 0 for r in b0 if b0[r][1] > 0)
    pwins = sum(b0[r][2] - bp[r][2] > 0 for r in b0 if b0[r][1] > 0)
    print(f"Fresh gain: mean over {nw} files with a start {fm:+.6f} ({wins}/{nw} positive); "
          f"point-weighted {pw:+.6f}")
    print(f"Placebo gain: mean over files with a start {pfm:+.6f} ({pwins}/{nw} positive); "
          f"point-weighted {ppw:+.6f}")
    groups = defaultdict(list)
    for i, p in enumerate(pts):
        groups[p["tag"], p["rec"]].append(i)
    rng = random.Random(q.SEED)
    null = []
    base = np.array([p["fresh"] for p in pts], float)
    for _ in range(a.rotations):
        lab = base.copy()
        for idx in groups.values():
            m = len(idx)
            if m < 2:
                continue
            off = rng.randint(1, m - 1)
            vals = [base[i] for i in idx]
            for j, i in enumerate(idx):
                lab[i] = vals[(j - off) % m]
        null.append(summary(b0, file_scores(pts, "fresh", lab))[0])
    p = (1 + sum(v >= fm - 1e-15 for v in null)) / (1 + len(null))
    print(f"Rotation null ({len(null)} draws): p = {p:.4f}, null mean {statistics.mean(null):+.6f}")
    g = defaultdict(list)
    for x in pts:
        g[x["rec"]].append(x)
    print(f"MH risk difference fresh - not fresh, stratified by REC: {q.mh(g.values()):+.4f}")
    old_rd = q.mh([[dict(x, fresh=x['old']) for x in v] for v in g.values()])
    print(f"Same for the placebo (old) indicator: {old_rd:+.4f}")

    # B. event-time counts
    print("\n## B. Event-time counts (quiet-wearer starts)")
    ev = [e for e in q.wearer_events(codas, tagdate) if e["date"] == DATE]
    byrow = {c.row: c for c in codas}
    share8, share18 = {}, {}
    for (tag, rec), idx in groups.items():
        st = [c for c in codas if c.tag == tag and c.rec == rec and c.focal == 0 and c.end is not None]
        ts = [pts[i]["t"] for i in idx]
        share8[tag, rec] = statistics.mean(any(t - 8 <= c.end < t for c in st) for t in ts)
        share18[tag, rec] = statistics.mean(any(t - 18 <= c.end < t - 10 for c in st) for t in ts)
    o8 = o18 = 0
    e8 = e18 = 0.0
    cue_pairs = []
    print("S19A row | REC | start | latest non-wearer end before (s) | 0-8 s | 10-18 s")
    for e in ev:
        c = byrow[e["row"]]
        st = [x for x in codas if x.tag == c.tag and x.rec == c.rec and x.focal == 0
              and x.end is not None and x.end <= c.start]
        in8 = [x for x in st if c.start - 8 <= x.end < c.start]
        in18 = [x for x in st if c.start - 18 <= x.end < c.start - 10]
        o8 += bool(in8)
        o18 += bool(in18)
        key = (c.tag, c.rec)
        if key not in share8:
            print(f"{e['row']} | {c.rec} | {c.start:.3f} | stream has no retained grid point; skipped")
            continue
        e8 += share8[key]
        e18 += share18[key]
        if in8:
            cue_pairs.append((max(in8, key=lambda x: x.end), c))
        since = e["since"]
        print(f"{e['row']} | {c.rec} | {c.start:.3f} | "
              f"{'none' if since is None else f'{since:.2f}'} | {len(in8)} | {len(in18)}")
    print(f"Observed with a non-wearer coda ending 0-8 s before: {o8}/{len(ev)} "
          f"(expected {e8:.2f} from the share of quiet grid time)")
    print(f"Observed 10-18 s before (placebo): {o18}/{len(ev)} (expected {e18:.2f})")

    # C. IPI of the cue coda against the wearer's starting coda
    print("\n## C. Cue coda IPI against the wearer's starting coda (exact decimals)")
    rows = {}
    with q.checked(a.root, q.S19A).open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            rows[i] = r
    within = known = 0
    for cue, w in cue_pairs:
        ci, wi = ipi_median(rows[cue.row]), ipi_median(rows[w.row])
        if ci is None or wi is None:
            print(f"cue row {cue.row} / wearer row {w.row}: IPI missing")
            continue
        known += 1
        d = ci - wi
        inside = abs(d) <= BAND
        within += inside
        print(f"cue row {cue.row} ({float(ci):.4f} ms) / wearer row {w.row} ({float(wi):.4f} ms): "
              f"diff {float(d):+.4f} ms, {'within' if inside else 'outside'} 0.10 ms")
    print(f"Within 0.10 ms: {within} of {known} pairs with IPI")


if __name__ == "__main__":
    main()

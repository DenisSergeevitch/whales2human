"""Separately written recount of s62r_end_level.py (no shared code beyond numpy/scipy/xlrd/soundfile).

Usage:
  python3 -I experiments/s62r_end_level_check.py XLS_DIR WAV_DIR

Re-reads the sheets and WAVs, re-derives kept rows, levels, floors, crowding,
encounter groups, the three scores, the group bootstrap and the verdict.
"""
import hashlib
import os
import re
import sys

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, hilbert, sosfiltfilt  # noqa: F401

MANIFEST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "paired-opening.sha256")


def digests():
    d = {}
    with open(MANIFEST) as fh:
        for ln in fh:
            h, name = ln.split()
            if name.startswith("Remote/"):
                d[name[7:]] = h
    return d


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def sheets(xls_dir, dg):
    out = []  # (file, idx, times)
    for name in sorted(k for k in dg if k.endswith(".xls")):
        p = os.path.join(xls_dir, name)
        assert sha(p) == dg[name], name
        sh = xlrd.open_workbook(p).sheet_by_index(0)
        for i in range(sh.nrows):
            vals = [v for v in sh.row_values(i) if v != ""]
            out.append((name[:-4], i, vals))
    return out


def keep(rows):
    kept, seen, dupmap = [], {}, {}
    for f, i, t in rows:
        g = [round(b - a, 6) for a, b in zip(t, t[1:])]
        if min(g, default=1) <= 0:
            continue
        hit = None
        for (ff, ii, gg) in seen.get(len(t), []):
            if max([abs(x - y) for x, y in zip(g, gg)] or [0]) < 0.002:
                hit = (ff, ii)
                break
        if hit:
            dupmap.setdefault(hit, set()).add((f, i))
            continue
        seen.setdefault(len(t), []).append((f, i, g))
        kept.append((f, i, t))
    return kept, dupmap


def audio(wav_dir, f, dg):
    p = os.path.join(wav_dir, f + ".WAV")
    assert sha(p) == dg[f + ".WAV"], f
    x, fs = sf.read(p, always_2d=True)
    x = x.mean(axis=1)
    sos = butter(4, [2000, 24000], btype="bandpass", fs=fs, output="sos")
    return sosfiltfilt(sos, x), fs


def peak_db(x, fs, t):
    c = int(round(t * fs))
    a, b = c - int(round(0.002 * fs)), c + int(round(0.004 * fs))
    # the scorer also requires the envelope window (+8 ms after the pulse) to fit
    if a - int(round(0.0005 * fs)) < 0 or b + int(round(0.008 * fs)) >= len(x):
        return None
    return 20 * np.log10(max(np.max(np.abs(x[a:b + 1])), 1e-12))


def groups_of(encs):
    by = {}
    for e in sorted(encs, key=lambda e: (e.split("-")[0], int(e.split("-")[1]))):
        y, n = e.split("-")
        by.setdefault(y, []).append(int(n))
    g = {}
    for y, nums in by.items():
        start = prev = nums[0]
        members = [nums[0]]
        chains = []
        for n in nums[1:]:
            if n - prev <= 5:
                members.append(n)
            else:
                chains.append(members)
                members = [n]
            prev = n
        chains.append(members)
        for ch in chains:
            label = f"{y}-{ch[0]:03d}" if len(ch) == 1 else f"{y}-{ch[0]:03d}..{ch[-1]:03d}"
            for n in ch:
                g[f"{y}-{n:03d}"] = label
    return g


def evaluate(rows):
    """rows: list of dicts with lv, F. Returns E_end, E_start, trend."""
    d = []
    for r in rows:
        lv = r["lv"]
        for k in range(1, len(lv) - 2):
            d.append(lv[k] - lv[k + 1])
    d = np.array(d)
    pe, ps, tr = [], [], 0
    for r in rows:
        lv, F = r["lv"], r["F"]
        me, mst = lv[-1] - F, lv[0] - F
        pe.append(1.0 if me <= 0 else float(np.mean(d >= me)))
        ps.append(1.0 if mst <= 0 else float(np.mean(-d >= mst)))
        tr += lv[-1] + min(0.0, lv[-1] - lv[-2]) <= F
    return float(np.mean(pe)), float(np.mean(ps)), tr / len(rows)


def main(xls_dir, wav_dir):
    dg = digests()
    allrows = sheets(xls_dir, dg)
    kept, dupmap = keep(allrows)
    print(f"kept {len(kept)} of {len(allrows)} rows")
    per_file = {}
    for f, i, t in allrows:
        per_file.setdefault(f, []).append((i, t))
    recs, n_crowd, n_short, n_meas = [], 0, 0, 0
    cur, x, fs = None, None, None
    for f, i, t in kept:
        if len(t) < 4:
            n_short += 1
            continue
        if f != cur:
            x, fs = audio(wav_dir, f, dg)
            cur = f
        lv = [peak_db(x, fs, s) for s in t]
        if None in lv:
            n_meas += 1
            continue
        excl = {(f, i)} | dupmap.get((f, i), set())
        oth = np.array([s for j, tt in per_file[f] if (f, j) not in excl for s in tt])
        if oth.size and (np.abs(oth - t[0]).min() < 0.010 or np.abs(oth - t[-1]).min() < 0.010):
            n_crowd += 1
            continue
        recs.append(dict(f=f, i=i, lv=lv, enc=re.sub(r"[a-z]$", "", f)))
    print(f"short {n_short}, unmeasurable {n_meas}, crowded {n_crowd}, eligible {len(recs)}")
    g = groups_of({r["enc"] for r in recs})
    for r in recs:
        r["g"] = g[r["enc"]]
    fi, gi = {}, {}
    for r in recs:
        fi.setdefault(r["f"], []).extend(r["lv"][1:-1])
        gi.setdefault(r["g"], []).extend(r["lv"][1:-1])
    use = []
    for r in recs:
        pool = fi[r["f"]] if len(fi[r["f"]]) >= 20 else (gi[r["g"]] if len(gi[r["g"]]) >= 20 else None)
        if pool is None:
            continue
        r["F"] = float(np.percentile(pool, 5))
        use.append(r)
    print(f"scored {len(use)}, groups {len({r['g'] for r in use})}")
    e, s, tr = evaluate(use)
    print(f"E_end {e:.4f} E_start {s:.4f} trend {tr:.4f}")
    gl = sorted({r["g"] for r in recs})
    byg = {k: [r for r in use if r["g"] == k] for k in gl}
    rng = np.random.default_rng(7)
    be, bd = [], []
    for _ in range(4000):
        pick = [r for k in rng.choice(gl, len(gl)) for r in byg[k]]
        if not pick:
            continue
        a, b, _ = evaluate(pick)
        be.append(a)
        bd.append(a - b)
    lo, hi = np.percentile(be, [2.5, 97.5])
    dlo, dhi = np.percentile(bd, [2.5, 97.5])
    print(f"bootstrap ({len(be)} draws, numpy seed 7): E_end [{lo:.4f}, {hi:.4f}], E_end-E_start [{dlo:+.4f}, {dhi:+.4f}]")
    lmax = max(evaluate([r for r in use if r["g"] != k])[0] for k in gl if byg[k])
    print(f"leave-one-group-out max E_end {lmax:.4f}")
    if e <= 0.10 and hi <= 0.15 and tr <= 0.10 and lmax <= 0.15:
        v = "FAINT TAIL RULED OUT on S62R"
    elif e >= 0.30 and e - s >= 0.10 and dlo > 0:
        v = "FAINT TAIL SUPPORTED"
    else:
        v = "INCONCLUSIVE"
    print(f"VERDICT (recount): {v}")

    # ---- POST HOC AFTER REVIEW (2026-12-23): recount the sensitivities, split and baseline too.
    spans = {}
    for f, i, t in kept:
        spans.setdefault(f, []).append((i, t[0], t[-1]))
    for r in use:
        t = dict((i, tt) for i, tt in per_file[r["f"]])[r["i"]]
        r["t0"], r["t1"], r["n"] = t[0], t[-1], len(t)
        r["ov"] = any(j != r["i"] and a < r["t1"] and r["t0"] < b for j, a, b in spans[r["f"]])
        g = np.diff(t)
        r["slow"] = bool(g[-1] >= 1.5 * np.median(g[:-1]))

    def refloor(q=None):
        out = []
        for r in use:
            pool = fi[r["f"]] if len(fi[r["f"]]) >= 20 else gi[r["g"]]
            out.append(dict(r, F=float(np.min(pool)) if q is None else float(np.percentile(pool, q))))
        return out

    def show(label, rows):
        a, b, c = evaluate(rows)
        print(f"  {label}: rows {len(rows)} E_end {a:.4f} E_start {b:.4f} trend {c:.4f}")
    print("SENSITIVITIES AND SPLITS (recount, post hoc after review)")
    show("S1 floor 1st percentile", refloor(1))
    show("S1 floor minimum", refloor(None))
    show("S3 no overlapping rows", [r for r in use if not r["ov"]])
    sizes = {k: len(v) for k, v in byg.items()}
    big = max(sizes, key=sizes.get)
    show(f"S4 without largest group ({sizes[big]} rows)", [r for r in use if r["g"] != big])
    show("S5 n >= 5", [r for r in use if r["n"] >= 5])
    show("slowed ending", [r for r in use if r["slow"]])
    show("other ending", [r for r in use if not r["slow"]])
    show("baseline: last click removed (n >= 5)", [dict(r, lv=r["lv"][:-1]) for r in use if r["n"] >= 5])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])

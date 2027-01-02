"""Does a marked S62R row end where its clicks fade below the marking floor? See s62r-end-level-plan.md.

Usage:
  python3 -I experiments/s62r_end_level.py XLS_DIR WAV_DIR

XLS_DIR holds the 33 Haifa .xls sheets and WAV_DIR the 33 .WAV files named in
paired-opening.sha256 (both hash-checked by the imported loaders). Levels in dB,
file-relative. Prints counts only; nothing is written.
"""
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import remote_shortage as rs  # noqa: E402  (band-pass, encounter groups; unchanged)
import s62r_seven_merge as sm  # noqa: E402  (click level, wav loader; unchanged)
import w04_remote as w4  # noqa: E402  (#1058 kept rows; unchanged)

MIN_N = 4
CROWD = 0.010        # s: first/last click this close to another row's click -> excluded
FLOOR_Q = 5.0        # percentile of interior levels
MIN_INTERIOR = 20
SLOW = 1.5
SEED = 20261223
DRAWS = 10_000
LOCAL_DB = 6.0
LOCAL_WIN = (0.020, 0.220)


def noise_db(y, rate, t0, t1):
    i0, i1 = max(0, round(t0 * rate)), min(len(y), round(t1 * rate))
    if i1 - i0 < 10:
        return None
    return 20 * np.log10(max(float(np.median(np.abs(y[i0:i1]))), 1e-12))


def collect(xls_dir, wav_dir):
    rows, dropped, bad = w4.build(xls_dir)
    dup_of = defaultdict(set)
    for a, b in dropped:
        dup_of[b].add(a)
    all_rows = defaultdict(list)
    for file, i, t in w4.read_rows(xls_dir):
        all_rows[file].append((f"{file}:{i}", np.array(t)))
    want = sm.wav_manifest()
    print(f"kept rows {len(rows)}, dropped duplicates {len(dropped)}, bad order {len(bad)}; "
          f"max clicks per kept row {max(r['n'] for r in rows)}")
    by_file = defaultdict(list)
    for r in rows:
        by_file[r["file"]].append(r)
    recs, excl = [], defaultdict(list)
    for file in sorted(by_file):
        y, rate = sm.load_wav(wav_dir, file, want)
        dur = len(y) / rate
        for r in by_file[file]:
            key = f"{file}:{r['row']}"
            if r["n"] < MIN_N:
                excl["n<4"].append(key)
                continue
            t = dict(all_rows[file])[key]
            ms = [sm.click_measure(y, rate, x) for x in t]
            if any(m is None for m in ms):
                excl["unmeasurable"].append(key)
                continue
            skip = {key} | dup_of[key]
            others = np.concatenate([tt for k, tt in all_rows[file] if k not in skip] or [np.array([])])
            crowded = len(others) and (np.min(np.abs(others - t[0])) < CROWD or np.min(np.abs(others - t[-1])) < CROWD)
            if crowded:
                excl["crowded end"].append(key)
                continue
            lv = [m["level"] for m in ms]
            gaps = np.diff(t)
            n_end = noise_db(y, rate, t[-1] + LOCAL_WIN[0], min(dur, t[-1] + LOCAL_WIN[1]))
            n_start = noise_db(y, rate, max(0.0, t[0] - LOCAL_WIN[1]), t[0] - LOCAL_WIN[0])
            recs.append(dict(key=key, file=file, n=r["n"], lv=lv, overlap=r["overlap"], enc=rs.encounter(file),
                             slowed=bool(gaps[-1] >= SLOW * np.median(gaps[:-1])), n_end=n_end, n_start=n_start))
    groups = rs.merged({r["enc"] for r in recs})
    for r in recs:
        r["group"] = groups[r["enc"]]
    return recs, excl


def floors(recs, q=FLOOR_Q, how="pct"):
    """Per-file floor from interior clicks; files with < MIN_INTERIOR borrow their group's pool."""
    f_int, g_int = defaultdict(list), defaultdict(list)
    for r in recs:
        f_int[r["file"]].extend(r["lv"][1:-1])
        g_int[r["group"]].extend(r["lv"][1:-1])

    def stat(v):
        return float(np.min(v)) if how == "min" else float(np.percentile(v, q))
    out = {}
    for r in recs:
        if len(f_int[r["file"]]) >= MIN_INTERIOR:
            out[r["key"]] = stat(f_int[r["file"]])
        elif len(g_int[r["group"]]) >= MIN_INTERIOR:
            out[r["key"]] = stat(g_int[r["group"]])
        else:
            out[r["key"]] = None
    return out


def drops(recs):
    d = []
    for r in recs:
        lv = r["lv"]
        d.extend(lv[k] - lv[k + 1] for k in range(1, len(lv) - 2))
    return np.sort(np.array(d))


def tail_frac(sorted_d, m):
    if m <= 0:
        return 1.0
    return float(len(sorted_d) - np.searchsorted(sorted_d, m, side="left")) / len(sorted_d)


def score(recs, fl, local=False):
    use = [r for r in recs if fl.get(r["key"]) is not None]
    if local:
        use = [r for r in use if r["n_end"] is not None and r["n_start"] is not None]
    if not use:
        return None
    d = drops(use)
    back = np.sort(-d)
    pe, ps, trend, below, me, mst = [], [], 0, 0, [], []
    for r in use:
        lv = r["lv"]
        fe = r["n_end"] + LOCAL_DB if local else fl[r["key"]]
        fs = r["n_start"] + LOCAL_DB if local else fl[r["key"]]
        m_end, m_start = lv[-1] - fe, lv[0] - fs
        me.append(m_end)
        mst.append(m_start)
        pe.append(tail_frac(d, m_end))
        ps.append(tail_frac(back, m_start))
        trend += (lv[-1] + min(0.0, lv[-1] - lv[-2])) <= fe
        below += m_end <= 0
    n = len(use)
    return dict(n=n, E_end=float(np.mean(pe)), E_start=float(np.mean(ps)), trend=trend / n, below=below / n,
                med_end=float(np.median(me)), med_start=float(np.median(mst)),
                med_diff=float(np.median(np.array(me) - np.array(mst))), drops=len(d),
                files=len({r["file"] for r in use}), groups=len({r["group"] for r in use}))


def line(label, s):
    if s is None:
        print(f"  {label}: no rows")
        return
    print(f"  {label}: rows {s['n']} (files {s['files']}, groups {s['groups']}, drops {s['drops']}) "
          f"E_end {s['E_end']:.4f}  E_start {s['E_start']:.4f}  trend {s['trend']:.4f}  below {s['below']:.4f}  "
          f"median M_end {s['med_end']:.1f} dB  M_start {s['med_start']:.1f} dB  M_end-M_start {s['med_diff']:+.1f} dB")


def main(xls_dir, wav_dir):
    recs, excl = collect(xls_dir, wav_dir)
    print("\nEXCLUSIONS")
    for k, v in excl.items():
        print(f"  {k}: {len(v)}" + (f"  {', '.join(v)}" if k != "n<4" else ""))
    fl = floors(recs)
    abst = [r["key"] for r in recs if fl[r["key"]] is None]
    print(f"  abstain (no floor): {len(abst)} {' '.join(abst)}")
    print(f"eligible rows {len(recs)}; by n: { {n: sum(r['n'] == n for r in recs) for n in sorted({r['n'] for r in recs})} }")

    print("\nPRIMARY (floor = 5th percentile of interior levels per file)")
    main_s = score(recs, fl)
    line("all", main_s)

    gl = sorted({r["group"] for r in recs})
    gr = {g: [r for r in recs if r["group"] == g] for g in gl}
    rng = random.Random(SEED)
    be, bd = [], []
    for _ in range(DRAWS):
        pick = []
        for _ in gl:
            pick.extend(gr[rng.choice(gl)])
        # duplicate rows get distinct keys so floors stay per file of origin
        s = score(pick, fl)
        be.append(s["E_end"])
        bd.append(s["E_end"] - s["E_start"])
    be.sort()
    bd.sort()
    lo, hi = be[int(0.025 * DRAWS)], be[int(0.975 * DRAWS) - 1]
    dlo, dhi = bd[int(0.025 * DRAWS)], bd[int(0.975 * DRAWS) - 1]
    print(f"  bootstrap over {len(gl)} encounter groups: E_end 95% [{lo:.4f}, {hi:.4f}]; "
          f"E_end-E_start {main_s['E_end'] - main_s['E_start']:+.4f} 95% [{dlo:+.4f}, {dhi:+.4f}]")
    logo = []
    for g in gl:
        s = score([r for r in recs if r["group"] != g], fl)
        logo.append((s["E_end"], g))
    print(f"  leave-one-group-out E_end: {min(logo)[0]:.4f} (without {min(logo)[1]}) to {max(logo)[0]:.4f} (without {max(logo)[1]})")

    print("\nPER GROUP")
    for g in gl:
        line(g, score(gr[g], fl))

    e, t = main_s["E_end"], main_s["trend"]
    lmax = max(logo)[0]
    if e <= 0.10 and hi <= 0.15 and t <= 0.10 and lmax <= 0.15:
        verdict = "FAINT TAIL RULED OUT on S62R"
    elif e >= 0.30 and e - main_s["E_start"] >= 0.10 and dlo > 0:
        verdict = "FAINT TAIL SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"
    print(f"\nVERDICT: {verdict}")

    print("\nDESCRIPTIVE")
    line("slowed ending", score([r for r in recs if r["slowed"]], fl))
    line("other ending", score([r for r in recs if not r["slowed"]], fl))
    for n in sorted({r["n"] for r in recs}):
        line(f"n={n}", score([r for r in recs if r["n"] == n], fl))

    print("\nSENSITIVITIES (do not change the verdict)")
    line("S1 floor 1st percentile", score(recs, floors(recs, q=1.0)))
    line("S1 floor minimum", score(recs, floors(recs, how="min")))
    line("S2 local floor N_loc + 6 dB", score(recs, fl, local=True))
    line("S3 no overlapping rows", score([r for r in recs if not r["overlap"]], fl))
    big = max(gl, key=lambda g: len(gr[g]))
    line(f"S4 without largest group {big}", score([r for r in recs if r["group"] != big], fl))
    line("S5 n >= 5", score([r for r in recs if r["n"] >= 5], fl))

    print("\nINSTRUMENT: floor minus median local noise after the last click, per file (dB)")
    for f in sorted({r["file"] for r in recs}):
        rr = [r for r in recs if r["file"] == f and r["n_end"] is not None]
        if rr and fl[rr[0]["key"]] is not None:
            print(f"  {f}: rows {len(rr)}, F - N_loc {fl[rr[0]['key']] - float(np.median([r['n_end'] for r in rr])):.1f}")

    print("\nROWS AT OR BELOW THE FLOOR AT THE END (key, n, M_end, M_start, last step)")
    for r in recs:
        f = fl[r["key"]]
        if f is not None and r["lv"][-1] - f <= 0:
            print(f"  {r['key']} n={r['n']} M_end {r['lv'][-1] - f:.1f} M_start {r['lv'][0] - f:.1f} "
                  f"step {r['lv'][-1] - r['lv'][-2]:+.1f}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])

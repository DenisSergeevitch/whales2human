"""Are the S62R rows cut at a seven-click ceiling? See s62r-seven-ceiling-plan.md.

Usage:
  python3 -I experiments/s62r_seven_ceiling.py XLS_DIR WAV_DIR

XLS_DIR holds the 33 Haifa .xls sheets and WAV_DIR the 33 .WAV files named in
paired-opening.sha256 (both are hash-checked). Times in seconds unless named ms.
Prints counts only; nothing is written.
"""
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from scipy.signal import hilbert  # noqa: E402

import remote_shortage as rs  # noqa: E402  (T-1056 instrument, unchanged)
import s62r_seven_merge as sm  # noqa: E402  (#1178 mirror search, unchanged)
import w04_remote as w4  # noqa: E402  (#1058 kept rows, unchanged)

SEP = sm.SEP            # 0.10 ms match tolerance
TOL_SENS = 0.05         # sensitivity tolerance (ms)
NEAR = 0.005            # 5 ms: recovered / excluded
SEED = 20261222
DRAWS = 10_000
GATE = 0.50
THRESH = 0.15
CHAIN = 5


def search(y, rate, times, ms, all_clicks, before=False):
    """Same window, threshold, suppression and exclusion as sm.mirror; returns L and the
    (time, IPI ms or None) of every surviving candidate, so that tolerances can vary."""
    gaps = [b - a for a, b in zip(times, times[1:])]
    L = min(1.0, 2 * max(gaps))
    if before:
        lo_t, hi_t = times[0] - 0.020 - L, times[0] - 0.020
    else:
        lo_t, hi_t = times[-1] + 0.020, times[-1] + L
    i0, i1 = max(1, round(lo_t * rate)), min(len(y) - 2, round(hi_t * rate))
    if i1 <= i0:
        return L, []
    env = np.abs(hilbert(y[i0 - 1: i1 + 2]))
    loc = [j for j in range(1, len(env) - 1) if env[j] >= env[j - 1] and env[j] > env[j + 1]]
    thr = 0.5 * float(np.median([abs(y[m["k"]]) for m in ms]))
    cand = []
    w = round(0.001 * rate)
    for j in loc:
        s = i0 - 1 + j
        a, b = max(0, s - w), min(len(y), s + w + 1)
        peak = float(np.max(np.abs(y[a:b])))
        if peak >= thr:
            cand.append((peak, s / rate))
    cand.sort(reverse=True)
    kept = []
    for peak, t in cand:
        if all(abs(t - u) >= 0.010 for _, u in kept):
            kept.append((peak, t))
    out = []
    for _, t in kept:
        if len(all_clicks) and np.min(np.abs(all_clicks - t)) < NEAR:
            continue
        out.append((t, rs.coda_ipi(y, rate, [t])[0]))
    return L, out


def matches(cands, ipi, tol=SEP):
    return sorted(t for t, c in cands if c is not None and abs(c - ipi) < tol)


def chain(y, rate, times, ms, all_clicks, ipi):
    """Extra clicks found by repeating the after search from each earliest match."""
    t = list(times)
    extra = 0
    for _ in range(CHAIN):
        _, c = search(y, rate, t, ms, all_clicks)
        m = matches(c, ipi)
        if not m:
            break
        t.append(m[0])
        extra += 1
    return extra


def row_record(y, rate, t, raw, file, row):
    rec = dict(file=file, row=row, n=len(t))
    c = rs.coda(y, rate, t)
    if not c["reliable"]:
        rec["status"] = "ipi"
        return rec
    ms = [sm.click_measure(y, rate, x) for x in t]
    if any(m is None for m in ms):
        rec["status"] = "edge"
        return rec
    gaps = [b - a for a, b in zip(t, t[1:])]
    L = min(1.0, 2 * max(gaps))
    if t[0] - 0.020 - L < 0 or t[-1] + L > (len(y) - 2) / rate:
        rec["status"] = "window"
        return rec
    rec["status"] = "ok"
    rec["ipi"] = c["ipi"]
    _, after = search(y, rate, t, ms, raw)
    _, before = search(y, rate, t, ms, raw, before=True)
    # cross-check against the imported #1178 function
    a_sm, _ = sm.mirror(y, rate, t, ms, raw, c["ipi"])
    d_sm, _ = sm.mirror(y, rate, t, ms, raw, c["ipi"], before=True)
    ma, mb = matches(after, c["ipi"]), matches(before, c["ipi"])
    if (a_sm, d_sm) != (len(ma), len(mb)):
        raise SystemExit(f"mirror mismatch at {file}:{row}")
    rec.update(after=len(ma), before=len(mb), first_after=(ma[0] - t[-1]) if ma else None,
               last_gap=gaps[-1], L=L,
               after05=len(matches(after, c["ipi"], TOL_SENS)),
               before05=len(matches(before, c["ipi"], TOL_SENS)))
    rec["chain"] = chain(y, rate, t, ms, raw, c["ipi"]) if ma else 0
    # recall: hide the last click
    rec["recall"] = None
    if len(t) >= 5:
        t2 = t[:-1]
        c2 = rs.coda(y, rate, t2)
        hidden = t[-1]
        others = raw[np.abs(raw - hidden) > 1e-9]
        shared = bool(len(others) and np.min(np.abs(others - hidden)) < NEAR)
        if not c2["reliable"]:
            rec["recall"] = "ipi"
        elif shared:
            rec["recall"] = "shared"
        else:
            ms2 = ms[:-1]
            g2 = [b - a for a, b in zip(t2, t2[1:])]
            L2 = min(1.0, 2 * max(g2))
            if hidden > t2[-1] + L2:
                rec["recall"] = "outside"
            else:
                _, cand2 = search(y, rate, t2, ms2, others)
                m2 = matches(cand2, c2["ipi"])
                rec["recall"] = any(abs(m - hidden) < NEAR for m in m2)
    return rec


def rate(recs, key="after"):
    e = [r for r in recs if r["status"] == "ok"]
    k = sum(1 for r in e if r[key] > 0)
    return k, len(e)


def frac(k, n):
    return k / n if n else float("nan")


def stats(recs):
    by = defaultdict(list)
    for r in recs:
        by[r["n"]].append(r)
    out = {}
    for n in (5, 6, 7):
        ka, na = rate(by[n])
        kb, _ = rate(by[n], "before")
        out[n] = (ka, kb, na)
    r = {n: frac(out[n][0], out[n][2]) for n in out}
    d = {n: frac(out[n][1], out[n][2]) for n in out}
    D = r[7] - r[6]
    did = (r[7] - d[7]) - (r[6] - d[6])
    return out, D, did, r[7] - r[5]


def main(xls_dir, wav_dir):
    rows, dropped, bad = w4.build(xls_dir)
    times = sm.times_of(xls_dir)
    raw_by_file = sm.raw_clicks_by_file(xls_dir)
    want = sm.wav_manifest()
    print(f"kept rows {len(rows)}, dropped duplicates {len(dropped)}, bad order {len(bad)}")
    by_file = defaultdict(list)
    for r in rows:
        by_file[r["file"]].append(r)
    recs = []
    for file in sorted(by_file):
        y, rate_ = sm.load_wav(wav_dir, file, want)
        for r in by_file[file]:
            rec = row_record(y, rate_, times[f"{file}:{r['row']}"], raw_by_file[file], file, r["row"])
            rec["overlap"] = r["overlap"]
            rec["enc"] = rs.encounter(file)
            recs.append(rec)
    groups = rs.merged({r["enc"] for r in recs})
    for r in recs:
        r["group"] = groups[r["enc"]]

    print("\nELIGIBILITY by click count (ok / ipi unreliable / edge / window)")
    for n in sorted({r["n"] for r in recs}):
        s = [r["status"] for r in recs if r["n"] == n]
        print(f"  n={n}: rows {len(s)}, ok {s.count('ok')}, ipi {s.count('ipi')}, edge {s.count('edge')}, window {s.count('window')}")

    print("\nRECALL (hidden last click recovered; denominators exclude ipi/shared/outside)")
    rec_ok = {}
    for n in (5, 6, 7):
        v = [r["recall"] for r in recs if r["n"] == n and r["status"] == "ok"]
        hit = sum(1 for x in v if x is True)
        tried = sum(1 for x in v if x in (True, False))
        rec_ok[n] = frac(hit, tried)
        print(f"  hidden click {n}: recovered {hit}/{tried} = {frac(hit, tried):.3f}; "
              f"not tried: ipi {v.count('ipi')}, shared {v.count('shared')}, outside window {v.count('outside')}")
    gate = rec_ok[7] >= GATE and rec_ok[6] >= GATE
    print(f"  gate (>= {GATE} on hidden 7th and 6th): {'PASS' if gate else 'FAIL'}")

    print("\nCONTINUATION (>= 1 IPI-matched unannotated click after the last click) and DECOY (before the first)")
    out, D, did, d75 = stats(recs)
    for n in (5, 6, 7):
        ka, kb, na = out[n]
        print(f"  n={n}: after {ka}/{na} = {frac(ka, na):.3f}; decoy {kb}/{na} = {frac(kb, na):.3f}")
    for n in (4,) + tuple(sorted({r["n"] for r in recs if r["n"] > 7})):
        ka, na = rate([r for r in recs if r["n"] == n])
        kb, _ = rate([r for r in recs if r["n"] == n], "before")
        print(f"  n={n} (descriptive): after {ka}/{na}; decoy {kb}/{na}")
    print(f"  D = r7 - r6 = {D:+.4f}; DiD = {did:+.4f}; r7 - r5 = {d75:+.4f}")

    gl = sorted({r["group"] for r in recs})
    gr = {g: [r for r in recs if r["group"] == g] for g in gl}
    rng = random.Random(SEED)
    boots = []
    for _ in range(DRAWS):
        pick = [x for _ in gl for x in gr[rng.choice(gl)]]
        o, dd, _, _ = stats(pick)
        if o[6][2] and o[7][2]:
            boots.append(dd)
    boots.sort()
    lo, hi = boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]
    print(f"  bootstrap over {len(gl)} encounter groups ({len(boots)} usable draws): D 95% [{lo:+.4f}, {hi:+.4f}]")
    logo = []
    for g in gl:
        o, dd, _, _ = stats([r for r in recs if r["group"] != g])
        logo.append((dd, g))
    print(f"  leave-one-group-out D: {min(logo)[0]:+.4f} (without {min(logo)[1]}) to {max(logo)[0]:+.4f} (without {max(logo)[1]})")

    print("\nPER GROUP (eligible sixes and sevens; continued counts)")
    pos = elig = 0
    for g in gl:
        o, dd, _, _ = stats(gr[g])
        print(f"  {g}: six {o[6][0]}/{o[6][2]}, seven {o[7][0]}/{o[7][2]}, five {o[5][0]}/{o[5][2]}")
        if o[6][2] >= 3 and o[7][2] >= 3:
            elig += 1
            pos += dd > 0
    print(f"  groups with >= 3 eligible sixes and sevens: {elig}; D > 0 in {pos}")

    if not gate:
        verdict = "NO VERDICT (instrument)"
    elif D >= THRESH and lo > 0 and did > 0 and elig and pos * 3 >= 2 * elig:
        verdict = "TRUNCATION SUPPORTED"
    elif hi < THRESH:
        verdict = "NOT SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"
    print(f"\nVERDICT: {verdict}")

    print("\nSENSITIVITIES (do not change the verdict)")
    o, dd, di, _ = stats([r for r in recs if not r.get("overlap")])
    print(f"  no overlapping rows: six {o[6][0]}/{o[6][2]}, seven {o[7][0]}/{o[7][2]}, D {dd:+.4f}, DiD {di:+.4f}")
    big = max(gl, key=lambda g: len(gr[g]))
    o, dd, di, _ = stats([r for r in recs if r["group"] != big])
    print(f"  without largest group {big}: six {o[6][0]}/{o[6][2]}, seven {o[7][0]}/{o[7][2]}, D {dd:+.4f}, DiD {di:+.4f}")
    o05 = {}
    for n in (5, 6, 7):
        ka, na = rate([r for r in recs if r["n"] == n], "after05")
        kb, _ = rate([r for r in recs if r["n"] == n], "before05")
        o05[n] = (ka, kb, na)
        print(f"  tolerance 0.05 ms, n={n}: after {ka}/{na}, decoy {kb}/{na}")
    print(f"  tolerance 0.05 ms D = {frac(o05[7][0], o05[7][2]) - frac(o05[6][0], o05[6][2]):+.4f}")
    for n in (5, 6, 7):
        ch = [r["chain"] for r in recs if r["n"] == n and r["status"] == "ok"]
        dist = {k: ch.count(k) for k in sorted(set(ch))}
        print(f"  chained extra clicks, n={n}: {dist}")

    print("\nCONTINUED SEVENS AND SIXES (file:row, first match after last click in ms, last gap ms, ratio, decoy, chain)")
    for r in recs:
        if r["status"] == "ok" and r["n"] in (6, 7) and r["after"] > 0:
            fa = r["first_after"] * 1000
            print(f"  n={r['n']} {r['file']}:{r['row']} first {fa:.1f} gap {r['last_gap'] * 1000:.1f} "
                  f"ratio {fa / (r['last_gap'] * 1000):.2f} decoy {r['before']} chain {r['chain']} overlap {r['overlap']}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])

"""Are the S62R seven-click rows one coda or two merged calls? See s62r-seven-merge-plan.md.

Usage:
  python3 -I experiments/s62r_seven_merge.py --self-test
  python3 -I experiments/s62r_seven_merge.py XLS_DIR WAV_DIR

XLS_DIR holds the 33 Haifa .xls sheets and WAV_DIR the 33 .WAV files named in
paired-opening.sha256. Times in seconds unless named ms; levels in dB (file-relative).
"""
import hashlib
import itertools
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
import w04_remote as w4  # noqa: E402  (#1058 row set and W04 rule, unchanged)

SEP = 0.10          # ms, voice separation (T-1056)
LEVEL_DB = 6.0      # dB, level break
SAME_VOICE = 0.02   # ms, same-voice-like synthetic pairs
MAX_PAIRS = 200
SEED = 20261222
PRIMARY = ["CETI23-104:5", "CETI23-104:6", "CETI23-203b:18", "CETI23-203b:31", "CETI23-222:57",
           "CETI23-223:35", "CETI23-223:47", "CETI23-223:52", "CETI23-223:205"]
SHORT_SHARP = ["CETI23-203:43", "CETI23-203:56"]


# ------------------------------------------------------------------ per-click measures

def click_measure(y, rate, c):
    """Per-click envelope autocorrelation, own IPI peak (samples), direct-pulse index and level,
    exactly as in rs.coda_ipi. None if the windows leave the file or the autocorrelation is flat."""
    lo, hi = math.ceil(rs.LAG[0] * rate), math.floor(rs.LAG[1] * rate)
    p0, p1, e0, e1 = (round(x * rate) for x in (*rs.PULSE, *rs.ENV))
    i = round(c * rate)
    if i - p0 - e0 < 0 or i + p1 + e1 >= len(y):
        return None
    k = i - p0 + int(np.argmax(np.abs(y[i - p0: i + p1 + 1])))
    level = 20 * math.log10(max(abs(y[k]), 1e-12))
    e = np.abs(hilbert(y[k - e0: k + e1 + 1]))
    e -= np.median(e)
    ac = np.correlate(e, e, "full")[len(e) - 1:][: hi + 2]
    if ac[0] <= 0:
        return dict(ac=None, peak=None, k=k, level=level, offset_ms=(k - i) / rate * 1000)
    ac = ac / ac[0]
    return dict(ac=ac, peak=lo + int(np.argmax(ac[lo: hi + 1])), k=k, level=level,
                offset_ms=(k - i) / rate * 1000)


def subset_ipi(ms, rate):
    """(IPI ms or None, agreement, used) from per-click measures, the remainder of rs.coda_ipi."""
    lo, hi = math.ceil(rs.LAG[0] * rate), math.floor(rs.LAG[1] * rate)
    acs = [m["ac"] for m in ms if m is not None and m["ac"] is not None]
    peaks = [m["peak"] for m in ms if m is not None and m["ac"] is not None]
    if not acs:
        return None, 0.0, 0
    mean = np.mean(acs, axis=0)
    local = [j for j in range(lo, hi + 1) if mean[j] >= mean[j - 1] and mean[j] >= mean[j + 1]]
    if not local:
        return None, 0.0, len(acs)
    j = max(local, key=lambda j: mean[j])
    curve = mean[j - 1] - 2 * mean[j] + mean[j + 1]
    ipi = (j + (0.5 * (mean[j - 1] - mean[j + 1]) / curve if curve else 0.0)) / rate * 1000
    agree = sum(abs(p / rate * 1000 - ipi) <= rs.AGREE for p in peaks) / len(peaks)
    return ipi, agree, len(acs)


def reliable(ms, rate):
    ipi, agree, used = subset_ipi(ms, rate)
    ok = ipi is not None and used == len(ms) and agree >= rs.MIN_AGREE
    return ok, ipi


# ------------------------------------------------------------------ break test

def split_test(ms, rate, k):
    """Block split after click k (1-based count k in A). Returns dict with IPI/level parts."""
    # Amendment 1: rank partitions by mean single-click IPI and mean level.
    n = len(ms)
    idx = range(n)
    block = tuple(range(k))
    single = [subset_ipi([m], rate)[0] for m in ms]
    ipi_stat, lev_stat = {}, {}
    for S in itertools.combinations(idx, k):
        Sc = tuple(i for i in idx if i not in S)
        a = [single[i] for i in S]
        b = [single[i] for i in Sc]
        ipi_stat[S] = (abs(float(np.mean(a)) - float(np.mean(b)))
                       if None not in a and None not in b else None)
        la = float(np.mean([ms[i]["level"] for i in S]))
        lb = float(np.mean([ms[i]["level"] for i in Sc]))
        lev_stat[S] = abs(la - lb)
    okA, ipiA = reliable(ms[:k], rate)
    okB, ipiB = reliable(ms[k:], rate)
    bi = ipi_stat[block]
    ipi_unique = bi is not None and all(v is None or v < bi for S, v in ipi_stat.items() if S != block)
    bl = lev_stat[block]
    lev_unique = all(v < bl for S, v in lev_stat.items() if S != block)
    d_ipi = abs(ipiA - ipiB) if (ipiA is not None and ipiB is not None) else None
    ipi_break = okA and okB and d_ipi is not None and d_ipi >= SEP and ipi_unique
    lev_break = bl >= LEVEL_DB and lev_unique
    return dict(k=k, okA=okA, okB=okB, ipiA=ipiA, ipiB=ipiB, d_ipi=d_ipi, ipi_unique=ipi_unique,
                d_lev=bl, lev_unique=lev_unique, ipi_break=ipi_break, lev_break=lev_break,
                measurable=okA and okB)


def classify(ms, rate, splits):
    if any(m is None for m in ms):
        return "unresolved", []
    res = [split_test(ms, rate, k) for k in splits]
    if any(r["ipi_break"] or r["lev_break"] for r in res):
        return "two-source", res
    if all(r["measurable"] and r["d_ipi"] < SEP for r in res):
        return "single-source", res
    return "unresolved", res


def describe(res):
    out = []
    for r in res:
        d = "na" if r["d_ipi"] is None else f"{r['d_ipi']:.3f}"
        ia = "na" if r["ipiA"] is None else f"{r['ipiA']:.3f}"
        ib = "na" if r["ipiB"] is None else f"{r['ipiB']:.3f}"
        out.append(f"k={r['k']}: IPI {ia}|{ib} d={d} rel={int(r['okA'])}{int(r['okB'])} "
                   f"uniq={int(r['ipi_unique'])} lev d={r['d_lev']:.1f} uniq={int(r['lev_unique'])}"
                   f"{' IPI-BREAK' if r['ipi_break'] else ''}{' LEVEL-BREAK' if r['lev_break'] else ''}")
    return "; ".join(out)


# ------------------------------------------------------------------ data

def wav_manifest():
    want = {}
    for line in (HERE / "paired-opening.sha256").read_text().splitlines():
        digest, name = line.split()
        if name.startswith("Remote/") and name.endswith(".WAV"):
            want[name[len("Remote/"):-4]] = digest
    return want


def load_wav(wav_dir, name, want):
    p = Path(wav_dir) / f"{name}.WAV"
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    if h.hexdigest() != want[name]:
        raise SystemExit(f"{name}.WAV differs from paired-opening.sha256")
    return rs.prep(p)


def raw_clicks_by_file(xls_dir):
    out = defaultdict(list)
    for file, _, t in w4.read_rows(xls_dir):
        out[file].extend(t)
    return {f: np.array(sorted(v)) for f, v in out.items()}


def times_of(xls_dir):
    """file:row -> click times for kept rows."""
    out = {}
    for file, i, t in w4.read_rows(xls_dir):
        out[f"{file}:{i}"] = t
    return out


# ------------------------------------------------------------------ mirror

def mirror(y, rate, times, ms, all_clicks, row_ipi, before=False):
    gaps = [b - a for a, b in zip(times, times[1:])]
    L = min(1.0, 2 * max(gaps))
    if before:
        lo_t, hi_t = times[0] - 0.020 - L, times[0] - 0.020
    else:
        lo_t, hi_t = times[-1] + 0.020, times[-1] + L
    i0, i1 = max(1, round(lo_t * rate)), min(len(y) - 2, round(hi_t * rate))
    if i1 <= i0:
        return 0, L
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
    count = 0
    for _, t in kept:
        if np.min(np.abs(all_clicks - t)) < 0.005:
            continue
        ipi = rs.coda_ipi(y, rate, [t])[0]
        if ipi is not None and abs(ipi - row_ipi) < SEP:
            count += 1
    return count, L


# ------------------------------------------------------------------ main

def main(xls_dir, wav_dir):
    rows, dropped, bad = w4.build(xls_dir)
    groups, cases = w4.analyse(rows)
    rowmap = {f"{r['file']}:{r['row']}": r for r in rows}
    tmap = times_of(xls_dir)
    all_clicks = raw_clicks_by_file(xls_dir)
    want = wav_manifest()
    sharp7 = [f"{c['case']['file']}:{c['case']['row']}" for c in cases if c["case"]["n"] == 7]
    assert sorted(sharp7) == sorted(PRIMARY), sharp7
    mild7 = [f"{m['file']}:{m['row']}" for g in groups.values() for m in g["mild"] if m["n"] == 7]
    peers = sorted({f"{p['file']}:{p['row']}" for c in cases for p in c["peers"]})
    print(f"kept rows {len(rows)}; sharp sevens {len(sharp7)}; eligible mild sevens {len(mild7)}: "
          f"{', '.join(sorted(mild7))}; matched peers {len(peers)}: {', '.join(peers)}")
    sevens = [k for k, r in rowmap.items() if r["n"] == 7]
    sixes = [k for k, r in rowmap.items() if r["n"] == 6]
    mirror_rows = peers + SHORT_SHARP
    by_file = defaultdict(list)
    for k in rowmap:
        by_file[k.split(":")[0]].append(k)

    meas, verdict, details, offsets = {}, {}, {}, []
    rowipi, rates = {}, {}
    synth_rows = defaultdict(list)
    mirror_out = {}
    for f in sorted(by_file):
        y, rate = load_wav(wav_dir, f, want)
        rates[f] = rate
        for key in by_file[f]:
            t = tmap[key]
            ms = [click_measure(y, rate, c) for c in t]
            meas[key] = ms
            offsets.extend(m["offset_ms"] for m in ms if m is not None)
            ok = None not in ms and len(t) >= rs.MIN_CLICKS and reliable(ms, rate)[0]
            rowipi[key] = reliable(ms, rate)[1] if ok else None
            if key in sevens:
                verdict[key], details[key] = classify(ms, rate, (3, 4))
            elif key in sixes:
                verdict[key], details[key] = classify(ms, rate, (3,))
        for key in mirror_rows:
            if key.startswith(f + ":"):
                if rowipi[key] is None:
                    mirror_out[key] = None
                else:
                    t = tmap[key]
                    after, L = mirror(y, rate, t, meas[key], all_clicks[f], rowipi[key])
                    dec, _ = mirror(y, rate, t, meas[key], all_clicks[f], rowipi[key], before=True)
                    mirror_out[key] = (len(t), after, dec, L)
        synth_rows[f] = [(k, rowmap[k]) for k in by_file[f] if rowipi[k] is not None]
        # synthetic pairs need click measures with this file's audio: build here
        for k1, r1 in synth_rows[f]:
            for k2, r2 in synth_rows[f]:
                if k1 == k2 or r2["n"] < 4 or (r1["start"] < r2["end"] and r2["start"] < r1["end"]):
                    continue
                d = abs(rowipi[k1] - rowipi[k2])
                cls = "diff" if d >= SEP else ("same" if d < SAME_VOICE else None)
                if cls:
                    synth_rows["__pairs__"].append((cls, f, k1, k2))
        del y

    print(f"direct-pulse offset from annotated time: median {np.median(offsets):.2f} ms, "
          f"IQR {np.percentile(offsets, 25):.2f} to {np.percentile(offsets, 75):.2f} ms, n {len(offsets)}")

    # ---- controls
    rnd = random.Random(SEED)
    pairs = synth_rows["__pairs__"]
    print("\nCONTROLS (synthetic merges: R1 clicks 1-3 + R2 clicks 1-4, same file, no overlap)")
    gate = None
    for cls in ("diff", "same"):
        pool = [p for p in pairs if p[0] == cls]
        pick = pool if len(pool) <= MAX_PAIRS else rnd.sample(pool, MAX_PAIRS)
        cnt = defaultdict(int)
        for _, f, k1, k2 in pick:
            ms = meas[k1][:3] + meas[k2][:4]
            v, res = classify(ms, rates[f], (3, 4))  # the primary test, both splits
            cnt[v] += 1
            cnt["ipi"] += any(r["ipi_break"] for r in res)
            cnt["lev"] += any(r["lev_break"] for r in res)
        n = len(pick)
        print(f"  {cls}-voice pairs: pool {len(pool)}, used {n}; two-source {cnt['two-source']}/{n} "
              f"(IPI break {cnt['ipi']}, level break {cnt['lev']}), single {cnt['single-source']}, "
              f"unresolved {cnt['unresolved']}")
        if cls == "diff":
            gate = n > 0 and cnt["two-source"] / n >= 0.5
        else:
            same_rate = cnt["two-source"] / n if n else float("nan")
    print(f"  power gate (diff-voice two-source >= 0.5): {'PASS' if gate else 'FAIL'}; "
          f"same-voice-like over-call rate {same_rate:.3f} (plan: weak if >= 0.25)")

    # ---- primary
    def key_date(k):
        return k.split(":")[0]
    print("\nPRIMARY: sharp sevens (splits k=3,4)")
    tally = defaultdict(int)
    for k in PRIMARY:
        v = verdict[k]
        if v == "single-source" and not gate:
            v = "unresolved (gate)"
        tally[v] += 1
        print(f"  {k} [{', '.join(f'{g * 1000:.0f}' for g in rowmap[k]['gaps'])}] -> {v}: {describe(details[k])}")
    two, single = tally["two-source"], tally["single-source"]
    pv = ("MERGED CALLS EXPLAIN THE SHARP SEVENS" if two >= 5 else
          "MOSTLY SINGLE-SOURCE (rival weakened)" if single >= 5 else "UNRESOLVED")
    print(f"  tally: two-source {two}, single-source {single}, unresolved {9 - two - single} -> {pv}")

    print("\nSECONDARY 1: eligible mild sevens")
    for k in sorted(mild7):
        print(f"  {k} [{', '.join(f'{g * 1000:.0f}' for g in rowmap[k]['gaps'])}] -> {verdict[k]}: {describe(details[k])}")

    print("\nSECONDARY 2: mirror (unannotated IPI-matched clicks after the last click; decoy before the first)")
    extended = set()
    for k in mirror_rows:
        m = mirror_out[k]
        if m is None:
            print(f"  {k}: abstain (no reliable row IPI)")
            continue
        n, a, d, L = m
        reach = n + a >= 7
        if reach:
            extended.add(k)
        print(f"  {k}: n={n}, window {L * 1000:.0f} ms, after {a}, decoy {d}{' -> REACHES SEVEN' if reach else ''}")
    na = [m for m in mirror_out.values() if m is not None]
    print(f"  rows measured {len(na)}; candidates after {sum(m[1] for m in na)}, decoy {sum(m[2] for m in na)}; "
          f"rows reaching seven {len(extended)}")

    print("\nSECONDARY 3: frozen W04 score with corrected outcomes")
    w4.score(cases, "as annotated")

    def corrected(unresolved_fails):
        new = []
        for c in cases:
            def fix(r):
                k = f"{r['file']}:{r['row']}"
                r = dict(r)
                if r["n"] == 7 and k in verdict:
                    v = verdict[k]
                    if v == "two-source" or (unresolved_fails and v == "unresolved"):
                        r["n"] = 6
                if k in extended:
                    r["n"] = 7
                return r
            new.append(dict(key=c["key"], case=fix(c["case"]), peers=[fix(p) for p in c["peers"]]))
        return new
    w4.score(corrected(False), "corrected (unresolved as annotated)")
    w4.score(corrected(True), "corrected (unresolved sevens fail)")

    print("\nSECONDARY 4: all kept rows (descriptive)")
    for name, ks in (("7-click (k=3,4)", sevens), ("6-click (k=3)", sixes)):
        c = defaultdict(int)
        for k in ks:
            c[verdict[k]] += 1
        print(f"  {name}: {len(ks)} rows; two-source {c['two-source']}, single {c['single-source']}, "
              f"unresolved {c['unresolved']}")
    # k=3 only for sevens, for a like-for-like comparison with sixes (reported)
    c3 = defaultdict(int)
    for k in sevens:
        v = verdict[k]
        if v == "two-source":
            r3 = details[k][0]
            v = "two-source" if (r3["ipi_break"] or r3["lev_break"]) else "no-k3-break"
        c3[v] += 1
    print(f"  7-click, break at k=3 only: {c3['two-source']}/{len(sevens)}")
    keys = sorted({w4.key_of(k.split(':')[0]) for k in sevens + sixes})
    per = {kk: [0, 0, 0, 0] for kk in keys}
    for k in sevens:
        per[w4.key_of(k.split(':')[0])][0] += verdict[k] == "two-source"
        per[w4.key_of(k.split(':')[0])][1] += 1
    for k in sixes:
        per[w4.key_of(k.split(':')[0])][2] += verdict[k] == "two-source"
        per[w4.key_of(k.split(':')[0])][3] += 1
    print("  per recording key: sevens two-source/n | sixes two-source/n")
    for kk in keys:
        a, b, c_, d = per[kk]
        print(f"    {kk}: {a}/{b} | {c_}/{d}")

    def diff(sel):
        a = sum(per[k][0] for k in sel); b = sum(per[k][1] for k in sel)
        c_ = sum(per[k][2] for k in sel); d = sum(per[k][3] for k in sel)
        return (a / b if b else float("nan")) - (c_ / d if d else float("nan"))
    obs = diff(keys)
    rnd = random.Random(SEED)
    boots = sorted(x for x in (diff([rnd.choice(keys) for _ in keys]) for _ in range(2000)) if x == x)
    print(f"  two-source fraction 7 minus 6: {obs:+.3f}; key bootstrap 95% "
          f"{boots[int(.025 * len(boots))]:+.3f} to {boots[int(.975 * len(boots)) - 1]:+.3f} ({len(boots)} valid draws)")

    print("\nSECONDARY 5: short later gaps (< 70 ms) in primary rows: level after minus before (dB)")
    for k in PRIMARY:
        g = rowmap[k]["gaps"]
        for j in range(3, len(g)):
            if g[j] < 0.070:
                ms = meas[k]
                print(f"  {k} gap {j + 1} = {g[j] * 1000:.0f} ms: {ms[j + 1]['level'] - ms[j]['level']:+.1f} dB; "
                      f"click IPIs {rs.coda_ipi(*load_cache(wav_dir, k, want), [tmap[k][j]])[0]!s:.6} -> "
                      f"{rs.coda_ipi(*load_cache(wav_dir, k, want), [tmap[k][j + 1]])[0]!s:.6}")


_CACHE = {}


def load_cache(wav_dir, key, want):
    f = key.split(":")[0]
    if f not in _CACHE:
        _CACHE.clear()
        _CACHE[f] = load_wav(wav_dir, f, want)
    return _CACHE[f]


def self_test():
    rng = np.random.default_rng(1)
    rate = 96000
    clicks = [0.05 + 0.2 * i for i in range(7)]
    y1 = rs.synth_train(rate, 3.0, clicks, rng)
    y2 = rs.synth_train(rate, 3.5, clicks, rng)
    one = [click_measure(y1, rate, c) for c in clicks]
    mixed = [click_measure(y1, rate, c) for c in clicks[:3]] + [click_measure(y2, rate, c) for c in clicks[3:]]
    for ms, c in ((one, clicks), (mixed[:3], clicks[:3])):
        a = subset_ipi(ms, rate)
        b = rs.coda_ipi(y1, rate, c)
        assert abs(a[0] - b[0]) < 1e-12 and a[1:] == b[1:], (a, b)
    v1, _ = classify(one, rate, (3, 4))
    v2, r2 = classify(mixed, rate, (3, 4))
    assert v1 == "single-source", v1
    assert v2 == "two-source" and r2[0]["ipi_break"], (v2, describe(r2))
    print("self-test ok:", v1, "/", v2)


if __name__ == "__main__":
    if sys.argv[1] == "--self-test":
        self_test()
    else:
        main(sys.argv[1], sys.argv[2])

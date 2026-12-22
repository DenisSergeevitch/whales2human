"""POST HOC (written after the frozen score of s62r_seven_merge.py; not a test).

1. Per-click single-click IPI (ms) and level (dB) for the 13 eligible sevens, with whole-row
   IPI agreement, to show why rows are unresolved.
2. Unresolved share: sharp sevens against all other kept 7-click rows (Fisher exact, descriptive;
   rows within a recording are not independent).
3. Level-free reading: the frozen classification with level breaks ignored (the synthetic
   same-voice-like pairs showed level breaks in 92/200, IPI breaks in 0/200).

Usage: python3 -I experiments/s62r_seven_merge_posthoc.py XLS_DIR WAV_DIR
"""
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from scipy.stats import fisher_exact  # noqa: E402

import s62r_seven_merge as sm  # noqa: E402
import w04_remote as w4  # noqa: E402

MILD7 = ["CETI23-203:82", "CETI23-222:22", "CETI23-222:64", "CETI23-225:40"]


def level_free(ms, rate, splits):
    if any(m is None for m in ms):
        return "unresolved"
    res = [sm.split_test(ms, rate, k) for k in splits]
    if any(r["ipi_break"] for r in res):
        return "two-source"
    if all(r["measurable"] and r["d_ipi"] < sm.SEP for r in res):
        return "single-source"
    return "unresolved"


def main(xls_dir, wav_dir):
    rows, _, _ = w4.build(xls_dir)
    rowmap = {f"{r['file']}:{r['row']}": r for r in rows}
    tmap = sm.times_of(xls_dir)
    want = sm.wav_manifest()
    sevens = sorted(k for k, r in rowmap.items() if r["n"] == 7)
    by_file = defaultdict(list)
    for k in sevens:
        by_file[k.split(":")[0]].append(k)
    frozen, free, info = {}, {}, {}
    for f in sorted(by_file):
        y, rate = sm.load_wav(wav_dir, f, want)
        for k in by_file[f]:
            ms = [sm.click_measure(y, rate, c) for c in tmap[k]]
            frozen[k] = sm.classify(ms, rate, (3, 4))[0]
            free[k] = level_free(ms, rate, (3, 4))
            if k in sm.PRIMARY or k in MILD7:
                ipi, agree, used = sm.subset_ipi(ms, rate)
                single = [sm.subset_ipi([m], rate)[0] for m in ms]
                info[k] = (ipi, agree, single, [m["level"] for m in ms])
        del y
    print("1. per-click single-click IPI (ms) / level (dB) for eligible sevens")
    for k in sm.PRIMARY + MILD7:
        ipi, agree, single, lev = info[k]
        tag = "sharp" if k in sm.PRIMARY else "mild"
        s = " ".join("na" if v is None else f"{v:.2f}" for v in single)
        lv = " ".join(f"{v:.0f}" for v in lev)
        print(f"  {tag} {k}: row IPI {ipi:.3f} agree {agree:.2f} | clicks {s} | levels {lv} | frozen {frozen[k]}")
    others = [k for k in sevens if k not in sm.PRIMARY]
    a = sum(frozen[k] == "unresolved" for k in sm.PRIMARY)
    b = sum(frozen[k] == "unresolved" for k in others)
    odds, p = fisher_exact([[a, len(sm.PRIMARY) - a], [b, len(others) - b]])
    print(f"\n2. unresolved: sharp sevens {a}/{len(sm.PRIMARY)}, other sevens {b}/{len(others)}; "
          f"Fisher p {p:.3f} (rows not independent)")
    print("\n3. level-free reading")
    t = defaultdict(int)
    for k in sm.PRIMARY:
        t[free[k]] += 1
    print(f"  sharp sevens: two-source {t['two-source']}, single {t['single-source']}, unresolved {t['unresolved']}")
    c = defaultdict(int)
    for k in sevens:
        c[free[k]] += 1
    print(f"  all 7-click rows: two-source {c['two-source']}, single {c['single-source']}, unresolved {c['unresolved']}")
    print("  two-source rows (frozen / level-free):")
    for k in sevens:
        if frozen[k] == "two-source" or free[k] == "two-source":
            print(f"    {k}: {frozen[k]} / {free[k]}")
    section4(xls_dir, wav_dir, rowmap, tmap, want)


def clusters(single, tol=0.05):
    """Largest set of clicks within +-tol of one click's IPI, then the largest such set among the rest."""
    vals = [(i, v) for i, v in enumerate(single) if v is not None]

    def best(pool):
        top = []
        for _, c in pool:
            s = [i for i, v in pool if abs(v - c) <= tol]
            if len(s) > len(top):
                top = s
        return top
    main = best(vals)
    rest = [(i, v) for i, v in vals if i not in main]
    return main, best(rest)


def section4(xls_dir, wav_dir, rowmap, tmap, want):
    """Added after seeing sections 1-3. Second consistent voice: >= 2 clicks outside the main
    single-click IPI cluster that agree with each other within 0.05 ms, and whose cluster centre
    differs from the main one by >= 0.10 ms. Descriptive; no threshold tuned."""
    import numpy as np
    groups = {"sharp 7 (W04 eligible)": set(sm.PRIMARY), "mild 7 (W04 eligible)": set(MILD7)}
    by_file = defaultdict(list)
    for k, r in rowmap.items():
        if r["n"] >= 5:
            by_file[k.split(":")[0]].append(k)
    flag, share = {}, {}
    for f in sorted(by_file):
        y, rate = sm.load_wav(wav_dir, f, want)
        for k in by_file[f]:
            ms = [sm.click_measure(y, rate, c) for c in tmap[k]]
            single = [None if m is None else sm.subset_ipi([m], rate)[0] for m in ms]
            a, b = clusters(single)
            ca = float(np.mean([single[i] for i in a])) if a else None
            cb = float(np.mean([single[i] for i in b])) if len(b) >= 2 else None
            flag[k] = cb is not None and abs(ca - cb) >= sm.SEP
            share[k] = len(a) / len(single)
        del y
    print("\n4. second consistent voice (post hoc, descriptive; rows within a file are not independent)")
    classes = list(groups.items())
    for n in (5, 6, 7):
        classes.append((f"all other {n}-click rows",
                        {k for k, r in rowmap.items() if r["n"] == n} - set(sm.PRIMARY) - set(MILD7)))
    for name, ks in classes:
        ks = sorted(ks)
        print(f"  {name}: {sum(flag[k] for k in ks)}/{len(ks)} flagged; "
              f"median main-cluster share {np.median([share[k] for k in ks]):.2f}")
    print("  flagged eligible sevens: " + ", ".join(k for k in sm.PRIMARY + MILD7 if flag[k]))
    for n in (5, 6, 7):
        per = defaultdict(lambda: [0, 0])
        for k, r in rowmap.items():
            if r["n"] == n and k not in sm.PRIMARY and k not in MILD7:
                per[w4.key_of(k.split(':')[0])][0] += flag[k]
                per[w4.key_of(k.split(':')[0])][1] += 1
        big = {kk: v for kk, v in per.items() if v[1] >= 10}
        print(f"  {n}-click by key (keys with >= 10 rows): " +
              ", ".join(f"{kk} {v[0]}/{v[1]}" for kk, v in sorted(big.items())))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

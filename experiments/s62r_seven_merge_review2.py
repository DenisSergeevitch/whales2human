"""POST HOC, after the second independent review (22 December 2026). Not a test. Nothing here
changes the frozen verdict, which stays UNRESOLVED under the plan's rule.

1. The primary tally read under two rules: the plan's three-way rule, and #1058's own rule
   (theories/current/fourth-remote.md, Next test 1: "If fewer than 5 of the 9 sharp sevens are
   single-source, record that merged calls explain the S62R sharp sevens"). Then the tally of the
   sharp sevens that are scored in #1058's 6/7 (matched cases with at least one peer).
2. Second consistent voice: the two single-click IPI clusters of each flagged sharp seven
   (s62r_seven_merge_posthoc.clusters, unchanged) and whether they form a block split at the
   tested junctions (clicks 1-3 | 4-7 or 1-4 | 5-7).
3. Fisher exact test (two-sided) of that flag: sharp sevens against the other kept 7-click rows,
   with and without the 4 eligible mild sevens. Rows within a recording are not independent, so
   the p-value is descriptive only.
4. Overlapping rows: per-click single-click IPI and level of each sharp seven that overlaps
   another annotated row, and of that row; for each click of the seven, the lag after the
   nearest earlier click of the other row.
5. Reconstruction of the separate recount's first run: s62r_seven_merge_check.py with the 1 us
   gap rounding removed. That version was never committed; this rebuilds it from the description
   in s62r-seven-merge-output.md and is not the original output.

Usage: python3 -I experiments/s62r_seven_merge_review2.py XLS_DIR WAV_DIR
"""
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from scipy.stats import fisher_exact  # noqa: E402

import s62r_seven_merge as sm  # noqa: E402
import s62r_seven_merge_check as chk  # noqa: E402
import s62r_seven_merge_posthoc as ph  # noqa: E402
import w04_remote as w4  # noqa: E402

BLOCKS = ({0, 1, 2}, {0, 1, 2, 3})


def fits_block(a, b, n=7):
    """True if one cluster lies inside a tested block segment and the other inside its complement."""
    for blk in BLOCKS:
        rest = set(range(n)) - blk
        for x, y in ((a, b), (b, a)):
            if set(x) <= blk and set(y) <= rest:
                return True
    return False


def unrounded_kept_rows(raw):
    """chk.kept_rows with the np.round(..., 6) of the gaps removed, as in the first run."""
    seen, rows = {}, []
    for f, r, t in raw:
        g = np.diff(t)
        if len(t) < 2 or np.any(g <= 0):
            continue
        dup = False
        for og in seen.get(len(t), []):
            if np.max(np.abs(g - og)) < 0.002:
                dup = True
                break
        if dup:
            continue
        seen.setdefault(len(t), []).append(g)
        rows.append(dict(id=f"{f}:{r}", file=f, key=chk.re.sub(r"[a-z]$", "", f), t=t, g=g, n=len(t)))
    return rows


def main(xls_dir, wav_dir):
    rows, _, _ = w4.build(xls_dir)
    groups, cases = w4.analyse(rows)
    rowmap = {f"{r['file']}:{r['row']}": r for r in rows}
    tmap = sm.times_of(xls_dir)
    want = sm.wav_manifest()
    sevens = sorted(k for k, r in rowmap.items() if r["n"] == 7)
    by_file = defaultdict(list)
    for k in sevens:
        by_file[k.split(":")[0]].append(k)
    overlap = {}
    for k in sm.PRIMARY:
        f, r = k.split(":")[0], rowmap[k]
        overlap[k] = [j for j, o in rowmap.items() if j.split(":")[0] == f and j != k
                      and r["start"] < o["end"] and o["start"] < r["end"]]
    verdict, single, flag, clus, ov = {}, {}, {}, {}, {}
    for f in sorted(by_file):
        y, rate = sm.load_wav(wav_dir, f, want)
        for k in by_file[f]:
            ms = [sm.click_measure(y, rate, c) for c in tmap[k]]
            verdict[k] = sm.classify(ms, rate, (3, 4))[0]
            s = [None if m is None else sm.subset_ipi([m], rate)[0] for m in ms]
            a, b = ph.clusters(s)
            ca = float(np.mean([s[i] for i in a])) if a else None
            cb = float(np.mean([s[i] for i in b])) if len(b) >= 2 else None
            flag[k] = cb is not None and abs(ca - cb) >= sm.SEP
            single[k], clus[k] = s, (a, b)
            for j in overlap.get(k, []):
                mj = [sm.click_measure(y, rate, c) for c in tmap[j]]
                ov[(k, j)] = (ms, mj, rate)
        del y

    print("1. primary tally under two rules")
    t = defaultdict(int)
    for k in sm.PRIMARY:
        t[verdict[k]] += 1
    two, one, unres = t["two-source"], t["single-source"], t["unresolved"]
    plan = ("MERGED CALLS EXPLAIN THE SHARP SEVENS" if two >= 5 else
            "MOSTLY SINGLE-SOURCE (rival weakened)" if one >= 5 else "UNRESOLVED")
    r1058 = ("merged calls explain the S62R sharp sevens" if one < 5 else
             "no statement (the rule names only the merged outcome)")
    print(f"  sharp sevens: two-source {two}, single-source {one}, unresolved {unres}")
    print(f"  plan's rule (>= 5 two-source: merged; >= 5 single-source: weakened; else unresolved): {plan}")
    print(f"  #1058's rule (fewer than 5 single-source: merged): {r1058}")
    scored = sorted({f"{c['case']['file']}:{c['case']['row']}" for c in cases
                     if c["peers"] and c["case"]["n"] == 7})
    unscored = [k for k in sm.PRIMARY if k not in scored]
    ts = defaultdict(int)
    for k in scored:
        ts[verdict[k]] += 1
    print(f"  scored in #1058's 6/7 ({len(scored)}): {', '.join(scored)}")
    print(f"    two-source {ts['two-source']}, single-source {ts['single-source']}, unresolved {ts['unresolved']}")
    print(f"  no peer, not scored ({len(unscored)}): "
          + ", ".join(f"{k} {verdict[k]}" for k in unscored))

    print("\n2. second consistent voice: clusters of flagged sharp sevens (click numbers 1-7)")
    fit = 0
    flagged = [k for k in sm.PRIMARY if flag[k]]
    for k in flagged:
        a, b = clus[k]
        ok = fits_block(a, b)
        fit += ok
        s = " ".join(f"{v:.3f}" for v in single[k])
        print(f"  {k}: {s} | main {[i + 1 for i in a]} second {[i + 1 for i in b]} | "
              f"{'fits' if ok else 'does not fit'} a tested junction")
    print(f"  fit a tested junction: {fit} of {len(flagged)}; do not fit: {len(flagged) - fit}")

    print("\n3. second consistent voice: sharp sevens against other kept 7-click rows "
          "(rows not independent; descriptive)")
    a = sum(flag[k] for k in sm.PRIMARY)
    for label, others in (("other sevens, without the 4 mild sevens (as in the post hoc section 4)",
                           [k for k in sevens if k not in sm.PRIMARY and k not in ph.MILD7]),
                          ("all other sevens", [k for k in sevens if k not in sm.PRIMARY])):
        b = sum(flag[k] for k in others)
        odds, p = fisher_exact([[a, len(sm.PRIMARY) - a], [b, len(others) - b]])
        print(f"  sharp {a}/{len(sm.PRIMARY)} vs {label} {b}/{len(others)}: odds ratio {odds:.2f}, "
              f"Fisher two-sided p {p:.3f}")

    print("\n4. overlapping rows: single-click IPI (ms) / level (dB); lag = ms after the nearest "
          "earlier click of the other row")
    for (k, j), (ms, mj, rate) in ov.items():
        for name, m in ((k, ms), (j, mj)):
            ipi, agree, _ = sm.subset_ipi(m, rate)
            s = " ".join(f"{sm.subset_ipi([x], rate)[0]:.2f}" for x in m)
            lv = " ".join(f"{x['level']:.1f}" for x in m)
            print(f"  {name}: row IPI {ipi:.3f} agree {agree:.2f} | clicks {s} | levels {lv} | "
                  f"mean level {np.mean([x['level'] for x in m]):.1f}")
        tj = np.array(tmap[j])
        lags = []
        for c in tmap[k]:
            e = tj[tj < c]
            lags.append(f"{(c - e.max()) * 1000:.0f}" if len(e) else "-")
        print(f"    lags of {k} clicks 1-7 after {j}: {' '.join(lags)}")

    print("\n5. reconstruction of the recount's first run (gap rounding removed; not the original output)")
    chk.kept_rows = unrounded_kept_rows
    chk.main(xls_dir, wav_dir)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

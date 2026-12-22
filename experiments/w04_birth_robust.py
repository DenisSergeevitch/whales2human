"""T-197. W04 Caribbean advantage robust to leaving out the birth encounter.

Aggregates the published derived fourth-by-day.csv into Caribbean total / excluding
birth / manual (Dominica dev) vs automatic (birth), with matched O/n vs expected,
per-case advantage, date breakdown, leave-largest-date-out, date-bootstrap CI and a
frozen verdict. Independently regenerates the birth sharp/mild counts from raw S05.

Caller-association timing only; no recipient claim. Reanalysis of the launch
recordings, not replication.

Usage (inputs outside the checkout, stdlib only):
    python3 -I experiments/w04_birth_robust.py --birth "$D/S05/Haifa_annotations.csv" \
        [--csv OUT.csv] [--boot 10000] [--seed 197]
The derived fourth-by-day.csv is read from the experiments directory.
"""
import argparse
import csv
import os
import random
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARIBBEAN = {"Dominica", "May", "birth", "historical"}


def load_rows():
    with (HERE / "fourth-by-day.csv").open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def aggregate(rows):
    keys = ("sharp", "sharp_seven", "mild", "mild_seven",
            "matched", "matched_seven", "expected_sixths")
    a = {k: 0 for k in keys}
    for r in rows:
        for k in keys:
            a[k] += int(r[k])
    return a


def matched_stats(rows):
    """Per-date matched rows (only dates with matched>0) for bootstrap/LODO."""
    out = []
    for r in rows:
        m = int(r["matched"])
        if m:
            O = int(r["matched_seven"])
            E = int(r["expected_sixths"]) / 6
            out.append((r["source"], r["date"], m, O, E))
    return out


def verdict(rows):
    a = aggregate(rows)
    n, O = a["matched"], a["matched_seven"]
    E = a["expected_sixths"] / 6
    D = O - E
    ms = matched_stats(rows)
    if not ms:
        return "no matches", D, None
    biggest = max(ms, key=lambda x: x[2])
    Dwo = D - (biggest[3] - biggest[4])
    up = sum(1 for x in ms if x[3] > x[4])
    down = sum(1 for x in ms if x[3] < x[4])
    if D <= 1 or O <= 1.25 * E:
        v = "not robust (fails gate)"
    elif D >= 3 and O >= 2 * E and Dwo > 0 and up > down:
        v = "robust (passes gate)"
    else:
        v = "inconclusive"
    return v, D, (Dwo, up, down, biggest)


def boot_ci(ms, boot, seed):
    if len(ms) < 2:
        return None
    rng = random.Random(seed)
    m = len(ms)
    diffs = []
    for _ in range(boot):
        s = [ms[rng.randrange(m)] for _ in range(m)]
        diffs.append(sum(x[3] for x in s) - sum(x[4] for x in s))
    diffs.sort()
    return diffs[int(.025 * boot)], diffs[int(.975 * boot)]


def birth_raw(path):
    """Regenerate birth sharp/mild and reach-seven from raw S05 ICIs using the
    strict W04 boundaries (gap1,gap2 >= 220 ms; 15 ms <= gap3 < 160 ms). Also
    return the row numbers whose gap3 is exactly 160 ms and that a +1e-9 tolerance
    would admit (the source of the 609-vs-607 mild discrepancy)."""
    sharp = sh7 = mild = mi7 = 0
    boundary = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f), start=2):
            g = [round(Decimal(row[f"ICI{i}"]) * 10**9) / 10**9 for i in range(1, 40)]
            while g and g[-1] == 0:
                g.pop()
            if len(g) < 3:
                continue
            g1, g2, g3 = g[0], g[1], g[2]
            if g1 < .220 or g2 < .220:
                continue
            if g3 < .015:
                continue
            mild_shape = g3 / ((g1 + g2) / 2) >= 1 / 3
            if g3 == .160 and mild_shape:
                boundary.append(idx)
            if g3 >= .160:
                continue
            seven = (len(g) + 1) >= 7
            if not mild_shape:
                sharp += 1; sh7 += seven
            else:
                mild += 1; mi7 += seven
    return sharp, sh7, mild, mi7, boundary


def report(name, rows, boot, seed, show_dates=False):
    a = aggregate(rows)
    n, O = a["matched"], a["matched_seven"]
    E = a["expected_sixths"] / 6
    print(f"\n== {name} ==")
    print(f"  sharp {a['sharp_seven']}/{a['sharp']}, mild {a['mild_seven']}/{a['mild']}")
    if n:
        print(f"  matched {O}/{n} vs {E:.4f} expected; O-E={O-E:+.4f}; "
              f"per-case advantage={(O-E)/n:+.4f}")
        ms = matched_stats(rows)
        ci = boot_ci(ms, boot, seed)
        if ci:
            print(f"  date-bootstrap {boot}x 95% CI for O-E: [{ci[0]:+.4f}, {ci[1]:+.4f}]")
        v, D, extra = verdict(rows)
        print(f"  frozen verdict: {v}")
        if extra:
            Dwo, up, down, biggest = extra
            print(f"    D_without_largest_date={Dwo:+.4f} (drop {biggest[0]} {biggest[1]}); "
                  f"dates up/down={up}/{down}")
        if show_dates:
            for src, date, m, dO, dE in ms:
                print(f"    {src} {date}: {dO}/{m} vs {dE:.4f} (O-E={dO-dE:+.4f})")
    else:
        print("  no matches")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--birth", type=Path, required=True)
    ap.add_argument("--csv", type=Path)
    ap.add_argument("--boot", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=197)
    args = ap.parse_args()
    rows = load_rows()
    by_src = defaultdict(list)
    for r in rows:
        by_src[r["source"]].append(r)

    carib = [r for r in rows if r["source"] in CARIBBEAN]
    nobirth = [r for r in carib if r["source"] != "birth"]

    # Guard: reproduce the launch Caribbean total (51/107, matched 48/99 vs 12).
    a = aggregate(carib)
    assert a["sharp"] == 107 and a["sharp_seven"] == 51, "Caribbean sharp guard failed"
    assert a["matched"] == 99 and a["matched_seven"] == 48, "Caribbean matched guard failed"
    assert a["expected_sixths"] == 72, "Caribbean expected guard failed"
    print("launch Caribbean guard PASS: sharp 51/107, matched 48/99 vs 12.00")

    report("Caribbean TOTAL (launch reference)", carib, args.boot, args.seed)
    report("Caribbean EXCLUDING birth (PRIMARY)", nobirth, args.boot, args.seed + 1,
           show_dates=True)
    report("Dominica dev (MANUAL annotation)", by_src["Dominica"], args.boot, args.seed + 2)
    report("Birth (AUTOMATIC annotation)", by_src["birth"], args.boot, args.seed + 3)
    report("May", by_src["May"], args.boot, args.seed + 4)
    report("Historical 2005-2012", by_src["historical"], args.boot, args.seed + 5)
    report("Pacific (descriptive)", by_src["Pacific"], args.boot, args.seed + 6)

    # Manual vs automatic per-case advantage.
    dm = aggregate(by_src["Dominica"]); bi = aggregate(by_src["birth"])
    dm_adv = (dm["matched_seven"] - dm["expected_sixths"] / 6) / dm["matched"]
    bi_adv = (bi["matched_seven"] - bi["expected_sixths"] / 6) / bi["matched"]
    similar = dm_adv >= 0.30 and bi_adv >= 0.30 and abs(dm_adv - bi_adv) <= 0.20
    print(f"\nManual-vs-automatic per-case advantage: Dominica {dm_adv:+.4f}, "
          f"birth {bi_adv:+.4f}; similar={similar}")

    # Independent raw birth recomputation (strict W04 boundaries).
    sh, sh7, mi, mi7, boundary = birth_raw(args.birth)
    db = aggregate(by_src["birth"])
    print(f"\nRaw S05 birth recomputation (strict): sharp {sh7}/{sh}, mild {mi7}/{mi}")
    print(f"Derived birth row:                    sharp {db['sharp_seven']}/{db['sharp']}, "
          f"mild {db['mild_seven']}/{db['mild']}")
    print(f"  sharp match: {sh == db['sharp'] and sh7 == db['sharp_seven']}; "
          f"mild match: {mi == db['mild'] and mi7 == db['mild_seven']}")
    print(f"  gap3==160 ms boundary rows a +1e-9 tolerance would admit: {boundary} "
          f"(explains the 609-vs-607 mild count; not trailing-zero handling)")

    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["source", "date", "matched", "matched_seven", "expected"])
            for src, date, m, O, E in matched_stats(nobirth):
                w.writerow([src, date, m, O, f"{E:.6f}"])
        print(f"\nwrote {args.csv}")


if __name__ == "__main__":
    main()

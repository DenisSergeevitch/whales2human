"""Independent check for T-197 (w04_birth_robust.py). Second implementation.

Does NOT import w04_birth_robust.py or closing.py. Re-aggregates fourth-by-day.csv
with its own reader and regenerates the birth sharp/mild counts from raw S05 with
its own parser, then asserts the decisive counts. Same analyst, same data: a
calculation check, not replication.

Usage:
    python3 -I experiments/w04_birth_robust_check.py --birth "$D/S05/Haifa_annotations.csv"
"""
import argparse
import csv
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARIB = {"Dominica", "May", "birth", "historical"}


def agg(rows):
    s = ss = m = ms = mm = mms = ex = 0
    for r in rows:
        s += int(r["sharp"]); ss += int(r["sharp_seven"])
        m += int(r["mild"]); ms += int(r["mild_seven"])
        mm += int(r["matched"]); mms += int(r["matched_seven"])
        ex += int(r["expected_sixths"])
    return s, ss, m, ms, mm, mms, ex


def birth_raw(path):
    sharp = sh7 = mild = mi7 = 0
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            g = []
            for i in range(1, 40):
                v = round(Decimal(row[f"ICI{i}"]) * 10**9) / 10**9
                g.append(v)
            while g and g[-1] == 0:
                g.pop()
            if len(g) < 3:
                continue
            a, b, c = g[0], g[1], g[2]
            if a < .220 or b < .220:
                continue
            if c < .015 or c >= .160:
                continue
            seven = (len(g) + 1) >= 7
            if c / ((a + b) / 2) < 1 / 3:
                sharp += 1; sh7 += seven
            else:
                mild += 1; mi7 += seven
    return sharp, sh7, mild, mi7


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--birth", required=True)
    args = ap.parse_args()
    with (HERE / "fourth-by-day.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    carib = [r for r in rows if r["source"] in CARIB]
    nobirth = [r for r in carib if r["source"] != "birth"]
    dom = [r for r in rows if r["source"] == "Dominica"]
    bir = [r for r in rows if r["source"] == "birth"]
    fails = []

    def check(label, got, want):
        ok = got == want
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}: got {got}, want {want}")
        if not ok:
            fails.append(label)

    print("Caribbean total (launch guard):")
    s, ss, m, ms, mm, mms, ex = agg(carib)
    check("sharp", s, 107); check("sharp_seven", ss, 51)
    check("mild", m, 1293); check("mild_seven", ms, 34)
    check("matched", mm, 99); check("matched_seven", mms, 48)
    check("expected_sixths", ex, 72)

    print("Caribbean excluding birth (PRIMARY):")
    s, ss, m, ms, mm, mms, ex = agg(nobirth)
    check("sharp", s, 85); check("sharp_seven", ss, 41)
    check("matched", mm, 78); check("matched_seven", mms, 38)
    check("expected_sixths", ex, 62)

    print("Dominica dev (manual):")
    s, ss, m, ms, mm, mms, ex = agg(dom)
    check("sharp", s, 63); check("sharp_seven", ss, 30)
    check("matched", mm, 63); check("matched_seven", mms, 30)
    check("expected_sixths", ex, 46)

    print("Birth (automatic) derived row:")
    s, ss, m, ms, mm, mms, ex = agg(bir)
    check("sharp", s, 22); check("sharp_seven", ss, 10)
    check("matched", mm, 21); check("matched_seven", mms, 10)
    check("expected_sixths", ex, 10)

    print("Raw S05 birth recomputation (strict W04 boundaries):")
    sh, sh7, mi, mi7 = birth_raw(Path(args.birth))
    check("raw sharp", sh, 22); check("raw sharp_seven", sh7, 10)
    check("raw mild_seven", mi7, 7)
    # Strict gap3 < 160 ms reproduces the derived 607 exactly; a +1e-9 tolerance
    # would admit rows 418 and 1581 (gap3 == 160 ms), giving 609.
    check("raw mild (strict)", mi, 607)

    if fails:
        print(f"\nFAIL: {len(fails)} checks disagreed: {fails}")
        raise SystemExit(1)
    print("\nOK: independent recount agrees on every decisive count.")


if __name__ == "__main__":
    main()

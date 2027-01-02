"""Descriptive counts of the Sorensen et al. 2023 Dryad tables (U1-U5 scoring).

Usage: python3 -I count_sorensen.py DIR   (DIR holds the verified CSVs)
"""
import collections, csv, os, sys


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main(d):
    w = rows(os.path.join(d, "Data_whistle_AOL_and_duration.csv"))
    b = rows(os.path.join(d, "Data_behaviour.csv"))
    s = rows(os.path.join(d, "Data_successrate.csv"))
    print("whistle rows:", len(w), "columns:", list(w[0]))
    print("whistles by animal (1=Reese, 2=Delta):", dict(collections.Counter(r["animal"] for r in w)))
    print("days with whistles:", sorted({int(r["day"]) for r in w}), "sessions:", len({r["session"] for r in w}))
    tr = collections.Counter((r["session"], r["trial"]) for r in w)
    print("trials with >=1 whistle:", len(tr), " trials with whistles of both animals:",
          sum(1 for k in tr if len({r["animal"] for r in w if (r["session"], r["trial"]) == k}) == 2))
    print("behaviour rows (one per trial):", len(b), "columns:", list(b[0]))
    print("success-rate rows (one per trial):", len(s), "columns:", list(s[0]))
    # Sanity check against the abstract: 85% ambient control, 62.5% very high noise.
    by = collections.defaultdict(list)
    for r in s:
        by[r["treatment "].strip()].append(int(r["outcome "]))
    for t in sorted(by):
        v = by[t]
        print(f"treatment {t}: success {sum(v)}/{len(v)} = {100 * sum(v) / len(v):.1f}%")
    print("any time-of-call column in whistle table:",
          any(k.lower() in ("time", "start", "onset", "start_time") for k in w[0]))


if __name__ == "__main__":
    main(sys.argv[1])

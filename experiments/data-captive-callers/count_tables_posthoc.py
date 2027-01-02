"""Post hoc, 26 December 2026: what one row of the Sorensen et al. tables is.

Usage: python3 -I count_tables_posthoc.py DIR   (DIR holds the verified CSVs)
count_sorensen.py did not read Data_echolocation.csv. Whistles are not
joined to trials of the other tables.
"""
import csv, os, sys


def rows(d, name):
    with open(os.path.join(d, name), encoding="utf-8-sig", newline="") as f:
        return [{k.strip(): v for k, v in r.items()} for r in csv.DictReader(f)]


def main(d):
    w = rows(d, "Data_whistle_AOL_and_duration.csv")
    e = rows(d, "Data_echolocation.csv")
    b = rows(d, "Data_behaviour.csv")
    print("whistle table:", len(w), "rows, one per whistle")
    of = {}
    for a, name in (("1", "Reese"), ("2", "Delta")):
        mine = [r for r in w if r["animal"] == a]
        of[a] = {(r["session"], r["trial"]): r["treatment"] for r in mine}
        n = sorted({int(r["trial"]) for r in mine})
        print(f"  {name}: {len(mine)} whistles, trial numbers {n[0]} to {n[-1]},",
              f"{len(n)} distinct, without a gap: {n == list(range(1, len(n) + 1))},",
              f"each in one session: {len(of[a]) == len(n)}")
    both = set(of["1"]) & set(of["2"])
    print("  numbers are counted per dolphin, so equal numbers need not be one trial:")
    print(f"  {len(both)} (session, trial) keys coincide,",
          f"{sum(of['1'][k] != of['2'][k] for k in both)} of them with different noise treatments")
    keys = {(r["session"], r["trial_number"], r["animal"]) for r in e}
    print("echolocation table:", len(e), "rows,", len(keys), "distinct (session, trial, animal) keys")
    print("  rows per animal (1=Reese, 2=Delta):",
          {a: sum(r["animal"] == a for r in e) for a in ("1", "2")})
    print("  columns:", list(e[0]))
    print("behaviour table:", len(b), "rows,", len({(r["session"], r["trial_number"]) for r in b}),
          "distinct (session, trial) keys, animal column:", "animal" in b[0])


if __name__ == "__main__":
    main(sys.argv[1])

"""Post hoc, after the third review (26 December 2026). How many cases could recorders outside the Northeast Channel give?

    python3 -I experiments/slow-click-guide/supply.py [FOLDER] > experiments/slow-click-guide/supply.txt

FOLDER is experiments/whale-minutes of T-2986 (tools/whale-minutes.md, @lemonleks), merged 25 December 2026 and the default.
Only counts are read, no click of a listener. The rule for a beginning is that of T-2038: 60 s from both ends of the recording,
90 s after the beginning of the row before. A pair is a beginning and a followed whale of the same recording at least 15 degrees
from every row in it. A followed whale needs about three minutes of steady clicks, so there are fewer pairs than cases in T-2038.
The three recorders of the Northeast Channel, where the cases of T-2038 are known, show how many fewer. Not counted: whether
the rows are slow clicks or chance. "Steady" rows have a scatter below 0.06."""
import csv
import gzip
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
KNOWN = ("2022", "2023", "2024")                    # the recorders of the Northeast Channel


def rows(folder, kind, name):
    with gzip.open(folder / kind / f"{name}.csv.gz", "rt") as f:
        return list(csv.DictReader(f))


def apart(a, b):
    return abs((a - b + 180) % 360 - 180)


def count(folder, name):
    length = {r["recording"]: float(r["seconds"]) for r in rows(folder, "recordings", name)}
    whales, slow, n = defaultdict(list), defaultdict(list), Counter()
    for r in rows(folder, "whales", name):
        whales[r["recording"]].append(float(r["bearing"]))
    for r in rows(folder, "slow", name):
        slow[r["recording"]].append((float(r["begin"]), float(r["bearing"]), float(r["scatter"]) < 0.06))
    for rec, found in slow.items():
        others, last = [w for w in whales[rec] if all(apart(w, b) >= 15 for _, b, _ in found)], -1e9
        for t, _, steady in sorted(found):
            n["rows"] += 1
            n["steady"] += steady
            if t - last > 90 and 60 <= t <= length[rec] - 60:
                n["beginnings"] += 1
                n["pairs"] += len(others)
                n["steady pairs"] += steady * len(others)
            last = t
    return n


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "whale-minutes"
    keys = ("rows", "steady", "beginnings", "pairs", "steady pairs")
    names = sorted(p.name[:-7] for p in (folder / "slow").glob("*.csv.gz"))
    if not names:
        sys.exit(f"no tables in {folder}")
    each = {n: count(folder, n) for n in names}
    known, rest = (sum((each[n] for n in names if (n in KNOWN) == k), Counter()) for k in (True, False))
    line = lambda name, n: print(f"{name:32s}" + "".join(f"{n[k]:14d}" for k in keys))
    print(f"{'':32s}" + "".join(f"{k:>14s}" for k in keys))
    for n in names:
        line(n, each[n])
    line("Northeast Channel, 3 recorders", known)
    line(f"the other {len(names) - len(KNOWN)}", rest)
    cases = 0
    for y in KNOWN:
        heard = Counter()
        with open(HERE.parent / "slow-listeners" / f"{y}-listeners.csv") as f:
            heard.update(r["recording"] for r in csv.DictReader(f) if r["who"] == "listener")
        last = {}
        length = {r["recording"]: float(r["seconds"]) for r in csv.DictReader(open(HERE.parent / "slow-listeners" / f"{y}-recordings.csv"))}
        for r in sorted(csv.DictReader(open(HERE.parent / "slow-listeners" / f"{y}-bouts.csv")), key=lambda r: (r["recording"], float(r["begin"]))):
            rec, t = r["recording"], float(r["begin"])
            if t - last.get(rec, -1e9) > 90 and 60 <= t <= length[rec] - 60:
                cases += heard[rec]
            last[rec] = t
    share = cases / known["pairs"]
    print(f"\nCases in the tables of T-2038, all three seasons: {cases}, {share:.1f} for each pair counted here")
    print(f"By that ratio the pairs of the other {len(names) - len(KNOWN)} recorders stand for about {rest['pairs'] * share:.0f} cases, with steady rows only {rest['steady pairs'] * share:.0f}")
    for n in ("AE22023-705", "WIL2020-371"):
        print(f"   {n}: {each[n]['pairs']} pairs, about {each[n]['pairs'] * share:.0f} cases")


if __name__ == "__main__":
    main()

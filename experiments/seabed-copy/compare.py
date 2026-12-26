#!/usr/bin/env python3
"""Do the heights rank the places as their ground does? The one test that decides.

    python3 compare.py ground.csv forecast.csv [forecast_clean.csv] > compare.txt

Rank correlation between the height at 22 degrees or more and the hardness (soft 1, sand 2, rock 3), ties share their rank. All seven Gulf places that have grain sizes have the same one, so nothing parts them within a word.
p: the share of all ways to deal the places' grounds among them that give this correlation or a higher one.
"""
import csv, itertools, sys
import numpy as np

HARD = {"soft": 1, "sand": 2, "rock": 3}
TWELVE = "PHR B", "Saipan", "Kona", "PHR A", "S9", "S1", "S3 moved", "S1 moved", "Wake", "S6", "S9 moved", "S3"
FORECAST = {"PHR B": "rock", "Saipan": "rock", "Kona": "rock"}                          # all others: soft (plan.md)


def ranks(x): x = np.asarray(x, float); return np.array([(x < v).sum() + ((x == v).sum() - 1) / 2 for v in x])
def alike(x, y): a, b = ranks(x), ranks(y); a, b = a - a.mean(), b - b.mean(); return (a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum())


def deal(x, h):
    """All ways to deal the grounds, if there are two kinds of them."""
    lo, hi = min(h), max(h); assert set(h) == {lo, hi}; r = alike(x, h); B = [alike(x, [hi if i in c else lo for i in range(len(h))]) for c in itertools.combinations(range(len(h)), h.count(hi))]; return r, np.mean(np.array(B) >= r - 1e-9)


if __name__ == "__main__":
    known = {r["place"]: r["word"] for r in csv.DictReader(open(sys.argv[1])) if r["decides"] == "yes"}; assert set(known) == set(TWELVE)
    for f in sys.argv[2:]:
        S = {r["place"]: float(r["steep"]) for r in csv.DictReader(open(f))}; print(f"\n{f}\nplace      height at steep angles   known   forecast")
        if f == sys.argv[2]: [print(f"{p:9s} {S[p]:12.3f} {known[p]:>17s} {FORECAST.get(p, 'soft'):>10s}  {'right' if known[p] == FORECAST.get(p, 'soft') else 'wrong'}") for p in sorted(TWELVE, key=lambda p: -S[p])]
        else: [print(f"{p:9s} {S[p]:12.3f} {known[p]:>17s}") for p in sorted(TWELVE, key=lambda p: -S[p])]
        for name, k in (("by the rule", known), ("Kona counted as rock, as the dives there say", known | {"Kona": "rock"}), ("without Kona", {p: v for p, v in known.items() if p != "Kona"})):
            P = [p for p in TWELVE if p in k]; r, q = deal([S[p] for p in P], [HARD[k[p]] for p in P]); w = sum(k[p] == FORECAST.get(p, "soft") for p in P); g = sum(k[p] == ("soft" if p.startswith("S") and p != "Saipan" else "rock") for p in P)
            print(f"{name:45s} {len(P)} places, rank correlation {r:.2f}, p = {q:.3f}: {'YES' if q <= .05 else 'NO' if r < .3 else 'UNDECIDED'}" + (f" | words right {w}, by the guess 'Gulf soft, islands hard' {g}" if f == sys.argv[2] else ""))

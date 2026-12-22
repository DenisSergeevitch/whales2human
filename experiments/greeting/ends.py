"""Post hoc look at G4: where do the repeats at the end come from?

Usage: python3 -I experiments/greeting/ends.py S02.csv S782M.csv [--typed]
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(4)
a = pd.read_csv(sys.argv[1], low_memory=False)
a = a[a.date.str.len() == 10]
a = a.assign(day=a["loc"] + a.date, at=s.number(a.coda_number), named=a.coda_number.astype(str).str.match("[A-Za-z]"))
if "--typed" in sys.argv:
    a = a[a.coda_type.notna()]
a["coda_type"] = a.coda_type.astype(object).where(a.coda_type.notna(), "none").astype(str)


def repeats(sets, back=0, k=3000):
    """Repeats in six calls that end `back` calls before the last, minus the rest, against random turns."""
    real, null = [], np.zeros(k)
    for kind in sets:
        same = (kind == np.roll(kind, 1)).astype(float)
        same[0] = np.nan
        n = len(kind)
        use = np.arange(n - 5 - back, n - back)
        rest = np.setdiff1d(np.arange(1, n), use)
        real.append(np.nanmean(same[use]) - np.nanmean(same[rest]))
        table = np.array([np.nanmean(same[(use + j) % n]) - np.nanmean(same[np.setdiff1d(np.arange(1, n), (use + j) % n)]) for j in range(n)])
        null += table[rng.integers(n, size=k)]
    null /= len(sets)
    d = np.mean(real) - null.mean()
    return f"days {len(sets):3}  {d:+.3f}  p {(1 + np.sum(np.abs(null - null.mean()) >= abs(d))) / (k + 1):.4f}"


sets, place, year, mixed, named = [], [], [], [], []
for day, g in a.sort_values("at", kind="stable").groupby("day"):
    n = g.nclicks.values
    if len(n) >= 20 and np.mean(np.diff(n) < 0) >= .5 * np.mean([np.mean(np.diff(rng.permutation(n)) < 0) for _ in range(60)]):
        sets.append(g.coda_type.astype(str).values)
        place.append(g["loc"].iloc[0])
        year.append(int(g.date.iloc[0][:4]))
        mixed.append(g.clan_name.nunique() > 1)
        named.append(g.named.iloc[0])
place, year, mixed, named = map(np.array, (place, year, mixed, named))
pick = lambda m: [q for q, ok in zip(sets, m) if ok]
print("Pacific, all", repeats(sets))
print("  days first left out for numbers such as TON0001", repeats(pick(named)))
print("  one clan in the day", repeats(pick(~mixed)))
print("  Galapagos", repeats(pick(place == "GAL")), "| elsewhere", repeats(pick(place != "GAL")))
print("  before 1996", repeats(pick(year < 1996)), "| from 1996", repeats(pick(year >= 1996)))
for back in (0, 6, 12):
    print(f"  six calls ending {back} before the last", repeats(pick(np.array([len(q) >= 40 for q in sets])), back))
print("  number of different types in the last six calls against six in the middle", round(np.mean([len(set(q[-6:])) for q in sets]), 2), round(np.mean([len(set(q[len(q) // 2 - 3:len(q) // 2 + 3])) for q in sets]), 2))
if "--typed" not in sys.argv:
    v = [(np.mean(q[-3:] == "none"), np.mean(q[:3] == "none"), np.mean(q[6:-6] == "none")) for q in sets]
    print("  share of calls without a type: last three %.3f, first three %.3f, between %.3f" % tuple(np.mean(v, 0)))

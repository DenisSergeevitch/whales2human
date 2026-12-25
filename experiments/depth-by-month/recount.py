#!/usr/bin/env python3
"""Second count of month.py --score and checks chosen after the score. Standard library.
The value of each day comes from likeness.py, the second program of #2713, which shares no code with depth.py.

python3 -I recount.py"""
import importlib.util, pathlib, random, statistics
from concurrent.futures import ProcessPoolExecutor

spec = importlib.util.spec_from_file_location("likeness", pathlib.Path(__file__).with_name("likeness.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
mean = statistics.fmean


def days(name):
    return {d: (mean(a - b for a, b, _ in v), len(v)) for d, v in L.season(name).items()}


def gap(label, a, b, seed=2):
    rng = random.Random(seed)
    s = sorted(mean(rng.choices(a, k=len(a))) - mean(rng.choices(b, k=len(b))) for _ in range(10_000))
    print(f"  {label:52s}{len(a):3d} and {len(b):2d} days  {mean(a):+.3f} less {mean(b):+.3f} = {mean(a) - mean(b):+.3f} ({s[250]:+.3f} to {s[9749]:+.3f})")


def main():
    with ProcessPoolExecutor(3) as ex:
        s = dict(zip(L.SEASONS, ex.map(days, L.SEASONS)))
    old, new = {**s["2017-2018"], **s["2018-2019"]}, s["2019-2020"]
    month = lambda d: int(d[7:9])
    pick = lambda x, f: [v for d, (v, n) in x.items() if f(d, n)]
    late = lambda d, n: month(d) >= 9
    early = lambda d, n: month(d) < 9
    print("Second count")
    gap("1. older seasons, late less early", pick(old, late), pick(old, early))
    gap("2. early months, older less 2019-2020", pick(old, early), pick(new, early))
    print("Chosen after review: the first contrast on fuller days, and older early days by pair-minutes")
    for k in (5, 10):
        gap(f"1. late less early, {k} pair-minutes or more", pick(old, lambda d, n: late(d, n) and n >= k), pick(old, lambda d, n: early(d, n) and n >= k))
    few = pick(old, lambda d, n: early(d, n) and n < 5)
    print(f"  older early days with 1 to 4 pair-minutes: {len(few)}, mean {mean(few):+.3f}")
    print("Chosen after the score: early months, older less 2019-2020")
    for name in ("2017-2018", "2018-2019"):
        gap(name + " alone", pick(s[name], early), pick(new, early))
    gap("Blake Escarpment alone", pick(old, lambda d, n: early(d, n) and d[:3] == "ble"), pick(new, lambda d, n: early(d, n) and d[:3] == "ble"))
    gap("days with 5 pair-minutes or more", pick(old, lambda d, n: early(d, n) and n >= 5), pick(new, lambda d, n: early(d, n) and n >= 5))
    gap("days with 10 pair-minutes or more", pick(old, lambda d, n: early(d, n) and n >= 10), pick(new, lambda d, n: early(d, n) and n >= 10))
    gap("March to July", pick(old, lambda d, n: 3 <= month(d) <= 7), pick(new, lambda d, n: 3 <= month(d) <= 7))
    a, b = sorted(pick(old, early)), sorted(pick(new, early))
    gap("without the 3 highest older and 3 lowest new days", a[:-3], b[3:])
    # each month of 2019-2020 set against the same month of the older seasons, weighed by days of 2019-2020
    common = [m for m in range(1, 9) if any(month(d) == m for d in old) and any(month(d) == m for d in new)]
    A, B = ({m: [v for d, (v, _) in x.items() if month(d) == m] for m in common} for x in (old, new))
    w = {m: len(B[m]) for m in common}
    f = lambda A, B: sum(w[m] * (mean(A[m]) - mean(B[m])) for m in common) / sum(w.values())
    rng = random.Random(6)
    s = sorted(f({m: rng.choices(v, k=len(v)) for m, v in A.items()}, {m: rng.choices(v, k=len(v)) for m, v in B.items()}) for _ in range(10_000))
    print(f"  month against the same month: {f(A, B):+.3f} ({s[250]:+.3f} to {s[9749]:+.3f}). " + ", ".join(f"{m}: {mean(A[m]) - mean(B[m]):+.2f} ({len(A[m])}, {len(B[m])})" for m in common))
    pool, k = a + b, len(a)
    real, hit = mean(a) - mean(b), 0
    for _ in range(10_000):
        rng.shuffle(pool)
        hit += abs(mean(pool[:k]) - mean(pool[k:])) >= abs(real)
    print(f"  seasons dealt to the days at random: as far apart in {hit} of 10,000")


if __name__ == "__main__":
    main()

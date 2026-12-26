# Tide and hunting depth by pressure: replay

[Plan](plan.md) · [Counts](count.txt) · [Trial](control.txt) · [Old site](blake.txt)

Python 3.11 or newer with NumPy and SciPy. Keep the two files outside the checkout: `accessory.csv.zip` ([S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)) and `BEHAV.csv` ([S2620B](../../SOURCES.md#s2620b-bahamas-dive-records), [Zenodo 4989990](https://zenodo.org/records/4989990)). The program stops if a checksum differs. From the repository root:

```sh
python3 -I experiments/tide-by-pressure/tide.py "$D/accessory.csv.zip" "$D/BEHAV.csv" experiments/adeon --blake
python3 -I experiments/tide-by-pressure/tide.py "$D/accessory.csv.zip" "$D/BEHAV.csv" experiments/adeon --count
python3 -I experiments/tide-by-pressure/tide.py "$D/accessory.csv.zip" "$D/BEHAV.csv" experiments/adeon --control 600
python3 -I experiments/tide-by-pressure/tide.py "$D/accessory.csv.zip" "$D/BEHAV.csv" experiments/adeon --score
```

The trial takes about two minutes, the others less than one. The published number of the old site: `cd experiments/adeon && python3 tide_depth.py score tide-depth-test.csv`.

After the score: attacks (about four minutes, `gps.csv` from the same deposit as the depth file is optional) and a second program written from the plan's text (standard library, about two minutes).

```sh
python3 -I experiments/tide-by-pressure/checks.py "$D/accessory.csv.zip" "$D/BEHAV.csv" "$D/gps.csv"
python3 -I experiments/tide-by-pressure/check.py "$D/accessory.csv.zip" "$D/BEHAV.csv"
```

After the review: p for each sea and whale by the plan's own chance (a minute), and the reviewing agent's own program, written from the plan's text without the other code (a minute, needs `gps.csv`).

```sh
python3 -I experiments/tide-by-pressure/dealt.py "$D/accessory.csv.zip" "$D/BEHAV.csv"
python3 -I experiments/tide-by-pressure/review.py "$D/accessory.csv.zip" "$D/BEHAV.csv" "$D/gps.csv"
```

The p of each sea and whale in `result.txt`, and those of sections 1, 3, 4 and 8 of `checks.txt`, come from a formula and are too small. Use [dealt.txt](dealt.txt).

Expected: [result.txt](result.txt) with `VERDICT HELD` and a swing of 25 m, [checks.txt](checks.txt), [check.txt](check.txt), [dealt.txt](dealt.txt), [review.txt](review.txt). All were repeated byte for byte with NumPy 2.5.5 and SciPy 1.18.1. Result page: [T-2620](../../theories/current/tide-by-pressure.md).

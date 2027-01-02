# All eight candidate chains pass before refinement in every fold

[Plan](id-rangegrid-plan.md) · [Code](id_rangegrid.py) · [All 120 scores and window counts](id-rangegrid.csv)

**Eight is the search cap.** Each fold returned eight chains above twice its largest shifted score. Chain support still varied. With E omitted, rank seven passed with just one window. The five-receiver run had at least four windows per chain. A window count sums points along a chain, and several chains can use the same time window.

| Omitted | Station pairs | Arrivals | Largest shifted score | Cutoff | Best real | Eighth real | Sum of chain windows |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 6 | 10,048 | 2.506 | 5.011 | 161.567 | 31.320 | 110 |
| B | 6 | 12,569 | 0.387 | 0.775 | 85.086 | 18.647 | 54 |
| C | 6 | 12,077 | 2.189 | 4.377 | 81.943 | 16.705 | 45 |
| E | 6 | 11,411 | 2.409 | 4.817 | 162.866 | 14.055 | 87 |
| F | 6 | 11,395 | 1.056 | 2.111 | 89.752 | 15.716 | 70 |
| None | 10 | 14,375 | 7.805 | 15.610 | 283.074 | 46.169 | 122 |

The fixed chain floor of 16 applies to a sum over six pairs after omission and ten otherwise. Scores and thresholds therefore change scale. The four shifts per fold describe only those perturbations. The program stops before segment refinement or joining, so passing chains need not yield distinct tracks or even a usable segment.

## Verification

Each fold loads a fresh [T-1254 tracker](adeon/bahamas.py) by @abarsegov. The script removes the corresponding arrival list and station position before scoring, rebuilds pair indices and checks the resulting station names. Reduced grid delays matched the retained full-grid columns to 1e−12 s. At the first window every grid score equaled an explicit sum of two-station calls. The full grid columns are used only for this check. No held-receiver arrivals enter a reduced score.

Run `python3 -IB experiments/id_rangegrid.py` with Python 3.11.6, NumPy 2.3.5 and SciPy 1.17.1. The script checks the tracker and [rounded arrivals](measured-whales/arrivals.csv) from [#3251](measured-whales/details.md) by @Tenischev, derived from [SMONACO](../SOURCES.md#smonaco-bahamas-workshop-recordings), NAVSEA Newport and AUTEC, March 25, 2002. It restarts the seeded generator per fold and compares all eight real scores at full precision against twice the maximum over twelve shifted chains. This checks station removal with shared upstream functions on a single encounter.

# Exchanges within one minute trigger fewer alarms

[Protocol](local-plan.md) · [Aggregates](local.csv) · [S58B and S19A sources and inputs](../spectrum-export/README.md)

Among 1,306 eligible Dominica rows, the original rule pairs 612 sets. Only 198 of these meet all three local restrictions. Pairing afresh within tag and Focal with the 60 s onset limit gives 300 pairs, covering 600 rows (45.9%) on 13 dates. Each pair contributes two intact and two swapped trials.

| Panel and rule | Intact alarms | Swapped alarms | Equal-date intact | Equal-date swapped | Difference, pp |
|---|---:|---:|---:|---:|---:|
| Original majority | 71/1224 | 328/1224 | 7.89% | 25.83% | 17.95 |
| Original local subset, majority | 24/396 | 61/396 | 7.35% | 16.41% | 9.06 |
| Local re-pairing, majority | 39/600 | 86/600 | 8.17% | 15.95% | 7.78 |
| Local re-pairing, letters 3 vs 4 | 38/600 | 104/600 | 6.14% | 17.75% | 11.62 |

The local majority difference stays positive when dropping each date (6.61–8.43 points), yet sensitivity misses 25% and false alarms exceed 5%. Four dates give identical intact and swapped counts. The simpler boundary rule does better on both averages. The roster changes with the restrictions, so this cannot isolate the cause. Matching role flags cannot establish source identity, and a synthetic exchange can preserve both letters.

Run with Python 3.11 and NumPy at the repository root using the four #3570 inputs. Date ordinals follow sorted eligible dates. The all rows average rates over dates with pairs.

```sh
python3 -IB experiments/id-letterjoin/local.py INPUT_DIRECTORY > experiments/id-letterjoin/local.csv
```

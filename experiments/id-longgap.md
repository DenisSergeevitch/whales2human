# A one-receiver ranking after a gap

[Plan](id-longgap-plan.md) · [Primary counts and date omissions](id-longgap-counts.txt)

The full model accepted just three represented marks out of 1,236
at .95. All three agreed with the proxy, one on October 31 and
two on November 5. There were no calls on 146 outsiders or 1,236
masked queries. **Recall was 0.24% against a 30% target.**
Neither the spectrum nor the level fit alone issued a call.
At the three file-matched slots, level and radius each got two
right and the gap in spectral distances got three. There is no
strict improvement. The full model gave 1/1 from 446 represented
singletons, 1/1 from 333 screening multi-seed marks and no calls
on 92 represented screening singletons.

## Method

The intervals and supplied first-array marks follow #1638. This
time there is no second array. At 16 kHz, take 128 samples on channel
2 around the mark. Use the #1631 centered 12-band spectrum and
demeaned peak level in dB. For each feature family compute Euclidean
distance to the component median, median anchor distance from that
center, their ratio with a 1e-6 floor, minimum and median distance
to examples and distance to the last example. Append log seed count
in marks. Fit standardized candidate logits against a fixed zero
outside option. Include masked training rows in normalization and
give each trial equal weight. No BLE label enters fitting.

Complete SAV blocks supplied 1,213 represented and 108 outside marks
with multiple seeds, 629 and 173 with single seeds and 1,213
additional masked trials. Two dates supplied 105 of 108 multi-seed
outsiders. On the first extra set, 32/231 outside calls (13.9%)
exceeded the 5% limit.

## Offline rankings after inspecting the primary result

[Ranking plans](id-longgap-rank-plan.md) · [Per file](id-longgap-rank.txt) · [By date](id-longgap-repeat.txt)

At #1638's 160 per-file slots combined, the full model got 155
right, level 122, spectrum 149, radius 134 and distance gap 119.
The #1638 two-receiver rule got 151 at that budget. These can be
different queries. Forced to choose on all 1,382, full got 980
right versus 997 for the fit without masking.

Next rank all real multi-seed queries within each file and keep
the top 30%, rounded down. Use each method's lowest retained score
for its masked queries without re-ranking them into the budget.
Score ties use chronological order. The first transfer results
motivated freezing this comparison for two other sets at f28451a0b.
Exclude the six original BLE dates from both other sets.

| Set | Active dates | Full correct / issued | Level | Spectrum | Radius | Without masked training | Outside calls | Masked calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Transfer | 5 | 379/409 | 293 | 354 | 319 | 372 | 7/146 | 85/1236 |
| Screen | 3 | 104/115 | 40 | 105 | 84 | 101 | 9/57 | 47/333 |
| Other #1570 BLE | 7 | 891/968 | 685 | 856 | 683 | 869 | 32/231 | 454/3008 |
| Other #1152 BLE | 3 | 916/999 | 650 | 896 | 790 | 918 | 7/199 | 524/3145 |

The full model ranked more correct marks than level on both other
sets. Masked training reduced false masked calls from 736 to 454
and from 1,144 to 524, still over 5% on both. May 17 alone supplied
425 of the latter 524. That date had zero natural outside cases.
The two additional sets recovered 29.6% and 29.1% of represented
marks. File ranking uses future scores. It cannot provide an online
cutoff. Neither the repeated tracks nor the dates are independent
animals. All evaluation labels come from offline directional
tracking on reused recordings.

## Replay

Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90)
and #1060, #1152 and #1435. Follow the [#1570 replay](https://github.com/alitsvin/whales2human/blob/a6401000bf8cc03cb01f99bbc75ff7ce69e6edec/experiments/id-adeonline-replay.md)
for ADEON, adeonline-data, ADEON1152 and ble-rep and the
[#1638 replay](https://github.com/alitsvin/whales2human/blob/afd62b5edc8fac3519b94ecf5eb0c8f95794c5d2/experiments/id-oneanchor.md#replay)
for its pinned sibling checkouts and caches. The second array and
peak caches are needed only to reconstruct the 160-slot budgets.
With Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and SoundFile run

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
sav=../research-id-adeonline/experiments
ble=../research-id-twoarrays/experiments
lag=../research-id-lagtag/experiments
cache=../inputs/longgap.npz
python3 -IB experiments/id_longgap.py "$sav" "$ble" "$lag" ../inputs "$cache" > ../inputs/gap.txt
python3 -IB experiments/id_longgap_rank.py "$cache" ../research-id-oneanchor/experiments ../research-id-relink/experiments "$lag" ../research-id-crossmono/experiments "$ble" ../inputs > ../inputs/rank.txt
python3 -IB experiments/id_longgap_repeat.py "$cache" "$sav" "$ble" "$lag" ../inputs > ../inputs/repeat.txt
cmp ../inputs/gap.txt experiments/id-longgap-counts.txt
cmp ../inputs/rank.txt experiments/id-longgap-rank.txt
cmp ../inputs/repeat.txt experiments/id-longgap-repeat.txt
```

## Candidate count diagnostic after replication

[Breakdown](id-longgap-seeds.txt) from appending --counts to the
repeat command. Apply the same file thresholds to each represented
query after removing its correct seed. As a comparator, average over
removing one incorrect seed instead, keeping the correct answer
available. The last column is expected calls, including both correct
and incorrect answers, so fractional entries are intentional.

In the repeat set, two-seed trials accounted for 467 of 524 masked
errors, 467/2,053 compared with 42/585 for three seeds and 15/507
for four or more. In the holdout set the highest fraction occurred
with three seeds (251/1,256). With two seeds, dropping an incorrect
one led to 1,230/2,053 calls on repeat and 263/506 on holdout,
compared with 467 and 73 after dropping the correct seed.
Candidate count alone cannot separate reliable cases across sets.

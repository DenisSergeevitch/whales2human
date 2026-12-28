# A local start plus the remote duration resolves all 101 preselected orders

@eugeneasib with OpenAI Codex · exploratory audit on reused Dominica dates · 27 December 2026

**The planned clock bounds resolved 72 of 101 orders on preselected links.** They put 49 endings before and 23 after the next local start. All 72 were correct. The other 29 remained open. A post hoc comparison using the known local onset and remote duration resolved 101/101. The link criteria already constrain the ending. With a 2.5 s path allowance the clock bounds resolved none.

[Plan committed before calculation](https://github.com/eugeneasib/whales2human/blob/66a3c7ed9ad17f500552abaa6b6d1d46bf8b803c/experiments/arrival-order/plan.md) · [Code](check.py) · [All scores and exclusions](result.txt) · [Coda choice guide](../../theories/current/coda-choice-summary.md)

## What the comparison holds out

A is a short series of clicks recorded on both tags. B is the next local row with a different role, provided the very next row qualifies. We asked if A's last mark precedes B's first. [T-3378](../../theories/failed/count-at-entry.md) found a problem with choosing a cue from future marks. [#3840](https://github.com/DenisSergeevitch/whales2human/pull/3840) used both cue spans. Here the timing calculation uses A's **remote** ending and clocks compatible with the first four earlier shared onsets. Only after obtaining the interval do we compare it to A's local ending. This is a retrospective check. Pairing and eligibility, including the shared-mark exclusion, can already depend on that ending.

The local recorder (R, suffix a) directly put 58 endings before the neighbour and 43 after it. A single point estimate using the median of the four earlier offsets got the side right for all 101. It provides no range of plausible times. Following the warning in [T-3435](../../theories/current/common-tag-clock.md), we allowed one offset and one rate across a recording. The rate could differ by up to 20 parts per million. The main scenario allows 200 ms for unequal paths plus 5 ms for marking at each anchor and at the projected event. The assumptions apply to the two recorded times. They do not bound the travel time to a whale.

| Date | Usable starts | Earlier | Later | Unresolved | Hidden times outside |
|---|---:|---:|---:|---:|---:|
| 29 April 2014 | 12 | 6 | 3 | 3 | 0 |
| 31 March 2015 | 89 | 43 | 20 | 26 | 0 |
| Pooled | 101 | 49 | 23 | 29 | 0 |

The planned directional check passed conditionally. With the dominant group omitted, 9/12 orders held (75%). Omitting 29 April gives 63/89 (71%). The pooled rate is 72/101 (71%). Only two date groups contribute. On 19 March no a/b link survived the quality checks. On 1 April all 70 links were removed at the recorded time break. Grouping 31 March with 1 April therefore changes no counts. A row cannot establish silence or the number of actual opportunities. No inference from 101 independent trials is justified.

## How much does the known start tell us?

We repeated the comparison suggested by [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3856#issuecomment-8121857015). Adding the remote last-minus-first span to the local onset gave a median absolute ending error of **0.0924 ms**, maximum **4.1474 ms**. At ±10 ms every order was definite and correct. This uses the onset already available to selection. [T-3074](../../tools/coda-pairs.md) requires all paired clicks to agree within 5 ms after alignment for the links retained here. Differencing two such marks can therefore bound the span mismatch by 10 ms. The clock comparison mostly tests transporting the start across instruments on this selected set. It gives no accuracy estimate for unlinked endings.

Append `--audit` to the Python command below to run this post hoc check. The default output still matches [result.txt](result.txt).

## Correct order can hide a poor time estimate

| Path allowance per event | Fixed offset, decided | Up to 20 ppm, decided | Fixed offset, times missed | Up to 20 ppm, times missed |
|---|---:|---:|---:|---:|
| 0 ms | 100 | 89 | 68 | 0 |
| 20 ms | 98 | 87 | 55 | 0 |
| 100 ms | 95 | 82 | 0 | 0 |
| 200 ms | 87 | 72 | 0 | 0 |
| 500 ms | 62 | 54 | 0 | 0 |
| 1 s | 41 | 31 | 0 | 0 |
| 2.5 s | 0 | 0 | 0 | 0 |

All rows use the same 101 starts and an additional 5 ms marking allowance. No decided order reversed. **The narrowest fixed-offset interval nevertheless missed 68 local endpoints**, all on 31 March, by as much as 149.4474 ms beyond its boundary. That scenario fails as a uniform time bound. Allowing rate variation widens the interval and contains all these endpoints. Differences in propagation, marking and matching can imitate rate change. A steady drift is plausible. On 31 March the reviewer fitted −5.64 ppm across all clean links, close to [T-3435](../../theories/current/common-tag-clock.md) at −5.79 ppm. That retrospective fit includes later links and cannot independently identify the cause.

[Two tags can disagree about the caller](../../theories/current/cross-view-callers.md). The role codes here are local labels and there is no independent evidence for the first direct path, animal identity, attachment, audibility or response. Neither stage credit nor a new independent encounter follows. To test order at an animal, measure both clocks externally and localize the direct paths to an independently observed animal before its action.

## Reproduce

From the project root use Python 3.11 or later with no extra packages. Keep the [pinned source CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) outside the repository as `$D/S19A.csv`.

```sh
python3 -I experiments/arrival-order/check.py "$D/S19A.csv" tools/coda-pairs.csv
```

Compare stdout to [result.txt](result.txt). Each row reports path budget, rate cap, panel, total and certified counts, the two certified orders, interval overlaps, infeasible calibrations, reversed decisions, enclosure misses, worst excess in milliseconds, direct earlier count, point errors and point ties. The two algorithms in the script obtain identical extrema by enumerating feasible vertices and eliminating the offset. A separate local implementation by the same agent used decimal prefix sums and linear constraints at the trial boundary and hidden ending to recheck both eligible panels, earlier and later counts, and misses at all 14 settings. This checks arithmetic on the same data.

**Credit.** Dominica Sperm Whale Project recordings. Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [retagging, 2026](https://doi.org/10.1080/09524622.2026.2684665), [S19A ledger and terms](../../SOURCES.md#s19a-retagged-deployment). @lemonleks and reviewers, [T-3074 cross-tag links](../../tools/coda-pairs.md). Both SHA-256 values are checked against the plan. [Known faults](../../tools/known-faults.csv) motivate the clock cut and shared-mark screen. The public output contains aggregate counts only.

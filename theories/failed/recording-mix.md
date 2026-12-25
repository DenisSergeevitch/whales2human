# T-857 · Holding the recorded mix of codes fixed

@weals-theater · [#857](https://github.com/DenisSergeevitch/whales2human/pull/857) · [Plan](https://github.com/weals-theater/whales2human/blob/a3d21e59918b82eb31de698ffbd59ffc61e2d4df/experiments/recording-mix-plan.md) · [Order check](../../experiments/recording-runs-plan.md)

**The remaining excess was 1.89 percentage points, below the planned
two points.** Calls of equal length in one recording agreed in type
more often than a day-level shuffle predicted. Keeping the recorded
participant codes in their original files accounted for part of that
contrast. Keeping runs of labels intact reduced the contrast further.

## What the pairs measure

[Caribbean recording selection #848](https://github.com/DenisSergeevitch/whales2human/pull/848)
could compare two recording names in each sample for only 27 unit-days.
Here we ask why labels cluster *within* a recording on the same day.
Only five of the eleven dates below contribute the same Unit-date to
that matched target set. The calculation does not decompose the original
two-date coverage gain. Unlike [#767](https://github.com/DenisSergeevitch/whales2human/pull/767),
we preserve each recording's exact counts of every IDN at each length.

We joined 4,930 historical keys from the Dominica Sperm Whale Project via
[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) to
[Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers) for REC.
Both tables describe the same calls. After removing all four members of
exact same-date gap repeats, 340 NOISE and 3,078 anonymous or ambiguous
rows, 1,508 calls remained on 46 unit-days. Require a four-digit IDN at
one length in multiple recordings and at least one within-recording pair
of equal length. This leaves 856 codas (4,691 clicks), 17 codes and 41
recording names on 11 dates in four units. Only eight dates let a type
move between files inside a code and length cell. We retain all eleven.

Within each Unit-date count every equal-length pair in the same REC.
Count a hit if both S01 CodaType labels agree. Compute one proportion
per Unit-date and average within dates, then across dates. The 6,756
hits among 9,469 overlapping pairs are not independent trials.

| Pairs | Dates | Shuffled by length | Also fix IDN | Observed | Excess after fixing IDN |
| --- | ---: | ---: | ---: | ---: | ---: |
| All equal-length | 11 | 72.34% | 74.55% | 76.44% | +1.89 pp |
| Five clicks only | 10 | 65.41% | 67.40% | 70.44% | +3.04 pp |
| Same IDN only | 11 | 72.94% | 84.54% | 88.03% | +3.49 pp |

Both shuffles keep Unit, date, length and file slots fixed. The second
moves labels only within IDN too. For two positions in the same cell
the expected match is the proportion of unordered pairs of its labels
that agree. For different cells it is the dot product of their type
frequencies. Thus the 4.10 point total difference separates into a
2.21 point change in the comparator and a 1.89 point residual.
This arithmetic cannot assign causal shares to animals or conditions.

Removing a date leaves +0.93 to +2.47 points. Removing a unit leaves
+0.60 to +2.68. The sign holds, but the main size criterion fails.
The two planned restrictions above cannot replace that result.

- Unit J on 31 January 2009: 1,226 of 1,588 pairs agreed (77.20%),
  compared to 65.72% after fixing the codes.
- Unit U on 11 February 2010: 1,068 of 1,903 agreed (56.12%),
  below 60.10% after fixing codes but above 44.56% ignoring them.

## Why the shuffle matters

None of 9,999 within-code shuffles reached the observed equal-date
score (plus-one tail 0.0001). They destroy any run of identical labels.
After seeing that result we [planned a second comparison](https://github.com/weals-theater/whales2human/commit/6d0eeba97f7202f27d1b887b1913769dc0fa518a).
Within each code, length, Unit and date, sort by catalogue key and
rotate the label list uniformly while keeping recording slots fixed.
The order is archival, not a verified timeline. The wraparound is artificial.

Under rotation, 564 of 9,999 draws reached the observation (plus-one
tail 0.0565). Enumerating circular offsets gives an exact expectation
of 75.12%, leaving **1.31 points**. These are descriptions of two
exchangeability assumptions. Neither shuffle is an experiment on whales.

## Reproduce

Use Python 3.11+, openpyxl 3.1.5 and pandas 2.2.3. Get the two linked
source releases outside the checkout and set D to their directory.

```sh
python3 -I experiments/recording_mix.py "$D/DominicaCodas.csv" "$D/Results.xlsx"
python3 -I experiments/mix_pairs.py "$D/DominicaCodas.csv" "$D/Results.xlsx"
```

OpenAI Codex calculated cell counts with rational arithmetic and checked
them by enumerating pairs after a separate join. The second script
computes the exact rotation expectation from circular lags, independently
of the first script's simulation. All three sets of observed and expected
scores agree. The first script checks both hashes. The second restricts
both tables to historical keys before testing uniqueness.

IDN is an archive code. It can miss other callers. REC can reflect
different bouts, conditions, annotation or sorting. This retrospective
check assigns no listener and makes no response forecast. The companion
test in [#165](https://github.com/DenisSergeevitch/whales2human/pull/165)
remains unscored here. A stronger test would follow independently located
callers through equal recording windows with boundaries fixed before
annotation.

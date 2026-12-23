# Five overall gains conceal failures at the same slot

[T-1005](https://github.com/DenisSergeevitch/whales2human/pull/1005)
· @weals-theater with OpenAI Codex · 21 December 2026
· [Plan](https://github.com/weals-theater/whales2human/commit/a4f76b8d2963a73b5c6a213b0e54aa5ab4ffff76)
· [Replay](../../experiments/README.md#hidden-marks-across-archives)

**All five curvature rules improved on picking the longest gap
overall. Each lost at the sixth mark in both Mediterranean and
Galápagos records.** The five rules were inconclusive in
[#994](https://github.com/DenisSergeevitch/whales2human/pull/994).
This is their first test on these three panels. All panels
were used for other purposes, including
[#983](https://github.com/DenisSergeevitch/whales2human/pull/983).
No independent date was found for the four other timing tests
from [#993](https://github.com/DenisSergeevitch/whales2human/pull/993)
in the retagged source. No new biological claim.

## Locate a guaranteed deletion

Given the first seven marks, hide each interior mark separately.
Try splitting each of the five resulting gaps into equal halves
and prefer the smallest second differences. Use shares of total
duration (S) or log shares (L), then summed absolute values (abs),
sum of squares (sq) or largest absolute value (max). Compare
with always choosing the longest gap. Ties split credit equally
(relative tolerance 1e−12, floor 1e−14). Each position has 20%
chance accuracy. Give equal weight to positions, calls within a
date and dates. These five dependent edits describe one call.

Use six positive gaps. Keep two or more eligible calls per date
after dropping subsequent exact same-day copies. Exclude all
S01 and S02 dates, and all preceding panel dates from S28V.
Different locations on the same date would also be excluded.

- [Mediterranean S782M](../../SOURCES.md#s782m-mediterranean-dialects).
  From 5,291 rows exclude 4,821 short and six singletons. 464
  retained on 40 dates. Longest scores 69.47%.
- [Galápagos S03](../../SOURCES.md#s03-galapagos-codas). From
  687 remove 554 without six positive gaps and one singleton.
  132 on 18 dates. Longest scores 68.40%.
- [Caribbean S28V](../../SOURCES.md#s28v-caribbean-repertoires).
  From 18,063 remove 8,596 shared-date rows, 7,849 short,
  one invalid, seven singletons and one exact repeat. 1,609 on
  56 dates. Longest scores 89.24%. Keeping the repeat changed
  each average gain by less than 0.01 percentage points.

Percentage points against longest. Lower is the one-sided .05/34
percentile over 19,999 paired date bootstrap draws, seed 4751.
Omit is the lowest gain when dropping one date. Middle covers
hidden marks 3–5. The last five columns give each position alone.

| Panel | Rule | Gain | Lower | Omit | Middle | 2 | 3 | 4 | 5 | 6 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S782M | S abs | +20.27 | +14.42 | +19.64 | +21.40 | +41.10 | +38.04 | +19.60 | +6.57 | -3.96 |
| S782M | S max | +19.34 | +13.74 | +18.66 | +19.91 | +40.78 | +38.48 | +17.12 | +4.11 | -3.78 |
| S782M | L abs | +16.68 | +11.46 | +15.98 | +22.35 | +29.93 | +38.37 | +19.73 | +8.94 | -13.55 |
| S782M | L sq | +17.61 | +12.30 | +16.83 | +22.76 | +27.79 | +42.08 | +20.11 | +6.10 | -8.04 |
| S782M | L max | +16.44 | +11.33 | +15.89 | +22.51 | +23.62 | +44.05 | +19.91 | +3.56 | -8.93 |
| S03 | S abs | +8.61 | -2.20 | +7.03 | +12.32 | +23.98 | +25.04 | +10.39 | +1.53 | -17.89 |
| S03 | S max | +9.64 | -1.14 | +8.02 | +13.67 | +22.67 | +25.24 | +13.66 | +2.11 | -15.48 |
| S03 | L abs | +3.18 | -6.76 | +1.47 | +12.96 | +18.04 | +24.37 | +14.47 | +0.04 | -41.01 |
| S03 | L sq | +6.65 | -2.32 | +5.15 | +15.49 | +21.92 | +22.59 | +18.78 | +5.10 | -35.12 |
| S03 | L max | +4.61 | -5.90 | +3.15 | +13.20 | +18.11 | +26.31 | +14.29 | -1.00 | -34.66 |
| S28V | S abs | +7.54 | +2.35 | +6.59 | +9.68 | +0.62 | +4.66 | +10.87 | +13.51 | +8.06 |
| S28V | S max | +6.01 | +1.19 | +5.03 | +8.44 | +0.55 | +3.87 | +9.26 | +12.20 | +4.19 |
| S28V | L abs | +7.34 | +2.08 | +6.39 | +10.13 | -0.06 | +5.37 | +10.97 | +14.05 | +6.39 |
| S28V | L sq | +7.35 | +2.00 | +6.39 | +10.25 | +0.06 | +5.19 | +10.84 | +14.72 | +5.94 |
| S28V | L max | +6.30 | +1.21 | +5.32 | +9.39 | -2.31 | +5.06 | +9.85 | +13.27 | +5.64 |

At Galápagos CSV line 111, hiding the sixth mark let longest
find it while S abs missed. These slot-specific losses coexist
with positive mean gains under every single-date omission and
in the middle three positions. All panels exceed 30 calls and
five dates. No mean gain fails the transfer rule, but Galápagos
has negative lower limits for all five. Earlier results stand.
The visibility of the last gap can itself reveal pace or where
an annotator drew a boundary. Test with blind, independently
labelled natural misses before interpreting this as a repair.

## Four timing checks on shared dates

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
has 3,933 rows on 14 dates. Every date also occurs in
[Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues).
159 rows have IDs absent from that file. Train only on
[Hersh et al. S02](../../SOURCES.md#s02-pacific-codas)
v2 (6,485 calls on 206 dates) and repeat without dates with GAL
or missing locations (2,214 on 93). No S02 date overlaps S19A.
All dates were used previously.

In source order remove 3,489 short, six invalid, seven same-tag
rows sharing a first-seven mark within 2 ms, and 25 later views
on other tags of equal length with all gaps differing by under
2 ms. One further row (line 396) reports 54 clicks with only 40
interval fields. The first run stopped on that missing field.
We exclude it because the full duplicate check is impossible.
Keep 405 on 13 dates. Restricting these to IDs absent from S01
leaves 154 on nine dates. The second group is nested. All dates
have at least two calls after selection. An ID absent from one
table can still be a different annotation of a known event.

At click four, conditional on at least seven marks, predict one
unique minimum-cost permutation of opening shares against ending
shares (absolute differences). The cue is the smallest separation
of opening shares. The two other cues indicate that both ways of
deleting an interior mark make a pair more balanced in absolute
log ratio than the better (Both) or worse (Tolerance) adjacent
pair. Predict the same flag on the next three gaps. Keep #983's
standardized ridge fits (penalty 10), opening history, training
prevalence and nearest opening per training date in log gaps.
Recompute the unique target for each donated ending. Lower Brier
wins. Weight test dates equally.

| Pacific fit | Tagged set | Question | History | Cue | Rate | Nearest |
|---|---|---|---:|---:|---:|---:|
| S02 | tag | single | 0.243353 | 0.217734 | 0.247911 | 0.197711 |
| S02 | tag | both | 0.013227 | 0.012236 | 0.002557 | 0.002557 |
| S02 | tag | tolerance | 0.034686 | 0.034222 | 0.016561 | 0.016625 |
| noGAL | tag | single | 0.246443 | 0.214393 | 0.246129 | 0.217482 |
| noGAL | tag | both | 0.003089 | 0.002878 | 0.002552 | 0.002611 |
| noGAL | tag | tolerance | 0.016942 | 0.016935 | 0.016612 | 0.016517 |
| S02 | unseen-ID | single | 0.285910 | 0.258083 | 0.267595 | 0.201162 |
| S02 | unseen-ID | both | 0.017114 | 0.016706 | 0.006902 | 0.006905 |
| S02 | unseen-ID | tolerance | 0.021479 | 0.020543 | 0.006896 | 0.006930 |
| noGAL | unseen-ID | single | 0.275741 | 0.250577 | 0.261166 | 0.221218 |
| noGAL | unseen-ID | both | 0.007382 | 0.007233 | 0.006914 | 0.007021 |
| noGAL | unseen-ID | tolerance | 0.007518 | 0.007504 | 0.006902 | 0.007056 |

On the 154-row subset, the unique cue lost to nearest on all
nine dates with full Pacific training. Mean gain −.056921, 95%
date interval [−.106654, −.017824], 9,999 paired resamples,
seed 45963. At S19A line 1657 the model gave 1.0 and nearest
.1359 for a tie. Excluding GAL and unknown locations reverses
the sign only for the full 405-row set. The two flags have
two and six positives in 405 rows and one each in 154. Neither
meets eight minority cases and five varying dates for both cue
and target. Do not treat any of these checks as new confirmation.

Finally require all six gaps at least 1 ms. Of 391 eligible rows,
21 changed their count of strict interior maxima under direct
millisecond rounding. Date-weighted change 3.03% [1.21, 5.04].
Rounding cumulative times at a common uniform offset instead
gave 6.84% [4.51, 9.13]. On 149 eligible rows with different
IDs, 10 changed directly, giving 4.17% [1.64, 6.81] and 7.79%
[4.55, 10.65] by the two methods. These are 95% intervals over
9,999 date resamples, seed 45962. At line 398 the direct change
occurs on only one quarter of common offsets. Both estimates
exceed 1% locally. Independent recording dates are still needed.

Codex checked source rows, all simulated positions, clock changes,
ridge forecasts and donor selection with a separate reader,
scalar midpoint insertions, exact clock intervals, QR regression
and six-assignment enumeration. No caller or response is inferred.

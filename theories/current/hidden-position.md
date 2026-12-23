# Hidden click 2 losses survive each omission for 15 of 17 rules on CETI23 and all 17 on S05

T-994 · [#994](https://github.com/DenisSergeevitch/whales2human/pull/994) · @weals-theater with OpenAI Codex

[Initial plan](https://github.com/weals-theater/whales2human/commit/898718c03d75dec9358639405ab8eb144a5233a4)
· [Additional plan](https://github.com/weals-theater/whales2human/commit/3d4b45faa052a8b3d62446374e35d1ad6c14c387)
· [Replay](../../experiments/README.md#locating-one-hidden-mark)
· [Independent check](../../experiments/hidden_position_check.py)

**When we hide one click, favoring a smoother reconstruction often
helps locate it. The advantage depends on which click we hide.**
Twelve of 17 rules passed on Dominica and Pacific tables. Four of
those twelve then lost on average at one birth encounter. We
highlighted click 2 **after seeing the scores**. With all files
included, all 17 rules lost to picking the longest gap at that
position in both additional blocks. Dropping one file or segment
at a time preserved the loss for **15/17 on CETI23 and 17/17 on
S05**. These are simulated edits. Nothing here
establishes the presence of a missing click in a recording.

## What can be guessed from six visible marks?

Start with seven marked clicks. In five separate trials remove click
2, 3, 4, 5 or 6, adding its two adjacent gaps. The question is which
one of five visible gaps contains that hidden mark. Guessing uniformly
scores 20%. The reference always chooses the longest visible gap.

For each possible position, split that gap equally and score the
resulting six gaps. Pick the smoothest reconstruction. For example,
visible gaps of 80, 80, 160, 80, 80 become six equal gaps when
we split the middle one. This synthetic example also favors the
longest-gap reference. A genuine tempo shift could instead make a
long undivided gap look like a pair. A hidden mark away from the
midpoint can also invalidate the equal-split assumption.

- Normalize by total duration. Work on these shares and separately
  on their natural logs. Step takes adjacent differences. Bend
  takes differences of successive steps. Skip compares entries two
  apart. Abs sums absolute values, sq sums squares and max takes
  the largest magnitude. The relative rule sums absolute adjacent
  differences divided by the sum of each pair.
- Use the least score. Share credit uniformly within the larger
  of 1e-14 and 1e-12 times the absolute optimum. Use the same tie
  rule for longest. Give equal weight to hidden positions, then
  calls within dates, then dates. No training or intact gaps
  available to the decision. Eligibility conditions on seven marks.
- [#586](https://github.com/DenisSergeevitch/whales2human/pull/586)
  asked which of two openings had an omission.
  [#986](https://github.com/DenisSergeevitch/whales2human/pull/986)
  forecast sensitivity to two possible edits. Here exactly one
  omission is known and the location is unknown.

## Original test

Start with two archives already studied for other purposes.
[Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) gives
961 calls on 63 dates from 8,719 rows after excluding 7,747 short,
two invalid and nine on singleton dates. [Hersh et al. S02 v2](../../SOURCES.md#s02-pacific-codas)
gives 6,485 calls on 206 dates from 24,237 after 36 invalid dates,
17,704 short calls and 12 singletons. Follow
[#983](https://github.com/DenisSergeevitch/whales2human/pull/983)
for the first six positive contiguous gaps. Removing all Pacific
dates with GAL or blank locations leaves 2,214 calls on 93 dates.

Longest scores **87.90% and 82.09%** respectively, 73.49% without
those Pacific dates. Tables give accuracy in percent and gains in
percentage points. Paired columns follow the two source columns.
Lower limits use 19,999 paired resamples of dates within each
archive, seed 4751, percentile fraction 0.05/34 for the 17 rules
on two archives. These approximate simultaneous limits assume
exchangeable dates. Shared animals can violate that assumption.

| Rule | S01 | S02 | Gains | Lower limits | No GAL gain | Initial |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Share step abs | 95.19 | 90.58 | +7.29 / +8.49 | +3.29 / +6.18 | +12.98 | Pass |
| Share step sq | 94.01 | 90.13 | +6.11 / +8.04 | +2.68 / +5.88 | +12.37 | Pass |
| Share step max | 91.85 | 89.39 | +3.95 / +7.30 | +1.27 / +5.31 | +11.55 | Pass |
| Share bend abs | 92.86 | 91.89 | +4.96 / +9.80 | -0.29 / +6.82 | +17.01 | Open |
| Share bend sq | 93.09 | 91.99 | +5.19 / +9.90 | +0.42 / +6.95 | +17.01 | Pass |
| Share bend max | 91.24 | 90.87 | +3.34 / +8.78 | -0.83 / +6.02 | +15.17 | Open |
| Share skip abs | 91.54 | 85.45 | +3.64 / +3.36 | +1.17 / +2.00 | +6.12 | Pass |
| Share skip sq | 90.66 | 85.20 | +2.76 / +3.11 | +0.62 / +1.97 | +5.45 | Pass |
| Log step abs | 95.30 | 91.51 | +7.40 / +9.42 | +2.97 / +6.83 | +15.10 | Pass |
| Log step sq | 95.33 | 91.45 | +7.43 / +9.36 | +3.16 / +6.73 | +15.77 | Pass |
| Log step max | 92.67 | 88.93 | +4.77 / +6.84 | +0.98 / +4.43 | +12.73 | Pass |
| Log bend abs | 91.90 | 90.59 | +4.00 / +8.49 | -1.91 / +5.68 | +14.81 | Open |
| Log bend sq | 92.29 | 90.49 | +4.39 / +8.40 | -1.10 / +5.54 | +14.97 | Open |
| Log bend max | 91.35 | 88.80 | +3.45 / +6.71 | -1.73 / +4.00 | +12.75 | Open |
| Log skip abs | 90.97 | 84.85 | +3.07 / +2.76 | +0.38 / +1.24 | +5.58 | Pass |
| Log skip sq | 90.88 | 85.57 | +2.98 / +3.48 | +0.53 / +1.96 | +6.81 | Pass |
| Relative | 95.28 | 90.91 | +7.38 / +8.82 | +2.83 / +6.29 | +13.86 | Pass |

Both archives exceed 30 calls on five dates. All 17 rules gained
on average, after every one-date omission, on the three central
positions combined and in the no-GAL repeat. Five have a nonpositive
S01 lower limit and stay open. Twelve met every planned condition.
These are correlated tests of one idea.

For the first listed rule, leaving out one date gives gains of
6.63–7.46 and 8.23–8.58 points respectively. By hidden click
2 through 6 the gains were +1.47, +8.01, +10.97, +11.30, +4.70
in S01 and +14.08, +15.97, +9.97, +3.36, −0.95 in S02. On S02
line 93 with click 5 hidden, only the reference among these two
choices was correct. On the Pacific table all 17 rules gained at
click 2 and all 17 lost at click 6. The vulnerable position differs
between samples.

## Two additional blocks

The original counts include repeated worksheet locations. See
the [139/136 remote and 383/379 birth checks](#sensitivity-to-repeated-locations) below.

After seeing the original scores, freeze all 17 rules for another
test under the second plan. Their timing data had already been
examined in [#993](https://github.com/DenisSergeevitch/whales2human/pull/993).
Do not promote rules based on these results.

- [Aluma et al., CETI, DSWP and Haifa S05](../../SOURCES.md#s05-birth-encounter)
  gives 386 eligible calls of 5,731 on 8 July 2023. The 17 segments
  form one encounter. Ignore the whale column.
- [CETI, DSWP and Haifa S62R](../../SOURCES.md#s62r-remote-codas)
  gives 146 of 919 rows from 17 of the 20 additional CETI23 sheets.
  Take first-sheet marks. Compare complete equal-length trains
  across files, starting with the twelve from #983 and continuing
  by filename. Exclude a later possible copy if every gap differs
  by less than 2 ms. None removed. The separate CETI22 file gives
  one of 91, below two. Capture dates are unconfirmed. The CETI23
  gaps already have whole-ms resolution.
- Pool calls within each block. Use the same five positions. Longest
  scores **84.82% and 62.81%**. Minimum shows the lowest gain after
  omitting one recording segment or file. Central combines hidden
  clicks 3–5. Second means hiding click 2. Omission sensitivity
  cannot estimate uncertainty across dates.

| Rule | S05 | CETI23 | Gains | Minimum | Central | Second |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Share step abs | 87.62 | 73.90 | +2.80 / +11.10 | +2.05 / +5.84 | +6.82 / +14.16 | -5.31 / -5.14 |
| Share step sq | 86.84 | 72.60 | +2.02 / +9.79 | +1.29 / +4.85 | +5.27 / +10.16 | -4.53 / -1.03 |
| Share step max | 85.95 | 72.21 | +1.13 / +9.41 | +0.18 / +4.09 | +3.04 / +9.23 | -3.71 / -0.23 |
| Share bend abs | 84.04 | 71.85 | -0.78 / +9.04 | -1.58 / +3.96 | +6.99 / +16.78 | -14.90 / -16.78 |
| Share bend sq | 83.11 | 71.64 | -1.71 / +8.84 | -2.35 / +3.47 | +4.84 / +14.95 | -13.08 / -14.04 |
| Share bend max | 81.01 | 69.86 | -3.81 / +7.05 | -4.60 / +1.88 | +4.15 / +11.64 | -12.82 / -12.67 |
| Share skip abs | 85.18 | 68.42 | +0.36 / +5.62 | +0.00 / +3.17 | +2.33 / +5.02 | -4.02 / -4.45 |
| Share skip sq | 85.34 | 66.71 | +0.52 / +3.90 | +0.18 / +1.88 | +2.07 / +1.94 | -2.98 / -1.03 |
| Log step abs | 86.68 | 73.42 | +1.87 / +10.62 | +1.03 / +5.54 | +6.39 / +15.07 | -6.61 / -9.59 |
| Log step sq | 86.42 | 71.92 | +1.61 / +9.11 | +0.65 / +3.47 | +5.79 / +11.07 | -5.31 / -7.19 |
| Log step max | 84.79 | 71.58 | -0.03 / +8.77 | -1.11 / +2.44 | +3.22 / +9.61 | -4.62 / -4.22 |
| Log bend abs | 82.85 | 70.62 | -1.97 / +7.81 | -3.11 / +1.88 | +6.82 / +17.58 | -17.75 / -19.52 |
| Log bend sq | 81.24 | 68.77 | -3.58 / +5.96 | -4.63 / -0.10 | +4.84 / +16.32 | -17.49 / -25.68 |
| Log bend max | 79.82 | 66.10 | -5.00 / +3.29 | -6.16 / -3.76 | +2.76 / +11.64 | -16.32 / -25.68 |
| Log skip abs | 83.21 | 65.75 | -1.61 / +2.95 | -1.99 / +0.50 | +2.42 / +5.59 | -10.23 / -11.99 |
| Log skip sq | 84.15 | 63.01 | -0.67 / +0.21 | -1.06 / -3.07 | +1.04 / +0.57 | -5.05 / -11.30 |
| Relative | 86.74 | 72.88 | +1.92 / +10.07 | +0.94 / +4.65 | +6.48 / +15.41 | -7.38 / -11.30 |

Nine rules lost on S05, including four original passes. Share bend
sq, log step max and both log skip rules are those four. Eight
passed initially and gained in both extra blocks. Seven of these
keep a strictly positive gain after every file omission. Share
skip abs ties after one S05 omission. Three other methods can
lose after dropping one CETI23 file.

The central three positions favor all rules on both blocks.
With all files, every rule loses at click 2 on both. For the first rule,
the S05 losses at clicks 2 and 6 were 5.31 and 1.17 points. In
CETI23 the 5.14 point loss at click 2 contrasts with a 30.48
point gain at click 5. One counterexample is CETI23-038, sheet
row 9 with click 6 hidden. Longest was correct and the first
rule missed. An edge has only one neighboring gap to constrain
a split. Natural changes in tempo are another plausible source of
error. The experiment cannot separate those explanations.

## Check and limit

An independent scalar implementation reconstructs exact decimal
clocks, removes a mark and inserts trial midpoints. Every candidate
choice including tie weights agrees on 670,140 decisions and
47,880 more in the additional blocks. The original calculation
also checks the row sets, date omissions and bootstrap bounds by
resample counts. The extra blocks reuse the #993 row selection and
check choices with the scalar version. All five edits from each call
are dependent. The same animals may recur across sources.

Future tests should compare blinded audio annotations with known
misses, including intact calls to measure false alarms. Equal
omission risk across positions is artificial. A method for finding
a guaranteed omission cannot tell us if an omission occurred,
whether a whale responded or what the clicks mean.

## Sensitivity to repeated locations

[Follow-up plan](https://github.com/weals-theater/whales2human/commit/d6e1ecc57539169912990a11897e4b1447cdbeea)
· [Run](../../experiments/README.md#hidden-position-after-removing-repeated-locations)
· [Script](../../experiments/hidden_position_repeats.py)

**Removing repeated locations preserves all 17 losses at click 2
when all files contribute. Leaving one file out can reverse two
CETI23 losses.** The original 146 and 386 count annotation
rows. The different-file screen missed shared locations within a
file. Following the [#986 waveform comparison](https://github.com/DenisSergeevitch/whales2human/pull/986),
we froze two further remote selections with all earlier scores
known. A separate birth check was added post hoc.

- Compare the first seven worksheet times within each CETI23 file.
  Among 1,022 marks there are 962 distinct file and time combinations.
  Seven pairs share all seven and three more share 2, 3 or 6.
  These match the ten pairs with shared audio windows in #986.
  This script checks the times against that list without reading audio.
- For S05 add the first six gaps to TfS using decimal arithmetic.
  Among 2,702 marks, 2,672 distinct segment and time combinations
  remain. Three pairs match completely and four further pairs
  share 1, 1, 1 or 6. We checked annotations only on S05.
- Keep the first row per complete match. Separately keep the first
  row per connected component sharing any exact time. All overlaps
  are disjoint pairs. Each block retains 17 contributing files or
  segments. The checks cannot rule out near copies or calls recorded
  by different sensors.

The table shows gains against longest in percentage points, with
first-rule accuracy and longest accuracy in percent. Mean wins and
central wins count rules with a strictly positive gain across all
edits and across the three central edits respectively. Every one of
the 17 tests loses at click 2 in every row with all files included.

| Block | Rows | Longest | First rule | Gain at click 2 for first rule | Mean wins | Central wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CETI23 original | 146 | 62.81 | 73.90 | −5.14 | 17 | 17 |
| CETI23 complete | 139 | 62.88 | 74.32 | −5.40 | 16 | 17 |
| CETI23 any | 136 | 62.65 | 74.93 | −4.78 | 16 | 16 |
| S05 original | 386 | 84.82 | 87.62 | −5.31 | 8 | 17 |
| S05 complete | 383 | 84.91 | 87.78 | −5.35 | 9 | 17 |
| S05 any | 379 | 84.75 | 87.65 | −5.41 | 9 | 17 |

### Which click 2 losses survive file omissions?

The second plan asked for omission reversals. Our first report only
gave the omission minima averaged over positions. Here we hold the
hidden position at click 2, remove each of the 17 contributing files
or segments in turn and average over the remaining calls. Ranges
are percentage point gains over picking the longest gap. Column
counts identify the three selections above. These are sensitivity
ranges on the same recordings.

| Rule | S05 386 | S05 383 | S05 379 | CETI23 146 | CETI23 139 | CETI23 136 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Share step abs | -6.048 to -3.973 | -6.098 to -3.994 | -6.164 to -4.039 | -8.482 to -3.147 | -9.048 to -3.309 | -8.333 to -2.632 |
| Share step sq | -5.242 to -3.425 | -5.285 to -3.444 | -5.342 to -3.482 | -3.125 to +0.495 | -3.333 to +0.532 | -3.431 to +0.549 |
| Share step max | -4.643 to -2.466 | -4.487 to -2.479 | -4.541 to -2.507 | -1.488 to +0.816 | -1.587 to +0.858 | -1.634 to +0.877 |
| Share bend abs | -15.995 to -13.014 | -15.583 to -12.810 | -15.753 to -12.953 | -20.089 to -15.035 | -20.476 to -15.074 | -20.098 to -14.662 |
| Share bend sq | -14.113 to -11.096 | -13.686 to -10.882 | -13.836 to -11.003 | -17.411 to -12.238 | -17.619 to -12.132 | -17.157 to -11.654 |
| Share bend max | -13.930 to -11.096 | -13.462 to -10.882 | -13.623 to -11.003 | -14.732 to -10.993 | -14.762 to -11.397 | -14.216 to -10.902 |
| Share skip abs | -4.545 to -3.151 | -4.586 to -3.168 | -4.641 to -3.203 | -5.435 to -3.191 | -4.962 to -3.309 | -5.039 to -3.383 |
| Share skip sq | -3.372 to -2.507 | -3.402 to -2.522 | -3.443 to -2.537 | -1.449 to -0.446 | -1.527 to -0.476 | -1.562 to -0.490 |
| Log step abs | -7.478 to -5.616 | -7.544 to -5.647 | -7.635 to -5.710 | -12.054 to -7.692 | -12.381 to -7.721 | -11.765 to -7.143 |
| Log step sq | -6.305 to -4.521 | -6.361 to -4.545 | -6.437 to -4.596 | -9.375 to -5.245 | -10.000 to -5.515 | -9.314 to -4.887 |
| Log step max | -5.523 to -3.288 | -5.375 to -3.306 | -5.439 to -3.343 | -5.941 to -2.914 | -5.851 to -2.696 | -6.044 to -2.757 |
| Log bend abs | -19.208 to -15.753 | -19.083 to -15.840 | -19.311 to -16.017 | -23.661 to -16.667 | -23.333 to -17.279 | -23.039 to -16.917 |
| Log bend sq | -19.048 to -15.753 | -18.910 to -15.840 | -19.094 to -16.017 | -28.218 to -23.050 | -28.191 to -23.897 | -28.022 to -23.684 |
| Log bend max | -17.937 to -14.521 | -17.788 to -14.601 | -17.961 to -14.763 | -29.208 to -23.759 | -29.787 to -24.265 | -29.670 to -24.060 |
| Log skip abs | -11.746 to -9.178 | -11.859 to -9.229 | -11.974 to -9.331 | -13.406 to -9.574 | -12.595 to -9.924 | -12.791 to -10.150 |
| Log skip sq | -5.714 to -4.318 | -5.769 to -4.342 | -5.825 to -4.391 | -12.376 to -9.574 | -12.234 to -9.926 | -12.637 to -10.150 |
| Relative | -8.358 to -6.438 | -8.432 to -6.474 | -8.533 to -6.546 | -13.839 to -8.865 | -12.857 to -8.984 | -12.255 to -8.647 |

On the 146 CETI23 rows, share step max loses only a third of a call
in net tie credit. Its gain becomes +0.47, +0.82 or +0.33 points
without CETI23-163b, 163c or 223 respectively. Share step sq loses
1.5 calls and gains +0.35 without 163c or +0.50 without 223. The
same omissions reverse these two rules on 139 and 136 rows. The
other 15 CETI23 losses and all 17 S05 losses survive every single
omission on all three selections. We checked all 102 ranges with
scalar choices and exact fractional tie credit.

### Which averages depend on the repeated locations?

Gains below use the original, complete-match and any-shared-mark
selections in that order. Positive values favor reconstruction.

| Rule | CETI23 points | S05 points |
| --- | ---: | ---: |
| Share step abs | +11.096 / +11.439 / +12.279 | +2.798 / +2.872 / +2.902 |
| Share step sq | +9.795 / +10.216 / +10.882 | +2.021 / +2.141 / +2.164 |
| Share step max | +9.406 / +9.808 / +10.270 | +1.131 / +1.279 / +1.293 |
| Share bend abs | +9.041 / +9.424 / +10.368 | -0.777 / -0.522 / -0.475 |
| Share bend sq | +8.836 / +9.065 / +10.000 | -1.710 / -1.462 / -1.425 |
| Share bend max | +7.055 / +7.338 / +8.235 | -3.808 / -3.577 / -3.562 |
| Share skip abs | +5.616 / +5.396 / +5.368 | +0.363 / +0.157 / +0.158 |
| Share skip sq | +3.904 / +3.741 / +3.676 | +0.518 / +0.313 / +0.317 |
| Log step abs | +10.616 / +10.935 / +11.765 | +1.865 / +1.958 / +1.979 |
| Log step sq | +9.110 / +9.209 / +10.000 | +1.606 / +1.775 / +1.794 |
| Log step max | +8.767 / +9.065 / +9.657 | -0.026 / +0.165 / +0.167 |
| Log bend abs | +7.808 / +7.986 / +8.897 | -1.969 / -1.880 / -1.847 |
| Log bend sq | +5.959 / +6.187 / +7.059 | -3.575 / -3.394 / -3.377 |
| Log bend max | +3.288 / +3.309 / +4.118 | -5.000 / -4.804 / -4.802 |
| Log skip abs | +2.945 / +2.878 / +3.088 | -1.606 / -1.828 / -1.847 |
| Log skip sq | +0.205 / +0.000 / -0.147 | -0.674 / -0.888 / -0.897 |
| Relative | +10.068 / +10.360 / +11.176 | +1.917 / +1.880 / +1.900 |

Log skip sq goes from a small gain to a tie and then a loss in
CETI23. Its central gain also turns negative on 136 rows (−0.123
points). Log step max moves from just below to just above zero
in S05. The number gaining on both blocks moves from eight to
nine. The number gaining under every file or segment omission
moves from seven to six. The worst S05 omission now produces
a loss for share skip abs and a tie for share skip sq. Log bend
sq in CETI23 gains under every file omission on 136 rows only.
Removing repeated locations alone leaves the position signs unchanged. The scalar
midpoint and vectorized checks agree for all selections.

These are sensitivities to the choice of rows, without new dates
or verified naturally missed clicks. The initial twelve passes on
S01 and S02 and five open results are unchanged.

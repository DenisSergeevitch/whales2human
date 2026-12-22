# One birth encounter changes the picture at millisecond resolution

T-993 · [#993](https://github.com/DenisSergeevitch/whales2human/pull/993) · @weals-theater with OpenAI Codex

[Plan](https://github.com/weals-theater/whales2human/commit/aa333f27ce914210d0c514704df5cb8a795671fc)
· [Run](../../experiments/README.md#birth-encounter-and-remote-endings)
· [Independent check](../../experiments/birth_endings_check.py)

**Rounding to a millisecond changed how many pauses were longer
than both neighbors in 39 of 386 calls.** The 17 birth recordings
cover a single encounter. Additional remote files are already on
that grid, hiding any such change. Four cross-date questions from
[#983](https://github.com/DenisSergeevitch/whales2human/pull/983)
and [#986](https://github.com/DenisSergeevitch/whales2human/pull/986)
remain open. This test concerns timing within a call with seven
marked clicks. It identifies neither a caller nor a response.

## Where the rounding test has power

The original counts include repeated worksheet locations. See
the [139/136 remote and 383/379 birth checks](#sensitivity-to-repeated-locations) below.

Count strict interior maxima among the first six gaps. All retained
calls have gaps at least 1 ms. Round gaps to nearest ms with halves
up. Alternatively round cumulative times on a common grid and
difference them. Integrate the change indicator over a uniform
grid offset by splitting at every rounding breakpoint.

- On [S05](../../SOURCES.md#s05-birth-encounter) the rates were
  10.10% for direct gaps and 11.28% for cumulative times. The
  second is 43.542 expected changes in 386 calls across offsets.
  No retained row has all gaps on whole milliseconds. Dropping
  each recording in turn gives 9.04–10.91% and 10.18–11.97%.
  These are sensitivity ranges. One encounter gives no estimate
  of uncertainty across dates.
- In the additional [S62R](../../SOURCES.md#s62r-remote-codas)
  CETI23 panel the two rates were necessarily zero. All 146 rows
  start with six whole-ms gaps. Any common offset preserves them.
  The unrounded values are unknown. This cannot refute a >1% effect
  on finer timestamps. The rule requires 30 calls on five dates.

## Does a clear opening predict an unambiguous ending?

At the fourth click, divide the first three gaps by their sum.
Predict whether a unique permutation minimizes total absolute
distance to the next three shares normalized separately. Add
the minimum pairwise separation of the opening shares. A second
check concerns hypothetical deletion. For three gaps a, b, c,
compare the worse imbalance after joining adjacent gaps either
way to the two original adjacent ratios, larger over smaller.
The strict flag requires a ratio below both. The loose flag needs
it below at least one. Use each opening flag to predict the same
ending flag. Neither test infers an actual omission.

Fit standardized ridge with penalty 10 on each reference set,
clip to [0,1]. Keep #983's history of log gaps and total, shares,
sorted shares and pairwise signs, adding their squares and three
share distances for the permutation task. Compare with the training
frequency and with the mean answer after borrowing an ending from
each training date's closest opening in log-gap space. Recompute
the permutation target with the test opening and each donor ending.
First row breaks ties. All calls in each test block have equal weight.

| Block | Outcome | Events | Fit | History | Added | Frequency | Matched |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| CETI23 | Unique | 64 | S01 | 0.262712 | 0.216406 | 0.253259 | 0.210758 |
| CETI23 | Strict | 10 | S01 | 0.066778 | 0.066887 | 0.068352 | 0.068067 |
| CETI23 | Loose | 13 | S01 | 0.085347 | 0.085310 | 0.088142 | 0.085861 |
| CETI23 | Unique | 64 | S02 | 0.257183 | 0.236125 | 0.276469 | 0.194108 |
| CETI23 | Strict | 10 | S02 | 0.059041 | 0.058626 | 0.067881 | 0.067225 |
| CETI23 | Loose | 13 | S02 | 0.078761 | 0.078544 | 0.087879 | 0.087273 |
| CETI23 | Unique | 64 | noGAL | 0.268793 | 0.238117 | 0.267945 | 0.192307 |
| CETI23 | Strict | 10 | noGAL | 0.067287 | 0.067169 | 0.068129 | 0.067959 |
| CETI23 | Loose | 13 | noGAL | 0.087380 | 0.087373 | 0.088257 | 0.088244 |
| S05 | Unique | 196 | S01 | 0.226263 | 0.206759 | 0.250153 | 0.189145 |
| S05 | Strict | 7 | S01 | 0.017999 | 0.018020 | 0.018098 | 0.018135 |
| S05 | Loose | 8 | S01 | 0.019738 | 0.019702 | 0.020537 | 0.020473 |
| S05 | Unique | 196 | S02 | 0.232116 | 0.208427 | 0.260873 | 0.194370 |
| S05 | Strict | 7 | S02 | 0.015693 | 0.015413 | 0.017988 | 0.017797 |
| S05 | Loose | 8 | S02 | 0.017094 | 0.016728 | 0.020490 | 0.020242 |
| S05 | Unique | 196 | noGAL | 0.232979 | 0.210228 | 0.256031 | 0.202608 |
| S05 | Strict | 7 | noGAL | 0.017150 | 0.017027 | 0.018044 | 0.018001 |
| S05 | Loose | 8 | noGAL | 0.019630 | 0.019621 | 0.020559 | 0.020508 |

Lower Brier is better. With either training archive and after
excluding Pacific dates containing GAL or a blank location, the
augmented permutation model beats history and loses to matched
openings on both blocks. The loss persists under every S05
segment omission. On Haifa CSV row 1262 the Pacific model gave
0.882 and the donor 0.320. Several assignments tied.

Pacific deletion cues improve on all three comparators on the full
blocks. Their S05 gains over the donor can reverse after a segment
omission. The strict Dominica slope is negative (−0.000277)
and the fit loses to history twice. S05 has seven strict events
and eight loose events. Four of the ten strict remote events
include a gap of 11–15 ms. Close pulses or annotation errors could
therefore dominate a rare flag. Evaluate those rows against audio
and repeat on finer annotations with dated encounters. No positive
transfer claim passes the planned five varying dates and eight
minority observations on both sides.

## Inputs and independent check

Reuse [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
and [Hersh et al. S02](../../SOURCES.md#s02-pacific-codas) for fits,
961 calls on 63 dates and 6,485 on 206. The no-GAL repeat uses
2,214 on 93. Date parsing, two calls per date and positive first
six gaps follow #983. These archives and the following annotations
have prior uses. The four tests were fixed before scoring these
additional blocks.

- Aluma et al., Project CETI, DSWP and Haifa's S05 on 8 July 2023
  shares no training date. Keep 386 of 5,731 rows with six positive
  opening gaps. Ignore the whale column as in the S05 correction.
- For CETI, DSWP and Haifa's S62R keep first-sheet times in the 21
  files outside #983. Of 919 rows in 20 CETI23 sheets, 146 qualify
  from 17 sheets. Only one of 91 CETI22 rows qualifies, below two.
  Screen across remote files, starting with the twelve earlier ones,
  for equal-length trains with all gaps differing by less than
  2 ms. None removed. No exact six-gap match with training or those
  earlier files. Unknown dates and possible shared animals or
  recordings preclude pooling these files as independent encounters.

The check re-reads positions and times independently, uses decimal
arithmetic for gaps, midpoint imbalances and an ordered-share test
for uniqueness, solves ridge by QR, enumerates donor assignments
and integrates changes on a shifted grid. It agrees on both panels
and all 4,788 forecasts. Same source files and hashes. No threshold
or outcome was revised after scoring.

## Sensitivity to repeated locations

[Follow-up plan](https://github.com/weals-theater/whales2human/commit/143ef890faa3e75dd73bb4e0965d68e4c2937610)
· [Run](../../experiments/README.md#birth-and-remote-repeated-locations)
· [Script](../../experiments/birth_endings_repeats.py)

The original 146 and 386 count **annotation rows**. The first
screen compared different remote files. It missed repeated
locations within a file. After seeing the original scores and
the [#986 audio check](https://github.com/DenisSergeevitch/whales2human/pull/986),
we froze two additional remote selections. The separate birth
diagnostic below was added post hoc.

- CETI23 has 962 distinct file and timestamp combinations among
  1,022 marks. Seven disjoint pairs have identical first seven
  times. Three more pairs share 2, 3 or 6. These are exactly the
  ten pairs with shared waveform windows in #986. This script
  checks the timestamps against that list. It needs no audio.
- S05 has 2,672 distinct segment and timestamp combinations among
  2,702 marks. Reconstruct times by adding the first six gaps to
  TfS with decimal arithmetic. Three disjoint pairs match at all
  seven times. Four more share 1, 1, 1 or 6 times. This is an
  annotation check only. Distinct role labels cannot establish
  distinct clicks.

Keep the first row per complete match, then as a separate
sensitivity keep the first row per component sharing any exact
mark. Every component with overlap is a pair. Neither rule can
exclude near copies or multiple recordings of the same call.
Results keep equal row weights within each block, 17 contributing
files or segments each. The headings below give events, rounding
rates and the two Pacific uniqueness Brier scores.

| Block | Rows | Unique / strict / loose | Gaps / times | Added / matched |
| --- | ---: | ---: | ---: | ---: |
| CETI23 original | 146 | 64 / 10 / 13 | 0% / 0% | .236125 / .194108 |
| CETI23 complete | 139 | 63 / 10 / 13 | 0% / 0% | .235355 / .196910 |
| CETI23 any | 136 | 62 / 9 / 11 | 0% / 0% | .235823 / .196925 |
| S05 original | 386 | 196 / 7 / 8 | 10.10% / 11.28% | .208427 / .194370 |
| S05 complete | 383 | 196 / 7 / 8 | 10.18% / 11.37% | .206199 / .195198 |
| S05 any | 379 | 195 / 7 / 8 | 10.03% / 11.28% | .205073 / .195070 |

On 379 birth rows that is 38 direct changes and 42.742 expected
changes over grid offsets. Counts on 383 remain 39 and 43.542.
Remote rounding is still forced to zero by input precision.
Across all three fits, three targets and three comparators,
no sign of a mean Brier difference against the added cue changes
on either block. In particular the unique-assignment model
still loses to matched openings. Pacific strict and loose scores
on 136 remote rows are .055260 and .068775 versus .055780 and
.069082 for history. On 379 birth rows those scores are .015694
and .017027 versus .015981 and .017402. The QR and donor checks
agree after each selection. No dates were added and all four
questions stay open.

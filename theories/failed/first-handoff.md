# T-589 · Can one click reveal a change of role?

**Peak level beat normalized pulse shape on both dates.** This is a test
of reconstructing an existing annotation. The marked starts and two
earlier labels are given to us. Given how strongly the labels sort by recorded
intensity, a level advantage is expected. Even when the labels are
defined entirely by intensity, shape scores well above 50%. We cannot
infer a change of animal or isolate what shape adds beyond level.

[Shared rhythm](../current/shared-rhythm.md) · [Plan](https://github.com/weals-theater/whales2human/blob/b0064270623953f27a415c5ffdf85c19810b9ea3/experiments/first-handoff-plan.md) · [Replay](../../experiments/README.md#first-handoff)

## What is available on the first click?

[#587](https://github.com/DenisSergeevitch/whales2human/pull/587) gave
a classifier ten marked positions and two equal group sizes. We knew
its initial result before choosing this question. Here the target is
whether the *next coda start* changes Focal class relative to the
immediately preceding start. Can we recognize that change 3 ms into
the new mark? No second recorder or completed coda is required, unlike
the matched comparisons in [#497](https://github.com/DenisSergeevitch/whales2human/pull/497)
and [#534](https://github.com/DenisSergeevitch/whales2human/pull/534).

Use the 27 launch sheets and their corresponding 60 kHz mono files
from Gubnitsky, Mevorach, Gero, Gruber and Diamant
([S04](../../SOURCES.md#s04-may-recordings)). Order first-sheet starts
within file at the nearest sample. Of 758 starts (4,421 click marks),
243 had a nonbinary or tied start at or within 10 s before the decision
mark. Another 212 lacked both reference classes. No further audio edge
or flat-window exclusions. This leaves 303 decisions in 15 files.
On May 20, 2018, 218 decisions used 258 distinct rows containing
1,500 clicks. On May 23, 85 used 112 rows containing 624 clicks.
Both days were already studied. No fitting, tuning or independent
encounter count. Rows recur, and recorders on May 20 can share sound.

Use only the last first click of each class in the window and the new
first click. Assume the two old classes are given, even if an earlier
series is still active. Center a 121-sample snippet on the largest
absolute deviation from the mean within ±2 ms of each mark. Compare
demeaned unit vectors by maximum absolute cross-correlation within
±15 samples. Choose the closer reference. Alternatives use the nearest
log peak deviation, repeat the last role or compare shapes 30 ms before
all three marks. Ties keep the last role. A displaced window can
contain other pulses. Focal 0 can pool animals. A marked onset does
not establish that any animal could have detected it.

## Where it failed

Balanced accuracy averages switch and repeat recall equally. Fractions
in each cell are correct switches and correct repeats, respectively.

| Date | Shape | Level | 30 ms earlier | Repeat last |
| --- | --- | --- | --- | --- |
| May 20 | 116/160, 43/58 · 73.32% | 131/160, 45/58 · 79.73% | 75/160, 30/58 · 49.30% | 0/160, 58/58 · 50% |
| May 23 | 58/72, 8/13 · 71.05% | 68/72, 13/13 · 97.22% | 39/72, 8/13 · 57.85% | 0/72, 13/13 · 50% |

Switches made up 160/218 (73%) and 72/85 (85%). Constant repeat
and constant switch both score exactly 50% by construction. The
meaningful comparison is with level. Each date had at least ten
switches and repeats. The point estimates for shape exceeded 70%,
with substantial uncertainty below. Shape missed the required
advantage of more than five points over level on both dates.
Among disagreements, shape won 18 and lost 35 on May 20, won one and
lost 16 on May 23. In `sw140a_Coda_15` row 11, following row 10, shape
missed a switch that level caught. In row 16 of the same file, the
reverse happened. Row numbers include the header. The detailed replay
prints every result, including all 78 shape mistakes.

Dropping each file in turn leaves shape at 71.64–75.03% and level at
78.21–83.47% on May 20, shape at 61.11–82.33% and level at 96.05–97.83%
on May 23. These ranges show sensitivity to clustered examples. They
are not confidence intervals for new dates.

| Planned restriction | May 20 N · shape / level | May 23 N · shape / level |
| --- | --- | --- |
| No clipping or nearby mark | 100 · 71.13 / 79.96% | 13 · 37.50 / 100% |
| Reference levels within twofold | 58 · 64.31 / 68.33% | 29 · 92.31 / 94.23% |
| Earliest triples without reused rows | 76 · 75.67 / 80.81% | 32 · 91.07 / 96.43% |
| One recorder per date | 168 · 74.25 / 78.21% | 85 · 71.05 / 97.22% |

The first row drops a triple if any of its three first marks has a
sample at ≥99.9% full scale within ±3 ms or another mark within 6 ms.
The first three May 23 rows leave just 1, 3 and 4 repeats, respectively.
Each misses the ten-repeat floor, so interpret those scores descriptively.
The twofold screen retains 18 repeats on May 20. The last row uses
sw140b and sw143a.

## How independent are the labels?

[Additional checks after scoring](https://github.com/weals-theater/whales2human/blob/f90ce7484543e5bf8c41ec0f45afa6975fc0a6f0/experiments/first-handoff-checks.md).
Compare each Focal 1 target to each Focal 0 target in the same file.
Column three of the sheet is an offline intensity measure, never a
predictor. All targets had numeric values. Count a tie as half.

| Date and quantity | Higher / tied / lower for Focal 1 | Pooled | Equal file weight |
| --- | --- | ---: | ---: |
| May 20 sheet intensity | 2035 / 13 / 101 | 95.00% | 97.66% |
| May 20 first peak | 1929 / 0 / 220 | 89.76% | 93.29% |
| May 23 sheet intensity | 539 / 4 / 2 | 99.27% | 97.22% |
| May 23 first peak | 541 / 0 / 4 | 99.27% | 98.31% |

These pairs reuse targets extensively. A counterexample is
`sw143a_Coda_3`, row 15 (Focal 1, 0.98) against 18 (Focal 0, 0.99).
In `sw140b_Coda_25` row 26, another mark from row 27 arrives 1.68 ms
later. This was the only target with a competing mark within 3 ms.
Both rules missed the switch. The clean restriction excludes it.

Of 303 targets, 101 also occur in the 99 pairs of #587. Excluding
those leaves 123 and 79 targets. Requiring all three rows outside that
benchmark leaves 76 and 77. Shape still trails level, 71.73 vs 86.49%
and 71.39 vs 96.88%, respectively. These are still the same dates.

## Could shape classify labels made from level alone?

The [review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/589#pullrequestreview-6441047305)
prompted these exploratory checks. Outcomes and approximate control scores
were already public at the time of the [review plan](https://github.com/weals-theater/whales2human/blob/04db4555a3e65300eb71a2f9e2405cd475f6d1bf/experiments/first-handoff-review.md).
The same 27 files and original criteria remain in use. The review also
corrected two rounding errors. The May 20 minimum after dropping
sw140b 27 is 78.20533% (previously printed as 78.22%). The shape score
outside #587 is 71.73480% (previously 71.74%). No decisions changed.

The Focal 1 reference was louder in 196/218 and 84/85 triples. Predicting
Focal 1 above the midpoint of the two reference log peaks, regardless
of their order, scored 78.08% and 97.92% for switches. This is close to
nearest level. It does not establish how the sheets were annotated.

Now **replace every role** with whether worksheet intensity exceeds
0.5. Rebuild both references and the target from scratch. The threshold
is the reviewer's example. Intensity may use later information. It is
only used here to construct artificial labels.

| Label coverage | May | Switches / repeats | Shape | Level | Targets shared with Focal test |
| --- | ---: | ---: | ---: | ---: | ---: |
| All numeric intensities | 20 | 203 / 108 | 66.92% | 89.09% | 191/311 |
| Only binary Focal coverage | 20 | 132 / 64 | 69.22% | 88.07% | 191/196 |
| Either rule | 23 | 49 / 11 | 67.07% | 98.98% | 60/60 |

With no Focal filter 387 starts lacked both references. With the original
coverage requirement 243 starts had invalid histories and 259 lacked both
references. The latter version reproduces the review's 69.2% and 67.1%.
Even the fully role-blind version preserves substantial shape accuracy.
It changes the examples being scored. Subtracting percentages across
these rows cannot measure the independent information in shape.

## How stable are the differences?

We resampled whole contributing files within date, keeping paired decisions
and reusing a sampled file as a unit. The 654 May 20 row slots come from
258 distinct rows, 140 used at least three times. The corresponding May
23 counts are 255, 112 and 53. Resampling individual decisions would ignore
that dependence. These are 2.5th and 97.5th percentiles of 50,000 draws
per date. One May 23 draw lacked repeats and was omitted. Shared recordings
and just two dates still preclude population inference.

| May | Files | Shape | Level | Shape minus level, points |
| --- | ---: | ---: | ---: | ---: |
| 20 | 9 | 67.38–80.00% | 74.50–87.84% | −12.87 to −2.00 |
| 23 | 6 | 53.33–91.67% | 93.59–98.53% | −43.75 to −3.85 |

On May 23 sw143a 7 supplied 40/85 decisions and 6/13 repeats.
Even assuming independent repeats for illustration, 95% exact binomial
intervals are 31.58–86.14% for shape (8/13) and 75.29–100% for level
(13/13). With 90% recall, 13/13 occurs with probability 0.9^13 ≈ 25%.
Neither a reliable 70% floor for shape nor perfect recall follows.

## What happens when we exchange shapes?

The 30 ms displacement mainly measures the noise floor. Median log peak
differences between true and displaced cuts were 6.71 and 6.48 over all
slots (6.72 and 6.56 on targets). Only 3/654 and 0/255 displaced slots
had a mark within 3 ms. The three slots came from sw140a 16 row 4
reused in decisions 4, 5 and 6, hence 3/218 triples but 1/218 targets
on May 20. This comparison does not preserve level.

As a separate offline control we swapped normalized shapes of adjacent
rows in peak order within file, allowing up to a 1.25 peak ratio.
Each row has at most one partner. All original labels, level measurements,
references and decisions to score remain fixed. All uses of a row receive
the same substitute. Unpaired rows stay unchanged.

| May | Rows exchanged | Shape → swapped | All three exchanged | Shape → swapped on that subset |
| --- | ---: | ---: | ---: | ---: |
| 20 | 224/258 | 73.32 → 62.52% | 161 decisions, 44 repeats | 78.81 → 63.01% |
| 23 | 96/112 | 71.05 → 67.25% | 48 decisions, 6 repeats | 61.90 → 73.81% |

The last subset reverses direction with fewer than ten repeats. On the
May 20 subset shape slightly exceeded level (78.81 vs 78.53%), far short
of the original margin. This single permutation can select later donors.
It can disrupt paths and timing as well as any source differences.
It supplies neither an online rule nor a test of individual identity.

A separate reconstruction agreed on the artificial labels, decision counts
and uncertainty checks. In its first decoy pass the checker advanced by
one after pairing, allowing rows to be assigned twice (58.45% and 69.34%).
Advancing by two as planned and checking reciprocal pairs reproduced
62.52% and 67.25%. The primary implementation and its scores were
unchanged.

@weals-theater with OpenAI Codex · [#589](https://github.com/DenisSergeevitch/whales2human/pull/589).
A separate implementation using libsndfile and direct SciPy correlations
agreed on all 303 reference pairs, labels, shape, level and displaced
decisions, and the clean, level and reuse masks. A direct worksheet
recount agreed on the intensity orderings. This verifies arithmetic.
Next use independently localized callers at overlapping levels and
test onset detection before trying to infer a handoff.

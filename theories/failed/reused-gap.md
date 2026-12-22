# How much does a reused first gap help?

[T-584](https://github.com/DenisSergeevitch/whales2human/pull/584) · @weals-theater with OpenAI Codex · 2026-12-21

[Plan](../../experiments/reused-gap-plan.md) · [Replay](../../experiments/README.md#reusing-a-test-gap) · [Shared rhythm](../current/shared-rhythm.md)

**The predicted 1 ms advantage failed.** On 403 matched starts,
keeping training examples containing the answer saved **0.123 ms**
against keeping nearby alternatives. Replacing just the copied
gap slightly improved the prediction. On all 613 starts, holding
out a whole date raised error by 5.573 ms relative to holding out
one row. The matched comparison gives little reason to attribute
that larger difference to the copied gap alone.

[#561](https://github.com/DenisSergeevitch/whales2human/pull/561)
traced exact rows without fitting a model. Here the model,
features, split and test cases are new. We reuse Assayag, Gero,
Paradise and Diamant's retagged Dominica Sperm Whale Project
table [S19A](../../SOURCES.md#s19a-retagged-deployment).
This exploratory test estimates no effect on the paper's scores.

## The prediction

At the marked start of B, predict the time to its second click.
A is the immediately preceding start on this tag, in the other
focal class. Both directions qualify. Use the last two first gaps
of A's class including A, the last first gap of B's class, B's
class and the delays to B from A and the previous B. Only gaps
completed at least 100 ms before B may enter.

Take the mean answer of the five nearest training examples by
Euclidean distance. One unit is 100 ms for each gap, 7 seconds
for each delay and one class switch. Break ties in CSV order.
The context model drops both A gaps but keeps the clocks.
Also [repeat B's last gap](latest-gap.md). Unlike
[#314](https://github.com/DenisSergeevitch/whales2human/pull/314),
the main question concerns which examples enter training.

From 3,933 marks on 23 tags, 1,508 of 3,932 adjacencies switch
class on the same tag within 7 seconds. Drop 536 without both
histories (each previous start within 7 seconds of its own class's
next start), zero for invalid gaps and 275 missing the deadline.
Keep the alphabetically first eligible tag on each date, removing
84 other views. Every fit has at least five neighbors.

## Two ways to test the copied gap

Hold out one example. Its answer row can supply an input gap to
later examples even though that row is never another training label.
This deliberately permits shared dates. Of 613 answers, 166 never
recur and 44 lack a full set of controls. On the other 403, compare
the following arms on identical test cases.

- **Delete examples.** Remove every training example using the
  answer in any of its three gap slots. In the placebo arm instead
  remove one unaffected example per affected one. Match without
  replacement within each test, same tag and direction, nearest B
  onset within 60 seconds, in CSV order. Both arms remove 782
  examples in total over 403 fits. The five neighbors before
  deletion include affected examples in 162 fits and controls in 126.
- **Replace the field.** Keep all training examples and replace
  every copy of the answer gap with the previous B gap of the
  test case. Recompute neighbors, keeping labels fixed. This
  changes less of the training data, though the replacement itself
  may make a vector artificially close.

| Mean absolute error (ms), dates weighted equally | All 613 | Matched 403 |
| --- | ---: | ---: |
| Hold out one row | 21.761 | 21.388 |
| Delete affected examples | — | 21.962 |
| Delete controls | — | 21.838 |
| Replace only the answer gap | — | 21.324 |
| Hold out whole date | 27.333 | 27.273 |
| Whole date, context only | 28.529 | 27.461 |
| Repeat B's last gap | **15.743** | **13.305** |

The primary gain (delete affected minus delete controls) favored
keeping affected examples on 95 starts and opposed it on 93,
with 215 tied. It was positive on 8/13 dates. Leaving out a date's
scores gave −0.143 ms without sw103a to +0.278 without sw115b.
Without the largest date it was +0.080 ms. Of 8,192 sign flips
of the date means, 6,160 gave at least as large an absolute gain.
This is a sensitivity reference. Shared training sets and
nonrandom matching preclude a randomization claim.

Replacing the gap raised error on ten, lowered it on twenty and
left 373 unchanged. The mean change was **−0.064 ms**. This fails
the required advantage for keeping the original value, along with
the 1 ms deletion test and the positive leave-one-date-out rule.

## Check two neighboring misses

On sw085a, line 1686 of the source CSV (header 1) has a 44.72 ms
answer. Deleting affected examples predicts 241.02 ms and deleting
controls predicts 164.48 ms. Two rows later the answer is 49.91 ms
and those predictions are 163.45 and 242.45 ms. The deletion gain
swings from +76.54 to −79.01 ms. Direct field replacement changes
neither prediction from the unpurged fit. B's prior gaps are 46.25
and 44.72 ms respectively.

## Date scores

One tag per recording date. Full, context and repeat are errors
in ms on all eligible starts with dates held apart. The last two
columns are differences on matched cases only. Positive values
favor keeping examples or the original field, respectively.

| Tag | All | Full | Context | Repeat | Matched | Deletion gain | Replace minus keep |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sw061b | 288 | 48.64 | 36.47 | 32.61 | 203 | +0.651 | -0.795 |
| sw078a | 40 | 49.83 | 46.94 | 38.82 | 23 | +0.147 | -0.039 |
| sw085a | 88 | 33.96 | 30.14 | 24.25 | 56 | +0.496 | -0.263 |
| sw090a | 56 | 26.60 | 20.91 | 13.13 | 31 | -0.599 | +0.254 |
| sw091a | 37 | 40.23 | 31.33 | 20.23 | 27 | +0.025 | +0.170 |
| sw097a | 14 | 20.50 | 18.58 | 11.59 | 11 | -0.248 | 0.000 |
| sw100a | 18 | 14.54 | 16.99 | 7.81 | 14 | +0.647 | 0.000 |
| sw103a | 18 | 29.15 | 24.05 | 17.13 | 10 | +3.324 | 0.000 |
| sw106a | 9 | 44.12 | 49.57 | 9.93 | 3 | -1.048 | 0.000 |
| sw114b | 16 | 15.00 | 32.28 | 6.41 | 15 | +0.210 | -0.161 |
| sw115b | 7 | 8.18 | 22.20 | 11.08 | 4 | -1.736 | 0.000 |
| sw119a | 8 | 22.85 | 17.79 | 8.26 | 4 | +0.046 | 0.000 |
| sw133a | 5 | 7.33 | 18.73 | 7.76 | 0 | — | — |
| sw134a | 9 | 21.73 | 33.42 | 11.38 | 2 | -0.308 | 0.000 |

## Limits

A separate implementation used the exported pair and history links,
normalized calendar dates and direct distance sorting. It agreed
on all 613 targets, control lists, original neighbors and every
prediction to the six printed decimals in ms. Same recordings.

Exposure and matching require future marks. Only the whole-date
test on **all** starts avoids both future selection by reuse and
training on the same recordings. Dropping a date also changes
training size, local pace, callers and activity. Matching cannot
balance all of these. A and B are local classes that may pool
animals. We cannot settle competing credits, echoes, missing calls,
travel time or whether one whale heard another. For a biological
test keep whole encounters apart on fresh dates, verify identities
and arrival times independently and retain the simple repeat
forecast as a benchmark. It beat the full date model on 12/14 dates.

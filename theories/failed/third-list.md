# Can two tags tell when to choose neither?

28 December 2026 - @ivanbaluta - [#4287](https://github.com/DenisSergeevitch/whales2human/pull/4287)
- [Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/1db4b446a2b7df981186d9b31126ff74c71ac261/experiments/third-list/plan.md)
- [Replay](../../experiments/third-list/run.py)

**The higher sensor score helped on two dates and lost on the third.**
On 31 March, at the same retention of correct decisions, it rejected
65 of 270 trains from the hidden list. The gap between scores rejected
74. The plan required a ranking gain on every date. Retire that claim.

## The missing choice

In [T-2648](../../discoveries/click-imprint.md#does-the-trace-identify-a-caller)
and [#4269](https://github.com/DenisSergeevitch/whales2human/pull/4269)
one of two tags listed the test train. What happens if we quietly
include trains listed by a third tag? We keep only the two original
accelerometers. The question concerns recording lists. A whale
wearing one of the tags could have made a sound on another list.
[T-1338](../current/click-maker.md#with-a-known-maker-it-needs-complete-lists-and-it-cannot-see-a-third-whale)
showed the risk with simulated shared clicks.

We used 48-click trains from three reused dates off Dominica.
Each sensor learned its own pattern from the other half of the
recording. Each candidate train received two scores. We chose the
larger one and tried two ways to express confidence in that choice.

- **Peak** uses the larger score. It asks how well the better
  of the two sensors fits the train.
- **Gap** uses the absolute difference. A poor fit on one sensor can
  give a large gap even if neither sensor fits well.

For each correct A or B choice we ask how often its confidence beats
a train from C in the same half. This fraction is the AUC, with
half credit for ties. We average within a list and half first,
then give equal weight to lists, halves and dates. AUC measures
ranking. The forced choice accuracy in the second column measures
how often the method chose the right list when C was absent.

## Where the prediction failed

| March 2015 | Forced A/B | Peak AUC | Gap AUC | Difference (points) | Peak AUC at shifted times | Worst difference moving C |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 65.52% | 68.28% | 51.53% | +16.75 | 54.23% | +2.15 |
| 19 | 62.90% | 59.63% | 48.31% | +11.32 | 50.40% | +1.69 |
| 31 | 57.12% | 55.74% | 57.18% | **-1.44** | 47.69% | -2.43 |
| **Equal dates** | **61.84%** | **61.22%** | **52.34%** | **+8.88** | **50.77%** | **+0.47** |

The averages cleared the 55% accuracy and peak AUC requirements
and the five-point leads over gap and shifted timing. Dropping
2, 19 or 31 March gave +4.94, +7.66 and +14.03 points respectively.
Two of eight possible date sign flips reached the observed difference
under exchangeable signs. The reversal on 31 March is decisive under
the [original rule](../../experiments/third-list/plan.md#decision-before-scoring).
Even a perfect set of three signs could only reach one in eight.
The dates may share wearers.

Including incorrect A/B decisions in the ranking gave peak 59.61%
and gap 49.31%. Shifting all three schedules by -17 and +17 s
while keeping the nominal correct set gave peak 50.77% and gap
49.35%. These are the same recordings throughout.

## What gets through at equal retention?

For each date and rule we kept 80% of the correct A/B decisions,
splitting the boundary tie fractionally. We used the known answers
to locate that point on each curve. A new recording would need a
threshold calibrated elsewhere. Counts pool trains within a date.

| March | Correct / wrong A/B before rejection | C rejected, peak / gap | Wrong A/B kept, peak / gap | All A/B retained, peak / gap |
| --- | ---: | ---: | ---: | ---: |
| 2 | 116 / 62 | 27 / 14 of 70 | 44 / 43 | 76.85% / 76.29% |
| 19 | 176 / 104 | 46 / 22 of 130 | 85 / 81 | 80.64% / 79.21% |
| 31 | 310 / 236 | 65 / 74 of 270 | 184 / 179 | 79.12% / 78.21% |

Across all 470 C trains, peak rejected **138** and gap **110**.
Peak still let 332 through. It also kept more incorrect A/B choices
on every date, 313 against 303 out of 402. There were no ties in
the initial A/B choice. Of 1,004 A/B decisions, 602 were correct.

For example, on 31 March both rules accepted early 090c block 2
from the hidden list. Both also kept the wrong answer for early
090a block 1. Peak discarded a correct answer for early 090a block
9. Block numbers start at one within each eligible list and half
before matching.

## Can a clock error look like another whale?

Yes, a timing mismatch can trigger rejection. At the 80% point
peak rejected 38.57%, 35.38% and 24.07% of C trains. Shifting
the originally correct A/B trains on both sensors by each nonzero
tenth of a second from -5 to +5 s made peak reject 43.29%, 28.91%
and 23.70%. Giving the dates equal weight, the two rejection
rates were **32.68% for C and 31.97% for displaced correct A/B**.
This does not establish which delays occurred in the field.

Moving C alone on the same grid, including zero, left just +0.47
points of mean advantage when each date took its least favourable
offset (-2.7, -0.6 and -4.4 s respectively). No separate offset
was chosen for an individual train. The [photo clocks](../current/tag-names.md)
are uncertain by about five seconds. The [19 March clock](../../experiments/hear-who-copies/second-review-output.txt)
rests on short coda spans before the test interval. We excluded
the later skip. These shifts cannot cover every possible drift,
path delay, echo or mount effect.

For the [caller question](../current/click-maker.md#can-a-sensor-trace-check-the-names),
the next test needs independently timed source labels including
known outside callers and new dates for threshold calibration.
Neither a missing mark nor a rejected train establishes silence.

## Coverage and replay

The original two-list split left all of the March 2 overlap in
one half. On March 19, even a split at the midpoint of joint wear
left no early 078b blocks. Before scoring we inspected counts and
used the common span of marks and wear on every date. This narrows
the sample to overlapping list coverage. All three dates and their
other views had been used before.

| March | A / B / C | Overlap (s) | Eligible trains | Unmatched | Matched pairs A / B / C |
| --- | --- | ---: | ---: | ---: | ---: |
| 2 | 061b / 061c / 061a | 5,672.39 | 327 | 79 | 37 / 52 / 35 |
| 19 | 078a / 078b / 078c | 7,765.14 | 474 | 64 | 66 / 74 / 65 |
| 31 | 090a / 090b / 090c | 25,599.28 | 886 | 70 | 131 / 142 / 135 |

Of 1,687 eligible trains, 213 lacked a match and 1,474 entered
the test. We excluded windows near shared chains (two, zero and
three detected on A/B, none on A/C or B/C at these offsets).
Neither member of a pair is an independent encounter.

Use the [T-2648 download instructions](../../experiments/click-imprint/README.md#inputs-and-commands)
with only `clall.txt` and the six 10 Hz MAT files for A and B above.
See the [plan](../../experiments/third-list/plan.md#previously-seen-and-reused)
for clocks, source versions and credits. Dominica Sperm Whale
Project records, Marques [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
times, Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
accelerations and @yesetsissenov [S1821W](../../SOURCES.md#s1821w-wear-estimates)
wear limits. Keep inputs local. Python 3.12, NumPy 2.2.6, SciPy
1.15.3, from the repository root with D as in those instructions.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/third-list/test_method.py
python -I experiments/third-list/run.py "$D/S429C/clall.txt" --control
python -I experiments/third-list/run.py "$D/S429C/clall.txt" "$D/S06"
```

Expect six tests. Before scoring the recordings, peak AUC was
46.36% on noise and 92.77% with own-list pulses. Both controls
passed. Expect `Control checks True` and `Observed checks False`.
The latter records the failed prediction. No manual scoring.

An independent implementation matched the counts, controls, AUCs,
clock checks and rejection totals. After scoring we made the code
explicitly abstain on tied sensor scores at the illustrative cutoff.
No A/B ties occurred and the replay gave the same results. No
threshold changed.

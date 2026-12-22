# Do early timing patterns predict three later gaps across regions?

T-923 · [#923](https://github.com/DenisSergeevitch/whales2human/pull/923)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/c68e0cd26b8088d2c7e87a25bfb115f25b0a3ff5)
· [Replay](../../experiments/README.md#four-timing-patterns-across-regions)
· [Independent calculation](../../experiments/trio_shape_check.py)

**Retire all four broad transfers.** Every timing cue improved the
original linear forecast in both directions between Dominica and
the Pacific. All four lost at least one comparison in the Mediterranean
with either training archive. The closest exception was the grid cue,
which beat all three controls in both Galápagos tests.

## What was known at the fifth click?

Name the first seven intervals A through G. At click five we know A
through D. Each cue summarizes B, C, D. Predict the same property
of the three hidden intervals E, F, G together, conditional on a
recorded eighth click. For a triple of positive intervals X, Y, Z
the [four open rules](https://github.com/weals-theater/whales2human/tree/aa0997dc77bf27d6026db6554f929beee4d34ee8/experiments/response-screen/regions)
are as follows.

- **Turn** is one if Y is strictly above both neighbors or below both.
- **Compression** is minus the smallest absolute difference of any two
  log intervals in the triple.
- **Threshold** is one if X < A < X + Y. A tie at either end fails.
- **Grid** is minus the larger absolute deviation of X/S from 1/3 and
  (X + Y)/S from 2/3, where S is the duration of the triple.

The cue and target can share a reference, as in [#915](https://github.com/DenisSergeevitch/whales2human/pull/915).
Even without a shared reference, the cue can approximate a nonlinear
function of the known rhythm. Add the squares and six pair products
of the four training-centered log gaps to the original baseline of
the four log gaps, log total span and absolute log ratio of D to C.
Fit ridge 10 with training population scaling and a free intercept.

Compare the stronger baseline to that baseline plus one cue. Also
use the training prevalence or median, and shift the test cue forward
by half its date's row count rounded down, wrapping in file order.
Use Brier loss on clipped predictions for turn and threshold, mean
absolute error for the other two. Average within each date, then
across dates. Lower is better. All fitted cue slopes were positive.

## Samples and exclusions

| Archive | Rows | Too short | Bad date or gaps | Singleton dates removed | Eligible | Dates | Turn events | Threshold events |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [Dominica S01](../../SOURCES.md#s01-dominica-dialogues) | 8,719 | 8,152 | 1 | 7 | 559 | 55 | 208 | 213 |
| [Pacific S02](../../SOURCES.md#s02-pacific-codas) | 24,237 | 20,073 | 36 | 20 | 4,108 | 184 | 1,364 | 1,250 |
| [Mediterranean S782M](../../SOURCES.md#s782m-mediterranean-dialects) | 5,291 | 5,030 | 0 | 8 | 253 | 32 | 81 | 29 |
| [Galápagos S03](../../SOURCES.md#s03-galapagos-codas) | 687 | — | 602 | 1 | 84 | 16 | 24 | 16 |

S03 uses availability of seven positive finite intervals instead of
a separate count. No S03 date occurred in the complete valid-date
S02 calendar. For the Pacific the original screen checked length first,
excluding 20,107 short rows then two invalid dates. Here we checked
dates first. The same 4,108 rows qualify. Both Dominica date separators
are accepted. Every evaluation has at least 30 series on five dates,
with at least eight of each binary outcome.

## Replaying the two original directions

The first comparison reproduces the linear screen. The second adds
the quadratic terms before testing the same cue. In each pair the
first score omits the cue. The last column shows the training constant.
All eight linear improvements remain improvements over the expanded
baseline. Each cue loses to the constant in at least one direction.

| Train → test | Rule | Linear | Quadratic | Constant |
|---|---|---:|---:|---:|
| S01 → S02 | turn | .236358 → .233855 | .227967 → .225061 | .220610 |
| S01 → S02 | compression | .071078 → .069457 | .070826 → .070425 | .075366 |
| S01 → S02 | threshold | .278805 → .233432 | .305601 → .240427 | .211950 |
| S01 → S02 | grid | .047735 → .045180 | .047683 → .046106 | .048575 |
| S02 → S01 | turn | .288167 → .284651 | .275015 → .274156 | .247463 |
| S02 → S01 | compression | .073679 → .072422 | .079426 → .078610 | .051456 |
| S02 → S01 | threshold | .214156 → .190506 | .223922 → .207459 | .231114 |
| S02 → S01 | grid | .046861 → .046304 | .047764 → .047451 | .033801 |

## What happened in the two additional archives?

The same test windows are scored twice, once per training collection.
The plan retires a broad transfer for a tie or loss to any control on
a supported Mediterranean or Galápagos test. Of these 16 comparisons,
only the two Galápagos grid forecasts beat every control.

| Train → test | Rule | Quadratic | With cue | Constant | Shifted cue |
|---|---|---:|---:|---:|---:|
| S01 → S782M | turn | .226936 | .222752 | .218406 | .222191 |
| S01 → S782M | compression | .062488 | .060924 | .059560 | .060723 |
| S01 → S782M | threshold | .057776 | .063922 | .179261 | .082008 |
| S01 → S782M | grid | .041056 | .034156 | .032055 | .036752 |
| S01 → S03 | turn | .242784 | .242039 | .231985 | .239215 |
| S01 → S03 | compression | .111808 | .111598 | .115472 | .110114 |
| S01 → S03 | threshold | .218856 | .244981 | .198475 | .276020 |
| S01 → S03 | grid | .060859 | .057786 | .065373 | .058459 |
| S02 → S782M | turn | .217467 | .218238 | .215239 | .216703 |
| S02 → S782M | compression | .080606 | .084978 | .062596 | .082733 |
| S02 → S782M | threshold | .076061 | .083459 | .148642 | .105369 |
| S02 → S782M | grid | .039799 | .039330 | .035093 | .037275 |
| S02 → S03 | turn | .219481 | .223473 | .233072 | .215961 |
| S02 → S03 | compression | .103574 | .103974 | .120836 | .099176 |
| S02 → S03 | threshold | .131239 | .147099 | .180253 | .173635 |
| S02 → S03 | grid | .048876 | .048081 | .068736 | .048318 |

## How sensitive are the failures to individual dates?

Positive gain means lower loss with the cue. The table shows one
failed comparison per rule. Central 95% ranges use 9,999 resamples
of fixed scored dates. Omission ranges drop one test date at a time.
Neither calculation refits the model.

| Rule and transfer | Reference | Gain | Central 95% | Omission range | Dates won |
|---|---|---:|---:|---:|---:|
| Turn, S01 → S03 | Shifted | −.002823 | −.008854 to +.001919 | −.003806 to −.000517 | 6/16 |
| Compression, S02 → S782M | Quadratic | −.004372 | −.005805 to −.002976 | −.004628 to −.004073 | 4/32 |
| Threshold, S01 → S782M | Quadratic | −.006146 | −.016019 to +.003452 | −.008453 to −.003983 | 14/32 |
| Grid, S02 → S782M | Shifted | −.002054 | −.003773 to −.000559 | −.002283 to −.001666 | 10/32 |

For the strongest counterexample, the Pacific-trained compression
forecast lost to all three controls after every single Mediterranean
date omission. On 12 July 2006, Mediterranean line 4035, the observed
value was −.020070. The cue cost .319512 absolute error against
.010641 for the constant. For threshold, the Dominica-trained model
gave probability one to a non-event on Mediterranean line 3051.

The Galápagos grid advantage over shifted cues remained uncertain.
For S01 training it was .000673 (−.003138 to +.004033). For S02
training it was .000237 (−.003407 to +.003468).

## The 10 ms check

Requiring each of the seven gaps to be at least 10 ms removed five
Dominica and 33 Pacific calls. Both other test sets were unchanged.
One grid comparison reversed. With Pacific training the Mediterranean
grid error fell from .035821 to .034152 with the cue, beating both
the median .035309 and the shift .034446. With Dominica training the
Mediterranean error was still .039687 against a median .032138.
All four broad claims still fail under the floor. In particular, the
Pacific-trained compression forecast gives .080780 in the Mediterranean
against .078143 for the baseline and .062808 for the median.

Two readers and fits agree on every test outcome and all four main
predictions within 3 × 10⁻¹³. This checks the arithmetic on reused
archives. Date resampling cannot resolve dependence across dates,
and selecting four questions from a screen gives no multiplicity
guarantee. A new test of grid regularity would need untouched dates
and a fixed treatment of very short intervals. These within-call
results cannot establish a speaker change, hearing, a response or
whether a series reaches eight marks.

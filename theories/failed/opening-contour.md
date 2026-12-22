# A caller's opening contour did not reliably predict the tagged whale's next opening

**The proposed robust gain failed.** On 65 marked returns from six scoring
dates, adding the direction of A's first two gaps reduced mean absolute
error from **0.037825 to 0.035491** (equal date weights), short of the
frozen 0.01 minimum. Simply repeating B's last opening did better
(**0.034541**). The advantage over the richer baseline reversed in
alternate tag views and when including marked overlapping returns.

[Plan, committed before scoring](../../experiments/opening-contour-plan.md) ·
[Replay](../../experiments/README.md#opening-contour) ·
[Data S01](../../SOURCES.md#s01-dominica-dialogues) and
[S19A](../../SOURCES.md#s19a-retagged-deployment) ·
[Shared rhythm](../current/shared-rhythm.md) · [PR #364](https://github.com/DenisSergeevitch/whales2human/pull/364) · @gusnalame

Closest work: [#5](https://github.com/DenisSergeevitch/whales2human/pull/5)
forecasts the first gap; [#281](https://github.com/DenisSergeevitch/whales2human/pull/281)
forecasts continuation; [#88](https://github.com/DenisSergeevitch/whales2human/pull/88)
forecasts B's second gap after B has already clicked twice; [#315](https://github.com/DenisSergeevitch/whales2human/pull/315)
audits a multi-turn acceleration chain. This test isolates the signed
within-opening contour before B begins, in reused recordings.

## Forecast and eligibility

At the other marked voice's third click on B's recorder, forecast B's
normalized opening contour, (gap 2 − gap 1)/(gap 2 + gap 1). The baseline
knows both histories, the cue's mean pace and absolute asymmetry, and
recent marked activity. Only its **direction** is added to the second
model. Thus a general relation with fast clicks or an uneven opening
is not sufficient. Models are fit without the scored date, with one
view per date and no use of the six spent S01 dates. This is exploratory
reuse of recordings, not independently replicated behavior.

Seven recorder-days contain 2,453 codas in 101 REC files. The 1,593 valid
non-focal labels yield 238 issued windows after 1,088 lack a preceding
adjacent B, 85 lack eligible history and 182 have an ambiguity. Of the
238, 73 lack a next adjacent marked B, 99 fail timing and one fails
return attribution/quality; 65 score. None of those abstentions is
interpreted as silence. The absolute 100 ms arrival buffer is on the
tag clock. Other mark collisions and competing focal assignments are
screened, but A's physical identity, sound path and perception aren't
independently verified. Requiring the recipient to begin after the
annotated end of A uses retrospective information to select returns;
neither that end nor B's eventual start time is in a predictor.

## Comparison

| Scoring date | Returns | Repeat last B | Baseline | Add A direction | Worsened |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | .034238 | .032040 | .027424 | 1 |
| 2014-04-24 | 4 | .020363 | .009380 | .012061 | 3 |
| 2014-04-29 | 0 | — | — | — | — |
| 2015-03-02 | 39 | .068129 | .049756 | .047805 | 19 |
| 2015-03-19 | 6 | .020791 | .024182 | .022468 | 1 |
| 2015-03-26 | 8 | .027302 | .064620 | .062559 | 3 |
| 2015-03-31 | 3 | .036426 | .046970 | .040633 | 2 |
| **Equal scoring dates** | **65** | **.034541** | **.037825** | **.035491** | **29** |

The observed gain was +.002334. The descriptive date bootstrap interval
[+.000059, +.004549] resamples the six already scored date-level means,
not data collection or model training. More demanding deletion and
refitting changes the gain to −.001567 without April 16, −.000574
without March 26, and −.001896 without March 31; deleting the largest
date (39/65) gives +.002599. Reversing all cue directions gives .036859
on the primary set. The within-REC/local-role sign rotation involved
35 movable rows; 363/499 draws did at least as well as the observed
cue (add-one tail .728). This is a temporal diagnostic, not a randomized
test. The current opening's direction did not beat the structured decoys.

| Challenge | Returns | Repeat last B | Baseline | Add A direction | Reverse A direction |
| --- | ---: | ---: | ---: | ---: | ---: |
| Wait at least 0.50 s | 53 | .030787 | .048746 | .046438 | .046279 |
| Allow B to start before A ends | 77 | .032888 | .028855 | .029102 | .028890 |
| Alternate same-date views | 56 | .030709 | .044839 | .046319 | .043593 |
| S19A sw103a, frozen S01 fit | 1 | .037094 | .015045 | .008804 | .011107 |

In S01 rows 3135/3137/3138/3139 (header counts as row 1), A shortens
the second gap (−.123965) while B lengthens it (+.041978);
the cue moves the baseline forecast from +.033070 to +.029772, farther
from B. Rows 65/66/67/68 show another opposition (−.291874 vs +.106700).
These are counterexamples to a uniform pull toward the caller, not
evidence against coordination in general. The single S19A return is
below the frozen minimum and gives no transfer result.

The replay independently checks the fit using an augmented
least-squares solution, and the second script reconstructs all 65
primary cases from Decimal timestamps with direct source scans.
Both checks use the same recordings. No changes to the frozen
criteria were made after scoring.

**Next decisive test:** reserve previously unused dates of simultaneous
tags or independently localized animals with continuous coverage. Fix
arrival order before scoring, compare opposite-direction openings of
similar pace and asymmetry against the same B history, and score enough
matched returns on several dates before interpreting a null. To ask
about actual movement rather than the next vocal pattern, add synchronized
depth/posture data and nominate that separate endpoint before analysis.

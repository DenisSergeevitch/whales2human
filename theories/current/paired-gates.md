# T-934 · Could the forecasts ever have gained enough?

**Two nontrivial absolute-error tests could not reach their own thresholds
on their scored cases, even with ideal answers.** In #364 the signed opening
contour moved predictions too little. In #423 the adjustment was both small
and rare. Their original verdicts stand. These limits concern
the predictions issued here. They say nothing about the largest possible
effect of the sounds on another animal.

[@weals-theater · #934](https://github.com/DenisSergeevitch/whales2human/pull/934)
with OpenAI Codex · exploratory extension of
[#905](https://github.com/DenisSergeevitch/whales2human/pull/905) ·
[plan](../../experiments/paired-gates-plan.md) ·
[replay and input versions](../../experiments/README.md#paired-forecast-limits).
The posted outcomes were known. The plan was committed locally before
computing the bounds and published after the first calculations. We selected recoverable contrasts with
absolute targets, including losses and gains. No new encounters.

## How far apart were the forecasts?

Let b be the comparator and a the proposed forecast. Saving is comparator
loss minus proposed loss. For any answer y, **|y−b| − |y−a| ≤ |a−b|**.
Setting y to a attains equality in the scoring calculation. Use the original
weights throughout, averaging rows within date then giving each represented
date one vote. If b is a mixture of controls scored separately, average
the distances to a. Taking the distance to their mean can understate the
maximum. We keep the rows, features, control weights and fitted predictions
fixed. Even independent choices of y may be more generous than a real
recording allows.

| Test | Scored / dates | Comparator → proposed MAE | Gain | Required | Best possible gain on these predictions |
| --- | ---: | ---: | ---: | ---: | ---: |
| [#364](https://github.com/DenisSergeevitch/whales2human/pull/364) signed contour | 65 / 6 | .037825 → .035491 | +.002334 | .010 | **.004869** |
| [#423](https://github.com/DenisSergeevitch/whales2human/pull/423) level rise, first CCES sample | 480 / 12 | 77.360 → 77.182 ms | +.178 ms | 1 ms | **≤.714300 ms** by counts alone |
| [#23](https://github.com/DenisSergeevitch/whales2human/pull/23) first gap | 83 / 6 | 1207.495 → 1219.785 ms | −12.290 ms | 50 ms | 215.275 ms |
| [#390](https://github.com/DenisSergeevitch/whales2human/pull/390) third gap | 293 / 7 | 27.336 → 27.148 ms | +.189 ms | 1 ms | 4.945 ms |

A missed threshold with a larger maximum is different. In #23, 400 ms
after A starts, adding its first gap to B history worsens the next marked
return forecast (within 8 s). In #390 at B3 the actual A4, available
≥20 ms earlier, beats the exact deadline-preserving assignment average
by too little for B4. We keep all 293 targets, including 81 unchanged
fallbacks. Neither miss follows from forecast separation alone.

### #364 · Every date falls short

At a local nonwearer's third mark, can the **order** of its first two
gaps improve on both histories, mean pace, absolute asymmetry and local
activity? The target is the next eligible wearer opening's contour
(gap 2 − gap 1)/(gap 1 + gap 2). It has no time units. Of 238 issued
forecasts on [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues),
73 lacked the next adjacent wearer, 99 failed timing (including the
0.10–5 s window and overlap screen) and one return was ambiguous or
short. April 29 supplied no score. The 65 targets are unique. Sixteen
reappear as history elsewhere. The full predictions lie inside (−1,1).

| Held date | n | Actual gain | Maximum on date | Maximum on other dates, frozen | Maximum on other dates, refitted |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | +.004616 | .005935 | .004655 | .007729 |
| 2014-04-24 | 4 | −.002680 | .004745 | .004893 | .005269 |
| 2015-03-02 | 39 | +.001952 | .004872 | .004868 | .006145 |
| 2015-03-19 | 6 | +.001714 | .002081 | .005426 | .005573 |
| 2015-03-26 | 8 | +.002062 | .002262 | .005390 | .002541 |
| 2015-03-31 | 3 | +.006337 | .009316 | .003979 | .003717 |

No reweighting **of these dates** can get to .010 with the same within-date
means. The last column removes one date from both training and scoring,
rebuilds each remaining held-date fit on observed outcomes, then freezes
again. Applying .010 to those smaller panels is a sensitivity check. The
original deletion guard asks only for positive savings.

S01 row 2337 improved by .023480 while row 68 lost .017720. Simply
repeating the previous B contour scored .034541, beating both regressions.
As a counterexample, replace every target with A's contour and refit
both models at fixed features. Saving becomes **.076372**. This invented
perfect-copy response illustrates why the bound does not cover all refits.

### #423 · An upper bound from counts alone

Use @vezmenov's [table](https://github.com/vezmenov/whales2human/blob/75ca7eb37f23d700b8da8853764e1608507a9140/theories/current/beam-pace.md#separate-cces-survey)
and [scorer](https://github.com/vezmenov/whales2human/blob/75ca7eb37f23d700b8da8853764e1608507a9140/experiments/beam_pace.py).
At B4 + 50 ms, a ≥6 dB rise on both sensors on path A shortens the
two-history forecast for B's next detected interval by 2% of B's last
gap. Each eligible gap is at most 1,400 ms. The move is therefore at
most **28 ms** on warnings and zero elsewhere.

After waveform checks in the first 102-file survey, 39 files contribute
480 scores. Exclude 3 underway, 18 missing, 9 competing and 1 clipped.
Only five of 12 scored UTC dates have any warnings. Thus the cap in ms is

`28 × (1/45 + 7/94 + 5/127 + 2/14 + 4/147) / 12 = 0.714299631` (rounded).

Omitting one date gives count bounds .41560–.77924. Even the most generous
1 ms design would need a date-average warning fraction of at least 1/28
(3.57%) versus 2.55% here. This is necessary only. No date reached ten
warnings. The two November 9 gains shared one trigger. Repeating B alone
scored 76.848 ms. The original missing-outcome bound varies unresolved
returns. This calculation lets **every scored answer** vary.

A second check uses the report's opposite adjustment. Let s be the actual
nonnegative move, g the saving from shortening, o the extra error from
lengthening. Then s ≤ o + 2 max(0,−g). Below the baseline forecast o=s,
above it g=−s and o≥−s. On a date with n cases, W warnings, H improvements
and average gain G, summed losses on worsened cases cannot exceed either
28(W−H) or 28H−nG. Allow .001 ms per difference of rounded means.
The opposite error was 77.573 ms. These summaries constrain the original
mean displacement to **≤.482174 ms**, assuming nearest rounding and the
same rows. The exact maximum remains unknown.

Pooling 19/480 instead would give a loose count bound of 1.10833 ms.
Even then, o−g ≥ 0 by convexity. Its date mean is ≤.037 ms from
77.573 + 77.182 − 2×77.360 and rounding. Its pooled mean is at most
147×12/480 times that. With pooled gain ≤.121 and summed negative
contributions ≤175.896, the pooled bound tightens to .989875 ms.
No inference for the second survey, other detectors or unscored rows.

[NOAA SWFSC, Simonis et al. and Rankin et al.](https://github.com/vezmenov/whales2human/blob/75ca7eb37f23d700b8da8853764e1608507a9140/SOURCES.md#s279a-california-current-audio)
collected, documented and annotated the underlying survey. This audit
uses published summaries only.

## Binary forecasts depend on what can change

The Brier saving is `b² − a² + 2y(a−b)`. With binary answers, take
y=1 where a>b, otherwise 0. To keep exactly k positives in an equal-weight
block, put them on the k largest differences a−b. Any inverted pair can
only improve or tie on exchange. We check distinct target rows within each
panel. **Date** holds each day's positive count fixed. **REC** fixes each
exact recording excerpt's count, a stronger condition. These are extra
constraints for diagnosis. The original studies did not require these
hypothetical reassignments.

| S01 development forecast | n / dates / REC | Positives | Gate | Observed | Free maximum | Date maximum | REC maximum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [#16](split-switch.md) strict split | 7 / 3 / 4 | 0 | .010 | 0 | 0 | 0 | 0 |
| [#16 broader](../../experiments/split-switch-sensitivity.md) | 105 / 7 / 29 | 17 | .010 | +.001161 | .020548 | .011187 | **.008700** |
| [#62](paired-opening.md) quick second click | 174 / 6 / 37 | 24 | .005 | −.004097 | .016586 | **.000555** | **−.002707** |
| [#108](../failed/early-entry.md) early return | 433 / 7 / 48 | 204 | .001 | −.000931 | .006609 | .006231 | .004718 |
| [#156](../failed/timing-risk.md) timing miss | 509 / 7 / 50 | 159 | .005 | −.000716 | .061767 | .034455 | .028316 |
| [#204](../failed/regional-rhythm.md) regional opening | 86 / 7 / 30 | 69 | .002 | −.004887 | .005535 | .005535 | **−.002673** |
| [#242](../failed/next-click-mark.md) phase | 296 / 7 / 41 | 141 | .005 | −.000974 | .031388 | .029582 | .025954 |
| #242 pace, same rows | 296 / 7 / 41 | 141 | .005 | +.002157 | .022228 | .019073 | .014037 |

- **#16** asks at A5 about a split opening on B's return within 8 s.
  The strict sample's two models both predict zero, already apparent in
  the parent. It lacks support. The broader prior-opening sensitivity
  retains the same gate and compares with history including prior shape.
  Remove April 24 and refit before freezing, and the REC maximum rises to .010250.
- **#62** adds A's quick opening to history at B1 to predict B2 by 180 ms.
  On April 29 the only target (3509) is negative. March 19 has 0/14.
  At fixed date totals neither can improve, leaving at most four positive
  days against five required. Only four days had ten cases. After each
  single-date deletion and refit on actual outcomes, the date maximum
  ranges from −.000048 to .004547.
- **#108** adds an A entry to B's clock one second before its expected
  return. **#156** uses A's deviation at B2 to flag B3 timing errors
  above 30 ms relative to its neighbor median. Both have room under all
  three calculations. [#932](https://github.com/DenisSergeevitch/whales2human/pull/932)
  fixes the observed #156 misses and varies adjustment weights. Here the
  original forecasts and neighbor medians stay fixed as answers vary.
- **#1** can also be checked from [F05](../failed/fast-listener.md).
  Of 37 forecasts on four dates for a 3 m descent within 20 s of A5,
  both events occurred on March 2. Both probabilities were zero on
  all 13 cases that day. The other days have no positives. Every
  date-preserving rearrangement keeps the same −.00001585 reported gain
  versus .010. We cannot read off the unrestricted maximum from that table.

### What survives refitting?

These **post-screen** checks keep features and eligibility fixed. Revised
labels can contradict later histories in a real recording. They are
mathematical sensitivity tests only.

- For #16 broader and #62, swap outcomes within excerpts (three and
  seven pairs respectively, listed in [the scorer](../../experiments/gate_brier.py)).
  With the same synthetic labels, freezing versus refitting changes the
  gains from .004858 to **.012238** and −.005530 to **.006322**.
  Both clear the numerical threshold after refitting. Other guards still apply.
- **#204** doubles B's odds after A's regional pattern at A5, versus
  history alone for the next B opening within 10 s. Only five excerpts
  have both outcomes. Across **all 864** label allocations preserving
  excerpt totals, even refitting on each allocation gives at most
  **−.000770**. Row 3203 is a miss (.547 → .707 on a negative).
  April 16 matters. Delete that date, refit on observed labels and
  freeze again, and the REC maximum becomes +.002746.
- **#242** predicts one more mark on B's row at click k. Keep continuation
  counts within the parent's rotation groups (REC and k, pooling k≥8).
  This additional constraint came after the REC screen. Only 6 of 81
  groups mix outcomes (54 rows). We enumerated **40,824** allocations,
  refitting each held-date logistic regression on the other dates.
  Identical training vectors share one fit. That requires 181,467 distinct training fits across seven folds. The original solver agrees
  within 1e−12 on the observed labels and both maximizing assignments.

| #242 change within rotation groups, all 296 rows | Best phase gain | Best pace gain |
| --- | ---: | ---: |
| Reassign labels only, forecasts fixed | .003977 | .002987 |
| Reassign labels and refit each time | .003950 | .003050 |
| Best circular shift of signs per group, observed labels | .003269 | .002995 |
| Any permutation of signs per group, observed labels | .003581 | .003215 |
| Move signs and labels independently, baseline fixed | **.005280** | .003538 |

The last line shows how phase can exceed .005 after relaxing the comparison.
All rows count, including singletons. The parent's one-step rotation
diagnostic scores 263 rows. Dropping April 29, refitting on measured
labels and then freezing also allows phase .005043 under the position
constraint. No claim about undetected clicks follows.

## What to check on another sample

For a future validation, train once on other encounters. Publish paired
forecasts, eligibility, group weights and the minimum useful gain before
opening held-out answers. First check whether the **unrestricted** bound
allows that gain. Report an infeasible test even if it leads to redesign.
Keep the original threshold and score any replacement on a fresh sample.
Only after scoring can the event-count diagnostics use observed totals.

The panels reuse overlapping dates and local roles across analyses.
[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) retags
some of the same material. [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)
underlies the published #1 summary. No pooled sample size, significance
test or independent replication follows. Repeated animals, shared activity,
echoes, propagation and annotation choices remain possible explanations.
No mark establishes hearing, absence, identity or causality.

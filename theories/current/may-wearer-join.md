# T-737 holdout · The tag wearer's start into other codas on the May 2018 tags

**Status: supported (transferred, exploratory).** Holdout check for [T-737 wearer joining](wearer-join.md), added to the same PR. @Takexito · [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) · [frozen plan](../../experiments/may-wearer-join-plan.md) · [scorer](../../experiments/may_wearer_join.py) · [independent check](../../experiments/may_wearer_join_check.py) · [replay](../../experiments/README.md#may-wearer-joining) · parent: [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) (wearer joining on the 2014–2016 tags) · parent track [T02 shared rhythm](shared-rhythm.md)

## The question in plain words

A sperm whale carrying a tag (the *wearer*) makes codas, short patterns of
clicks. Other whales nearby are recorded on the same tag.
[#737](https://github.com/DenisSergeevitch/whales2human/pull/737) compared
moments at the **same time since the wearer's own last coda ended** on the
2014–2016 Dominica tags. In the second after another whale's coda began,
the wearer started a coda about 2.5× as often as at other moments
(hazard ratio 2.54). The excess was already present within 0.2 s of the
other whale's first click. *Corrected after review (#737):* an earlier
version of this page said that was too soon for a reply to a heard click.
That does not follow, and the parent page withdrew it: the lag is measured
from the click's **arrival** on the wearer's tag, so travel time has already
elapsed, and no minimum reaction latency is established for sperm whales
(see [two-tag order](two-tag-order.md)). Reaction versus shared
anticipation stays unresolved, and annotation remains a live alternative.

This page applies the **same model, unchanged**, to other tags on other
days, annotated in a separate release. These are the May 2018 worksheets of
Gubnitsky et al. ([S04](../../SOURCES.md#s04-may-recordings)): sw140a and
sw140b on 20 May 2018, and sw143a on 23 May 2018. On these tags
[#404](https://github.com/DenisSergeevitch/whales2human/pull/404) checked
the wearer marks against the audio. *Corrected after review (#737):* an
earlier version said these were other whales. Wearer identity was not
checked: no source we use identifies the animals carrying sw140a, sw140b or
sw143a, or whether any of them was also tagged in 2014–2016. In S04
`Focal` is an annotation role, not proof of identity. The holdout is
independent in dates and recordings, not demonstrably in animals.

## What was measured

- **Case:** a wearer silence interval. It runs from the last click of a wearer
  coda until the wearer's next coda starts (an *event*). It is censored at
  60 s, at the end of the annotated activity cluster, or at a duplicate-flagged row.
- **Cue:** the first click of a non-wearer coda (`Focal` = 0) in the last second.
  The onset indicator uses only that first click, including an exact tie
  with the comparison time. Both models also use the ending controls below.
- **Control:** a stratified Cox model whose clock is the time since the
  wearer's own last coda ended. Each tag has its own free baseline. The model
  also includes the #465 shortage cue (a non-wearer coda ended in the last
  2 s), non-wearer ends 2–60 s ago, non-wearer onsets 1–60 s ago, and the
  wearer's own ends in the last 60 s.
- **Comparisons:** E_own is the number of cue events expected at equal
  elapsed time if the cue did nothing. E_rot is the number expected when
  non-wearer codas are rotated within each activity cluster (499 seeded
  rotations).

## Result

| | Value |
| --- | --- |
| Cases (intervals) / wearer starts (events) | 258 / 248 |
| Starts with a non-wearer first click in the last second (O) | **53** |
| Expected at equal own elapsed time (E_own) | 28.14 → **O/E_own 1.88** |
| Expected under rotation (E_rot) | 32.06 → **O/E_rot 1.65** |
| Hazard ratio for the cue (full model) | **2.10** (profile 95% interval 1.51–2.89, model-based) |
| Rotation p for an HR this high or higher (predicted direction) | **0.002** (0 of 499 rotations at or above; opposite direction 1.000) |
| Held-out gain, leave one date out | **+0.0275** nats per start (20 May +0.0446, 23 May +0.0042) |
| HR fitted on 20 May alone / 23 May alone | 2.39 / 1.62 |
| HR with the shared-click screen (gate) | 2.10 (the screen removes no row) |
| Approximate power at HR 2.0 | 0.99 |

| Stratum | Cases | Starts | O | E_own |
| --- | ---: | ---: | ---: | ---: |
| 20 May 2018 | 152 | 143 | 37 | 18.50 |
| 23 May 2018 | 106 | 105 | 16 | 9.64 |
| sw140a | 36 | 33 | 8 | 3.97 |
| sw140b | 116 | 110 | 29 | 14.53 |
| sw143a | 106 | 105 | 16 | 9.64 |

The other coefficients in the full model: shortage cue β −0.548 (HR 0.58),
non-wearer ends 2–60 s −0.209, non-wearer onsets 1–60 s +0.487, and the wearer's own
ends −0.419.

The frozen gates for "supported (transferred)" were β_on > 0, rotation
p ≤ 0.05, pooled held-out gain > 0, β_on > 0 on each date fitted alone,
and β_on > 0 with the shared-click screen. **All five passed. Verdict:
supported (transferred, exploratory).**

### How soon after the other whale's first click

The lag split was pre-registered in the plan (no gate). It reports the age of
the latest non-wearer first click at each wearer start, at equal own elapsed
time:

| Age of the other coda's first click | O | E_own | O/E_own | #737 (S19A, post hoc) |
| --- | ---: | ---: | ---: | ---: |
| 0–0.2 s | 7 | 6.88 | **1.02** | 2.13 |
| 0.2–0.5 s | 19 | 8.80 | **2.16** | 1.81 |
| 0.5–1 s | 27 | 12.46 | **2.17** | 1.88 |

On the 2018 tags, **the near-coincident excess is absent**. Wearer starts
within 0.2 s of another first click occur as often as the own cycle
predicts. The whole excess sits 0.2–1 s after the other onset. This differs
from the 2014–2016 tags, where the fastest bin was as large as the others.
A delayed rise is what a reply to a heard first click would predict. It is
also what a split or double annotation would **not** produce, because those
put the two first clicks together. With 7, 19 and 27 events, the bins are
small, so read this as a lead, not a measured latency.

A post hoc breakdown (`--posthoc`, added after the frozen run) splits the
bins by date and adds two later ones:

| Unit | 0–0.2 s | 0.2–0.5 s | 0.5–1 s | 1–2 s | 2–3 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 7 / 6.88 | 19 / 8.80 | 27 / 12.46 | 21 / 19.86 | 13 / 22.13 |
| 20 May 2018 | 4 / 4.77 | 16 / 5.61 | 17 / 8.12 | 9 / 13.07 | 11 / 15.40 |
| 23 May 2018 | 3 / 2.12 | 3 / 3.18 | 10 / 4.34 | 12 / 6.79 | 2 / 6.73 |

Each cell gives O / E_own. On 23 May the excess appears only at 0.5–1 s (and 1–2 s).
On 20 May it is at 0.2–1 s. By 2–3 s, when the other coda has usually
ended, starts are scarcer than the own cycle predicts. This matches the
shortage after other ends
([#465](https://github.com/DenisSergeevitch/whales2human/pull/465) and its
May transfer).

Side by side with the parent:

| | 2014–2016 tags (#737) | May 2018 tags (this page) |
| --- | --- | --- |
| Starts / cue events (O) | 959 / 262 | 248 / 53 |
| O/E_own | 1.93 | 1.88 |
| O/E_rot | 1.71 | 1.65 |
| HR | 2.54 (jackknife 2.24–2.87, [too narrow](wearer-join-interval.md); sensitivity range 2.06–3.13) | 2.10 (profile 1.51–2.89) |
| Held-out gain | +0.065 | +0.027 |
| Excess within 0.2 s | yes (2.13) | no (1.02) |

## What weakens it

- **Two dates and three tags.** These are cases, not animals. sw140a and
  sw140b were recorded on the same day and may record the same whales.
- **One tag dominates.** sw140b supplies 110 of 248 starts and 29 of 53 cue
  events. With sw140b removed and the model refitted, HR is 1.81 (24 cue events vs
  E_own 13.61). The held-out gain then falls to +0.0065 overall, and the
  23 May score is −0.0040 (trained on only 33 sw140a starts). The sign of the
  effect survives the dominant tag, but the forecast gain barely does.
- **23 May is weaker:** HR 1.62 fitted alone, with a held-out gain of only
  +0.0042.
- **Non-wearer voices are not separated** in S04. A non-wearer onset annotated
  on the wearer's tag need not be what the wearer heard, and the travel time
  from caller to tag is unknown.
- **The excess vanishes under an audio cue screen** (third-party, post hoc,
  added after review; not recomputed here). @abarsegov kept only non-wearer
  cues whose audio pulse interval is at least 0.10 ms from the wearer's, the
  cue screen of [#1068](remote-join.md)
  ([comment](https://github.com/DenisSergeevitch/whales2human/pull/1068#issuecomment-7929565658),
  [results](https://github.com/abarsegov/whales2human/blob/115fed6efd421799ca9014c6c8e9562c4aa6c017/experiments/join-selection.md)).
  That leaves **6 starts against 5.04 expected, HR 1.08 (0.46–2.17)**, against
  2.10 with all labelled cues. 15 of 21 pooled exposures lack a reliable
  interval, so this is imprecise: choosing the same number of onsets at
  random among reliable calls gives an HR that low or lower in 407 of 999
  draws. It shows that on these tags the transfer cannot be attributed to
  cues measured as coming from another whale.
- **Coverage.** The worksheets are annotated excerpts. An interval with no
  annotated wearer start is not silence, so follow-up stops at cluster ends.
- **The recordings are reused** by several earlier tests, including our two
  earlier S04 transfers (below). The case set and duplicate flags were known
  before the plan was frozen. Wearer starts relative to non-wearer onsets
  had not been computed.

## Competing explanation

The excess is **consistent with** the wearer starting into a coda that another
whale has just begun. It does not identify that mechanism. Both whales could
follow a third voice or a shared cue that the model does not see, and the
own-cycle clock cannot remove every shared rhythm. On these tags the absence
of a near-coincident excess makes double annotation an unlikely explanation
for the whole effect. No non-wearer row shares a click within 1 ms with a
wearer row. The closest is 2.016 ms (post hoc diagnostic). The progress bar does not move.
This is a timing association on reused recordings, and its parent (#737) is
not yet merged.

## Sensitivity (frozen in the plan, no gate)

| Variant | HR | Note |
| --- | ---: | --- |
| Cue first click 0.2–1 s old | 2.50 | O 46, E_own 21.27, gain +0.0302 |
| Shared-click screen / shared plus echo-copy screens | 2.10 / 2.10 | both screens remove 0 of 241 non-wearer rows |
| Without sw140b (refitted) | 1.81 | 138 starts, O 24, E_own 13.61, gain +0.0065 |
| Earlier duplicate rule (wearer vs wearer only) | 2.15 | 0 flags, 259 cases, 249 starts, O 54, E_own 28.38 |

## Accounting

There are 27 worksheets with 758 rows. 8 sheets (all sw140b; 243 rows) carry
no role labels. They supply no case and no covariate, and their rows count
only for the duplicate flags. The 19 sheets with roles contain 274 wearer
rows, and every row is accounted for:

| Reason | Wearer rows |
| --- | ---: |
| Unknown end | 0 |
| Duplicate flag | 1 |
| Own overlap (next coda starts before this one ends) | 1 |
| Origin blocked | 0 |
| No follow-up (last row of its cluster) | 14 |
| **Retained** | **258** |

With the 243 rows of unlabelled sheets, there are 517 candidates in total, and the
scorer checks the reconciliation. Of the 258 retained intervals, 248 end in
a wearer start. 10 are censored: 1 at 60 s, 8 at a cluster end and 1 at a
flagged row. The **cross-view duplicate rule** compares a wearer coda with
a coda of any role on the other tag of the same day (equal click count,
every gap within 2 ms). It flags 2 rows: sw140a_Coda_16 line 21 and
sw140b_Coda_27 line 58. The rule **removed 1 case and censored 1 other
case** at the flagged row's first click. No row had a click-count
mismatch, so no row has an unknown end.

**Timing correction by @rocketmandrey with OpenAI Codex, 27 December 2026.**
This correction finds that the claim that eligibility was known at the
origin does not hold. The [duplicate screen](../../experiments/may_wearer_join.py#L119-L161)
compares complete click sequences across tags, and the [interval builder](../../experiments/may_wearer_join.py#L238-L256)
requires follow-up beyond the origin. As in the [2014–2016 audit](../../experiments/join-correction/README.md#same-history-different-input),
the [ending controls](../../experiments/may_wearer_join.py#L275-L299)
use completed annotations. A later click can change whether the
last visible click counts as an end. In T-737's 2014–2016 recordings,
the strict check found [two examples among 959 wearer starts](../../experiments/join-correction/ending.txt#L7).
This is not an exhaustive count of inputs affected by later clicks.
The May 2018 results describe
an association in the annotations. **We did not rescore the 2018
data for this correction.**

## Independent check

A separate agent wrote
[may_wearer_join_check.py](../../experiments/may_wearer_join_check.py)
from the frozen plan alone, without reading the scorer. It has its own
reader, screens, interval builder and Cox fit, and uses exact time
arithmetic. It implements the same model, objective, penalty (λ = 1, not
scaled) and covariates. The two case tables agree on all 258 intervals
(sheet, line, origin, follow-up, event). Every count, E_own, coefficient,
gain, per-date fit, sensitivity and lag bin agrees to all 8 printed
decimals. Under the same seed and draw order, the rotation null gives the
identical E_rot 32.05811623 and p 0.002 / 1.000.

The scorer's Newton loop halves a step only if a full step would lower the objective. It is a safeguard that a synthetic self-test needed. On the S04 data both scripts converge to the same optimum in 5–6 full steps. The checker has no synthetic self-tests; those are in the scorer (`--test`). The checker does confirm that a zero rotation offset reproduces the primary fit.

One difference was found and fixed. The first scored run used the exact
χ² (3.841459) and normal (1.644854) quantiles. The plan, and so the
checker, gives 3.8415 and 1.6449. The profile bounds then differed by up to
5.5e-6 in HR (frozen run: 1.50828897–2.88805028), and the approximate power by 7e-7 (0.99453983). The scorer now uses the
plan's values. No gate depends on them, and the verdict is unchanged. The
checker's documented readings of ambiguous wording, such as closed
tolerances and the cue window "(0.2, 1]" as a lag in (0.2, 1), are printed
in its output. None changes a number.

## Reproduce

See [experiments/README.md](../../experiments/README.md#may-wearer-joining).
`python -I experiments/may_wearer_join.py "$D"` prints every number on this
page, except the post hoc table and the closest-click diagnostic, which
`--posthoc` prints.

## Next decisive test

The two collections now disagree on the **timing** of the excess, although
they agree on its size. Measure the latency on recordings where the
non-wearer caller's position is known, for example localized pairs or two
tags on the same group. A reply to a heard click predicts an excess that begins
after the travel time from caller to wearer and is absent before it. A
shared rhythm predicts no such gap. A third collection with separated
voices would also show whether the 2018 delay or the 2014–2016
near-coincidence is the usual case.

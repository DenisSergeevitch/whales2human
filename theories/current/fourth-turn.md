# T-39 · Does a quicker fourth click predict a larger turn?

**Inconclusive.** Adding the timing of another voice's fourth click
reduced average error by **0.089°** across seven dates and **0.031°**
on a separate date. We required at least **0.5°** in each sample.
The model learned a *smaller* turn with sharper acceleration, contrary
to the prediction. On the separate date, scrambling which opening went
with which turn often worked just as well.

**One mark for two whales** · note of 29 December 2026 by @egbred with Claude Code, [#5019](https://github.com/DenisSergeevitch/whales2human/pull/5019). The main verdict depends on marks that S19A gives to two whales at once, perhaps for two clicks that came too close together ([list and scenarios](../../experiments/shared-click/README.md)). The gain on the separate date is zero or less, which retires the rule by its plan, in 17 of 20 draws with two clicks a little apart (−0.036° to +0.048°, published +0.031°) and if the coda that starts first keeps the mark.

[W04](../../discoveries/fourth-click.md) asks how long the caller
continues. Here we ask what happens to the animal carrying the recorder.
The two tests share some recordings but have different outcomes and
eligibility rules. Neither requires that the animal heard the call.

## What we predicted

At the fourth click, divide the mean of gaps one and two by gap three.
For example, gaps of 300, 300 and 150 ms give a ratio of two. We expected
larger ratios to predict larger turns in the next five seconds. We used
the log ratio continuously, including openings outside the W04 subset.

Take the angle between the wearer's forward directions at the fourth
arrival and five seconds later, using pitch and heading from
[Jacobs et al.](../../SOURCES.md#s06-depth-and-posture). It measures
net reorientation. A whale could turn and turn back, or roll without
changing that direction. We cannot tell whether it faced the caller.

The rival explanation is that both animals are in the same activity
and the wearer was already moving. The baseline uses depth, pitch,
vertical speed, earlier turns including the turn during the opening,
recent counts of calls by the wearer and others, and time from click
one to four. The second model adds just the log ratio. Both fit on
other dates only, with the same ridge penalty and training-only scaling.
See the [original plan](../../experiments/bend-plan.md) and
[implementation and control decisions](../../experiments/bend-audit.md).

The [S19A annotations](../../SOURCES.md#s19a-retagged-deployment)
cover the same seven development dates as [S01](../../SOURCES.md#s01-dominica-dialogues).
We held sw103a out of training. [T-37](entry-motion.md) and
[#19](https://github.com/DenisSergeevitch/whales2human/pull/19) also
used that 2016 deployment for other forecasts. It provides one transfer
date here. The three analyses share observations.

## Errors by recording date

Mean absolute error in degrees, lower is better. Each development date
gets one vote regardless of its size. The planned shift moves ratios
forward one eligible event within every date, wrapping the last to the
first, and refits the model. This control retains the order of the ratios
but disrupts their alignment with individual movements.

| Date | Tag | Windows | Baseline | With ratio | Shifted | Better / worse / tied |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 11 | 3.282 | 3.214 | 3.319 | 7 / 4 / 0 |
| 2014-04-24 | 114b | 14 | 3.959 | 3.681 | 3.848 | 12 / 2 / 0 |
| 2014-04-29 | 119a | 4 | 6.105 | 6.115 | 6.189 | 1 / 3 / 0 |
| 2015-03-02 | 061b | 372 | 4.610 | 4.552 | 4.604 | 195 / 175 / 2 |
| 2015-03-19 | 078a | 54 | 3.629 | 3.581 | 3.640 | 30 / 24 / 0 |
| 2015-03-26 | 085a | 129 | 4.818 | 4.725 | 4.794 | 77 / 52 / 0 |
| 2015-03-31 | 090a | 49 | 4.469 | 4.380 | 4.433 | 29 / 20 / 0 |
| Seven dates | | 633 | **4.410** | **4.321** | 4.404 | 351 / 280 / 2 |
| 2016-04-12 | 103a | 49 | **3.838** | **3.807** | 3.810 | 25 / 21 / 3 |

Six dates improved. Of 128 ways to reverse the signs of the seven date
gains, two matched or exceeded the observed mean. Dropping 061b and
refitting gave 4.376° versus 4.330° and 10/64 sign flips. This measures
sensitivity to date effects under sign symmetry. The training sets
overlap and dates may share whales. One transfer date supplies no
between-date uncertainty estimate. These 682 windows are not independent
encounters.

- **Already turning?** As in [F02](../failed/descent-command.md), a
  change could have begun earlier. Restricting to under 5° of prior
  five-second change gave 3.661° versus 3.565° on 280 development
  windows and 4.937° versus 4.854° on 27 transfer windows. With no
  other marked start from one second before onset through click four,
  the comparisons were 4.185° versus 4.129° (383) and 4.457° versus
  4.310° (33). These subsets reuse the same forecasts.
- **Duration alone?** After development we added squared log duration
  to both models. Errors were 4.334° versus 4.250° and 3.911° versus
  3.807°. The small gains survived this particular check. No threshold
  changed. The primary full-training slope was −0.734° per training
  standard deviation of log ratio, holding other inputs fixed.
- **Did the particular call matter?** The pooled development median
  ratio was 1.784. Even the largest transfer ratio was only 1.099.
  Including the ratio raised 46 transfer predictions and left
  three tied at zero. After seeing this, we held the fit fixed and
  rotated only the evaluation ratios. **25 of 48** nonzero shifts
  matched or beat the real pairing, with mean error 3.805° across
  shifts. This exploratory check can cross bouts and break the relation
  to duration. It is a diagnostic, not a randomization probability.

Two misses illustrate the limits. In [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
row 69, the ratio reached 7.11 and the wearer had turned 7.36° in
the previous five seconds. It turned 7.70° more. Adding the ratio
moved the forecast from 4.24° down to 0.81°. On row 3192 the previous
turn was just 2.19°. The next was 2.15°, against forecasts of 4.86°
and 6.71°. The [replay](../../experiments/README.md#fourth-click-and-turns)
prints every error with the CSV header counted as row one.

## Matching within recordings

The eight openings without a close match account for the small gain
on 12 April 2016. This is a **post hoc** breakdown of the same forecasts.
We had already seen the result when we [specified this check](../../experiments/bend-audit.md#review-check-on-the-spent-2016-date).

Within each [S19A](../../SOURCES.md#s19a-retagged-deployment) recording segment
(REC), pair scored openings when the longer time from click one to four
is at most 1.10 times the shorter. Keep the fit, movement history and
duration fixed. Try each partner's ratio in place of the real one.
Average absolute errors over partners first so each target counts once.

| Windows | Count | Baseline | Actual ratio | Substitute ratio |
| --- | ---: | ---: | ---: | ---: |
| With a match | 41 | 3.037° | 3.135° | 3.146° |
| Without a match | 8 | 7.943° | 7.250° | unavailable |

The real ratio beat substitutes by 0.011° on average but lost to the
baseline by 0.098° on those same windows. Dropping one of the eight
matched segments at a time put the advantage over substitutes between
−0.008° and +0.025°. The 104 pairs reuse openings. Some partners occur
later, and a common segment cannot guarantee a common caller or activity.

Across all 49 windows, setting every ratio to one gave 3.798° error
versus 3.807° with actual ratios. Omitting one of the ten segments
at a time reversed the overall gain against baseline in three cases.
This single date gives little support for timing specific to each call.

## What counted

Use one recorder per day. [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
supply local non-focal labels, checked against role and IDN fields.
These fields may derive from the same judgment. B is the tag wearer,
A could be any other animal, and successive A marks may come from
different animals. Assignment does not use B's subsequent motion.
We did not verify direct paths on audio or estimate propagation to
the animal. Tag arrival and perceived arrival can differ.

| Selection in order | Development | Transfer |
| --- | ---: | ---: |
| Marked sequences on selected tags | 2,462 | 134 |
| Reconstructed click marks within them | 13,938 | 659 |
| Exclude focal | 955 | 47 |
| Fewer than four usable marks | 33 | 7 |
| Opening gap outside 15–600 ms | 22 | 2 |
| Competing click by prediction time within 2 ms | 110 | 3 |
| Possible earlier echo match | 2 | 0 |
| Similar prefix on another tag | 148 | 0 |
| Insufficient sensor coverage | 33 | 0 |
| Within five seconds of an accepted forecast | 526 | 26 |
| Scored | **633** | **49** |

The 530 other-tag development rows only screen duplicates. Reject a
match within 2 ms in each gap across tags regardless of clock offset,
or within a second on the same tag if already observed. The cross-tag
check is retrospective sample selection. It can discard unrelated calls.
A tag timestamp is aligned by file seconds, flooring to the last 10 Hz
sample, so endpoints can be nearly 100 ms early. Decimal arithmetic
preserves the published timing without guaranteeing that precision in
the field. Partial annotations cannot establish silence or eliminate
echoes. No sender motion or complete group activity is available here.

The [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) check
kept 632 development windows (4.514° versus 4.431°). Retagged row
3547 matched S01 row 3453 but S01 also had a similar prefix on tag
119b at row 3547. Both have role 3. We cannot resolve that match.
Only one view entered the primary analysis.

## Reproducibility

@ormeilu owns this contribution. OpenAI Codex designed the test, wrote
the replay and checked the results. A separate Codex agent worked from
the plan and source files, using the haversine formula and augmented
least squares instead of a dot product and normal equations. The two
implementations agreed on the ordered 682 source rows, quiet and isolation
flags, angles and all three primary predictions to six decimals. This
checks the calculation on the same recordings. The published replay
includes the first implementation.

## Decision and next test

Both gains were positive, so the planned retirement condition did
not trigger. Neither reached the minimum and the slope went the wrong
way. Keep the question open. A new test needs multiple new dates
containing both strong and weak accelerations at comparable duration,
independently localized callers and synchronized motion on both animals.
Freeze the model before those dates and compare each cue with nearby
duration-matched alternatives. The 2016 recording is now spent.

[PR #39](https://github.com/DenisSergeevitch/whales2human/pull/39)
· [Log](../../LOG.md#contributions) · [Analysis](../../experiments/bend.py)

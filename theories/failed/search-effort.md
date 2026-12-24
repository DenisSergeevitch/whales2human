# Faster search clicks gave little warning of movement in another whale

[T-687](https://github.com/DenisSergeevitch/whales2human/pull/687) · @ormeilu · 2026-12-21 · exploratory
· [Plan and decisions](../../experiments/search-effort/plan.md)
· [Reproduce](../../experiments/search-effort/README.md)

**Retire this forecast.** We asked whether whale A shortening its
search-click gaps predicts more variable acceleration on tag B over
the next ten seconds. Adding A's change of pace to recent click
and movement histories raised mean squared error from **.179993 to .180071** on four dates
after the clock correction. This is a 0.044% increase. We had asked for
a 1% reduction. The original calculation also lost. These data have
little power to rule out a modest response.

## What changed on review?

On 22 December we [recorded the replay procedure](https://github.com/ormeilu/whales2human/commit/d66e6df020bd395ae16dac5c6544c942a779b33a)
after seeing the original results. [Revised #429](https://github.com/lazarevtill/whales2human/blob/4bc282693c5733bff0049f198d68748dbe4ec3aa/theories/failed/next-click.md#a-clock-that-is-11-seconds-off)
and [#531](../../experiments/ascent-steps.md) report gaps in two sensor
records. Restore 11.23 s on 078c for both clicks and movement, on 091a
for movement alone. Simply shifting the whole April pair as in the
original stress test moves clicks that already agreed. Agreement
between listed click depth and the pressure file cannot detect this
if both use the same uncorrected index.

| Corrected clock | Forecasts | B alone | Context | Add A's change | Better / worse |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 1,160 | .213640 | .214258 | .214225 | 567 / 593 |
| 2015-03-02 | 1,312 | .167997 | .169881 | .170310 | 628 / 684 |
| 2015-03-19 | 1,644 | .151717 | .152121 | .152058 | 859 / 785 |
| 2015-03-31 | 1,622 | .183991 | .183711 | .183692 | 849 / 773 |
| **Four dates** | **5,738** | **.179336** | **.179993** | **.180071** | **2,903 / 2,835** |
| 2015-04-01, separate | 1,308 | .162454 | .162429 | .162386 | 670 / 638 |

On March 19, 184 forecasts leave and 196 enter. Of 1,448 retained
forecasts, 390 have different targets. April keeps every forecast time,
but all 654 targets for 091a change. Refitting also changes predictions
for unchanged dates. Only deleting March 2 turns the loss into a gain
(+0.033%). On that date mean squared error fell by .000201 on 061b
and rose by .001060 on 061c. The last 061c target ends at 20,736.1 s,
over 23 minutes before the [disputed final ascent window](../current/last-ascent.md).
Release cuts, deep movement and separate depth traces support treating
the tags as proxies. We lack independent proof of attachment throughout.

All four slopes remain positive. **777 of 999** rotations did at least
as well. The planted effect saved 0.157%. The separate April gain
survived all 26 block deletions but reversed when excluding TBB and
March 2 from training (0.053% loss). All eight clock combinations
below still lose on development. The two April corrections pick the
same 10 Hz samples on this grid.

| Restored on 078c | Development n | Context → with A | April with 11.230 or 11.268 s on 091a, context → with A |
| --- | ---: | ---: | ---: |
| 9 s | 5,752 | .179628 → .179705 | .162436 → .162391 |
| 11.23 s | 5,738 | .179993 → .180071 | .162429 → .162386 |
| 13 s | 5,752 | .180316 → .180405 | .162379 → .162343 |
| 17 s | 5,748 | .181190 → .181302 | .162584 → .162561 |

The [summary replay](../../experiments/search-effort/README.md#replay-without-mendeley)
reproduces both primary scores, both rotation counts and both April
runs. A separate calculation from the source files matched the original
7,034 and corrected 7,046 forecasts within 1e−8. This is a reanalysis
of the same five dates.

## Original analysis before the clock correction

When A shortened its search-click gaps, B became more active in 1,624
of 3,118 windows (52.1%). B also became more active in 1,344 of 2,608
other windows (51.5%). These pooled counts describe the recordings.
The forecast allowed for what both whales were already doing.
Adding A's change of pace raised error 0.036%, **.180180 to .180244**.

### What was predictable?

We took two consecutive ten-second stretches of regular clicks on each
tag and compared their median gaps. Five seconds later, we forecast how
much the strength of acceleration on B's tag would fluctuate in the
next ten seconds. B did not have to keep clicking. Activity here means
the standard deviation of acceleration magnitude. We scored its natural
log. Tag movement itself can change this measure.

The context forecast knew both animals' recent depth, vertical speed,
tilt, activity and earlier click spacing, their depth difference and B's
change of pace. The second forecast added A's log ratio of earlier to
later spacing. Each fit used only other dates. Both directions stayed
together. Each date had equal weight.

| Date | A sped up / forecasts | B history alone | Context | With A's change | Better / worse |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 633 / 1,160 | .214322 | .214864 | .214836 | 565 / 595 |
| 2015-03-02 | 702 / 1,312 | .167666 | .169080 | .169519 | 630 / 682 |
| 2015-03-19 | 911 / 1,632 | .152665 | .152921 | .152829 | 836 / 796 |
| 2015-03-31 | 872 / 1,622 | .183966 | .183854 | .183792 | 845 / 777 |
| **Four dates** | **3,118 / 5,726** | **.179655** | **.180180** | **.180244** | **2,876 / 2,850** |
| 2015-04-01, separate | 703 / 1,308 | .185303 | .185876 | .185863 | 687 / 621 |

All four fits associated shorter gaps with greater subsequent activity.
Three dates improved slightly. The loss on March 2 outweighed all three.
The forecast improved for 061b on that date but worsened for 061c.
Simply repeating B's previous activity gave .221578 overall. Removing
B's own pace change from context gave .180121. Even that change on the
same whale added little once its movement was known.

**One miss and one improvement.** On March 2, near the last regular
gap ending at [S687C](../../SOURCES.md#s687c-search-clicks) line 2249929
on A (B line 2270389), A's median gap fell to 54% of its earlier value.
Context predicted 1.48 times B's previous activity. Adding the cue
raised this to 1.57. B fell to 0.70. In the reverse direction, lines
2272199 and 2251438, the forecast rose from 1.22 to 1.25 and B reached
3.22. These are the largest loss and gain among speedups that day.

### Could shared activity explain the apparent gains?

[Fais et al.](../../SOURCES.md#s687f-search-behaviour) describe changes
in sonar sampling during an animal's own search. Both whales could be
maneuvering in the same prey layer. For each date we compared B's
change in log activity when A sped up versus when it did not. Before
A's second click window even began, the differences were already
positive on all four dates.

| Difference of mean changes, unadjusted | Apr 29 | Mar 2 | Mar 19 | Mar 31 | Separate Apr 1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Before A's recent window | .0349 | .0634 | .0075 | .0172 | .0128 |
| From B's last 10 s to its next 10 s | .0256 | −.0130 | .0067 | .0312 | .0181 |

This comparison cannot establish when a response began. Rotating A's
changes within each direction and ten-minute block kept local sequences
but broke their alignment with B. **737 of 999** refits did at least
as well. The middle 90% of these gains ran from −.000173 to +.000074
against −.000065 observed. These rotations can also disturb the link
between A's clicks and its own motion.

### How fragile is the result?

- **Date and identity.** Dropping one date and refitting gave savings
  from −0.132% to +0.050%. Only omitting March 2 reversed the loss.
  The [wearer key](../../experiments/recipient-sex-plan.md#before-scoring)
  identifies Fork on March 19 and March 31 and TBB on April 29 and
  April 1. Omitting March 2 (incomplete key) and withholding known
  repeat wearers from training saved 0.018% on 4,414 rows. B alone
  still did better (.188127 vs .190364). Two folds then trained on
  just one date.
- **Timing and attribution.** The wider screen for copied clicks left
  3,402 forecasts and raised error by 0.142%. A ten-second allowance
  saved 0.016%. Changing the allowance changes which clicks and movement
  histories qualify. On the 4,442 common rows (post hoc refit), savings
  were −0.036% at five seconds and +0.011% at ten. Requiring the last
  observed gap itself to be regular removed two forecasts at one instant
  on March 2 and left a 0.037% loss.
- **Separate date.** We recorded the failure before scoring April 1
  with all four dates as training. That [already studied date](../../experiments/README.md#which-recordings-count)
  saved 0.007%. Excluding TBB and March 2 from training lost 0.066%.
  The [disputed clock](https://github.com/DenisSergeevitch/whales2human/pull/488)
  matters. With the second tag's offset reduced by 11.27 s the forecast
  lost 0.052% on 1,398 cases. Increasing it by the same amount saved
  0.032% on 1,410. All three versions lost to B alone.
- **Hindsight checks.** Removing any single occupied ten-minute block
  of scores, both directions together with predictions fixed, kept
  the four-date loss in 96/96 deletions. The April gain survived 17/26.
  Even choosing one nonnegative multiplier on the fitted adjustments
  after seeing all four dates saved at most 0.00016% (multiplier 0.062).
  This bound applies only to rescaling these particular predictions.
- **Sensitivity.** Planting a 10% rise in activity per halving of A's
  gap before refitting saved only 0.178%, below the 1% threshold.
  Only **two** development windows actually halved the gap or more.
  This exercise changes the targets alone. It shows why the failure
  cannot exclude a modest response.

## What would settle more?

The [pressure records](../../SOURCES.md#s06-depth-and-posture) support
distinct wearers. Individual click sources, paths and reception remain
uncertain. Four dates and a fifth reused check cannot separate a stable
listener effect from shared foraging conditions. A stronger test needs
new synchronized pairs with independently verified arrivals on B,
measured separation and enough large changes in A's pace to recover
a planted response before evaluating real outcomes.

OpenAI Codex designed and ran the test. A second implementation from
the plan checked the original keys, targets, cue and five forecasts.
We extended both programs to handle the sensor gaps during review.
A separate review prompted the last-gap and common-window checks.

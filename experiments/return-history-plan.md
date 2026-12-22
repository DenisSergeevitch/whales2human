# Do the other voice's later clicks help after accounting for the returning voice?

[T02](../theories/current/shared-rhythm.md) · @khakhulin with OpenAI Codex
· 20 December 2026 · exploratory comparison before scoring

At each 250 ms step after a marked start by B, predict another
start by B during the next 250 ms, until B returns or ten seconds
pass. A means all other local labels in the same recording. Does A's
continued clicking improve the forecast once we know B's own tempo,
B's current clicks and exactly how recently the other series began?
I expect a lower immediate return probability during continuing A
activity, especially when B would otherwise be due. The rival is
a changing rhythm shared by both, with B's own activity and the
placement of annotation boundaries doing all the useful work.

## Why change the previous forecast?

I made [#359](https://github.com/DenisSergeevitch/whales2human/pull/359),
[#85](https://github.com/DenisSergeevitch/whales2human/pull/85),
[#383](https://github.com/DenisSergeevitch/whales2human/pull/383) and
[#389](https://github.com/DenisSergeevitch/whales2human/pull/389).
I have seen these dates, the old scores and individual timings.
No date here is new evidence. In #359 crediting a delayed window
after A's actual ending lost to timing it from onset plus one second.
B's preceding interval shifted all its odds by a constant factor.
It could not create a peak at *that interval* or account for clicks
currently arriving from B. We will reproduce the old forecasts.

- [#69](https://github.com/DenisSergeevitch/whales2human/pull/69)
  and [#398](https://github.com/DenisSergeevitch/whales2human/pull/398)
  motivate an explicit peak near B's previous period. The latter
  warning was a follow-up, and
  [#405](https://github.com/DenisSergeevitch/whales2human/pull/405)
  showed sensitivity to screening. Keep uncertainty about pace.
- [#19](../theories/current/return-clock.md) already used B's clicks
  and A's recent starts on a shorter wearer-only return task. Its
  corrected development gain nearly vanished. Put those predictors
  in the comparator before asking about continuing A clicks.
- [#343](https://github.com/DenisSergeevitch/whales2human/pull/343)
  motivates checking incomplete history and censoring. As in
  [#294](https://github.com/DenisSergeevitch/whales2human/pull/294),
  keep starts fixed for a control. Here change the whole click
  sequence rather than only the duration. No code from other PRs
  is required.

## Same forecast opportunities

Match #359's 2,057 development and 543 later intervals. Source pins
and terms in [S01](../SOURCES.md#s01-dominica-dialogues),
[S19A](../SOURCES.md#s19a-retagged-deployment) and
[S04](../SOURCES.md#s04-may-recordings). One S01 tag per development
date (106a, 114b, 119a, 061b, 078a, 085a, 090a). S19A sw103a only.
Use the 27 S04 launch sheets without duplicate views, first sheet,
requiring both and only Focal labels 0 and 1. No spent F04 dates.
Use positive-duration series, at least two roles and ≥28 s from
earliest start to latest click in a recording. Use each local role
as B in turn. No crossing recordings. Include each positive interval
to its next mark. Exclude terminal starts from the primary sample.
This conditions on a later mark, possibly beyond ten seconds. No
assumption of silence, hearing, or a true speaker change.

## Model ladder, fixed before the new scores

Use #359's unscaled logistic regression with an unpenalized intercept,
unit L2 penalty (half squared slopes added to summed negative log
likelihood), no tuning. One forecast at the start of each bin with
target (issue, issue + 0.25 s]. Stop after the first hit. No later
click count, ending, or gap may enter an issue-time feature. An
exception only for replaying the old ending flag is assuming a
recognizable end at least 2.375 s earlier as in #359.

1. Reconstruct history (age indicators, previous log gap clipped
   to 0.25–30 s before taking logs, missing-gap flag, log one plus
   counts of both roles' starts within 5 and 30 s and A near the
   anchor). Reproduce **fixed** by adding #359's indicator for bin
   midpoint (2.5, 3.5] s after any A start plus one second. Reproduce
   **ending** by also using the actual ending indicator. Only fixed
   continues up the ladder. Keep that timing flag in every new model.
2. **Pace** adds B's expected phase. For the previous interval and
   separately the median of up to three previous intervals, let
   z = log(bin midpoint age / period), periods clipped as above.
   Use exp(−0.5 (z/0.25)²) and an overdue flag z > 0 for each.
   For the median peak also interact with the range of the log periods
   (cap 2, zero with one interval) and include that range. Set added
   features to zero when no history exists. No global individual IDs.
3. **Own** adds B's arrived clicks after its start in this series.
   Use log(1 + number) in disjoint lag bands [0,.25), [.25,.5),
   [.5,1), [1,2), [2,4) s relative to issue minus 100 ms. This is a
   recognition allowance on noninitial clicks. All onset histories
   remain visible through issue as in the old forecast.
4. **Starts** adds log one plus counts of A onsets in the same
   five bands relative to issue. Also add log one plus counts of
   A starts since the anchor and an indicator for a full 30 seconds
   of observed history since the recording's first mark.
5. **Clicks** adds A's noninitial clicks across roles in those five
   bands with the same 100 ms allowance as B. Add one interaction
   between any such A click in the last 0.5 s and B's median peak.
   No identity, audio quality or end labels as features.

Primary comparison: clicks versus starts. Also ask separately if own
improves fixed. Report each step including losses, quarter-second
Brier scores, date wins, examples and calibration. Fit on six of
seven earlier dates for the omitted date, then all seven for three
later dates. No refitting on transfer. Sum log loss in nats within
interval, average within date, equal date weights in each panel.
Do not treat bins as independent trials.

## What would disprove it?

Require ≥0.005 nats saved per interval in both panels, wins on ≥5/7
earlier and 3/3 later dates, and positive mean gains when dropping
each date from evaluation. Nonpositive mean in either panel retires
that prediction here. Lesser or inconsistent gains are inconclusive.
Apply this separately to the own-versus-fixed question. Even a pass
only improves prediction of marked times on reused data.

For the A-click claim additionally require a lower chance near B's
median peak for one just-arrived noninitial A click versus none
(first band coefficient times log 2 plus interaction, transfer fit),
and a better transfer gain than at least 95% of 199 rotations.
Keep both voices' starts, B histories, outcomes and fitted models
fixed. Circularly reassign whole within-series relative click trains
among starts of the same other role in the same recording in start
order, a uniform nonzero shift for each eligible role and draw,
singleton unchanged. NumPy default_rng(359). This is an offline
control. Moved trains may overlap later calls. Report how much
actually changed. Do not treat this as an exact significance test.

For both comparisons also require positive later gains when (i)
refitting without March 2, (ii) omitting the two disputed May sheets
sw140b_Coda_27 and sw143a_Coda_8, (iii) delaying all noninitial
clicks by 250 ms instead of 100 ms, and (iv) allowing all B anchors,
censoring bins at the recording's last annotated click, requiring
a complete 250 ms step there. Keep entire timelines for context.
Also show later scores after 30 seconds of recording history and
for bins issued ≥2 seconds after B starts. Distinguish missing support
from disagreement. Record primary scores before any later diagnostics.
Independently reconstruct the design and check fits and prior scores.
A gain tied to ongoing B clicks may simply reflect how annotators
divide calls. Travel time, echoes, concurrent marks and inconsistent
labels prevent inferring a particular whale's decision.

## Scores at `a188eb7` and further checks, set before the checks

All 54,425 bin keys and three original probabilities matched #359
to the ten printed decimals. In nats per interval, fixed → own
saved 0.135103 earlier (7/7 dates), 0.030945 later (2/3). April 2016
lost 0.015476. This improvement missed the consistency requirement.
Starts → clicks **cost** 0.009433 and 0.002344. Of 199 rotations,
25 matched or beat it. Retire this update. Omitting the busy date
from training gave the opposite sign later (+0.008342 saved), so
keep the instability visible.

In the original ladder the starts model beat fixed on all ten dates.
This is a **post hoc** observation, not a test that met a frozen
criterion. Account for selecting one stage among several. Probe that
particular model without tuning it or changing the verdicts above.

1. Separate the incremental timing of A entries from simple counts
   and coverage. Refit the starts comparator without the five
   nonoverlapping onset bands, keeping both the number of entries
   since B began and the 30 s history flag. Also compare fixed plus
   the starts block alone, without B's new pace and clicks. Compare
   the full starts model to both on the same dates. Show recording
   deletions and examples of gains and misses. Check if early starts
   or very short-lag entries alone drive the pattern by summarizing
   bins with no A entry in (issue − 0.5 s, issue]. This subgroup
   analysis is descriptive.
2. Compare the fixed, own, starts and clicks scores separately for
   B role 1 versus all other local streams on later dates. Check
   whether restricting to B role 1, removing disputed S04 sheets
   and excluding intervals where the anchor or next B series has
   a competing annotated click within 2 ms from a different series
   in that recording changes the comparison. Use the whole recording
   for context, never join across a discarded interval. This is an
   evaluation filter using later information. No verified identity.
3. Use the [spent F04 dates](../theories/failed/dive-state.md) only
   as a separate sensitivity check of the **unchanged** fitted
   models. They were excluded from the primary comparison and fit.
   I saw earlier analyses and inspected available tag counts. No
   selection or fitting on these dates and no claim of fresh evidence.
   Apply the same eligibility rules to one S01 recording stream per
   date, choosing the tag with more marked series (091b, 097a, 100b,
   115b, 133b, 134a). Report all seven model scores by date, also
   switching to the other tag wherever one exists (091a, 100a,
   133a). Never pool the two views. Use nominal differences within
   each recorder only. Report unsupported dates explicitly. Treat
   even a reversal as informative about transfer. Score no other
   model versions on F04.

These checks cannot establish that A elicited a response. Compare
the new forecasts with the earlier one and look for when they fail.

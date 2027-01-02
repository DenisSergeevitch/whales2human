# T-4571 follow-up: how small a reaction could three "no reaction" studies have seen?

Owner: @lebedevilya with an AI agent. Written 2 January 2027, before any planted or null-world score of this folder.

**Exploratory.** The real outcomes of all three studies were seen long ago. They are not scored again and no verdict of theirs changes here. This measures what their rules can see.

## Question

[T-4571](../partner-bout-termination/plan.md), [T-4560](../post-overlap-perturbation/plan.md) and [T-4553](../match-response-latency/plan.md) report no link between another whale's coda and what the focal role does next. None gave the smallest link it could have found. We plant links of known size and count how often each study's own rule says "found".

Before writing this we searched the repository and pull requests for a detection limit of these three and found none. The method follows [T-1264](../partner-power-plan.md), which planted effects for another partner study.

## What we have seen

The published results of the three studies, their counts on 40 null worlds, their null-world values, and the [rerun on repaired S19A](../s19a-faults-own-studies/README.md).

## Inputs

S19A `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, S01 `sperm-whale-dialogues.csv` `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`, S01 `DominicaCodas.csv` `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Repository files: `tools/no_answer.py`, `tools/coda-pairs.csv`, the three `score.py` (imported, not changed) and their published `results.json`.

## Worlds: removing the real link

As in each study's own null worlds: `tools/no_answer.py OUT S19A dialogues DominicaCodas --world turned --tables 100 --first 1`, and the same with `--world family`. The tag wearer's calls stay. Other voices are moved. Dates, tags, bouts, focal codas and the calls of the other voices stay real, and so does the spread between dates. Each size is scored on the same 200 worlds (100 turned, 100 family). Worlds 1 to 20 of each kind are the ones the studies used. `turned` keeps part of the link in coda type, because a whale keeps its type for a while. The zero size measures what that does.

A date is the calendar date after each study's own normalisation (14 dates).

## Each study: estimate, unit and rule

All three treat calendar date as the resampling unit. The seeds, draws and formulas are those of the imported scorers.

**T-4571, bout end.** Events are focal codas followed within 10 s, and before the next focal coda, by another role's coda on the same tag. `stop` is 1 if the next focal coda starts more than 30 s later or there is none. Cross-tag second copies are not events. Estimates: the slope of `stop` on (a) `ln` duration of the partner coda and (b) same coda type, with (date, tag) fixed effects and `ln` and `ln`^2 of the position in the bout. **Rule, per predictor:** 95% interval from 1,000 date bootstraps excludes 0, and two-sided within-(date, tag) permutation p < 0.025 (1,000 permutations), and the slope keeps its sign without any one date, and at most 2 of 20 false alarms in `turned` and in `family`. Supported if either predictor passes.

**T-4560, after overlap.** Transitions are consecutive focal codas i and i+1 of one (date, tag, bout, whale) with gap from end to start in (0, 10] s, both with a `guy_coda_type`, coda i not a second copy. Overlapped means another role's coda on the tag overlaps coda i in time. Estimates: overlapped minus not overlapped within (date, tag, type of i), weighted n1·n0/(n1+n0), of P1 `ln` duration change, P2 its absolute value, P3 share of type switches. **Rule, per estimate:** at most 2 of 20 false alarms in each null family, and permutation p < 0.05/3 (2,000), and the 95% date-bootstrap interval (2,000) excludes 0, and the absolute value is reached by at most 1 of the 20 published `turned` values and at most 1 of the 20 published `family` values, and the sign holds without any one date. Supported if any estimate passes.

**T-4553, latency after a match.** Pairs are consecutive codas A, B on a tag with different whale and different focal role, B not a second copy, gap from end of A to start of B in (0, 10] s. Estimate E3b: effect of same type on `ln` gap with date, type of A and type of B fixed effects. **Rule:** at most 2 of 20 false alarms per null family; |E3b| > 0.05 in one direction; the 95% date-bootstrap interval (1,000) lies on that side of 0; permutation p <= 0.05 (2,000); sign held without any one date; E3a (within date and type of B) and E4 (with B's earlier pace) have the same sign; and E3b lies beyond at least 19 of 20 published `family` values and at least 18 of 20 published `turned` values in that direction.

**Two parts of the rules are held fixed.** The false-alarm condition was passed by all three studies and is taken as passed. The null values that T-4560 and T-4553 rank against are the published ones in their `results.json`. We do not build 40 new null worlds inside every planted world.

## Planting

Planting changes rows of a world's `retag.csv`. The unchanged loader and scorer then read the changed table. Who is an event, transition or pair is fixed on the world before planting. Rows that are removed or changed are CSV rows. Random numbers come from Python `random.Random(key)` with the text key `"STUDY|TARGET|KIND|SEED"` (for example `"T-4571|type_match|turned|7"`), so all sizes of one target share their draws.

**T-4571. Size d = difference in the share of events that end the bout.** Targets `type_match` and `ln_dur_partner`. For d > 0 the group is: events with the same type (`type_match`), or whose partner `ln` duration is above the median of the events of their (date, tag) (`ln_dur_partner`). For d < 0 it is the other events of the same predictor (different valid types, or at most the median). Events without both types are in neither `type_match` group. p is the share of `stop` in the group in that world. Draw one uniform per event, tags by name, then by onset. Go through the events in that order. If an event is in the group, is not a stop, has not itself been removed, and its uniform is below |d| / (1 - p), remove every later focal row of the same tag that belongs to the same bout (chain of focal onsets no more than 30 s apart, after the study's single-tag duplicate screen). The focal series then ends at that coda. Grid: d = 0, ±0.02, ±0.035, ±0.07, ±0.12, ±0.20. The published stop share is 0.07.

**T-4560.** Transitions in the order of the scorer: groups (date, tag, bout, whale) sorted, then onset. For each transition draw two uniforms, u then v.
* P1, size s = `ln` factor on the duration of coda i+1 after an overlapped coda: multiply `Duration` of coda i+1 by exp(s). Factors 1.02, 1.05, 1.1, 1.2, 1.35 and their inverses.
* P2, size s = extra change of duration, up or down: multiply `Duration` of coda i+1 by exp(+s) if u < 0.5, else exp(−s). Positive direction: overlapped transitions. Negative direction (overlap followed by a steadier tempo than otherwise): the same on not overlapped transitions. exp(s) = 1.05, 1.1, 1.2, 1.35, 1.6.
* P3, size d = difference in the share of type switches. Group: overlapped (d > 0) or not overlapped (d < 0). p is the switch share in the group. A transition of the group without a switch switches if u < |d| / (1 - p): set `guy_coda_type` of coda i+1 to element floor(v·n) of the list of the n types, in file order, of focal rows on that tag with a non-empty type other than that of coda i. Grid: d = ±0.02, ±0.05, ±0.10, ±0.15, ±0.25.

Coda onsets stay. The scorer recomputes overlap from the new durations.

**T-4553. Size s = `ln` factor on the gap before a same-type answer.** For every same-type pair of the world, set the gap to gap·exp(s) by shifting B and every later row of that tag (order: onset, then `codaNUM2018`) by gap·(exp(s) − 1). All other gaps stay. A gap that leaves (0, 10] s drops out, as in the study. No random numbers. Factors 1.05, 1.1, 1.2, 1.35, 1.6, 2.0 and their inverses.

## Faster equivalent for T-4553

The rule is a chain of conditions. For each world we test them in this order and stop at the first that fails: size and sign of E3b, E3a and E4 signs, rank against the null values, leave-one-date-out, bootstrap interval, permutation. Bootstrap and permutation use the scorer's seeds and draw order. The decision is the same by construction. We show it against the scorer's unchanged `evaluate_pairs` on at least 24 planted and unplanted worlds, some found and some not. T-4571 and T-4560 use the scorers' functions as they are.

## Numbers reported

Per study, estimate, direction and size: worlds "found" out of 200, by world kind too; mean estimate shift against the same world unplanted; realised natural size (share difference; gap or duration factor); finds with the sign opposite to the plant. At zero: false alarms per estimate and for the whole study. The size found in 50% and in 80% of worlds by linear interpolation on the grid (in d, or in s), or "not reached". 200 worlds give about ±7 points at 95%.

**Published interval.** Take the mean estimate shift at the 80% size. The published 95% interval "agrees" if it excludes that value with that sign.

## Verdict words

Two sizes are fixed now per quantity, by judgement. R is a size worth finding. M is the largest we call plausible.

| Quantity | R | M | Source of the judgement |
| --- | --- | --- | --- |
| T-4553 gap factor | 1.2 | 1.4 | 20% is the design threshold of [spectral-reply](../spectral-reply/plan.md); its estimate, 0.73 (factor 1.37), is the large end |
| T-4560 P1 duration change | 5% | 20% | published shift 1.6%; 20% as above |
| T-4560 P2 extra change | 10% | 20% | as above |
| T-4560 P3 switch share | 0.05 | 0.15 | judgement only |
| T-4571 stop share | 0.035 | 0.07 | 0.07 doubles the base share; a doubling is the example in [T-1667](../../theories/current/listener-map.md#what-new-recordings-must-bring) |

Per estimate and direction:
1. More than 20 of 200 zero-size worlds found: **false alarms too frequent**.
2. Else 80% size <= R: **could have seen a change of X or more**.
3. Else 80% size <= M: **could see only a large change, X or more**.
4. Else: **could see nothing of plausible size**.

## What would make this fail

Fewer than 200 usable worlds per size, a study whose published numbers the imported functions no longer give, or the faster T-4553 route disagreeing with the scorer on any world. In the last two cases that study is dropped or scored the slow way.

## Rival explanations and limits

A planted effect has one form: the same size on every date and whale, acting on one coda or one gap. A real effect that varies between dates would be harder to find, so these sizes are optimistic for it. A real effect of another form (delayed, only some types, only some whales) is not measured. The worlds are made from the same 14 dates, so the numbers say what the rule sees on these dates, not on new ones. "Partner" is a role label on the tag recording. The recorder hearing a coda does not show that the whale heard it. Missing annotations are not silence.

## Dated notes

**2 January 2027.** Details that the committed program settled and this text did not say. The first was in the program committed before the full run; these sentences were added while the run was going, after an earlier run had shown its numbers.
1. T-4571: "every later focal row of the same bout" reaches to 0.15 s after the bout's last focal onset, so that a duplicate copy of that coda goes too.
2. T-4571 realised size: the share of `stop` in the positive group minus the share in the other group, each computed on the events of the planted world (medians too).
3. The faster T-4553 route is compared on worlds 1 to 3 of each kind at s = 0, ±ln 1.35 and ±ln 2.0 (30 worlds).
4. `check.py` plants and scores worlds turned 1 and 58 and family 23 and 91.

**2 January 2027, added later.**
- The four notes above were committed after the commit that holds the results, so they are post hoc.
- The comparison of planted shifts with the published intervals, on the result page, is post hoc too. It was added after a separate review.
- The planting of T-4571 removes events, which can lower the count of finds. "These sizes are optimistic" above is therefore not the only direction of error.

**2 January 2027, after the review by @DenisSergeevitch.**
- Sizes are factors, as planned. Where the tables above say 20%, 10% or 5%, that holds for the longer direction. The shorter direction is the inverse factor: 1/1.2 is 16.7% shorter. The first version of the result page called the latency factor 1.2 "a 20% change" in both directions. A 20% shorter gap (factor 0.8) was not planted.
- "They are not scored again" means that no new verdict on the real data is given. The program does recompute the published point estimates on the real table and stops if they differ.

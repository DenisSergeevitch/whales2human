# NEW (third-voice-turn) · Does a listener turn more after a coda from a whale that wears neither tag?

**Not supported.** On the Dominica days with two tags, a coda from a third whale (listed on both
tags, credited to neither wearer) was not followed by more turning of the listening wearer than
a coda of its co-tagged partner. Beyond the rival the difference is −1.77° over 30 s (episode
bootstrap 95% −7.55 to +3.22). Adding the cue made held-out error worse. In the 30 s **before**
the coda the estimate leans the other way (+6.34°), but its interval includes zero (−0.41 to
+21.68).
Only two dates yielded moments, so the planned test could never have passed its date criterion.
Stage 4 Listener, check *found*, does not move.

@aklto · Claude Code (Claude Opus 5.5) chose the question, wrote the plan, the scorer, a separate
recount and this page · 26 December 2026 · **exploratory, reused dates** ·
[plan, committed before any outcome](../../experiments/third-voice-turn/plan.md) ·
[cue census before the plan](../../experiments/third-voice-turn/census.txt) ·
[scorer output](../../experiments/third-voice-turn/output.txt) ·
[recount output](../../experiments/third-voice-turn/check-output.txt) ·
[replay](../../experiments/README.md#third-voice-turn)

## Why we asked

A heard coda can come from the whale the listener is already with or from another whale. Two
tags worn at once tell the two apart without using the coda's own pulse intervals or level: a
call the partner's tag credits to its wearer is the partner's, and a call both tags list but
neither credits is a third whale's. If codas help a whale keep track of companions, news from
a whale outside the pair should make it reorient more. Earlier listener tests compared a heard
call with no call ([stillness](../current/stillness.md), T-688) or one of the partner's coda
types with its others (open #3260). None compared callers.

## The test

Four tag pairs with tied clocks: 119a/b (2014-04-29), 078a/c (2015-03-19), 090a/b (2015-03-31),
091a/b (2015-04-01). The clock offsets re-estimated from shared codas match the published ones to
the millisecond (73, 9, 176 and 60 shared codas). The outcome is the listener's absolute heading
change over the 30 s after the heard coda ends. The rival is the listener's prior turning, depth,
vertical speed, roll, pitch, activity, own and heard calling, the partner's depth, vertical speed,
turning and calling, their depth gap, clock hour and date. Headings come from
[`tools/s06.py`](../../tools/s06.md) with all repairs on (sw14_119b's wrong-sign axis turned).

| Stage | Count |
| --- | ---: |
| Non-wearer codas on the eight listener tags | 806 |
| Partner (credited by the partner's own tag) / third voice / listener tag only | 162 / 214 / 430 |
| Lost to the annotated span, depth below 5 m, or the listener's own coda over the cue | 28, 42, 48 |
| Lost because heading is undefined (\|pitch\| > 70°) | 118 |
| **Used: partner / third** | **50 / 90** |
| Episodes (moments ≤ 120 s apart on one pair) | 9 (third in 6, partner in 8) |

Every third-voice call is listed on both tags, so one call can give two moments, one per
listener. Episodes join them, and the bootstrap resamples episodes within dates.

| | Third voice | Partner |
| --- | ---: | ---: |
| Raw mean heading change in 30 s | 14.14° (90) | 15.15° (50) |

| Planned criterion | Result | Passed |
| --- | --- | --- |
| (a) `F` > 0, interval above 0 | −1.77° (−7.55 to +3.22) | no |
| (b) `D = F − P` interval above 0 | −8.11° (−29.59 to +2.54) | no |
| (c) cue lowers pooled held-out error | 955.12 → 980.67 | no |
| (d) `F` > 0 on ≥ 3 dates with ≥ 5 third moments | +0.56 (2015-03-31), −0.11 (2014-04-29); 2 dates qualify | no |

**Verdict by the plan: not supported.** The opposite-sign rule is not met either.

## What limits this

- **The date criterion was unreachable.** 2015-04-01 gave no moment and 2015-03-19 one partner
  moment ([where each coda went](../../experiments/third-voice-turn/check-output.txt), post hoc).
  The plan's feasibility gate counted moments and episodes but not dates. T-1943 on the same
  pairs ran into the same limit ([unanswered turn](unanswered-turn.md)). A planned test of this
  design needs a date gate written in.
- **Nine episodes.** The interval for `F` rests on nine resampled units, and most moments come from
  one date (101 of 140 on 2015-03-31). The interval's upper end is +3.22°. With nine
  clusters that is a rough guide, not a firm exclusion. A small or rare reaction stays possible.
- **The held-out comparison is fragile.** Each fold fits 16 numbers on one or two dates. The
  separate recount, which drops the single 2015-03-19 moment (next point), has only two folds, and
  its held-out errors run into the millions from extrapolation. The cue does worse in both.
- **A rule settled differently in the code (named after the score).** The plan says the 60 s
  before the coda must lie inside both tags' annotated span. The scorer, copied from T-1943,
  checks the span only from the coda start. Under the plan's reading one partner moment on
  2015-03-19 drops out: 139 moments (90 / 49). `F`, `P` and `D` are the same to two decimals,
  because the date effect absorbed that single moment. The verdict is the same.
- **Third voice means "credited to neither wearer".** A partner coda that the partner's tag failed
  to credit would be counted as third. The 2 ms interval match can pair two different calls with
  identical rhythm. Neither error was measured.
- **The listener heard the call?** Both tags list each used call, so the sound reached the
  listener's tag. Whether the whale attended to it is not known.
- **Not repaired:** slow posture drift within dives ([drifting posture](../../discoveries/drifting-posture.md))
  and record skips on 078c and 091a. The planned skip sensitivity removes no moment, so its
  row below repeats the primary with another bootstrap draw. Its code also uses a different rule
  from the plan: it drops everything from 100 s before a skip onward, not only ±100 s. Under the
  plan's rule, the post hoc script also finds 0 moments near a skip. The skips cannot affect the
  result.

## Planned sensitivities

| Variant | n (third) | `F` | `D` |
| --- | --- | --- | --- |
| Click count of the heard coda in the rival | 140 (90) | −2.12 | – |
| Horizon 15 s | 141 (91) | +0.95 (−2.24 to +6.04) | −4.19 (−14.17 to +1.31) |
| Horizon 60 s | 141 (91) | −3.04 (−9.09 to +2.34) | −8.19 (−22.61 to −1.26) |
| Depth gate 10 m | 116 (85) | −2.41 (−13.43 to +1.83) | −9.76 (−40.05 to +3.60) |
| Listener-tag-only codas counted as third | 195 (145) | −1.21 (−2.18 to +2.51) | −6.71 (−9.94 to −0.33) |
| Near record skips dropped | 140 (90) | −1.77 (−6.65 to +3.11) | −8.11 (−28.19 to +2.42) |

None points to more turning after a third voice. In the primary score the placebo interval
includes zero. Only when listener-tag-only codas count as third does it exclude zero: +5.50°
(+1.25 to +9.99). Read after the score, this hints that such calls arrive while the listener is
already turning, which would be a state rather than a response. It is not a result.

## Post hoc, after the pre-publication review

A reviewer subagent read the branch without seeing our reasoning. The
[post hoc script](../../experiments/third_voice_turn_posthoc.py) reuses the recount's code, not
the scorer's, and checks every input hash ([output](../../experiments/third-voice-turn/posthoc-output.txt)).
Earlier outputs are unchanged.

| Question from the review | Answer |
| --- | --- |
| Does the separate code reproduce the deciding numbers? | Under the scorer's span reading: 140 moments, `F` −1.77, `D` −8.11, held-out 955.12 → 980.67, bootstrap `F` −7.55 to +3.22 and `D` −29.59 to +2.54, identical. Under the plan's reading: 139 moments, the same `F` and `D` intervals, and 8 episodes on 2 dates. |
| Does the bootstrap silently drop resamples? | No: 0 of 2,000 lost a class, under either reading. |
| One listener, sw15_090a, heard only third voices (26 of 26) | With listener effects in place of date effects: `F` −0.42 (−7.70 to +4.01), `D` −7.31 (−29.31 to +3.28). Without sw15_090a: `F` +0.30 (114 moments). Not supported either way. |
| Does the pitch rule remove the arms unequally? | Yes: 55 of 105 partner moments that reached it (52%) against 63 of 153 third (41%). Steep swimming hides more partner moments. The arms are not balanced for posture, and this was not planned. |

With nine clusters, the interval for `F` is only a rough guide. It is not a firm bound on how
large a reaction these data can rule out.

## Related work

Merged, on the same pairs: [T-1943](unanswered-turn.md) (no reply to the listener's own coda,
heading, failed). [#1112 joint settling](../current/joint-quiet.md) (codas external on both tags,
pitch variation). [T-641](third-depth.md) (third whale and depth gap). Open: #3260 (partner's
identity coda versus its other codas, heading, too few), #2484 (T-1943 eligibility audit),
#3047 / #3264 (third caller's entry, vocal), #1370 (shared clicks named to a third whale).
Added after the review: #3189 (does an outside coda mark come before a faster ongoing turn? It
follows T-429 and compares a marked opening with no mark; here both arms heard a call). #3272
(@aklto, on the same four pairs: whether a call is missing from the listener's tag, as a
natural experiment; no caller contrast). #2898 (on the same dates, changing the presumed listener
reverses movement comparisons. Here the listener is fixed as the other wearer, but #2898 warns
that this naming matters).

## What would move it

New days with two or more tags on one group and every coda marked. Write a gate of at least
three dates with five third-voice moments each into the plan. Count third-voice codas from an
independent caller locator, not from the absence of a wearer credit.

## Sources

Assayag, Gero, Paradise and Diamant, retagged DSWP codas [S19A](../../SOURCES.md#s19a-retagged-deployment)
(`Tag`, `TsTo`, `nClicks`, `ICI1…`, `Focal`, `REC`, `TagOnTime`). Jacobs et al., Dominica tag
movement records [S06](../../SOURCES.md#s06-depth-and-posture) (`p`, `pitch`, `roll`, `head`, `A`)
for the eight tags, read through `tools/s06.py`. Both collected by the Dominica Sperm Whale
Project. Published here: counts and model coefficients only.

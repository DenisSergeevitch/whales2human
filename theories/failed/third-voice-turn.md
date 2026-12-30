# T-3480 · Too few exchanges to tell whether a third whale's coda turns the listener more than its partner's

*Corrected 26 December 2026 after an independent review. The plan, the scorer, its saved output and the
frozen verdict are unchanged. Corrected are the codas said to have no known caller, the clock hour, the
number of codas behind the moments and the title. [What was replaced](#replaced-after-the-independent-review).*

**Not supported under the frozen rule, and too small to decide.** On the Dominica days with two tags, we
compared the listening wearer's turning after a coda of a third voice (listed on both tags, credited to
neither wearer) with its turning after a coda of its co-tagged partner. There are 90 moments from
**53 third-voice codas** and 50 moments from 50 partner codas, in 9 episodes. All but one moment come from
2 dates.

- **Frozen score:** −1.77° over 30 s beyond the rival (episode bootstrap 95% −7.55 to +3.22).
- **With the clock hour corrected (post hoc):** −1.44° (−7.31 to +3.55). The frozen score used an hour that
  is one hour early for 76 of its 140 moments.
- None of the four planned criteria passes with either hour. Two of them were out of reach: (d) needs three
  dates and there were two, and (b) needed about 30° of extra turning, twice the mean turn.

*Added 28 December 2026 by @sergey-nechaev
([#4587](https://github.com/DenisSergeevitch/whales2human/pull/4587)):* with the slow [posture
drift](../../discoveries/drifting-posture.md) put right, which this page lists as not repaired, the
frozen score is +1.33° (−7.01 to +4.32), and +0.88° (−8.30 to +5.89) with the hour corrected. The
sign turns, and the interval holds zero as before. So does now the 30 s before the coda, `P` +2.56°
(−0.73 to +10.03) instead of +6.23°. None of the four criteria passes. [Second round of the posture
audit](../../experiments/posture-audit/second-round.md)

Stage 4 Listener, check *found*, does not move.

@aklto · Claude Code (Claude Opus 5.5) chose the question, wrote the plan, the scorer, a separate
recount and this page. Claude Opus 5.6 made the corrections · 26 December 2026 · **exploratory, reused dates** ·
[plan, committed before the results](../../experiments/third-voice-turn/plan.md) ·
[cue census before the plan](../../experiments/third-voice-turn/census.txt) ·
[scorer output](../../experiments/third-voice-turn/output.txt) ·
[recount output](../../experiments/third-voice-turn/check-output.txt) ·
[corrections, post hoc](../../experiments/third_voice_turn_corrected.py) ([output](../../experiments/third-voice-turn/corrected-output.txt)) ·
[replay](../../experiments/README.md#third-voice-turn) · guide: [does one whale's sound change what another does next?](../current/listener-summary.md)

## Why we asked

A heard coda can come from the whale the listener is already with or from another whale. Two
tags worn at once tell the two apart without using the coda's own pulse intervals or level: a
call the partner's tag credits to its wearer is the partner's, and a call both tags list but
neither credits is a third whale's. If codas help a whale keep track of companions, news from
a whale outside the pair should make it reorient more. Earlier listener tests compared a heard
call with no call ([stillness](../current/stillness.md), T-688) or one of the partner's coda
types with its others (open #3260). [T-171](other-voice-strokes.md) with #106 looked at both callers
one at a time, for stroking: no change in the 30 s after 32 partner calls or after 154 calls of untagged
whales. We found no study that compares the two callers on turning.

## The test

Four tag pairs with tied clocks: 119a/b (2014-04-29), 078a/c (2015-03-19), 090a/b (2015-03-31),
091a/b (2015-04-01). The clock offsets re-estimated from shared codas match the published ones to
the millisecond (73, 9, 176 and 60 shared codas). The outcome is the listener's absolute heading
change over the 30 s after the heard coda ends. The rival is the listener's prior turning, depth,
vertical speed, roll, pitch, activity, own and heard calling, the partner's depth, vertical speed,
turning and calling, their depth gap, clock hour ([one hour wrong for some tags](#the-clock-hour)) and
date. Headings come from [`tools/s06.py`](../../tools/s06.md) with all repairs on (sw14_119b's wrong-sign
axis turned).

| Stage | Count |
| --- | ---: |
| Non-wearer codas on the eight listener tags | 806 |
| Partner (credited by the partner's own tag) / third voice / no copy under the 2 ms rule | 162 / 214 / 430 |
| Lost to the annotated span, depth below 5 m, or the listener's own coda over the cue | 28, 42, 48 |
| Lost because heading is undefined (\|pitch\| > 70°) | 118 |
| **Used moments: partner / third** | **50 / 90** |
| Different codas behind them: partner / third | 50 / 53 |
| Episodes (moments ≤ 120 s apart on one pair) | 9 (third in 6, partner in 8) |

A third-voice call is listed on both tags, so it can count once per listener: 37 of the 53 do. Episodes
join both views, and the bootstrap resamples episodes within dates.

| | Third voice | Partner |
| --- | ---: | ---: |
| Raw mean heading change in 30 s | 14.14° (90) | 15.15° (50) |

| Planned criterion | Frozen result, hour as written | Hour corrected (post hoc) | Passed |
| --- | --- | --- | --- |
| (a) `F` > 0, interval above 0 | −1.77° (−7.55 to +3.22) | −1.44° (−7.31 to +3.55) | no |
| (b) `D = F − P` interval above 0 | −8.11° (−29.59 to +2.54) | −7.67° (−29.73 to +1.84) | no |
| (c) cue lowers pooled held-out error | 955.12 → 980.67 | 1,927.52 → 2,022.27 | no |
| (d) `F` > 0 on ≥ 3 dates with ≥ 5 third moments | +0.56 (2015-03-31), −0.11 (2014-04-29); 2 dates qualify | +0.55, −0.11 | no |

**Verdict by the plan: not supported.** The opposite-sign rule is not met either.

## The codas called "listener tag only"

The plan and the first version of this page said that 430 heard codas are on the listener's tag only and
have no known caller. **That is wrong for 184 of them.** They have a row on the partner's tag within 0.10 s,
and **53 of these are credited to the partner's wearer**. With the clock shifted by 7 to 37 s the same count
gives 7.6 and 1.9 on average. The rule asked for the same click count and every interval within 2 ms. Of the
184, 153 have the same count but an interval that differs more (median of the largest difference 6.3 ms), and
31 have another count. The other 246 have no row at that moment, 117 of them between the first and last
coda of the partner's tag.

Open [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) (@lemonleks) had already reported this
fault of the rule: across the whole table it misses 128 of 461 pairs. The plan did not cite it. We read only
the start of its text and did not use its list.

**What it changes** (post hoc, a row on the partner's tag within 0.10 s in place of equal intervals):

- **The primary classes stand.** None of the 140 used moments changes class.
- **The sample was smaller than it had to be.** By onset there are 194 moments (126 third, 68 partner), again
  9 episodes. `F` is −0.68° (−1.79 to +2.98) and `P` +0.66° (−0.30 to +6.36) with the hour corrected, and `F`
  −0.73° (−2.25 to +1.93) with the hour as written. (a), (b) and (d) are not met. **(c) is met** (23,083.86 →
  22,744.69, or 4,284.00 → 3,347.24 with the hour as written), but see the held-out errors
  [below](#what-limits-this).
- **One planned sensitivity was mislabelled, and the hint built on it is withdrawn.** "Listener-only codas
  counted as third" added 55 moments. 54 of them are on both tags and 18 are the partner's own calls, scored
  as a third voice. With the right classes the same 195 moments give `F` −0.74° (−2.13 to +1.79), or −0.68°
  (−1.83 to +2.56) with the hour corrected.

## The clock hour

The rival takes the time of day from the written tag-on time in S19A. For 078a, 090b, 091a and 091b that time
is one hour early, as [T-2023](../current/dive-order.md) had already documented, and
[T-208](../current/own-tag-reply.md) for the 078 and 090 pairs. The shared codas show it here too: the written times of 090a/b and 078a/c miss the clock offset by
3,600 and 3,599 s. So on 2015-03-31 one instant got two hours, one per listener. 75 moments of 090b and the
one of 078a are affected.

| Estimate | Frozen, hour as written | Hour corrected (post hoc) |
| --- | --- | --- |
| `F` | −1.77 (−7.55 to +3.22) | −1.44 (−7.31 to +3.55) |
| `P`, the 30 s before the coda | +6.34 (−0.41 to +21.68) | **+6.23 (+0.98 to +22.01)** |
| `D` | −8.11 (−29.59 to +2.54) | −7.67 (−29.73 to +1.84) |
| Click count of the heard coda in the rival, `F` | −2.12 | −1.88 |
| Horizon 15 s, `F` (141 moments) | +0.95 (−2.24 to +6.04) | +0.99 (−2.84 to +4.79) |
| Horizon 60 s, `F` (141 moments) | −3.04 (−9.09 to +2.34) | −3.09 (−9.20 to +4.49) |
| Depth gate 10 m, `F` (116 moments) | −2.41 (−13.43 to +1.83) | −2.37 (−12.97 to +3.62) |
| Listener effects in place of date effects, `F` | −0.42 (−7.70 to +4.01) | −0.30 (−7.67 to +3.94) |
| Without sw15_090a, which heard only third voices, `F` (114 moments) | +0.30 | +0.31 |

**The before-coda placebo is not clean.** The first version said that its interval includes zero. With the
right hour it does not: before third-voice codas the listener was already turning more. With classes by onset
the difference is gone (+0.66°). So the placebo depends on the matching rule, and nothing here shows why.

The code of the separate recount gives the same corrected `F`, `P`, `D`, intervals and held-out errors.

## What limits this

- **Little could have passed.** The regression is linear, so the interval shows how large an added turn would
  have had to be. Criterion (a) needed more than 7.6° added to every third-voice moment (7.3° with the hour
  corrected), about half the mean turn. (b) needed more than 29.6° (29.7°). (d) could not be met, because
  2015-04-01 gave no moment and 2015-03-19 one partner moment. The plan's feasibility gate counted moments and
  episodes, not dates, and the plan has no paragraph on what it could detect. T-1943 on the same pairs ran
  into the same limit ([unanswered turn](unanswered-turn.md)).
- **Nine episodes.** Most moments come from one date (101 of 140 on 2015-03-31). All 25 third-voice moments of
  2014-04-29 lie in one of its three episodes, so that date's −0.11° rests on one episode, and about 30% of
  resamples hold no third voice from that date. The intervals are a rough guide, not a firm exclusion.
- **The two callers are mixed in time.** 47 of the 140 moments (28 of 50 partner, 19 of 90 third) have a coda
  of the other class between the cue and the end of their own 30 s. Only 36 outcome windows (25 third) can be
  kept without overlap within a listener. The bootstrap allows for the dependence, not for the mixing.
- **The sign depends on the model.** Without the 47 mixed moments `F` is −0.57° (−52.18 to +17.55) with the full
  rival and +4.26° (−1.32 to +8.03) with a rival of prior turning, depth and vertical speed (post hoc).
- **The cue leaks into the rival.** The partner's own codas are counted up to the end of the cue, so every
  partner moment counts its own cue. The placebo's covariates are read after its window. T-1943, from which the
  code was copied, had [reported both faults](unanswered-turn.md#after-the-pre-publication-review-post-hoc).
  With counts that end before the cue `F` is −1.60° (−7.19 to +4.22). With the placebo's covariates also read
  before its window (134 moments) `P` is +8.43° (+3.76 to +23.74) and `D` −10.03° (−29.16 to −0.57). Hour
  corrected, post hoc.
- **The held-out comparison says little either way.** Each fold fits 16 numbers on one or two dates. Every
  pooled error here is several times the variance of the outcome itself (163, or 284 for the classes by
  onset), so neither model forecasts a new date. The separate recount, which drops the single 2015-03-19
  moment (next point), has errors in the millions.
- **A rule settled differently in the code (named after the score).** The plan says the 60 s
  before the coda must lie inside both tags' annotated span. The scorer, copied from T-1943,
  checks the span only from the coda start. Under the plan's reading one partner moment on
  2015-03-19 drops out: 139 moments (90 / 49). `F`, `P` and `D` are the same to two decimals,
  because the date effect absorbed that single moment. The verdict is the same. `P` rests on 139 moments
  under either reading, because one third-voice moment has no readable heading before the coda.
- **Third voice means "credited to neither wearer".** Credits are unreliable on 2014-04-29: both tags credit
  their own wearer with the same coda on 37 of 73 shared codas of 119a/b, against 8 of 176 on 090a/b and 6 of 60
  on 091a/b. Such codas are not used, but they show that a "third voice" may be a wearer whose credit is
  missing. Pairing two different calls is unlikely: matched codas start within 0.091 s of each other on the
  pair clock. The plan calls the third voice "untagged". A third tag, 090c, was worn on 2015-03-31, and S19A
  has no codas for it, so the rule shows only that neither of the two tags credits its wearer.
- **The listener heard the call?** Both tags list each used call, so the sound reached the
  listener's tag. Whether the whale attended to it is not known.
- **Unequal loss.** The pitch rule removed 55 of the 105 partner moments that reached it (52%) and 63 of 153
  third (41%). The arms are not balanced for posture, and this was not planned.
- **Not repaired:** slow posture drift within dives ([drifting posture](../../discoveries/drifting-posture.md))
  and record skips on 078c and 091a. The planned skip sensitivity removes no moment and only repeats the primary
  with another bootstrap draw (−1.77°, −6.65 to +3.11). Its code also uses a different rule from the plan: it
  drops everything from 100 s before a skip onward, not only ±100 s. Under the plan's rule there are also 0
  moments near a skip.

**Other pairs.** The plan says that no unused two-tag dates exist. S19A has six more same-day pairs. They have
too few codas with equal intervals on both tags: none on 106a/b, 114a/b and 078a/b, 1 on 100a/b, 4 on 078b/c. 133a/b has
9, but 133b has no wearer credits and its [heading is not usable](../../tools/s06.md). 061a, 061c and 090c have no codas
in S19A. We did not try matching by onset on these pairs.

## First post hoc checks

A first reviewer subagent read the branch without running it. The
[first post hoc script](../../experiments/third_voice_turn_posthoc.py) answers its questions with the recount's
code and checks every input hash ([output](../../experiments/third-voice-turn/posthoc-output.txt)). It uses the
hour as written. It reproduces the frozen numbers under the scorer's span reading and gives the same `F` and `D`
intervals under the plan's (139 moments, 8 episodes, 2 dates). None of 2,000 resamples lost a class. Its
bootstrap uses the scorer's seed and order, so this checks the code, not the uncertainty.

## Replaced after the independent review

| First version | Now |
| --- | --- |
| Title "A third whale's coda does not make the listener turn more than its partner's (90 vs 50 codas, 2 dates)" | The sample cannot tell, and the 90 are moments from 53 codas. |
| "430 listener-only codas have no known caller" (page and plan; the saved census and scorer output still print it) | 184 of them are on both tags, 53 credited to the partner's wearer. For the other 246 the caller is unknown. |
| Listener-tag-only codas counted as third: `F` −1.21 (−2.18 to +2.51), placebo +5.50 (+1.25 to +9.99), `D` −6.71 (−9.94 to −0.33), and the hint that "such calls arrive while the listener is already turning" | Withdrawn. The class was wrong. |
| Clock hour named in the rival without a caveat | One hour early for 76 of 140 moments. Both versions are shown. |
| "In the primary score the placebo interval includes zero" | Only with the hour as written. |
| `D` for the 15 s horizon −4.19 (−14.17 to +1.31) and the 60 s horizon −8.19 (−22.61 to −1.26) | Withdrawn. They subtract a 30 s placebo from a 15 s or 60 s turn. |
| Only criterion (d) called unreachable | (b) needed about 30° as well. |
| "Neither error was measured" (wrong credits, two calls with one rhythm) | Both now have a number, see above. |
| Earlier listener tests: "None compared callers" | T-171 with #106 looked at both callers, for stroking. |

## Related work

Merged, on the same pairs: [T-1943](unanswered-turn.md) (no reply to the listener's own coda,
heading, failed). Its code reads the hour in the same way, and 078a gives 23 of its 74 moments. We did not
rerun it. [#1112 joint settling](../current/joint-quiet.md) (codas external on both tags,
pitch variation). [T-641](third-depth.md) (third whale and depth gap). [T-171](other-voice-strokes.md) (stroking
after calls of untagged whales, other tags).

Open: **#3260** (@aklto) uses the same pairs, partner codas and 30 s heading outcome, so its result and the
partner arm here are not independent. It splits the partner's codas by type and is also too small. **#79**
(@HiGal) is the closest on the outcome: another whale's coda and the wearer's next turn, no lead or lag found,
no contrast of callers. **#3279** (@aklto) asks whether a partner's coda precedes the listener's first search
clicks on five aligned pairs, too few dives. **#3074** (@lemonleks) lists the codas that stand twice, see above.
**#3272** (@aklto, same four pairs) asks whether a call missing from the listener's tag is a natural
experiment. #2484 (T-1943 eligibility audit), #3047 / #3264 (third caller's entry, vocal), #1370 (shared
clicks named to a third whale). #3189 compares a marked opening with no mark before a faster ongoing turn.
#2898 (same dates) warns that changing the presumed listener reverses movement comparisons. Here the listener
is fixed as the other wearer. Opened after the plan: **#3320** (a third voice's return after overlaps) and **#3323** (the
third whale's next click count after a joint start), both @yes-i-like-pina-coladas, both with vocal outcomes.

## What would move it

New days with two or more tags on one group and every coda marked. Match calls across tags by onset, not
by equal intervals. Take clocks from shared codas, not from the written tag-on time. Write into the plan
a gate of at least three dates with five third-voice moments each, outcome windows without the other caller, and
the smallest added turn the test can find. Identify third-voice codas with an independent caller locator, not
by the absence of a wearer credit.

## Sources

Assayag, Gero, Paradise and Diamant, retagged DSWP codas [S19A](../../SOURCES.md#s19a-retagged-deployment)
(`Tag`, `TsTo`, `nClicks`, `ICI1…`, `Focal`, `REC`, `TagOnTime`). Jacobs et al., Dominica tag
movement records [S06](../../SOURCES.md#s06-depth-and-posture) (`p`, `pitch`, `roll`, `head`, `A`)
for the eight tags, read through `tools/s06.py`. Both collected by the Dominica Sperm Whale
Project. Published here: counts, model coefficients and clock offsets between tags. No coda or click times.

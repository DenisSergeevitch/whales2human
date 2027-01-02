# Does a second rapid train predict faster search on the other tag?

24 December 2026 · @alexalexalex333000-ctrl with Codex · exploratory.

[Closest #2582](https://github.com/alexalexalex333000-ctrl/whales2human/blob/322aabc2e0448421d599ebc4c1345c2cf80c2bcf/theories/failed/buzz-search.md)
failed to speed up B's forecast after every apparent buzz on the same
five dates below. If recurrence signals a productive patch, a second
train should predict **more** shortening than an isolated one on the
same pair, beyond any difference already underway before onset.
[#179](../../theories/failed/repeated-buzz.md), [#1582](../../theories/failed/buzz-spacing-motion.md)
and [#1655](../../theories/failed/buzz-next-move.md) used the same
Norwegian encounters for vertical movement or transitions. Here each
comparison has a rapid onset on both sides. Rival explanations are
co-foraging in the same layer and B already accelerating.

## Scope

All scores and mistakes of #2582 previously seen, including Norwegian
gains on 255 and 259. No recurrence contrast seen. One group per
deployment date including alternative annotations and excerpts, no
training, no new recordings. Use only [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2.
Whole click lists, both directions, including experimental periods.
Add seconds to the second tag, as in [#429](../next_click.py) and
[#2066](../buzz-after-buzz/plan.md).

| Date | Prefix and pair | Seconds |
| --- | --- | ---: |
| 2003-09-10 | sw03_253 ab, ac, bc | 582.55, 2363.91, 1781.36 |
| 2018-05-20 | sw18_140 ab | 2093.46 |
| 2019-08-29 | sw19_241 ab | 4230.11 |
| 2019-09-12 | sw19_255 bc | 3092 |
| 2019-09-16 | sw19_259 ab | 3804 |

The trio supplies multiple views and possible recipients. No other dates.
Exclude 061 with only attachment-clock resolution. A and B label lists
on different tags. Shared detections used for clock estimates cannot
prove who produced or received an individual signal.

## Freeze the rule

1. As in [#2582](https://github.com/alexalexalex333000-ctrl/whales2human/blob/322aabc2e0448421d599ebc4c1345c2cf80c2bcf/experiments/buzz-search/plan.md),
   stable sort each tag by time rounded to nearest microsecond, retain
   ties. No skipping intermediate marks. t is A's first click in each
   maximal run of ≥10 positive gaps strictly below 50 ms, known by t+1 s.
   For anchors keep the first then those ≥30 s after last kept per A
   before screening. For recurrence use **all** starts. Require ≥90 s
   of preceding A span and no gap >10 s from the last mark at or before
   t−90 through t. If the immediately preceding start is <30 s ago,
   abstain to avoid splitting one pursuit. Repeat if 30–90 s ago inclusive,
   otherwise single (no such start listed). This interval lets a new
   search intervene within roughly a minute. It cannot certify no buzz.
2. Decision at t+1. Both tags require last pre-t mark within 2 s, depth
   ≥300 m, and five or more consecutive-mark gaps of 0.25–1.5 s inclusive
   with both endpoints in [t−10,t). B also needs five such gaps
   in [t−20,t−10). Veto any positive B gap <50 ms ending in [t−5,t+1].
   Use median B ordinary gaps p and q in the recent and older windows.
   B travel v = depth of last minus first B mark in [t−10,t).
   Exclude missing required depths. No interpretation of silence.
3. Match each repeat to a single, same directed pair, within 1,800 s and
   ≥30 s apart. Require absolute differences ≤150 m in B's last depth,
   ≤0.15 s in p and ≤15 m in v. Greedily take available edges in ascending
   order of |Δtime|/1800 + |Δdepth|/150 + |Δp|/0.15 + |Δv|/15,
   ties earlier repeat then earlier single. No replacement within direction.
   Use no outcomes, keep even pairs with missing outcomes. This comparison
   is retrospective. The individual indicator is available at decision.
4. y = median B ordinary interval in [t+3,t+13), same five-gap rule.
   If either missing, no score on that pair and no rematching. Shortening
   in percent = 100(1−y/p). Lead = 100(1−p/q). Predict greater
   shortening after a repeat. Primary statistic is the average across
   dates of within-date fractions correct (ties half, null 50%).
   Compare also the forecast that the larger lead wins (ties on either
   side half). Report mean repeat minus single shortening and lead by
   date, all misses and bounds counting missing pairs as losses or wins.
5. Require ≥3 dates with ≥5 complete matches each. Use all such dates,
   show others separately. Otherwise inconclusive. Retire if primary
   <55%, no better than lead forecast or mean shortening difference
   ≤ mean lead difference (equal date weights). Otherwise require >50%
   leaving out any date, positive excess over lead difference, and
   >50% across qualifying dates under each clock change (add −2, −1,
   +1, +2 s to each listed offset separately within pair then rematch)
   and excluding matched pairs with any positive B gap <50 ms ending
   in (t+1,t+13] on either trial without rematching. Each stress test
   except omissions also needs three qualifying dates. Failed guards
   mean inconclusive. Report exact one-sided date sign flips of centered
   win fractions and leave-one-date-out range as descriptive uncertainty.
   Even a pass is a lead only.

Run `python -I experiments/repeat-pace/run.py PATH_TO_CLALL` with
Python 3.11+. Retain direction, run indices and eligibility. Independently
rebuild nominal matches and errors from original times. Check cutoffs.
Next decisive evidence would be new dyads with verified arrivals,
recipient movement and continuous, independently assigned clicks.

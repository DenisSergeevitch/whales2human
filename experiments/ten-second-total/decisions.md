# T-1239 · Decisions and replication limits

22 December 2026 · @storozhukkk with OpenAI Codex · [PR #1239](https://github.com/DenisSergeevitch/whales2human/pull/1239)

1. Published the [plan](https://github.com/storozhukkk/whales2human/blob/1f92fea1c77addb73a911c666d7c3382ed57fed9/experiments/ten-second-total/plan.md)
   before scoring. The 185 rough candidates used a different screen.
   In particular, the plan allows overlapping windows and matches on
   the wearer's prior activity. It keeps original dates together and
   separately reports disjoint follow-ups. No individual held out.
2. Committed the [first scorer](https://github.com/storozhukkk/whales2human/commit/2ded16b0f47b8d3fd7ef3316e3036fd87745b6ee)
   before running it. S19A gave 587 versus 567 over 308 pairs on
   14 dates, equal-date difference +0.444395, date interval
   [−0.007738, +0.994255]. S04 gave 103 vs 90 and 35 vs 39.
   **Inconclusive** under the published rule.
3. A second Codex worker independently parsed the originals, formed
   matches and counted starts from the plan. Its S19A count was 302.
   The first scorer tested positivity on decimal gaps before converting
   to the planned microsecond clock. For example, at S19A line 106
   two marks 0.3 µs apart coincide on that clock. At lines 106, 1843,
   3137, 3165 and 3462 a positive gap became zero. Corrected S19A to
   round absolute mark times before taking differences, as for S04.
   Added a regression test. Seven matches dropped and one entered.
   Four dropped matches were the only ones on 24 April 2016.
   The two implementations now agree on all 371 recording and time keys,
   cue and previous rows, twelve window counts per pair and the later-A
   check. The independent checker was external. This verifies the
   arithmetic on the same data. No threshold or verdict changed.
4. **Post hoc sensitivity planned after seeing the date table.**
   Two single-match dates contributed +2 and +3. Report the raw
   count-weighted result, remove both single-match dates together,
   then all dates with only one or two matches. Also restrict to
   controls in the same continuous piece and to pairs with exactly
   equal preceding counts on both roles, separately. Keep the matched
   rows fixed and never search for replacement controls. Report both
   panels. These checks diagnose sparse dates and differences between
   comparison windows. They cannot replace the main estimate.
5. **Review diagnostic.** A further Codex reviewer noticed that when
   anchors are less than 20 s apart the earlier follow-up can influence
   the later history. Report the subset with distance over 21 s, along
   with the unfiltered result on those same dates. This also removes
   both high singleton dates. [All results](../../theories/current/ten-second-total.md).

## Coverage

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) 3,933 rows.
Keep 3,080 on the 14 selected tags, including the one with no final
match. Use the other 853 for screening only. The [S01](../../SOURCES.md#s01-dominica-dialogues)
join recovers 74, 724 and 40 rows for sections 002, 003 and 004.
Use the [S04](../../SOURCES.md#s04-may-recordings) sheet and source
screen from [#33](https://github.com/DenisSergeevitch/whales2human/pull/33).
Of 30 sheets, three overlapping views, eight with missing roles and
two with disputed assignments stay out of scoring. The 17 retained
sheets contain 399 rows. Check all available same-date tags for
competing wearer credits using complete trains. Arrival gaps in a
train are distinct from pulse spacing within a click.

| First exclusion or outcome for each A onset | S19A | S04 |
| --- | ---: | ---: |
| A onsets on selected views | 1,899 | 171 |
| Insufficient time on either side | 614 | 61 |
| Flagged in history or at onset | 63 | 1 |
| Another A start in the preceding second | 148 | 4 |
| No recent B start | 481 | 6 |
| B still calling or ending exactly at cue | 192 | 18 |
| No matched control | 73 | 12 |
| Flag in cue follow-up only | 11 | 0 |
| Flag in control follow-up only | 15 | 0 |
| Flag in both follow-ups | 0 | 0 |
| Scored | 302 | 69 |

The [inventory command](../README.md#t-1239-ten-second-totals) prints
every tag, recording, date, first and last onset in microseconds, row
and flag counts and scoring status by piece. Times are local to each
annotation stream. The nominal May audio rate is 60 kHz. Rounding
the tables to microseconds cannot recover waveform precision.
No filtering, arrival correction or inference of physiological order.
The 200 ms exclusion is a stress test only. The envelope of marks
does not certify continuous observation. Windows with no marks can
include missed activity and other voices are incompletely annotated.

The main score uses whole dates, with replacement and equal weight,
sorted draws 250 and 9,750 of 10,000. The 2018 check has just two
dates. The same physical start can enter multiple windows.
Neither the number of comparisons nor the number of starts counts
independent animals.

## Final past-control check · 22 December 2026

Post hoc. We have seen the original scores, including the subset
with |u−t| > 21 s that still allowed later controls. This last check
returns to all eligible cues on the [same panels](plan.md#reused-inputs).
It does not select a subset of the old matches or change the original
decision.

Run `score.py D --past-only --details`. Use the [same rules](plan.md#rules)
for histories, count tolerances, masks, and ranking. Process cues t
in time order within each tag and recording. Before ranking, require
the entire control window [u−10,u+11] to end **strictly before** the
cue history begins at t−10. Thus t−u must exceed 21 s. Even a shared
endpoint fails. The eleventh second is the original advance check.

Use each full window once. If the cue span intersects any earlier
retained span in that recording, skip it. Exclude intersecting controls
from the candidate set before taking the best remaining one. Censor
flagged follow-ups after matching, without trying a second control.
Reserve both closed spans for each retained pair. Recordings have
local clocks. Do not compare time coordinates across files. These
constraints concern the comparison windows. The input labels and
coverage screen remain retrospective.

Report one strict result per panel, per-date and total counts, the
equal-date ten-second contrast, original timing checks, date omissions
and the original S19A date bootstrap. Keep the +0.20 benchmark and
minimum support (30 pairs on five dates, five per May date). Compare
with the original estimate on the retained dates to show changes in
date composition. We cannot isolate the effect of time order from
that of preventing reuse. No new tuning, alternative window lengths
or further experiments.

### Final recount

The original history and coverage checks left 401 main and 81 May
cue candidates. In time order within each recording, 105 and 15
intersected a reserved span. Another 232 and 57 lacked a qualifying
unused earlier control. In S19A, flags in the follow-up censored two
cue windows only, 14 controls only and one pair on both sides. None
were censored in May. That left 47 and 9 pairs. The closest anchor
spacings were 21.022275 s and 23.746483 s. The 21 s rule includes
the extra second for the boundary check.

A second Codex worker adapted the independent recount to this rule.
All 56 pairs agreed on recording, timing, source locators and twelve
window counts. The [test](test_score.py) checks the recount fingerprint
and verifies the chronological order and absence of intersections
directly from the exported anchors. [Results by date](../../theories/current/ten-second-total.md#final-check-with-earlier-controls).
The main estimate missed the proposed minimum. Only three comparisons
survived on 23 May. This closes the exploratory check on these records.

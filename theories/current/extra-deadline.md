# T-392 · Was there still time to warn of a late return?

27 December 2026 · @ormeilu · [#3731](https://github.com/DenisSergeevitch/whales2human/pull/3731)
· [Frozen plan](../../experiments/extra-deadline/plan.md)
· [Shared rhythm](shared-rhythm.md)

**One late return in 12 warnings, against 81 in 427 without one.**
Raising the predicted chance of a late start made the forecasts slightly
worse. Only five groups had both kinds of forecast. We required six,
so this comparison is **inconclusive**. Half the possible warnings
already had a B start by the time we could issue them.

## Two clocks

Suppose B last started four seconds apart. At A's start, give B five
seconds from B's last start to return, following the upper limit in
[T-604](../failed/missed-beat.md). An early return counts as on time.
We can only score lateness when we see a return within twelve seconds
of B's last start. Missing annotations cannot show that B skipped a turn.

Suppose A last made five clicks. When A reaches five again with each
gap within 20% of its earlier length, wait 400 ms. Did a sixth arrive
strictly before that decision? We take any continuation in that time,
without knowing where the call will end. For four of 1,051 comparisons
without an extension by then, A did continue later. This follows the
[availability check](../failed/pause-prefix.md) in #3388. The baseline
also uses only the opening and earlier activity. The rows and local
speaker numbers themselves come from retrospective annotation.

[T-392](extra-click.md) tested a switch across a fixed two seconds from
A. Here the deadline follows B's own tempo and only lateness counts.
Both roles can be any distinct local numbers in one conversation.
This differs from asking which voice starts next or how long a pause
lasts after A finishes ([joining](joining-summary.md), [pause](pause-summary.md)).

## Where the warnings went

There were 1,093 repeated openings paired with a B clock still open at
A's start, from 993 A rows. **42** pairs from **39** A rows had an
extension. In 39 pairs A added one click by decision, in three it added
more. The same A can face several different B deadlines.

* In 13 pairs B started by click n, where n is A's earlier count. In
  one more B started between n and the extra click. On sw090a, B line
  2200 started 122.717 ms before the extra mark on 2199.
* Another seven B starts followed the extra mark but came before issue.
  Eighteen started at or after issue and three lacked a return in range.
* In five pairs B's deadline had passed by the extra click. These overlap
  the early starts. Only 25 of 42 still had both an open deadline and no
  marked B return at that click, falling to 23 after 100 ms. These are
  upper counts before checking collisions or follow-up. On sw061b line
  1112 the extra click preceded B but missed the deadline by 3.925 ms.

Counts below refer to B opportunities. The two early columns partition
the 21 pre-issue starts among the 42. The last columns use only scored
returns. A dash means no forecast.

| Date and tag | Extended | B by extra | B between extra and issue | Late with extension | Late without |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 106a | 0 | 0 | 0 | – | 0/4 |
| 2014-04-24 114b | 1 | 1 | 0 | – | 2/10 |
| 2014-04-29 119a | 0 | 0 | 0 | – | 2/7 |
| 2015-03-02 061b | 20 | 4 | 7 | 1/6 | 41/211 |
| 2015-03-19 078a | 2 | 1 | 0 | – | 4/21 |
| 2015-03-26 085a | 4 | 1 | 0 | 0/3 | 9/65 |
| 2015-03-31 090a | 1 | 1 | 0 | – | 3/33 |
| 2015-04-01 091a | 2 | 0 | 0 | 0/1 | 4/18 |
| 2015-04-07 097a | 0 | 0 | 0 | – | 0/6 |
| 2015-04-10 100b | 3 | 1 | 0 | – | 7/26 |
| 2016-04-12 103a | 6 | 4 | 0 | 0/1 | 3/7 |
| 2016-04-24 115b | 1 | 0 | 0 | 0/1 | 2/7 |
| 2016-05-12 133a | 0 | 0 | 0 | – | 1/7 |
| 2016-05-13 134a | 2 | 1 | 0 | – | 3/5 |

## What the extra click could change

Estimate lateness from 25 nearby histories on other date groups,
using B pace and phase, A's return interval and opening, repetition
and activity. Double the odds on a warning. Score squared probability
error first within each group, then equally across groups. Bind March 31
and April 1 together. All dates overlap the parent study. The 439
returns have 433 different A rows. A single extension on line 420
warned two B roles, while a third deadline had already passed.

| Refit | B history and context | Add warning | Shift warning within conversation and role pair |
| --- | ---: | ---: | ---: |
| Repeats | .133955 | .134413 | .133804 |
| Without March 2 | .144525 | .145188 | .144292 |
| Exclude marks within 7 ms across rows | .190494 | .190979 | .191199 |
| Nonrepeats separately | .138277 | .163287 | .147447 |

The shift changed only 16 of 439 bits. Leaving out each group and
refitting cost .000201 to .000664 relative to history. **Even a perfect
correction of all 12 alerts could save only .000517**, the baseline
error on those rows with zero elsewhere and the original weights.
The planned .005 was out of reach on this sample. That bound applies
only to changes confined to these alerts. At a 50% threshold the update
changed no decisions and both forecasts missed 71 times.

On sw061b line 121, the only late case, B returned 542.4 ms past its
deadline. The warning raised the forecast from 11.1% to 20%. A check
of the source marks shows 4.197 ms between lines 118 and 119 in the
history and 4.2152 ms between 122 and 123 at the return. The 7 ms
screen removes it and seven other alerts, leaving **0/4 vs 51/259**.
On line 1201 the warning raised the forecast from 14.8% to 25.8%
and B returned 90.35 ms early. Restricting the original counts to
exactly one extra by issue leaves 1/11. Only 557 added two among
the scored warnings. Nonrepeats gave 7/32 vs 23/79.

## Replay and limits

Use Python 3.10+ and the pinned [S19A](../../SOURCES.md#s19a-retagged-deployment)
CSV from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant
(2026), recorded by the Dominica Sperm Whale Project. The ledger links
the original and explains unclear table terms. Keep it outside Git.
Pass its path in place of CSV. No manual scoring.

```sh
python3 -I experiments/extra-deadline/score.py CSV --rows
python3 -I experiments/extra-deadline/check.py CSV
```

[Plan commit](https://github.com/ormeilu/whales2human/commit/731bf154f339f8d26427e94cc138ac614ddabfa8).
OpenAI Codex wrote the analysis and a separate integer-time replay
starting from consecutive B intervals. Both found the same 12 pairs,
counts and primary losses to 12 decimals. This checks arithmetic on
the same material. The scorer prints file lines (header 1), timing
relative to D and errors. Erasing later marks and inserting a B start
at issue left the inputs and pre-lock screens unchanged in all 1,402
pairs. No rule changed after scoring.

Of 3,933 rows, 862 were other views. We kept 3,071 starts in 189 blocks,
truncating 50 click sequences. Of those starts 599 lacked a reference in
range, 11 had a short or recent reference and 372 lacked a timely prefix.
The 2,089 remaining A rows could each have several other roles. We lost
369 with one earlier B start and 1,040 on pace or deadline. The table
gives first exclusions in order. No A restart intervened after the
deadline and early-start checks.

| Opening | Pairs | Deadline | Early B | 2 ms overlap | Earlier forecast for B | Unknown | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Repeat, added | 42 | 8 | 16 | 5 | 0 | 1 | 12 |
| Repeat, no addition yet | 1,051 | 200 | 207 | 91 | 41 | 85 | 427 |
| Other, added | 85 | 14 | 17 | 5 | 4 | 13 | 32 |
| Other, no addition yet | 224 | 48 | 42 | 22 | 14 | 19 | 79 |

[Shared clicks and echoes](second-voice.md), [missing clicks](ending-sound.md),
[role changes](one-name.md) and [loss near the surface](deaf-surface.md)
limit the interpretation. Recorder order can differ from arrival order
at B. One tag per date supplies no independent path, attachment or
movement check. Activity counts cannot account for shared motion or A
timing its call to B. On new paired tags, identify both sources, record
pre-call movement and direct paths, and log the first extra click as
it arrives alongside the fixed decision. Keep early B starts and audit
whether quiet clicks remain detectable during overlap before scoring
any cancellation claim.

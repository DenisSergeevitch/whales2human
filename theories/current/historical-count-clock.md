# T-3160 · Which recordings could tell us whether a whale follows another's click count?

[@ivan-magda with OpenAI Codex · #3160](https://github.com/DenisSergeevitch/whales2human/pull/3160)
· 26 December 2026 · [Plan](../../experiments/count-clock-screen/plan.md)
· [Replay](../../experiments/count-clock-screen/README.md)
· [Coda choice guide](coda-choice-summary.md)

**Eight days are worth checking against the original field records.
No verified sequence was recovered.** Even granting every proposed
clip match, the public clip index could cover only four of the eight
days for this test. On the surviving indexed fragments there is no
comparison to score. We still don't know whether one whale's count
predicts another's next coda.

## What would distinguish the explanations?

Suppose B often uses five clicks. B gives four, A gives six, then B
gives five. B moved closer to A, but five could just be B's habit.
If A's only alternative were seven clicks, five would still count as
closer. A three-click alternative would change the answer.

[T-1242](../failed/count-convergence.md) compared actual approaches
with shuffled counts. On the 2014–16 tags,
[T-3152](https://github.com/DenisSergeevitch/whales2human/pull/3152)
found only seven of 496 returns that could change score when keeping
conversation and finishing time eligible. Here we look for dates
outside that sample, before trying to recover their clocks.

Take two distinct caller labels in one recording. A needs two different
counts, both different from B's previous count. B needs that previous
count twice and a third call whose count would move closer to one cue
but fail to approach the other. Without these ingredients no exchange
of cues can change even one approach score in that comparison.

The five calls could be arranged B4, A3, B4, A6, B5. The middle four
serves as both a return and a prior. Even a longer permutation that
changes a score must supply these ingredients. Its replacement cue
comes from a second return with the same previous count, and the
changed return must differ from both priors. This gives an upper
bound with all orders allowed. It says nothing about actual order.

## Where to look for original clocks

[Diamant, Gruber, Gero and Beguš, S82R](../../SOURCES.md#s82r-recording-identifiers)
supply 4,930 historical codas with 26,369 clicks on 83 days in
204 date and recording groups. Of these, 1,623 codas (8,667 clicks)
in 82 groups on 43 days have one usable caller code. The other
3,307 cannot supply a specific caller here. Neither start field
contains a time on any of the 4,930 rows. [The keys can be sorted by
click count](../failed/session-trend.md).

| Date | Candidate recordings | Ordered pairs within recordings | Pairs after removing later wearers | In clip index, before quality checks |
| --- | ---: | ---: | ---: | ---: |
| 2005-01-23 | 1 | 4 | 2 | 4 |
| 2009-01-31 | 2 | 2 | 0 | 0 |
| 2010-01-24 | 1 | 1 | 1 | 0 |
| 2010-02-01 | 1 | 2 | 0 | 0 |
| 2010-02-02 | 1 | 2 | 2 | 0 |
| 2010-02-11 | 2 | 4 | 2 | 2 |
| 2010-02-12 | 2 | 4 | 4 | 2 |
| 2010-03-04 | 1 | 4 | 4 | 4 |
| **Total** | **11** | **23** | **15** | **12** |

The last two columns are separate checks. Each pair counts once per
recording and direction. The two recordings on 31 January permit
only the same ordered pair. Counts of pairs are not independent trials.

**The planned inventory prediction passes.** Eight dates exceed the
six-date floor, with seven or eight left on deleting any date. Five
independent nonzero date contrasts all in favor would give a one-sided
sign tail of 1/32. Six would allow one date to be lost. This is a
best-case arithmetic requirement for that particular future test.
No contrasts have been observed here. Missing labels, duplicated
calls, shared families, incomplete coverage or a different true order
could erase every opportunity.

## How readily could the conclusion change?

| Inventory rule | Recording groups | Pair occurrences | Dates | Maximum dates with no reused caller |
| --- | ---: | ---: | ---: | ---: |
| Two unequal cue options and repeated prior, any third B | 28 | 53 | 15 | 8 |
| Approach could change | 11 | 23 | 8 | 6 |
| Exact copying could change instead | 12 | 27 | 8 | 5 |
| Allow equal starts too | 14 | 30 | 10 | 6 |
| Pool recordings within each day | 9 days | 37 | 9 | 6 |
| Assign even the callers freely | 107 | — | 54 | — |
| Require agreement with S01 | 11 | 23 | 8 | 6 |

The 54-day case discards **all** identity constraints. It is intentionally
unrealistic. Agreement on caller code, date and count for all 1,623
named rows in [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
checks shared catalogue entries. The fieldwork and attributions are
from the Dominica Sperm Whale Project. As in the
[caller audit](../../experiments/caller-truth-screen.md), acoustic size
and photo-ID do not independently place each call. [T-1969](role-ranks.md)
and [#3072](https://github.com/DenisSergeevitch/whales2human/pull/3072)
use this historical inventory for a different question about ranks
across recordings.

### Can existing recordings establish the sequence?

[Checks added after the eight-date result](../../experiments/count-clock-screen/overlap.md).
Removing the 14 known wearer codes across all [S19A](../../SOURCES.md#s19a-retagged-deployment)
tag views on the later dates leaves 15 pairs in seven recordings on
six dates. Only **three dates** can then use mutually distinct callers.
Unidentified companions could create further overlap.

The [T-1011 index](../../experiments/s07-join-audit/README.md)
links 1,203 historical entries to [WhAM clips](../../SOURCES.md#s07-wham-clips),
853 with usable codes. Even treating all links as sound and allowing
any order gives four dates. Excluding the two blocks that failed the
published crop checks leaves 404 entries, 359 named. Only **23 January
2005** could still work. Restricting further to shared continuous
groups in [T-486's index](../../experiments/borrow-links.csv) leaves
262 entries, 217 named, and zero qualifying groups. These are checks
on the published links. Other calls could be present in the audio.
We have no independently verified paths, drift bounds or complete
coverage through a return. No time lag, absence or listener
response is scored.

### Could two fragments each supply a return?

@ormeilu with OpenAI Codex · [#4342](https://github.com/DenisSergeevitch/whales2human/pull/4342) · 28 December 2026 · [Plan](../../experiments/count-fragment-order/plan.md) · [Pairs and replay](../../experiments/count-fragment-order/README.md)

The original inventory required a single fragment. We allowed two
separately timed returns with the same prior count and the same two
labels, plus one new offset between fragments. Of 2,271 pairs of
screened clips with different labels on 23 January 2005, 26 have
an order on the recorder allowing 25 ms error per endpoint. Only
eight leave 250 ms after the earlier coda ends.

Six candidate comparisons survived the relaxed timing rules.
Each requires a different cut between clips 76 and 81. Two other
clips already cover the gap. None of the six fits at any permissible
position if all are unchanged cuts of one mono channel. This rules
out the single extra offset under that assumption. Multiple links,
different channels, processed recordings and independent field clocks
remain open. The labels alone cannot identify a listener.

The next useful evidence is the continuous masters and a per-call
source check on the eight dates above, starting with the six that
retain a pair after excluding later wearers. Require aligned clocks,
localized callers linked to tracked whales, full click counts,
movement before the cue and coverage through the return. Check
actual timing and alternative counts before reserving new dates.
For a fresh test compare B's own recent counts and shared activity
with the same forecast adding A's completed count. The historical
inventory cannot validate that forecast. [Issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
already tracks requests. No outreach was sent.

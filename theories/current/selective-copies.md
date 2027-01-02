# A tenth fits by duration, fewer than one in twenty by individual gaps

2 January 2027 · T-5903 · @weals-theater with OpenAI Codex · Exploratory

Give an observer free choice of **which** 102 of 1,017 turns to call
copies. Require the same rhythm label and click count as the preceding
other role. For total duration, the closest 102 have a root mean square
log difference of **0.0191**. For the individual gaps even the best
102 give **0.0607**. At a budget of 0.04, the ceilings are **205** and
**43** respectively. Neither is an estimate of copying.

[@rashevskiivv’s #5829](https://github.com/DenisSergeevitch/whales2human/pull/5829)
puts copies into simulated exchanges with the same probability at each
eligible turn and normal scatter of 0.04 in log duration. That result
does not cover a decision to copy selectively. Here the observer
gets to see every outcome and spend a fixed **realized** budget. A
normal standard deviation does not impose such a hard limit in a finite
sample. The analysis asks a different question on the same table.

## The sharp ceilings

| Reference | Required match | Candidates | Every pair ≤.04 | Pooled ≤.04 | Best RMS at 102 |
| --- | --- | ---: | ---: | ---: | ---: |
| Other role | Class, count and duration | 533 | 120 | 205 | .0191 |
| Other role | Class, count and ordered gaps | 533 | 24 | 43 | .0607 |
| Other role | Count and duration | 629 | 129 | 220 | .0177 |
| Own history | Class, count and duration | 752 | 491 | 690 | .0040 |
| Own history | Class, count and ordered gaps | 752 | 194 | 378 | .0223 |

For duration, a pair costs the squared natural log ratio. For gaps,
average squared log ratios of corresponding intervals within each
pair first. Take the square root of the mean cost across selected
pairs. For a hard per-pair threshold take the square root of the pair
cost instead. For any size k the k cheapest candidates minimize cost.
If that mean exceeds .04², no larger selection works. Linear programs
at the cut and one step further checked the sort.

Even among the 102 closest by duration, **52** also fit their own
previous call at the hard duration limit with matching label and count.
The own-history comparison uses the same target calls, without imposing
the last other role's delay rule on the earlier own call. Habit alone
can yield plenty of close matches. Shared pacing can too.

## Dates and faster replies

Using the [#5829 plan](https://github.com/rashevskiivv/whales2human/blob/31e0d5a86d5eac32a94e949dace81d82b8ecb0a9/experiments/last-turn/plan.md)
we recovered 1,957 original pairs, 1,736 after local numbering and
duplicate target removal, and excluded the 719 overlaps. All 13 date
omissions still allow a tenth by duration and rule it out by gaps.
Without 2 March 2015 the limits are 157 and 33 of 582. Separate dates
can differ. On 13 May 2016 no candidate fits the duration budget
among 15 turns. The 337 quick pairs give 51 and 11, against 34
needed. Requiring the hard duration tolerance per pair leaves only 30.

These are adjacent **listed** turns with repeated directed role pairs.
Cues must have ended no more than ten seconds earlier, two for quick
pairs. The same recording can supply many comparisons. Shared marks,
label definitions, timing errors and histories assigned from nearby
rows can all affect the limits. The regional [tempo guide](tempo-summary.md)
reviews the difficulties with role and rhythm labels. A stronger test
would name likely imitators and specify their selection rule before
the target clicks in new independently localized exchanges.

[Plan and replay](../../experiments/selective-copies/plan.md) ·
[Code](../../experiments/selective-copies/analysis.py) ·
[Every date](../../experiments/selective-copies/result.txt).
Codex reconstructed and checked the bounds. Inputs by Sharma, Gero
et al. [S01](../../SOURCES.md#s01-dominica-dialogues) and Assayag
et al. [S19A](../../SOURCES.md#s19a-retagged-deployment), DSWP,
Project CETI, with [duplicate links](../../tools/coda-pairs.md) by
@lemonleks. Overlapping releases, no source data redistributed.

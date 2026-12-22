# T-765 · Do overlap constraints explain local roles?

@weals-theater with OpenAI Codex · 2026-12-21 · [#765](https://github.com/DenisSergeevitch/whales2human/pull/765) · [Plan](../../experiments/idle-roles-plan.md) · [Replay](../../experiments/README.md#study-t-765-idle-roles)

**Two predictions held for local labels.** A longer idle time
beat a more recent finish when choosing the role of a new onset.
Exchanging eligible role labels often made the sequence of rhythms
less consistent, even holding the broad type fixed. Peak overlap
underestimated the number of labels. Pulse spacing won by too little
over duration to meet its threshold.

[#129](https://github.com/DenisSergeevitch/whales2human/pull/129) simulated free tracks, [#159](https://github.com/DenisSergeevitch/whales2human/pull/159) reconstructed labels on a different
archive and [#714](https://github.com/DenisSergeevitch/whales2human/pull/714) compared recorders. Here we ask what distinguishes
roles *inside one recording*. [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) already cautions against treating
a role as an independently verified animal.

## Cohort and scores

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant (2026),
field recordings by the Dominica Sperm Whale Project. Keep the
most populated tag per date, alphabetical tie break. Of 3,933 marks,
748 belong to other tags and 12 lack a full positive train of at least
three clicks. This leaves 3,173 marks with 17,771 clicks in 156 REC
excerpts on 14 reused dates. No fitted model. Each comparison needed
25 cases across four dates. Average hits within date, then give dates
equal weight. Date omissions change scoring only. The early group
ends in March 2015. Later dates have also been studied.

| Test and comparator | Cases | Dates | Early | Later | Overall |
| --- | ---: | ---: | ---: | ---: | ---: |
| H1 peak vs two roles | 98 | 14 | 62.07 vs 67.58 | 67.57 vs 80.05 | 64.82 vs 73.81 |
| H2 idle vs recent | 1,474 | 14 | 59.68 vs 32.35 | 67.01 vs 30.44 | 63.35 vs 31.39 |
| H3 pulse vs duration | 1,474 | 14 | 82.34 vs 76.08 | 76.91 vs 71.44 | 79.63 vs 73.76 |
| H4 original vs equal odds | 207 | 11 | 89.37 vs 50 | 100 vs 50 | 94.20 vs 50 |

## H1 · Capacity failed

Use intervals from start up to but excluding the last mark, computed
from n−1 gaps. Each active train needs one track. Reusing a free track
at each start attains the peak number active, so that peak is the
minimum. Exclude 58 single-role excerpts. No same-role overlap occurs
on the other 98. Still, peak gives the supplied role count in only
65 excerpts vs 74 for always guessing two. The excerpt beginning on
line 3226 has four labels but needs only two simultaneous tracks.
The peak score misses 75% and trails by 6.39–9.68 points after
date omission instead of leading by ten.

## H2 · Longer idle time held

At a unique onset consider roles that started in the preceding 10 s
and have completed every prior train. Reject 14 tied onsets and 1,685
with fewer than two choices. Choose the role that last finished
earliest or the one that last finished latest, breaking ties by smaller
role number. If the target is outside the candidate set (63 starts),
both miss. Longer idle time wins 872/1,474 vs 443/1,474, clearing
the planned ten-point difference. Date omissions leave a 29.15–35.09
point advantage. On 12 April 2016 the order reverses, 18/45 vs 22/45.
Post hoc, favoring the most frequent eligible role by starts in the
last 10 s gives 717/1,474, 49.03% by date.

## H3 · Pulse margin failed

At completion of the same targets, take the median of positive IPI
entries among the declared clicks. All targets and each candidate's
last call have at least three. Compare the nearest median to both
time rules and nearest duration with the same tie rule. Pulse wins
1,084 vs 1,056 for duration. The date-balanced advantage of 5.86
points (3.60–7.53 after omissions) misses ten required over each
rival. On line 3232, pulse and duration choose role 1 while the
idle rule picks the assigned role 2. Marks may already have been
assigned using pulse spacing.

## H4 · Within-role rhythm continuity held

Of 3,017 adjacent pairs, 2,361 fail the requirements of different
roles, two five-click trains, no mutual overlap and starts at most
10 s apart. In 350 a role history would overlap after an exchange.
In 99 more a role lacks an earlier or later five-click flank.
For each of the other 207, compare both assignments with all other
labels fixed. Divide gaps by their sum. Add Euclidean distances to
the preceding and following five-click example for each of the two
roles. Give ties half credit. Original assignments win 171 times,
above the planned 60% with equal date weights. Omitting each date
gives 93.62–96.39%. Lines 504 and 505 counter the pattern, with
total distance 0.21982 vs 0.18773 after swapping.

There are 112 exchanges on 2 March 2015. The [additional checks](../../experiments/idle-roles-check.md)
were specified after these results. Take exchanges in time order,
retaining only six-row contexts with no already used row in the
excerpt. Separately require all six marks to have the same
guy_coda_type and the same decision_tree_coda_type within each field.
When combining, screen names first.

| Additional restriction | Wins | Mean across dates |
| --- | ---: | ---: |
| Disjoint contexts | 70/86 | 93.07% |
| Common type within each field | 123/151 | 92.40% |
| Both | 48/60 | 91.42% |

The last comparison includes 11 later cases on four dates. Small
dates with all wins lift the equal-date score above the pooled 80%.
Repeated contexts and label construction remain serious alternatives.
These are compatibility checks. They cannot establish source identity,
a direct path, hearing or that animals take turns by this rule.

Codex designed and ran the tests. An independent event sweep, array
search and recomputation of entire swapped histories agreed on all
cases. The first recount rounded pulse entries to six decimal places,
moving six nearest choices. Keeping all seven stored places reproduced
the exact-fraction primary calculation. The primary scores never
changed. Next test disjoint exchanges with independently localized
sources assigned without seeing pulse or gap similarity.

# How long does a marked follower keep predicting the next one?

Local exploratory T02 follow-up by @rtalyutin with OpenAI Codex (2026-12-22).
Record before crossing time bins with outcomes. We know the #1086
previous-follower scores and the aggregate 104/209 vs 89.01 in 47
mixed chains, the concentration on 2 and 19 March and the first-mark
challenge by @abarsegov. We have seen headers, group counts, examples,
and prior studies. All recordings are spent. No fitted cutoff.

## Unit, data and clocks

Use only the original S19A CSV, release aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93
from MaorAssayag/coda-sequences-relations-and-prediction, SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Assayag, Gero, Paradise and Diamant (2026), Dominica Sperm Whale Project.
Same encounters as #1086, overlapping S01 and S82R. One tag per day.
Development: 2014-04-16 sw106a, 04-24 sw114b, 04-29 sw119a,
2015-03-02 sw061b, 03-19 sw078a, 03-26 sw085a, 03-31 sw090a.
Separate: 2015-04-01 sw091b, 04-07 sw097a, 04-10 sw100b,
2016-04-12 sw103a, 04-24 sw115b, 05-12 sw133b, 05-13 sw134a.

Within each Tag/REC/Bout use all Whale labels, starts TsTo and Duration
rounded to microseconds (nearest even). No identity or emission clock.
One receiver. A role is a local annotation and may combine or split
individuals. No hearing, address, intent or memory claim. Movement,
position, path delay, echoes, roster changes and missed starts are
unresolved. Absence of a mark is never scored as silence.

## A. Lag in the original excess

Rebuild #1086 blocks: drop tied starts, split there and at gaps >4 s.
For a role A, consecutive occurrences delimit blocks. An empty block
breaks the chain. Retain at least three consecutive nonempty blocks.
For each adjacent pair let X and A be the sender's successive starts,
F the first other mark after X, Y the first after A. The second block
must close. Count Y.role == F.role. Use only chains having more than
one follower label, since constant chains always score one. This part
is retrospective and has no independent trial assumption.

At A onset, age = A onset minus F onset. Count intervening starts
strictly between F and A (0, 1, 2+). A refresh means another F label
among them. Show all, and the main clock contrast without refresh.
Use fixed age bins (0,1), [1,2), [2,4), [4,8), [8,infinity) in seconds.
Also measure from F end by subtracting Duration on unrefreshed trials,
show negative and zero as overlap and skip unknown durations. That gap
can include other voices. Check recurrence by count, not just age.

In a chain of n blocks, hold the earlier block fixed. Under a uniform
reordering of all other blocks, the next follower agrees with probability
(n_F-1)/(n-1). This descriptive reference accounts for the frequency
of F in that chain. Its observed-row sum need not equal #1086's
unconditional expectation, which averages over the first block too.
No permutation p-values on shared episodes. Show counts, time coverage,
and average hit minus reference by bin. Also leave out the largest day.

Prediction: short ages (<2 s) show at least 5 points more excess than
older ages (>=2 s) without refreshed F. Compare within each date and
average paired dates equally. Show delete-one-date sensitivity. To
count as supported require at least 4 paired dates, >=30 rows on each
side in total, positive after each deletion, positive in separate data,
and a positive comparison holding the exact intervening count fixed
within date (average common counts then dates). Else call missing
coverage inconclusive or retire the +5 forecast if adequately covered
and it fails. Report the sign using unadjusted switch rates too.
Show a check on greedy disjoint X,F,A,Y lines sorted by A start
within group. Check the first three IPIs in each of X,F,A,Y:
0 < min, max < 65535, spread <=0.10 ms, within-label median difference
<=0.10 ms and cross-label >=0.25 ms for every pair. A descriptive
screen only. No causal inference or half-life from an isolated bin.

## B. Open return opportunities

Use the same within-group raw order without a 4 s break or a maximum
lookback. At A's first mark, take the previous X from that same role.
Require a unique immediate different F 0.1 to 4 s after X (onsets),
strictly before A. Remove ties as boundaries. No refreshed F before A.
Retain all opportunities. Count subsequent competing starts, same role,
too early and no timely outcome. A scorable choice has a unique first
next mark Y, different from A, 0.1 to 4 s after A. Never skip a mark.
In this pass discard tied onsets and cut the run just as in part A.
Use all groups for coverage. For the main comparison require at least
two distinct non-A labels already seen in the same run before A (no
history cutoff). Compare F against the most recent other role, most
frequent other role so far (ties to most recent), and #1086's order
heuristic (recent with zero intervening starts, otherwise second most
recent). Keep outsiders as all misses. Report hits, disagreements,
age bins, possible exposure at longer gaps and a stricter end-to-onset
check. Repeat without 2 March and on separate days. No retuning.
This diagnostic relaxes closure and time selection at the same time.

Report the largest measured unrefreshed interval as exposure coverage
only. A late coincidence cannot date a memory. Verify via a second
implementation from the original CSV. Use --cases for all case locators.

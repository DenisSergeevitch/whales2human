# Can a noisy sequential audit certify excess switching?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory plan before computing packet costs or stopping probabilities.
All input dates are reused. The question concerns the reliability of a
retrospective count. Nobody has verified the recordings for this test.

## Why ask?

[#4036](https://github.com/DenisSergeevitch/whales2human/pull/4036)
uses a fixed design, accurate checks and a separate bound on missing
starts. [#4097](https://github.com/DenisSergeevitch/whales2human/pull/4097)
checks a different score with interacting role changes.
[#4306](https://github.com/DenisSergeevitch/whales2human/pull/4306)
asks how uncertain reviewers can bound the proportion of gaps affected.
Here one reviewed start may carry **several** problems, including a
change in order and omissions after it. Can one continue after flags
and stop when evidence suffices, without pretending the time of stopping
was fixed or each previous review was independent?

We already know from [#4398](https://github.com/DenisSergeevitch/whales2human/pull/4398)
that advancing times up to 0.2 s, 28 bad rows and 143 internal
omissions together can erase the ordinary excess. Each pair of
allowances leaves positive excess. There, relocation of a row and
its label correction had different costs. Here a packet can fail
once regardless of its number of faults. We have candidate arguments
for replacing deletions, extending undersupplied gaps and calibrating
the sequential rule. Their numerical consequences are unknown.

## Roster

Follow [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and [#4398](https://github.com/DenisSergeevitch/whales2human/pull/4398).
Use [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag,
Gero, Paradise and Diamant via the Dominica Sperm Whale Project.
The original CSV has SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
The [register](../../tools/encounters.csv) at this plan revision
has SHA-256
`16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21`
after CRLF to LF normalization. Terms unclear, no rows or reconstructed
orders distributed.

Use the first registered S19A tag in register order on each of all
14 date groups, resolving unique suffixes. Other tags, excerpts and
reannotations stay with the same group. Sort each tag by decimal
TsTo then source line, header 1. Exclude all tied starts and rows
without numeric Focal 0 or 1. Break at any exclusion, REC change or
gap strictly greater than ten seconds. Keep singletons. Require
2,888 rows in 221 blocks and 1,278 changes. Fix the largest date by
this size, earliest if tied. Following
[@egbred's #4389](https://github.com/egbred/whales2human/blob/c31810c3b0220c3c21eae66557e46fc43b7c6f24/experiments/tag-off/late-codas.md),
find the unique tag with 50 ones and with 25 ones and 34 zeros at
or after 30,625 s. Drop its ones from that second inclusive and
split at each. Require 2,863 starts in 228 blocks and 1,258 changes.
Analyze both this roster and the roster omitting the largest date
as **separate designs**. Report date contributions and leave out
each date in turn. No training split or independent biological sample.

## A packet and its true status

Keep all original post-cut blocks fixed. In each, a listed row may
be spurious and removed. Any surviving row may carry either binary
role and may advance independently by up to D=0.2 s, including zero.
Require strictly increasing corrected times in the chosen order.
Allow at most c=1 missed binary start of either role between any
consecutive survivors **in their corrected order**. Its time must
lie strictly inside the gap, without a minimum duration. No other
misses or hidden blocks. No role, order or missed-count limits
apart from those just stated.

One packet belongs to each listed start. It is bad if **any** of
the following holds.

* The row is spurious or has a wrong binary role.
* It survives and precedes any earlier-listed surviving row of its
  block in corrected order. Mere time shifts preserving the order
  do not count.
* It survives and at least one missed start follows it before its
  next surviving listed neighbor. The last survivor has no such gap.

Charge each bad packet once. In particular a role error, an overtake
and a miss after the same row can cost one in total. The review would
need a reference for identity, relative order and coverage to the
**next actual surviving neighbor**, even across several deleted or
moved marks. Checking only the original adjacent pair cannot ensure
this. Gaps without reliable coverage cannot be signed off as empty.

For n corrected starts in a block with b ones, S counts adjacent
changes and U = 2b(n−b)/n, zero when empty. Recompute both on each
completion. The null consists of all completions with total S−U ≤ 0
over blocks. Find **K**, the smallest number of bad packets in the
null. Certify the boundary with exact scores and an attaining
completion. Report separately the values at D=0, c=0, and c=3,
changing one condition at a time. Neither time advances nor the
one-per-gap capacity are measured physical limits.

## A single random review order

Let N denote the listed roster size. Fix the completion before drawing
a uniform random permutation of its packets, without replacement.
Reveal the next packet without seeing future choices. Return a binary
flag. A discrepancy, refusal or inconclusive check counts as a flag.
One review per packet. Do not retry or restart the audit. On each bad
packet require probability at least s=4/5 of a flag **conditional on
that packet and the entire history so far**, with no bound on false
positives. Errors may be dependent. The next randomized draw stays
uniform among remaining packets conditional on this history. A marginal
80% sensitivity is a competing weaker assumption, to be challenged.

Write q(k,t,f) for the probability of one **specified ordered binary
prefix** of t answers with f flags in a reference audit with k bad
packets, independent sensitivity s and no false positives. Equivalently
draw L from Binomial(k,s), then place L flags uniformly among N
positions. For a prefix use its probability under this placement,
averaged over L. Do not multiply by the number of prefixes of that
count for an ordered probability.

Compare two rules, each inspecting every prefix t=1,…,N.

1. Repeated fixed-time rule. Certify when the reference probability
   under k=K of **at most f flags** by t first reaches .05 or below.
2. Sequential rule. Let u=floor(K/4). Certify at the first prefix
   with [q(0,t,f)+q(u,t,f)] / [2 q(K,t,f)] ≥ 20. A count below
   the null support certifies and a count above it never certifies.

No certification means unresolved. Show whether the actual worst
probability of ever certifying in the null equals the reference
first-crossing probability with K bad packets, and whether earlier
discretionary stopping is safe when certification still requires
crossing. Compute risks exactly. Also give the stopping distribution
under the reference alternative u and no defects, including shares
by one third of the roster. Compare independent 1% false positives
on good packets under u with the zero-false-positive alternative.

## Prediction and checks

On **both** primary rosters predict that repeating the fixed-time rule
exceeds .10 worst risk, while the sequential rule stays at or below
.05 and can certify a prefix with no flags by floor(N/5) and one flag
by floor(N/3). Require these inequalities and proof of sharpness under
the assumptions. Failure of any clause defeats the prediction. Missing
input, arithmetic disagreement or a gap in the impossibility argument
leaves the numerical verdict unresolved pending correction.

For each roster give the least positive integer ratio threshold at
most 20 meeting .05 by exact crossing probabilities. Report sequential
sensitivity at s=1/2 and s=1 with the rule recalculated, and show
what a shared reviewer failure can do when the conditional assumption
is dropped. Verify short rosters against direct enumeration, count
the packet frontier a second way around K and check ordered prefix
probabilities and repeated testing independently. Keep any later
refinements separate.

No measured sensitivity, actual verification, hidden Markov assumption
or listener forecast. The [chance guide](../../theories/current/chance-summary.md)
and [#4407](https://github.com/DenisSergeevitch/whales2human/pull/4407)
explain why a robust binary excess can reflect ordinary timing or
pooled voices. Independent synchronized sources with known errors and
complete coverage would be needed before applying a packet test.

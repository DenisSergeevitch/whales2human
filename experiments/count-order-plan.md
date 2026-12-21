# Do two past counts predict the next coda better than one?

Exploratory plan frozen locally before scoring. 20 December 2026,
@eugeneasib with OpenAI Codex. Both datasets were inspected for other
questions, including #225 and #271. Related work includes #207 (ABA),
#161, #252, #266, #267 and #268. Here we test held-out order across
all four count classes, conditional on the exact adjacent-pair counts
of short local sequences. This tests a history baseline needed before
crediting a partner. There is no identified listener in this test.

## Selection

Use the original S01 dialogue file (Project CETI / DSWP, Sharma et al.,
7228c8e) on development dates only. In chronological order select sw106a,
sw114b, sw119a, sw061b, sw078a, sw085a, sw090a. Keep only the presumed
wearer (Whale=1). Flag a disputed mark if a different tag's role 1 on
this day has the same number of clicks and every corresponding ICI
differs by strictly less than 2 ms. Use only sw103a on 12 April 2016
in Assayag et al. S19A (aab40e2) as a separate transfer diagnostic,
checking Whale=1 agrees with Focal=1. Verify both file hashes as in
the previous continuation study. Do not mix the overlapping recordings.

Group by full REC. In each focal stream sort by TsTo, then CSV row
(header = 1). A dispute or an onset tied with another focal onset
excludes that mark and breaks the stream. Ignore intervening other
roles. Break before a focal start more than 10 s after the preceding
focal start, or at/before the preceding focal end (onset plus all
listed positive gaps). Use decimal times. Partition each resulting
stream from the beginning into consecutive nonoverlapping blocks of
ten, retaining a shorter final block only if it has at least three
codas. No cross-block predictions. Count excluded marks, blocks and
recordings by day. Assign categories 0,1,2,3 to counts <=4, 5, 6, >=7.

This offline analysis conditions on observed annotations, focal credit,
a subsequent onset and block eligibility. At the next onset only counts
of finished earlier focal codas are used. The order comparisons shuffle
class labels on fixed slots after selection, never re-time a recording.
Gaps in the annotations, echoes, attribution, local changes in activity
and the duration filter can all affect this comparison.

## Scores

Pool training counts over training blocks. Leave out one entire S01
date at a time. For transfer train only on all S01 development dates.
P0(x) uses all training tokens including starts, with 1/2 pseudocount
per class. P1(x|b) uses all adjacent pairs with four pseudocounts
distributed as P0. P2(x|a,b) uses all adjacent triples with four
pseudocounts distributed as P1(x|b). No tuning. Report the mean
log2(P2/P1) on targets from the third token onward as primary gain,
and log2(P1/P0) on targets from the second onward as a descriptive
first-order comparison. Report both component losses, positive and
negative examples, counts and pooled gains. Give each represented
test date equal weight. More positive is better.

## Reference distributions and guards

For each null draw 9,999 random corpora independently by block, keeping
block membership fixed. Refit all folds for each corpus. Generate in
chronological date, REC, then time order with NumPy default_rng(seed).
First, permute all labels within each block uniformly (seed 20261220).
Compare the first-order gain to this composition-only null. Second,
sample uniformly among distinct strings with identical first and last
classes and exactly the same directed bigram counts, including repeats
(seed 20261221). Enumerate these strings lexicographically by extending
from the first class along unused transitions. Compare the primary gain
to this pair-preserving null. Count blocks with more than one possibility.
Include unchanged blocks. For each comparison report the null mean,
central 95% range and upper tail (1 + number >= observed minus 1e-12)
divided by 10,000. For transfer only shuffle the extra day with the
training corpus intact, using seeds 20261222 and 20261223 respectively.
A randomization reference describes exchangeability of labels subject
to these constraints, not independence of animals or biological syntax.

Refit leaving out each S01 date entirely. As a sensitivity check, collapse
consecutive identical classes within each original block, retain blocks
with at least three runs and refit the observed scores. Repeated counts
and changes in local repertoire can mimic longer memory. Independently
check extraction, losses and the exact null generator on small examples.

## Decision

Require at least 100 primary targets, four dates with >=10 each and
ten reorderable blocks under the pair-preserving null across at least
three dates. Less support is inconclusive. With support, nonpositive
primary gain fails the prediction. A candidate needs >=0.02 bit per
primary target, upper tail <=0.05, positive gain after every date
omission, positive collapsed gain on >=30 targets and a positive
transfer gain on >=10 targets. Other results are inconclusive. The
first-order comparison alone cannot establish longer memory. One
extra reused day cannot establish replication. No translation claim.

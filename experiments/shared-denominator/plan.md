# Can three incomplete lists reject transfer without a known total?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory method and timing audit.** In [#4506](https://github.com/DenisSergeevitch/whales2human/pull/4506)
natural misses and deliberately hidden marks can have different
sensitivities. [#4547](https://github.com/DenisSergeevitch/whales2human/pull/4547)
models repeated searches of the same gap. Here the lists are already
fixed, each mark is assumed real and each method is used once. No
independence of errors. In [#4440](https://github.com/DenisSergeevitch/whales2human/pull/4440)
only one reused S19A group had three views. [#4516](https://github.com/DenisSergeevitch/whales2human/pull/4516)
found at least 153 absent counterparts on 441 two-view links in five
groups at 0.5 ms. I know those counts, the alignment method and the
register. I have not computed three-list alignments or transfer scores.
[#4548](https://github.com/DenisSergeevitch/whales2human/pull/4548)
compares readings conditional on an anchor. **Here the denominator
includes even emissions unknown to all three.**

## Target and prediction

Take one finite population of pulses represented on any subset of
three lists, including none. For each ordered choice of a first list
and a check list, compare the fraction checked positive on the first
list to that among *all* pulses absent from the first. The former is
the recovery expected when hiding a uniformly drawn first-list mark
from a check that was made without seeing that list. The latter
concerns natural omissions. The check does not get to see either
assignment. No simulated audio, timing shifts between groups,
additional readings or independent holdout. This retrospective
comparison assumes one-to-one correspondence, correct mark placement
and no false positives. It cannot show that a recorded animal heard
a signal or establish the within-transition calibration in #4506.

Use the largest absolute difference over the six directions. Minimize
over the common unknown integer size N no smaller than the observable
union and strictly greater than every first-list count. All three
lists must be nonempty. Also give the result when each direction
gets its own total as a diagnostic with the same lower bound. Allow
arbitrarily many jointly invisible events, even if timing would limit
them. Seek a sharp threshold test and a terminating optimization,
including zero overlaps, complete coverage and unattained limits.
Test synthetic tables against independent enumeration. Seek small
examples with exact zero error in every two-list check in isolation
but a strictly positive joint lower bound, including a case with
all seven recorded patterns present. Test what changes on conditioning
on the third list, and distinguish pairwise from joint independence.

The empirical prediction is a *necessary* discrepancy greater than
0.10 (ten percentage points) on the pooled matched trains, for
every admissible matching maximizing the total number of shared
pairs below, with an observed opportunity for a miss on each list
(union strictly larger than every list for every optimum). A single
eligible fit with discrepancy no greater than 0.10 defeats it.
If there are fewer than three linked train triples, a missing list,
or if any optimum lacks that observed opportunity, withhold the
empirical decision. Report conditional bounds if requiring unseen
pulses creates the only miss opportunities. The 0.10 is a design
stress level, not an estimated tolerance or biological criterion.
No listener test, acoustic response window or progress change.

## Three linked pulse trains

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica
Sperm Whale Project recordings via Assayag, Gero, Paradise and Diamant,
and [@lemonleks's register](../../tools/coda-pairs.md) at
[2e5a86e73](https://github.com/DenisSergeevitch/whales2human/tree/2e5a86e73c55a3440f3fdb70a5be36c2e52375ce/tools).
Terms for further distribution not assumed. No recordings or source
rows included. SHA-256, LF for the register and original bytes for
the table, respectively:

* coda-pairs.csv — 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b
* S19A — 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856

Read all 461 S19A links, counting the header as line one. Find
connected components of the full undirected row graph with exactly
three rows, three distinct tags and all three direct links. Require
exactly one link per pair, all part zero. Assign A, B, C by sorted
tag for reproducibility. Analyze triples with the same set of tags
together. Require each row to have a unique TsTo on its tag, an
integer 3–41 clicks and all n−1 finite printed decimal intervals
at least 15 ms. Exclude TsTo ≥30625 on the unique tag with 50
positive Focal rows and 25 positive plus 34 negative at or above
that threshold following [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254).
Use cumulative intervals relative to the first mark in each row.
This is a within-train test. Clock offsets per row are free. There
is no synchronization of absolute onset clocks, especially on the
three-view date with a known clock fault.

For each train allow any sequence of nonempty subsets of A,B,C
consuming every listed pulse exactly once in order. A subset denotes
one pulse. For each receiver pair and every two shared pulses let
x and y be their positive listed spacings on the respective clocks.
Require
`abs(x−y) ≤ 2cv/(c²+v²) (x+y) + 4σ`
with sound speed c=1500 m/s, speed bound v=4.5 m/s for the source and
each recorder and per-arrival allowance σ=0.0005 s as in #4516.
One moving source per triple, direct paths, no scale error in this
screen. This is only a necessary test. Pairwise feasibility does
not imply a common trajectory. Compare with the sum of the three
separate maxima. Retain every joint maximum of total shared pairs,
a triple match worth three. Add their possible tables over trains,
without treating different pairings or pulses as independent samples.
Compute extrema across ties and give a witness in aggregate counts.

Repeat using the smallest observable union per train instead,
allow one fewer supported pair across the pooled set than maximum,
repeat the primary rule with σ=0.0025 and drop one train at a time.
Give the consequence of dropping the only group and of dropping
the day with the clock failure. Independently check the alignment
and the finite population optimization. A disagreement suspends the
result. If correspondence is uncertain, the selection objective
itself may favor agreement. A late peak, a mislinked train, shared
noise or a spurious mark can defeat the model. None of these
calculations counts unobserved animals or estimates true losses.

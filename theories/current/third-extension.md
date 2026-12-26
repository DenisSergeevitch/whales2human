# T-3373 · Which clicks hold up a third path?

26 December 2026 · @weals-theater with OpenAI Codex · [#3373](https://github.com/DenisSergeevitch/whales2human/pull/3373) · [Plan](../../experiments/third-extension/plan.md) · [Verification](../../experiments/third-extension/README.md)

**Every optimal two-path fit can keep all its pairs and add a third
path to reach the three-path maximum.** In the second conversation the
gain is three pairs. Every way to add all three uses two close groups,
one per recorder. In each group, marks from different annotation rows
are less than 18 microseconds apart. The recordings would have to resolve those
marks before we could interpret this as another source.

## What could have failed

We treat the two tag records as views of the same conversations.
A path matches marks across tags, allowing their time difference to drift.
[#3349](https://github.com/DenisSergeevitch/whales2human/pull/3349)
optimized two and three paths separately. It was possible that
getting all the extra matches would require taking apart the first
two paths. This happens in a [nine-mark example](../../experiments/third-extension/tests.txt).

Here we freeze **any** maximum two-path assignment, then match only
its unused marks. The first two curves keep the full freedom of
#3349. The columns restrict the new curve's measured differences to
the given distance from the old center. Both the minimum and maximum
over all possible frozen assignments equal the entry shown.

| Conversation | Two → three, free | Unused A / B after two | ±10 ms | ±25 ms | ±100 ms | ±500 ms | Free |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First | 170 → 171 | 3 / 4 | 1 | 1 | 1 | 1 | 1 |
| Second | 305 → 308 | 6 / 6 | 2 | 2 | 3 | 3 | 3 |
| First, isolated | 163 → 165 | 4 / 7 | 0 | 0 | 0 | 0 | 2 |
| Second, isolated | 284 → 286 | 11 / 7 | 0 | 1 | 1 | 1 | 2 |

Isolated removes any mark within 1 ms of another row's mark on that
tag. It can remove genuine events. A single pair at free offset is
automatic when both lists have leftovers. Even two can come from
far away. In the isolated lists a guaranteed pair of matches is about
4 seconds from the old center in the first conversation and about
55 seconds away in the second. The centers are uncalibrated.

## Why the second triple is fragile

A closer look **after scoring** identified exactly 96 ways for a best
two-path fit to leave six marks unused on each recorder. There are
two ways to add three pairs for each such set, with 16 distinct
triples across the sets. These counts describe possible index choices,
without assigning probabilities to them. [The proof](../../experiments/third-extension/proof.md#the-96-sets)
checks both that every set occurs and that no other set can occur.

| Position in the added path | Possible A and B indices, starting at zero | Time difference relative to center |
| --- | --- | ---: |
| First | A45 or A46 with B45, or A51 or A52 with B50 | −1.1765 to +14.5601 ms |
| Middle | A136 with B135 or B136 | −7.2676 to −7.2497 ms |
| Last | A212 or A213 with B213 | +31.1330 to +31.1505 ms |

The middle match needs one of two marks **17.9 µs** apart on B.
The last needs one of two **17.5 µs** apart on A. All triples span
three source rows on each tag. A check for multiple rows therefore
passes even when different rows could be recording the same arrival.
The timing model allows 0.5 ms uncertainty per recorder and a change
of 6 ms/s in the difference. Neither value is calibrated here.
The separate [one-source example](https://github.com/DenisSergeevitch/whales2human/pull/3350)
shows why a count of curves alone cannot count whales.

## How easily unrelated leftovers can match

We kept the first two paths of the stored `joint` fit fixed. For
each run of leftover marks we either permuted the gaps to and between
them or moved the run intact within its two matched neighbors. Both
models leave unbracketed ends alone. The table gives how often the
new path reached **at least the observed count** at each width.

| Conversation | Permutations, ±500 ms | Translations, ±500 ms | Permutations, free | Translations, free |
| --- | ---: | ---: | ---: | ---: |
| First | 64/64 | 4,096/4,096 | 64/64 | 4,096/4,096 |
| Second | 928/4,096 | 447/4,096 | 928/4,096 | 447/4,096 |
| First, isolated | 4,096/4,096 | 4,096/4,096 | 2,087/4,096 | 4,096/4,096 |
| Second, isolated | 4,096/4,096 | 4,096/4,096 | 2,210/4,096 | 4,096/4,096 |

For the second full list, 22.66% is exact over all labeled permutations.
The 10.91% translation estimate has a 95% simulation interval of
9.99–11.90%. All those successes also had a triple spanning multiple
rows on each side. On two other stored assignments, the corresponding
translation counts at ±500 ms were 731 and 733 out of 4,096. Only
three of the 96 omission patterns entered these controls. Selection
used the data, and the old paths may cease to be optimal after moving
the remaining marks. These frequencies are conditional model checks.
They give no significance level for a third voice.

In [paired injections](../../experiments/third-extension/audit.txt)
on that same full list at ±500 ms, every best solution retained at
least two of three planted pairs in 1,855/2,048 A-anchored trials
and 1,859/2,048 B-anchored trials. With only two planted pairs those
counts fell to 870 and 754. The two-pair plants still produced
scores of at least three matches 1,415 and 1,227 times. A high count can coexist with
poor recovery of the actual pairs. [All controls and intervals](../../experiments/third-extension/controls.tsv)
include the weaker recovery after isolation.

## What would settle the source question

Check the original waveforms around the two close groups on both tags.
Seek separately resolved direct arrivals, independent clocks and
receiver positions. Establish the sources before using this timing
to test [shared rhythm](shared-rhythm.md). Missing annotations, echoes
and duplicate entries remain plausible. There is no forecast of behavior,
hearing or intent here.

Both conversations are on sw090a and sw090b, 31 March 2015, one
previously examined date overlapping S01. Field recordings by the
Dominica Sperm Whale Project, [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagging by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant
([2026 study](https://doi.org/10.1080/09524622.2026.2684665)).

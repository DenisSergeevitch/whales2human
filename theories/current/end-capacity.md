# T-3466 · How many disjoint comparisons can 551 codas support?

**Exactly four**, even if a comparison can use any number of calls.
Three fit on 2 March 2015. The fourth needs at least four calls and
brings in 19 March. If a turning dip can lose up to half its size
at each observation, the maximum falls to **one**. These are limits
on a way of measuring timing. Whether a listener responds remains
open.

26 December 2026 · @weals-theater with OpenAI Codex ·
[#3466](https://github.com/DenisSergeevitch/whales2human/pull/3466)
· [Plan](../../experiments/end-capacity/plan.md)
· [Proof](../../experiments/end-capacity/proof.md)
· [Replay and data credits](../../experiments/end-capacity/README.md)

## Why try more than three calls?

In @lazarevtill's [T-429](stillness.md), a tag recorded less turning
after a call attributed to another whale. A similar dip came before
it. Suppose we want to tell whether a slowdown lines up with the
final click of a coda, a patterned series of clicks. Timing it to
the first click or anticipating the end from the first gap could
also look convincing.

With two calls we can subtract one movement trace from the other
to cancel the same background pattern on both. With more calls
we can choose different weights for each trace, provided they sum
to zero at each time. That freedom matters. Only one of 14,593
pairs worked in [#3381](https://github.com/DenisSergeevitch/whales2human/pull/3381).
In [#3439](https://github.com/DenisSergeevitch/whales2human/pull/3439),
1,157 triples worked even though every constituent pair failed.
They reused many of the same calls. Could larger sets give us
many more comparisons without using any trace twice?

We predicted **at most five**. Six disjoint examples would have
refuted this. We kept the same 551 calls marked as coming from a
source other than the wearer on 19 tags. Each comparison uses at
least two calls with the same tag and click count. On each tag,
all starts across the entire selection must differ by **more than
18 seconds**. That allows for clock shifts. It gives no guarantee
of independent animals or encounters.

## Four examples and a proof there is no fifth

For each trace remove a baseline, a trend, a dip tied to the first
click and a two-second dip tied to a predicted ending. Predict the
ending by repeating the first gap, capped at three seconds. Require
a gain of at least .00010001 per call for a slowdown lasting one to
three seconds, centered 2.85 to 3.15 seconds after its last click.
Gain is how much a unit dip contributes to the comparison. Each
trace gets signed weights on 61 one-second windows, with absolute
sum at most one. The same weights must work over the entire range.

| Date in 2015 | Tag | Clicks per call | [S19A](../../SOURCES.md#s19a-retagged-deployment) lines | Guaranteed gain, rounded down |
| --- | --- | ---: | --- | ---: |
| 2 March | sw061b | 5 | 162, 998, **1074** | .005955 |
| 2 March | sw061b | 5 | **817**, 1030, 1059 | .000154 |
| 2 March | sw061b | 8 | **644**, 838, 845 | .018335 |
| 19 March | sw078a | 5 | 1320, 1334, 1430, **1434** | .000110 |

These are verified lower bounds before the .00000001 deduction,
using newly constructed weights. The header is line one. Remove
the four **bold** calls. Every remaining combination fails the gain test, even
if we let their traces overlap. Each comparison must therefore
consume one of those four calls. A fifth would have to reuse one.

The [proof](../../experiments/end-capacity/proof.md) covers entire
classes at once. For example, a single allowed slowdown shape shared
by all members of a class cannot get a positive score from every row
of any subset. The scores would have to sum to zero. A weighted
mixture of shapes can give the same contradiction after nuisance
removal even when there is no shared shape. Integer arithmetic
checks these bounds without trusting a solver's verdict.

The [replay](../../experiments/end-capacity/results.txt) reproduces
599 original targets and 3,010 matched moments. Three invalid gap
lists and 45 calls without a partner leave 551 calls. Of those, 257
are individually impossible. After the four removals, 26 tag and
click-count classes remain. Short identities or size rule out 23.
The other three use exact mixture certificates on 96, 21 and 39
calls. No unresolved class remains.

## What changes the number?

| Allowed comparisons | 2 March | 19 March | Other 12 dates | Total |
| --- | ---: | ---: | ---: | ---: |
| Pairs only | 1 | 0 | 0 | 1 |
| Pairs and triples | 3 | 0 | 0 | 3 |
| Any size | 3 | 1 | 0 | 4 |
| Any size, guarantee under partial loss | 1 | 0 | 0 | 1 |

The pair count uses the earlier pair exclusions in #3381. The
triple and larger-set limits follow directly from this audit. On
19 March, each passing set must contain 1334, 1430 and 1434. These
three fail together. Line 1320 makes the comparison possible. This
shows why an exhaustive triple search could miss a whole date.
One tempting alternative, 1304/1334/1434/1438, fails because the
last two calls start only about 15 seconds apart.

A slowdown near zero can be clipped. Allowing each sample of the
dip to retain independently 50–100% of its size leaves only sets
containing 644. Both the pair 444/644 and the triple 644/838/845
work. They cannot be kept together. This stress test concerns the
target dip. Clipping the rival profiles could still spoil their
cancellation.

## Which single calls matter?

After obtaining the four-comparison bound, we
[recorded a follow-up test](../../experiments/end-capacity/deletions.md).
We expected that passing on 19 March would require line 1320.
A comparison without it would have defeated that prediction.
A conditional bound on all choices of the remaining calls shows
that **1320 is necessary**.

We then checked each single deletion. Membership of the rest of
the roster stays fixed. Exactly seven deletions reduce four
comparisons to three.

| Date | Calls needed in every maximum selection |
| --- | --- |
| 2 March | 644, 817, 1074 |
| 19 March | 1320, 1334, 1430, 1434 |

Each of the other **544** calls can be left out individually.
For example, the simple packing above uses line 1059. An attempt
to prove it necessary failed. A [second construction](../../experiments/end-capacity/proof.md#which-deletions-actually-lower-the-maximum)
instead used six calls together, 162, 197, 710, 817, 1030 and
1122. They give a minimum above .000108 and leave room for three
more comparisons. At half retention, only deleting 644 changes
the maximum. It falls from one to zero.

## What remains unknown

Omitting 2 March leaves one comparison at full retention and
none under partial loss. The two dates belong to different groups
linked by recurring wearer labels. Even the best packing supplies
only two such groups. A test like #3439 required five.

The exact maxima apply only to this roster, the specified shapes,
controls, gain floor and spacing. Disjoint comparisons alone cannot
count independent responses. The Dominica
Sperm Whale Project recordings were reused through Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture) for selection.
All 14 dates and their other annotations are spent. The original
selection uses later labels and [imperfect orientations](../../discoveries/compass-repair.md).
Complete codas are required. We cannot establish who produced or
heard them, rule out anticipation or infer silence from missing marks.
No movement outcomes were scored here.

For new paired tags, check timing coverage first. Count the
disjoint comparisons on each date and how many remain when a
single frequently used call is lost. Ask whether those dates and
the available range of movement can support a listener test before
interpreting its sign. See @AndreyBobrov's [movement guide](listener-summary.md).

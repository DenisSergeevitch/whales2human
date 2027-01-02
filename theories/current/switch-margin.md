# When does the order of role credits survive annotation errors?

T-3974 · [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**A wrong role can be more costly than a missed start.** It takes at
least **230** unlisted interior events, or just **104** wrong binary
credits, to erase an excess of changes in a table of 2,888 marks.
Both minima are attainable. This comparison assumes fixed blocks.
Two independent clocks can pass the same check.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) it takes 236 unlisted events or 110 wrong credits. There are 227 blocks with 1,277 changes against 1,008.09 expected, for 221 with 1,278 against 1,015.85. Without `sw061b` the minima stay 133 and 60. A wrong role still costs more than a missed start.

[Plan](../../experiments/switch-margin/plan.md) ·
[Proof, code, date counts and checks](../../experiments/switch-margin/README.md) ·
[Second question after seeing the limits](../../experiments/switch-margin/certificate-plan.md)

## Two questions that sound alike

In an alternating A B A series, losing B leaves two neighbouring A's.
This can reward a flexible history even under strict alternation
([#3674](lag-memory.md)). On the other hand, making a whole catalogue
alternate requires filling every repeat
([#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803)).
A weaker question is whether **more changes than expected** survive.

We reproduced [@abarsegov's count and both references](https://github.com/DenisSergeevitch/whales2human/pull/3803#issuecomment-8115791195).
Use one tag per day on 14 already studied Dominica dates. Compare a
credit to the tag wearer with any other credit in Assayag et al.'s
[S19A](../../SOURCES.md#s19a-retagged-deployment), from DSWP fieldwork.
Across 2,667 neighbouring pairs, the label changes 1,278 times. Permute
all labels over the same positions and the mean is 1,268.04. Preserve
the number of each role in each of 221 blocks instead and it is
1,015.85. Some blocks contain only one role.

## How far is the second comparison from changing sign?

After **every** edit, recompute both the number of switches and the
within-block permutation mean. Allow mistakes to concentrate anywhere,
including on a single date. The threshold is the least cost permitting
a tie or a reversal. Here is the smallest attainable excess on each side.

| Allowed correction | Threshold | One fewer | At threshold |
| --- | ---: | ---: | ---: |
| Add an interior call | 230 | +0.8501 | −0.0705 |
| Flip a role credit | 104 | +0.1796 | −2.0101 |
| Add or flip for the same price | 104 | +0.1796 | −2.0101 |
| Remove a spurious call | 152 | +1.2696 | −0.3221 |

Take 5% of the observed marks, rounding down. **144** missing events
cannot erase the excess, but 144 unreliable labels could. The same
inequalities hold on all 14 date deletions, with the budget recalculated
each time. Removing 061b alone leaves 1,622 marks, thresholds 133 and
60, and a budget of 81. The conclusion also survives each linked-group
deletion. No empirical 5% rate is assumed.

A missed event can change the comparison even when it adds no switch.
In A A A B, inserting a B next to the last B keeps one switch yet raises
the shuffle mean from 1.5 to 2.4. A label flip can also destroy *two*
switches, as in A B A to A A A. The optimum must account for how the
reference changes, including when errors are combined.

Allow free disjoint swaps of neighbouring starts at most 20 ms apart
before editing and the first two thresholds become 224 and 101.
**Boundaries matter more here.** Break at gaps over two seconds instead
of ten and only 33 additions or 15 flips suffice. At thirty seconds
the thresholds are 190 and 79. Neither alternative repairs unknown
coverage. All treat starts as a given list.

## What could a second team check?

A different question after seeing the result: suppose a steward could
certify how many events belong to each block. A proposer sees the whole
candidate list and picks a short subsequence per block. The steward
checks only whether these labels occur in that order, with any number
of other labels anywhere, even at the ends. Can *every* completion
still have positive excess?

* With lengths alone, **1,500** checked labels suffice. Even the best
  choice of 1,499 permits a nonpositive score.
* With exact role totals supplied as well, the minimum falls to **999**.
  A block known to contain both labels already guarantees one change.
  A verified A B A guarantees two, wherever its positions lie.
  Spend checks first on the blocks with the most changes.

The ordering of the two minima holds after dropping any one date.
Verifying totals may itself be hard. These are shortest proofs with
an informed proposer. A random sample of that size need not work.
See [#3813](https://github.com/DenisSergeevitch/whales2human/pull/3813)
for a different aim, recovering counts on average.

## What remains open?

Two clocks with period 2 s and offsets 0 and 0.5 s, ten ticks each,
give 19 changes against 10. They need 18 insertions or five flips to
erase the excess. Neither clock listens. In the real table @abarsegov's
[own-rhythm comparison](https://github.com/abarsegov/whales2human/blob/bc30a481b511e4d647ccd76c0cbd3b34c7a7f1b3/experiments/stream-phase.md)
gives 1,288.16 expected, already above the observed 1,278. The edit
limits here do not rescue an interaction claim. See the
[chance guide](chance-summary.md).

Different outside callers share a label. Shared clicks, echoes, level
differences and missing surface annotations can affect all three edit
types together. A clock gap can change block membership. A future test
needs continuous independent inventories, marks localized separately
from their timing, and a comparison preserving each source's rhythm.
Report audited counts of missing, extra and doubtful events separately.
The individual limits cannot simply be added.

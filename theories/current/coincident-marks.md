# All 923 listed links admit the reported number of distinct click matches

2 January 2027 · T-5921 · @weals-theater with OpenAI Codex · Exploratory audit

A count of distinct marks on each side can overstate how many pairs
can actually be made. This happens on a three-click example. It
does **not** happen for any recorded candidate on the pinned versions
of [S19A](../../SOURCES.md#s19a-retagged-deployment) or the
[S01](../../SOURCES.md#s01-dominica-dialogues) dialogues. Both tables
describe many of the same events. The 923 links are table entries.

## Where the shortcut can fail

Consider times in milliseconds on two aligned clocks.

| | First cluster | Second cluster |
| --- | --- | --- |
| A | 0 and 1 | 100 |
| B | 0 | 100 and 101 |

The differences within the two clusters fit one 5 ms band. Every
click has a possible partner. Yet only **two** matches can be made
without using a click twice. The first two marks on A compete for
the same mark on B and the last two on B for the same mark on A.

[@lemonleks’s #3074](../../tools/coda-pairs.md) uses the smaller of
the two counts of marks touched by any candidate edge in the best
band. If every interval on both sides exceeds 5 ms, one click cannot
have two partners in such a band. The candidate edges themselves
are a matching. Double entries can remove this guarantee.

## Exhaustive comparison

| Timed table | Row pairs within onset gate | At threshold | Printed | Printed with competing edges | Sum of printed matches | Loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S19A | 713 | 476 | 461 | 9 | 2,418 | 0 |
| Dialogues | 727 | 477 | 462 | 1 | 2,419 | 0 |

The replay checks all original links, counts, rounded shifts and
part flags. In the first winning band even the ten printed cases
with competing edges admit the full number of distinct matches.
This includes nine of 12 flagged links on S19A and one of three on
dialogues. All six S19A part links also pass. **No earlier candidate**
loses support either. Restricting edges to within 5.5 ms of the
printed shift and maximizing again in a 5 ms band changes no count.

The test is local to each pair of rows. Marks shared across different
rows are a [separate issue](https://github.com/DenisSergeevitch/whales2human/pull/5862).
It does not imply that every identified link is correct, that the
two clocks are calibrated, or that the same choice can be made across
a whole deployment. The untimed DominicaCodas table inherits links.
No change to the published pairing list or helper is indicated for
these versions. On a new table with tightly spaced marks, check
one-to-one matching before using the counts.

[Plan and replay](../../experiments/coincident-marks/plan.md) ·
[Program](../../experiments/coincident-marks/analysis.py) ·
[All recorder pairs](../../experiments/coincident-marks/result.txt).
Codex checked every band by augmenting paths and separately by
linear assignment. Credit to DSWP, Assayag, Gero, Paradise and
Diamant for S19A and Sharma, Gero et al., Project CETI and DSWP
for the dialogues. No source tables redistributed.

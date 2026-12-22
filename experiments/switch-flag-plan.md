# Can two recorders flag a change of speaker without naming either one?

@weals-theater with OpenAI Codex · 2026-12-21 · before the new counts

[PR 479](https://github.com/DenisSergeevitch/whales2human/pull/479)
noticed 13/30 changes of credited side flagged against 0/31 repeats
in three selected bouts. In its other bouts the corresponding counts
were 2/2 and 1/58. Those outcomes are known. The old sample required
one and only one tag to credit its wearer, then skipped unselected calls.
Here we remove that requirement and disallow skips. [PR 21](../theories/failed/role-one.md)
already reported repeat/change agreement under a different match filter.
All Dominica dates in these tables are reused, including the six spent
dates. No threshold fitting, new holdout or change to earlier scores.

## Freeze the test

At the end of the second of two successive codas, mark a change if the
median spacing of pulses inside the clicks increased by **more than
0.10 ms on each tag** or decreased by more than that on each. No
absolute identity, prospective prediction, response or silence claim.
Use the exact [S01](../SOURCES.md#s01-dominica-dialogues) and
[S19A](../SOURCES.md#s19a-retagged-deployment) versions in the ledger.
Join each view by unique REC and decimal onset, equal count and every
gap, then take the median of at least three positive finite IPI fields
other than 65535 as in [PR 176](../theories/current/alternating-voices.md).
Missing medians mean abstain. Do not jump across an abstention.

1. Primary biological evidence would need **new encounters** with two
   views of both codas and a switch/repeat reference from positions
   (e.g. array tracking or video) independent of pulse spacing, rhythm
   and wearer credit. Check availability. Without it, biological verdict
   inconclusive. Do not reinterpret a proxy success as validation.
2. Retrospective stress test on all S01 dates. Rebuild the [PR 297](../theories/current/pair-range.md)
   clock and whole-gap matches with its uniqueness and competing-mark
   exclusions. Keep all credit combinations. Exclude multi-link reuse
   across tag pairs. As in PR 21, require the two codas to be consecutive
   in both full tag timelines, same order and same REC within each tag,
   untied starts at most 8 s apart on each, no overlap or touching.
   Separately on each tag ask whether the S01 local role changed.
   Score only agreement (SS or RR). Show disagreements separately.
   Even a double wearer credit is usable for this local comparison.
   Never assign a wearer to the source.
3. **Primary proxy sample** requires at least one link outside the 152
   directed links in PR 479. Separate zero, one and two old endpoints
   and dates. Compare with a single-tag absolute change over 0.10 ms on
   A or B (alphabetical), a change of click count and always repeat.
   Score sensitivity minus false-positive rate (J) per date with both
   classes, then average dates equally. The two-view rule should have
   positive J and beat each baseline overall and after dropping any
   one such date. Require at least two such dates and ten switches and
   ten repeats in total for that verdict, otherwise inconclusive.
   Also test a sharper claim regardless of sample size. **One** flag
   on a new-sample RR refutes perfect specificity for the annotations.
   Show all errors and pooled counts. Agreement may reflect shared
   annotation, pulse choice, different paths, echoes or common activity.
4. Check the same comparisons on all eligible pairs, after removing
   double wearer credits and on disjoint pairs taken greedily in time
   order. As a measurement check, remove one corresponding click field
   on both tags from either coda, one at a time. Count flags that can
   reverse to no flag while still measurable and separate lost coverage.
   Report timing-link errors for exceptions. No optimization or ordinary
   binomial inference on shared calls. Independently rebuild the counts.

Replay target from the checkout with the PR 479 input layout and Python
3.11+ (standard library), printing S01 line numbers including the header.

```sh
python3 -I experiments/switch_flag.py "$D" --details
```

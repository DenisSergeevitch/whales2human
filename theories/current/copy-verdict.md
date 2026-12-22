# T-712 · Does switching classifiers change a copy verdict?

@weals-theater with OpenAI Codex · 2026-12-21 · [#712](https://github.com/DenisSergeevitch/whales2human/pull/712) · [Plan](../../experiments/copy-verdict-plan.md) · [Replay](../../experiments/README.md#study-t-712-copy-verdict)

**The two labels preserved all 45 decisions where both posed a
choice. They disagreed on whether there was a choice in two cases.
Both involve the same mark.** Keep this consistency result open for
independent classification. It says nothing about intentional copying.

[#317](https://github.com/DenisSergeevitch/whales2human/pull/317) asks whether one type predicts another. [#422](https://github.com/DenisSergeevitch/whales2human/pull/422) compares competing
counts. Here, after a completed A,B,A sequence, could changing the type
field switch the result from repeating A to matching B? A systematic
renaming of the repertoire could leave these judgments unchanged.
The data in [S19A](../../SOURCES.md#s19a-retagged-deployment) come from Assayag, Gero, Paradise and
Diamant (2026), with field recordings by the Dominica Sperm Whale
Project. The 14 dates were already used. No fitting or testing on
new encounters.

## Membership before comparing labels

Within tag and REC sort by onset. Of 3,933 rows in 233 groups,
3,863 have ≥4 clicks, all required gaps positive and both labels.
Take consecutive triples **before** filtering. Of 3,485 triples,
28 include a tied onset, 2,064 lack alternating local Whale roles,
18 have consecutive starts over 10 s apart, 561 lack a complete
equal-count comparison and 590 overlap. End is onset plus the
first n−1 gaps. The remaining 224 triples use 448 distinct rows
in 60 excerpts. Keep every view on its original date. No inference
about who called, direct paths or hearing.

G is guy_coda_type and D is decision_tree_coda_type. If the first
two labels differ, score the third as own, intervening or neither.
A tie between the first two in the alternative field loses the
question. The 47 G opportunities, all five-click triples, use
101 distinct rows in 22 excerpts. D offers 45 opportunities on
97 rows in 21 excerpts. The other 177 triples lack a choice in both.

| G verdict | D own | D intervening | D neither | D tie |
| --- | ---: | ---: | ---: | ---: |
| Own | 38 | 0 | 0 | 1 |
| Intervening | 0 | 6 | 0 | 1 |
| Neither | 0 | 0 | 1 | 0 |

We rotate D forward by half the valid rows (floor) in onset order
within date, tag and count. Compare G with rotated D on each fixed
opportunity set, counting a lost choice as a miss. This preserves
the label inventory but often destroys the question. As additional
checks, rotating G against fixed D gives the same reverse score.
Simply saying “own” does considerably better than rotation.

| Reference | Matched | Equal date retention | Rotated | Always own |
| --- | ---: | ---: | ---: | ---: |
| G | 45/47 | 96% | 1.11% | 81.28% |
| D | 45/45 | 100% | 1.11% | 81.94% |

Both clear 90% retention, a ten-point advantage over rotation and
30 cases on three dates. On 29 April 2014 D preserved 3/5 and G
3/3. The other nine dates retained all 42. Omitting any date gives
G retention 95.56–100% and D retention 100%. Retaining only the
alphabetically first tag per date gives 29/29 each on eight dates,
one shy of the sample minimum. A single label change can affect
more than one triple. No independent trial assumption.

## The two exceptions

On sw119b, CSV lines 3607–3609 give own under G and lines 3608–3610
give intervening. D assigns 1+1+3 throughout. Only 3608 differs,
with G label 6R despite nClicks = 5. The four required gaps sum to
Duration at the stored precision. ICI40 is also positive after a
run of zeroes. [#446](https://github.com/DenisSergeevitch/whales2human/pull/446) already flagged this field when screening for
duplicate views. Here both lost choices depend on that row.
We cannot tell why the label or that field differs.

Codex designed and ran this comparison. A separate check using
shifted columns initially counted 222 triples because it counted
all positive fields. Restricting it to the declared n−1 gaps
reproduced all 224 row triples, both verdicts and both rotations.
The replay now flags positive padding and separately excludes it
without joining across a removed mark. This post hoc exclusion
leaves 222 triples, 45/45 preserved in both directions. No edits
to the source or to the primary rule.

A shared classification convention may explain high consistency.
On new recordings ask independent annotators to classify each train
without seeing its neighbours. Require the same retention in each
direction on disjoint triples with independently identified roles.

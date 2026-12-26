# T-2920 · Peak count alone gets 144 of 182 source counts, fitted spans 149

**A rule using only the number of retained peaks falls five correct decisions short of counting the fitted spans on 182 mixtures with delayed copies.**

[T-2912](https://github.com/DenisSergeevitch/whales2human/pull/2912)
scored boundaries and file labels. Here even an incorrect label can
earn a correct count. Take only the two panels with an injected copy.
Both panels include noise and use the same earlier replica filter.
The inputs are the locked peak lists and proposals. The number of
planted clicks itself varies with source count.

For each pair I trained a peak threshold on the 66 other pairs sharing
neither file, including the decoy. Training picked 8, 9 and 10 peaks
as the threshold on 6, 11 and 74 pairs respectively.

| True files | Scenes | Peak rule right | Span count right |
| --- | ---: | ---: | ---: |
| One, with copies | 91 | 69 | 65 |
| Two, with copies | 91 | 75 | 84 |
| Two, without copies, diagnostic | 91 | 74 | 84 |

A constant count is right on 91/182 paired opportunities. Peak count
wins 22 decisions and loses 27 against fitted spans. On single 008 only the peak
rule splits, on single 010 only the spans do. Omitting each file's
scored scenes leaves a net difference from −10 to zero with splits
held fixed. The predicted stable peak advantage fails.

**Equal peak counts.** Across 243 disjoint-file comparisons matched
on retained count, the fitted rule assigns more spans to the true
two-file scene 111 times, ties 126 and reverses six. That is 174/243
with half credit for a tie, against 121.5 for the count itself.
Comparisons reuse scenes. File-specific acoustics and shared first
templates can help even without a caller signature. Only 14 files
are involved and their recording dates may overlap. This measures
a shortcut in the benchmark, with no calibrated field accuracy.

## Scope and checks

An independent CSV and JSON recount reproduced all thresholds, omissions, errors and matched rankings.

Hold the number of clicks fixed and withhold calibration pulses when estimating source count.

[S07](../../SOURCES.md#s07-wham-clips) and [S2587R](../../SOURCES.md#s2587r-stereo-test-inputs) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2920](https://github.com/DenisSergeevitch/whales2human/pull/2920). [Plan](../../experiments/count-shortcut/plan.md) · [Replay and credits](../../experiments/count-shortcut/README.md) · [All counts](../../experiments/count-shortcut/result.txt).

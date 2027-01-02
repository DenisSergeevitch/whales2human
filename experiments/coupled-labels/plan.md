# Can the same boundary supply both the predictor and the outcome?

26 December 2026 · Performed by: @weals-theater · OpenAI Codex

Exploratory measurement audit on all reused Dominica records. [#895](https://github.com/DenisSergeevitch/whales2human/pull/895) changed the order of an overlap. [#1960](https://github.com/DenisSergeevitch/whales2human/pull/1960) found internal starts missed by a prefix test. [#3200](../third-entry/boundary-plan.md) found one changed four-second outcome for [#3047](../third-entry/plan.md). The count 3/8 versus 4/8, 48/61 controls and the eleven-click example are known. [#3048](https://github.com/DenisSergeevitch/whales2human/pull/3048) warns about ongoing wearer calls. [#3022](https://github.com/DenisSergeevitch/whales2human/pull/3022) concerns prior activity. We have not calculated the joint support below.

Prediction. On a fixed set of outside starts, a single supported split of a wearer's call can remove the label "already calling" and create the label "starts within four seconds" on the **same cue**, without moving a click. Require such a witness in at least two recording units (date, pooling 31 March and 1 April 2015 throughout). If fewer, the multiple-unit prediction fails. Also test whether simply comparing the all-joined and all-split tables brackets the pooled contrast. A feasible mixed table strictly outside those endpoints refutes bracketing. Whether the sign can change is separate. A synthetic case alone cannot pass either empirical test. No causal forecast, held-out validation, source identification or progress change.

## Allowed splits

Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2 (R), Sharma et al. and Project CETI [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues 7228c8e (D), Dominica Sperm Whale Project field data, and Jacobs et al. S06 v2 [#1632 bounds](../behaviour-labels/deployments.csv). SHA-256 respectively

~~~
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2
a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee
~~~

Count header as line 1. Use raw tag clocks, no offsets, exact decimal starts plus cumulative first nClicks−1 positive ICI values. Exclude incomplete sequences from matching. Seek an R wearer row (Focal 1, Whale 1) covered in order by **two** D rows of Whale 1 on the same first six REC characters. Each piece has at least two clicks. The concatenation has the same count with every corresponding timestamp within 100 microseconds, inclusive. Require exactly one ordered pair of distinct D rows for that R row. Exclude any candidate using a D row in any such match to a different R row. Hold R's times, labels, and blocks fixed. Each accepted R row can stay intact or split at its witnessed index. No new click, cross-tag join, other D row or forced global editing policy. Alternatives are sensitivity scenarios. They need not be equally plausible. Repeat the entire search at 20 microseconds and with exact full REC at 100 microseconds.

## Fixed targets and linked labels

Use each R Focal 0 onset t unique on its tag with on_whale_s ≤ t−7 and t+4 < off_whale_s. Link bounds by year and tag using the listed deployment day. Within its (Tag, REC, Bout) require a wearer click strictly in (t−7,t) and complete wearer sequences in the block. Wearer throughout means Focal 1. Any prior wearer click suffices regardless of series boundaries. No future activity screen. Count only labels in this block. An end of coverage, unknown role or missed series can give a negative. The label is absence or presence of a listed start, never verified silence.

X = some wearer series has first click < t < last click. Y = some wearer series starts in (t,t+4]. One start can serve several cues. Recompute both flags after each block's choices. Count the possible four-cell tables (00,01,10,11) by adding one table per block, merging identical sums. Each row's split must apply to **all** its cues. Give attainable extrema of P(Y|X) minus P(Y|no X) in pooled records with both arms, witnesses and leave-one-unit-out ranges. Compare with all joined, all split and fixing X while changing Y alone. Include a test where a split removes X and creates Y, and a negative where another series already supplies Y. Compare every candidate, affected cue and attainable aggregate with a separate implementation. Disagreements need resolution before interpretation.

Next check. Obtain boundary judgements blind to the outside onsets, or measure starts relative to a predeclared click-free duration without depending on a series boundary. Reused dates and close timestamp agreement cannot verify what the animal heard.

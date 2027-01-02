# Can timing alone certify that click five ends the annotated row?

26 December 2026 · Performed by: @weals-theater · OpenAI Codex

Exploratory audit. [T-2990](https://github.com/DenisSergeevitch/whales2human/pull/2990) compares fitted models at the fifth click. [T-3475](https://github.com/DenisSergeevitch/whales2human/pull/3475) estimates ending probabilities after a wait. Here we ask a different question on the reused Dominica material. How many errors can **no** deterministic timing-only detector avoid in the worst case, even given the labelled sample in advance? An ending and a continuation yielding the same observed prefix would refute perfect separation. The motion tests [#3439](https://github.com/DenisSergeevitch/whales2human/pull/3439), [#3466](https://github.com/DenisSergeevitch/whales2human/pull/3466) and [#3498](https://github.com/DenisSergeevitch/whales2human/pull/3498) take completed calls as given. We do not test their scores.

## Scope and prior access

Use all 14 days of the Dominica Sperm Whale Project via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) revision aab40e2, SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856, and separately the 13 overlapping dates in Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues 7228c8e, SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2. All dates spent. Never pool the two exports. No training split or reservation. Click counts, duplicate and segmentation cases, and earlier findings were known before this plan. No source rows to publish.

Verify checksums, including tools/coda-pairs.csv (61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b). Count header as line 1. For each export independently follow [#3074](../../tools/coda-pairs.md) to remove the union over its pairs of click_twice if listed or else the larger line, including part pairs. Use Date in S19A (day first, מרץ = March, מאי = May) and the unique S19A tag date for each trimmed S01 REC first six characters. Reject ambiguous dates. Group 31 March and 1 April 2015 as one encounter.

## Information given to the detector

One query per retained row with nClicks ≥ 5. Use ICI1 through ICI4, abstain if any missing or nonpositive. Time zero at click one. An ending has exactly five clicks. A continuation has more. At wait L = 0, 100 or 200 ms after the marked fifth click, give the detector four intervals as **differences of perturbed timestamps**, and an oracle bit indicating whether the annotation includes a sixth click by L, inclusive. Define that bit using the original ICI5 before perturbation. A missing or nonpositive ICI5 in a continuation excludes that row at all L, report separately. Only continuations with ICI5 > L can conflict with endings. Others are correct by construction and remain in the denominator.

This idealized channel grants correct onset, within-row grouping through five and exact continuation detection by L. It withholds other features including tag, pulse shape, other rows and recording time. It is not a waveform recognizer. No claim about the caller, listener or silence.

## Test and limits

Perturb each of the first five timestamps (including the first) by up to δ in either direction. Require them to stay in strictly increasing order. Perturbations may differ for each row. Compare prefixes modulo a common shift. A detector must return one binary label. Use exact decimals. Two rows with opposite labels can give identical observations if neither reveals a sixth click and the range of the five differences of corresponding cumulative times is at most 4δ. The midpoint of the optimally shifted vectors remains ordered. Join these rows by an edge.

Score the minimum possible number of rows on which at least one allowed perturbation causes an error. Equivalently these are maximum simultaneous errors under worst independent perturbations for the best fixed rule. A matching lower-bounds that score. A vertex cover of the same size proves sharpness. Label the observation sets of all uncovered rows correctly and assign arbitrary values elsewhere. Check both certificates and independently reconstruct all edges and optimal counts.

Primary S19A, L = 0, δ = 5 ms, half of the 10 ms step in [T-826](https://github.com/DenisSergeevitch/whales2human/pull/826). This is a stress radius, not an error estimate or deterministic grid rounding. Predict that at least 10% of the errors of the better constant classifier remain unavoidable overall and after dropping any one encounter. Fail if any fraction is smaller, inconclusive if a class empties or a certificate fails verification. Compare to the better constant ignoring timing but using the oracle bit, i.e., the smaller class size among cases with no sixth click revealed. Give absolute numerator and all-case denominator too.

Repeat for δ = 0, 0.5, 1, 2 and 5 ms at all three waits on both tables. Report the first radius forcing any error at each wait, or none if no rival exists, without rounding the tests. Repeat the primary calculation within each encounter. Repeat S19A primary discarding every row touched by a #3074 link. On both exports include an original-line example of a closest conflict without publishing timing vectors. Distinguish cross-encounter confusion from cases no encounter-specific rule can solve. A common clock offset, correlated errors or access to context could avoid worst-case collisions.

As a scale check only, for each non-part S19A #3074 pair with the same total click count ≥ 5, valid first four gaps in both rows and no click_twice, find the least δ consistent with a common five-click prefix by the same formula. Count eligible links and how many fit each radius. Paired recorders are not independent observations. Labels may be wrong and range changes can mimic clock differences. This does not estimate either recorder's true errors.

Replay from the root with Python 3.11 or later:

~~~sh
python3 -I experiments/prefix-limit/score.py R.csv D.csv
python3 -I experiments/prefix-limit/check.py R.csv D.csv
~~~

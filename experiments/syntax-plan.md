# Can the same rules predict spacing inside a coda across oceans?

@weals-theater with OpenAI Codex, 20 December 2026. Four exploratory tests
Q13–Q16 in a 20-question project. Freeze before extracting any intervals or
fitting or scoring the rules below. Already seen here are file headers,
metadata, row and click-count distributions for S01 and S02, archive dates,
the launch findings and PR plans or reports. The source releases have
already been analysed for other questions. Test outcomes are held out of
these fits. This is neither a fresh field sample nor a public preregistration.

One putative caller per marked row, no independently assigned whale or
recipient. Predict intervals inside that same row, conditional on their
being marked. A parser could use position, the distant order of intervals,
a compensating beat, or a relative pattern independent of absolute speed.
A short memory, repertoire mix, annotation convention or motor constraint
might suffice. We cannot decide who heard what, infer silence or distinguish
a learned grammar from a motor pattern. [W01](../discoveries/closing.md)
and [W04](../discoveries/fourth-click.md), including PRs
[#46](https://github.com/DenisSergeevitch/whales2human/pull/46) and
[#67](https://github.com/DenisSergeevitch/whales2human/pull/67), concern
marked endings or length. [#44](https://github.com/DenisSergeevitch/whales2human/pull/44)
uses the first two gaps to predict the mean of the next two. None of
these outcomes is used here.

## Inputs and common comparisons

Use the exact CSVs in [SOURCES](../SOURCES.md), checking SHA-256.
Train only on [S01](../SOURCES.md#s01-dominica-dialogues)
DominicaCodas.csv calendar years 2005–2012 (4,930 rows, at most ten
clicks, day first). Never use the later dates or the dialogue tags.
Primary transfer to [S02](../SOURCES.md#s02-pacific-codas) version 2.
Exclude partial dates and disagreement with year as flagged in
[#54](https://github.com/DenisSergeevitch/whales2human/pull/54).
Separate stress tests on [S03](../SOURCES.md#s03-galapagos-codas)
and [S05](../SOURCES.md#s05-birth-encounter), all 17 segments of S05
one day. Use unique source keys (S01 coda number, S02 date, grpvar
and coda number together, S03 date and codanum, S05 recording, segment
role and start together). Stop on duplicate keys. No target fitting,
selection on full-row duration, inferred type, clan, identity or ending.
Never pool the archives into a single transfer statistic.

Let g1 be the gap ending at click two, etc. Use seconds rounded to nearest
nanosecond. At a stated cutoff require every gap through that click finite
and ≥15 ms. Issue even when no later click is marked. Score only when the
required subsequent gaps exist, finite and positive, with no skipping of
blanks or zeros. Use nClicks where available to recognize padding.
Report unscored issues. Repeat on scored cases with at least one further
positive gap beyond the target to challenge terminal-gap artifacts.
This is a sensitivity analysis conditional on more future marks.

Nearest-template rules take the 32 closest eligible S01 training windows
in Euclidean distance on the stated log coordinates, using all ties at
the cutoff (equal weights per window). Fit class fractions for binary
targets and median log changes for continuous targets. Train on all
eligible windows, no validation tuning. If fewer than 32 training windows
for any required cell, abstain on that cell for all paired forecasts.
Audits include counting exact shared numeric prefixes.

## Four different predictions

1. **Q13, ordinal position.** At clicks 3, 4, 5 and 6 (k = 2 to 5 gaps),
   does knowing which click we have reached improve prediction of a
   slowdown, g(k+1) ≥ 1.4 gk? Use log g(k−1), log gk within the same k.
   Primary comparator pools k with identical coordinates, preserving the
   last two spacings and local trend. Also compare a source rate per k.
   Score Brier loss. A win could still reflect different mixtures of
   long calls surviving to each position.
2. **Q14, distant order.** At click five predict log(g5/g4) by matching
   the four ordered log gaps. Compare to the same fitted rule averaged
   over the observed and swapped (g1, g2) forecasts. This erases only
   orientation while preserving every heard spacing, tempo, elapsed time
   and the complete last pair. Also require beating a last-two-gap
   template and persistence (zero log change). Absolute log error.
3. **Q15, phase correction.** At click four after a steady opening
   (max/min of g1 and g2 ≤ 1.20), put m = (g1+g2)/2. Require
   0.6 ≤ g3/m ≤ 1.4 and |g3/m − 1| ≥ 0.05. Predict g4 = m −
   0.25(g3−m). A delayed beat should be followed by a shortened one,
   beyond simply returning to m (primary comparator). Also compare
   mirrored drift m + 0.25(g3−m), persistence g3 and a last-two
   log-gap template predicting log(g4/g3). Mean absolute error in ms.
   Measurement jitter at click four alone can mimic compensation.
4. **Q16, transfer across speeds.** At click four forecast a contrast
   in the next *pair*, max(g4,g5)/min(g4,g5) ≥ 1.30. Find neighbours
   using log(g1/g3), log(g2/g3), dropping the common time scale.
   Primary comparator uses all three absolute log gaps. Also compare
   only log(g2/g3) and the constant training rate. Brier loss.
   Extra required challenge for a scale-free result: use only relative
   templates whose geometric mean opening speed (inverse spacing)
   differs by a factor ≥ 1.25 from the query, still beating the ordinary
   absolute comparator on the same eligible cases. Hold speed separation
   fixed. Do not interpret pooled performance as speed invariance.

## Decision and reproduction

Within each test average loss over windows per call, calls per calendar
date, dates per year, then years equally. Gain is comparator minus rule,
positive preferred. S02 needs ≥200 scored calls on ≥20 dates spanning
≥10 years for a decision, and ≥20 cases in each binary class where
applicable. Lower support is inconclusive. With support a nonpositive
gain versus the primary or any named ordinary comparator fails the
forecast. Otherwise require ≥5% relative loss reduction versus primary,
positive gain removing any single year, positive gain weighting dates
equally, positive gain without the most numerous location (lexical
tie-break), positive interior-only sensitivity with ≥100 calls, and
a positive gain on S03 with ≥30 scored calls across ≥5 dates. Require
that same 100-call minimum and positive gain on the Q16 speed challenge.
S05 is descriptive only. Report failures and exceptions including
example misses, wins and losses by year and largest-date deletion.

Use 10,000 whole-year bootstrap draws for 95% descriptive intervals and
19,999 paired whole-year model-label swaps for a one-sided reference
(plus-one upper tail, ties included, NumPy default_rng seeds 20261220 +
question number, bootstrap first). A candidate must also have a strictly
positive lower interval bound and tail ≤0.0025 vs primary. The swaps
leave all timings and weighting intact, assuming exchangeable model
losses per year. Archive years can share teams or animals and this
assumption is uncertain. These diagnostics cannot establish significance
for a biological claim. Positive primary gains missing any required
guard without an ordinary loss are inconclusive. No alternate cutoffs.

Run `OPENBLAS_NUM_THREADS=1 python3 -I experiments/syntax.py "$D" --details`
on the launch directory layout with NumPy and SciPy. Independently
rebuild eligibility and outcomes from original rows, verify selected
forecasts by a second algorithm and preserve any discrepancies. Stop
with the frozen comparisons. A new test would need new examples of
independently attributed and resegmented sound.

# Do four opening cues help when the two unknown gaps come from one real ending?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Take **all four open** questions from [the twelve-question screen](https://github.com/weals-theater/whales2human/blob/85b66c173d22f80e3f580ea12a6ff747d4638bca/experiments/next-signals/oceans/results.tsv).
Both original directions gained over the simple base. Three lost
to a constant in Dominica, the fourth gained less than 1%.
[#898](https://github.com/DenisSergeevitch/whales2human/pull/898)
tested another cue. These archives have been studied before.
The new comparisons below have yet to be scored.

Use [the same four sources and hashes](https://github.com/weals-theater/whales2human/blob/26470e85f8cfaefd27ed0b2cfcdb1207fc9fa141/experiments/crossings-plan.md).
Train on S01 and S02 separately. Test each on the other and on
S782M and S03. Remove every S02 calendar date from S03.
Require valid dates (both separators in S01), ≥7 marks and six
positive finite initial gaps. Infer support from the gaps in S03.
Keep dates with ≥2 eligible series. Repeat, refitting, excluding
any first-six gap below 10 ms before the date rule.

Predict at mark five conditional on seven. Write a through f for
log gaps in seconds, L for log sum of raw gaps and X(a,b,c,d)
for exactly one of c,d strictly between a and b.

|Question|Added cue|Target|
|---|---|---|
|paired-balance|−abs(L(a,b)−L(c,d))|−abs(L(e,f)−(L(a,b)+L(c,d))/2)|
|interlace|X(a,b,c,d)|X(c,d,e,f)|
|future-crest|b−max(a,c)|e−max(d,f)|
|second-difference|abs(c−2b+a)−abs(d−2c+b)|−abs(f−(3d−2c))|

First repeat the original base with and without each cue. It uses
a,b,c,d,L(a,b,c,d), plus L(c,d) for balance or abs(d−c) otherwise.
Use ridge with penalty 10 on slopes after population SD scaling
in training, free intercept, absolute loss or clipped Brier for X.
Add abs(b−a), abs(c−b) and opening range to both models to absorb
early variation. Compare this stronger cue model to the stronger
base and three direct predictions.

1. Training median target or training event frequency.
2. Ignore opening similarity. Recompute the target on each test
   opening with e,f replaced together by each real training pair.
   Predict median or event frequency across these replacements.
   This captures how the target depends mechanically on the opening.
3. Repeat (2) using just 25 endings from **25 different dates**.
   Use each training date's closest a,b,c,d and take the 25 closest
   among them. Use squared distance in training population SD
   units. Break ties by earlier source line at both steps.

Weight series equally within date, dates equally. Require ≥30 rows,
≥5 dates and for X ≥8 per class. For each question retire general
transfer if the stronger cue fails to beat any rival on any supported
main test. Advance only with all six directions supported, ≥1% lower
loss than each rival in each, positive gains on every date omission,
at the lower limit of central 95% ranges from 9,999 bootstrap draws
of scored dates and on all supported filtered refits. Otherwise
open. Report all losses and verify donor selection and scores
independently. No multiplicity adjustment, caller identification,
evidence of replies or prediction that click seven occurs.

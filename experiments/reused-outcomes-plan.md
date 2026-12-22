# When an answer becomes a later input

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory sequel
to #905 and #934. Main 9fd51e07215717dc339d3bd649c5a0ab28373ac2.
Read the results and code descriptions before this exercise. Save locally
before computing the following ceilings. Already scored dates stay spent.
No new measurements, training labels, caller assignments or horizons.

For an upper bound with fixed predictions one can let every answer vary
independently. Can the original numerical targets still be reached if an
answer that is *itself part of a later history on the same date* has
to agree across both uses? This differs from row-split training overlap
(#561, #584), quotas on labels (#934) or fitting weights to observed data.
Check the original selections and controls at these commits, original
weights within and across dates, and no mixing of views. Use only S01
and S19A. Keep REC boundaries exactly as in each source. Do not adjust
the rules to get a pass or failure.

* #722 stale_gap.py 0ad7a994, S01. At next start, switch to three-gap
  median after 5 s. Require ≥.5 ms MAE saving vs both latest and median
  in development, positive later. First let each gap be arbitrary,
  then force gaps reused as latest, then freeze all three prior gaps.
  If needed constrain the median exactly and keep 100 ms readiness.
  Check attainable witnesses against the original selection.
* #664 opening_width.py d6ed8fa4, S19A. At returning B start forecast
  absolute departure from its previous gap with a width changed by A's
  own change. Require .25 ms saved in development under .8/.2 quantile
  loss, positive later. Freeze width predictions and prior gaps, compare
  free targets, fixed direct repeat and all five earlier gaps. Distinguish
  fixed inputs from preserving training neighbor widths.
* #697 rhythm-bend.py 2c5252e6, S19A. At B3 use an intervening A start
  to predict a reversal in relative middle-gap length. For ≥2% relative
  Brier gain maximize .98 times baseline loss minus updated loss over
  binary answers. Check reused signs in prior features of subsequent
  tests, starting from any answer. Keep original tag grouping.
* #298 other_count.py f5b5c2e6, S01. At B onset add A count to context
  including B's own prior count. Require .05 click saved in MAE. Preserve
  earlier counts that later enter the history, check the release screen
  and unfiltered panel separately. Use integer targets.
* #604 missed_beat.py 60a5ceff, S19A. At half the preceding B period
  use A's miss to forecast a miss on B's next return. Require .005 Brier
  gain on development, positive later. Hold observed onsets fixed where
  explicitly needed for another trial's timing features. Treat remaining
  unrestricted labels as a relaxation.

For each panel report fixed-prediction caps, observed gain, reuse counts,
counterexamples, single-date dependence where informative, and which
extra invariants are essential. Explicitly distinguish strict consequences
of forecast values from additional conditions that fix empirical features
or clocks. An upper bound may allow changes incompatible with physical
recordings. Validate results separately with source row checks and direct
loss computations. Leave results that cannot be recovered marked unresolved.
Shared activity, repeated roles and annotation choices remain rivals.
No claims about silence, behavior of identified animals or hearing.

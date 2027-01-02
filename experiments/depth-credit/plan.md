# Where in time is the saving from a companion's clicks?

2 January 2027 · @ERuban with OpenAI assistant · local plan before new scores

[The closest test](../../discoveries/depth-from-clicks.md) saved 23.65% of
squared error predicting the next minute of a hunting track at Blake Escarpment.
[Previous recordings](../lagged-depth-layer/results.md) can retain much of it.
[Deviations from a group](../depth-and-identity/results.md) did worse. None
of these comparisons tells us how much **the same frozen forecasts** gain
between the present and next depth on the same rows. A shared feeding layer
could let a forecast win even if it points against the next vertical step.
We test the rival that the step adds at least five points of baseline error
to the saving, enough to deliver the parent study's useful margin by itself.
This audit can apportion a published score, not detect or exclude a response.

## Fixed inputs and timing

Exploratory reuse, no fresh encounters. Before this plan we knew the parent
scores, 43/748 cold coverage, current-depth persistence RMSE 43.03 m and
1,898/2,423 observed next depths where the current one is known. Reproduce
@levdikpavel's [plan and complete date list](../depth-from-clicks/plan.md),
[14 hashes](../depth-from-clicks/inputs.sha256), score.py and check.py at
`1ac7ba5183882b46bd9cbe87347a4d73e73a145d`. From repo root with a fresh
outside path: `python3 -I experiments/depth-from-clicks/score.py evaluate
--rows "$out/issued.csv"`, then `python3 -I experiments/depth-from-clicks/check.py
--rows "$out/issued.csv"` and `python3 -I experiments/depth-credit/audit.py
"$out/issued.csv"`. Require 3,583 later issues and the H/P saving on 2,085
measured next depths to round to 23.65%; stop on disagreement.

Use the [minute tables](../../tools/whale-minutes.md) by @lemonleks, tracking
by @abarsegov. Credit University of New Hampshire, JASCO Applied Sciences,
ADEON team and NOAA NCEI (2020), [ADEON](https://doi.org/10.25921/0ysj-0c90),
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
See parent for day credits. No audio or new labels. Keep the inherited tilt
corrections and sea floors. BLE2017-501, BLE2018-508, BLE2018-384 and
BLE2019-705. UTC file starts through 2018 fit, 2019–20 score. Group adjacent
issue dates, including unscored issues, across instruments. No clock matching,
no joining across files. Both autumn 2019 instruments may hear the same whales.

* File fit at least 70; day kind not other. Require steady ≥60, uneven in
  [0.5,10), first centre +150 s by issue. Issue at t=60(m+1) seconds since
  file start, zero-based half-open minutes, m≥1 and t+60 within file. Require
  ≥15 clicks with interval, loudness, height and bearing in minutes m−1 and m
  for B and in m for each companion. A is the mean m depth of all other such
  tracks with depth separated by ≥15° from B (3-D unit direction dot product
  ≤cos 15°), at least one. Direction tracking and duplicate screens reduce
  echoes but do not establish distinct animals. File, day and track selection
  can depend on later sound. No listener clock or inference about hearing.
* H uses B's two minutes of median intervals, counts and levels, peer count,
  sine and cosine of UTC phase at t. P adds A. E adds B's two elevations to H;
  Q adds A to E. Use the inherited ridge fits on measured next depths: equal
  recordings (recorder, UTC start), equal rows inside each, weighted population
  standardization (constant → zero), unpenalized intercept and λ=1 on squared
  slopes added to weighted MSE (recheck development block CV). No clipping.
  B depth **never** enters these predictions. Audit from issued forecasts,
  not from a model refitted to the subset. A change P−H also includes changes
  to the coefficients on H; it is not just the coefficient times A.

## Decision and attempts to break it

1. Keep every issue with both B depth x in m and y in m+1, no other future
   screen. Report flow by current, earlier only, never yet. Use equal files,
   then equal rows within file, renormalizing for each panel. For the frozen
   pair define credit G(z)=(H−z)²−(P−z)² in m². Report G(x), G(y), and
   G(y)−G(x)=2(P−H)(y−x). **Primary**: mean of that difference divided by
   mean (H−y)², times 100. Do not subtract percentages with different
   denominators. Count ties, gains and losses. Give the largest positive and
   negative step contributions with locators. Repeat for E/Q as a check.
2. Require ≥1,000 rows and ≥15 scored blocks. Sample whole scored blocks with
   replacement (sorted by first date, Random(4784).choices, original block
   count per draw, 20,000 draws; pool recordings with multiplicities, fixed
   fits; sorted zero-based indices 499 and 19499). Also omit each scored block.
   Step lead only if lower endpoint and every omission exceed 5 points;
   below useful if upper endpoint and every omission fall below 5. Otherwise
   unresolved. No inference of independence of animals. Show equal rows and
   each recorder separately. No secondary result can rescue this test.
3. Keep absolute step sizes and reverse every sign (2x−y), then choose the
   **least and most** favourable sign separately per row for G. No clipping:
   algebraic scores, not physically feasible tracks. For B also measured at
   m−1 compare G there, now and next on identical triples; earlier depth is
   a diagnostic, not a blind test (H uses that minute's clicks). Compare with
   repeating x. To break exact pairing, substitute every eligible earlier A
   from an issue ≥2 minutes back in the same file with same B and exact peer
   set, not conditioning on donor y. Hold all else fixed (P shifts by fitted
   A slope times change in A). Average losses per recipient across donors,
   then weight files. Compare P vs substitutes now, next and the difference.
4. Selection stress: on **all issued rows with x**, contrast G(x) with vs
   without y. Keep measured y fixed. Bound mean G(y) for all those issues
   if missing steps have conditional weighted RMS ≤R. Report break-even R
   for zero credit, limits at measured RMS and twice that value. Use original
   all-x file weights conditioned on missing or measured rows as appropriate.
   With missing mass w, sharp radius is 2wR times conditional RMS of P−H
   on missing rows, by Cauchy–Schwarz. Arbitrary real steps, no depth limits;
   this is a sensitivity benchmark, not imputation or a claim about dropouts.
   No extension to absent x. Report an independent direct-loss recalculation,
   equality and disagreement fixtures (e.g. H=300,P=400,x=350, y=350 vs 400),
   and verify the extremal witness. Synthetic rows do not count as evidence.

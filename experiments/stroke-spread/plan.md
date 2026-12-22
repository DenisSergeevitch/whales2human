# Does a feeding buzz warn of unexpectedly high **or low** stroke counts?

22 December 2026 · @storozhukkk with OpenAI Codex · exploratory

[148](../../theories/failed/buzz-strokes.md) tried raising the mean.
[1203](../../theories/failed/steady-strokes.md) forecast the range
across three minutes. Here a sudden pursuit or a glide might both be
plausible around prey. Keep the expected number of strokes **identical**
and put more probability on both extremes in the very next minute
after another tag reports a feeding buzz. A rival is that both animals'
movements already capture dive phase and any need to widen is just
poor calibration across cruises. Shared prey could affect both.

I read these results, [1166 on depth](../../theories/failed/buzz-interval.md),
[1266 on order](../../theories/failed/stroke-depth-order.md),
[1230 on earlier activity](../../theories/current/buzz-history.md),
the public queue (including [1466](https://github.com/DenisSergeevitch/whales2human/pull/1466)
on extra strokes), source methods and hashes. This owner has studied
these data before. No new scores yet. No untouched encounters reserved.

## Units and eligibility

Adopt the [per-tag times, releases and digests](../buzz-interval-plan.md#freeze-the-recordings)
and [1266's reader](../stroke-depth-order/score.py). Fit on Isojunno
and the field teams' [S148M](../../SOURCES.md#s148m-norwegian-minute-records),
18–19 Jul 2005 (199a → b → c → a, common clock offset cancels),
1–2 and 5–6 Jul 2017 (182a/b, 186a/b). Require Baseline and stop
by 22:18 UTC Jul 1 and 04:12 Jul 6 in 2017. Score both directions of
Wensveen et al. and the 3S teams' [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
2019 pairs 241a/b (Aug 29–30), 244a/245a (Sep 1–3), 255b/c (Sep 12–13),
259a/b (Sep 16–17). Both directions in 2017 too. Require fitBool_baseline
in 2019, a retrospective mask that can include post-exposure periods.
Hold all sensors, S101B/S299R views and overnights together, no partial
dates or assumption of different whales across years.

Use [field assignments and team labels](../../theories/failed/repeated-buzz.md)
independent of timing, excluding other deployments. Only
[241](../../theories/failed/norway-pair-separation.md) has positive
evidence of sustained proximity. The minute records on 0.1 s grids
cannot verify attachment throughout, clipping, echoes, competing peaks,
sample or filter delay, masking, drift, direct paths or propagation time.
Abstain on arrival order, hearing, intent and individual responses.

At B's boundary t at least 100 m deep take A's latest boundary u
30 to <90 s earlier. Require five complete minutes of stroke counts,
buzz flags and depths on each, including boundary depth and period
eligibility through t and u. X = any marked feeding buzz start in
[u−60,u) versus explicit zero (ongoing clicks possible). Assume
annotations available at bin close. Score B's detected stroke count
in [t,t+60) if present and still in period at t+60. Report later
losses by X. Check unchanged features with future marks hidden.

## Forecast and decision

* H uses B's ten [history features](../repeated_buzz.py) plus the
  population SD of its last five stroke counts. C adds A's nine donor
  features (movement through u, buzz history excluding X), A's
  corresponding SD, absolute depth gap and lag in seconds. Each
  predicts the distribution of counts among 40 nearest training
  minutes, equal weights, Euclidean distance standardized by training
  population SD (1 if constant), break ties by ascending B R row name.
* F starts with C. After X=1 only, replace a quarter of the mass at
  each count y by equal halves at y ± min(2,y). Do this once. This
  adds up to one stroke squared of variance with no change in mean.
  Compare also with always applying the same spread.
* Score the integral of squared CDF error against the step at the
  observation (CRPS, lower wins). Average minutes within each pair,
  then pairs equally. Inconclusive if any pair has <100 minutes or
  <20 in either class. Otherwise retire unless C minus F saves ≥.002
  strokes, F beats H and always spreading overall, and beats C on
  ≥3 pairs. The threshold is a small practical hurdle, equivalent to
  correcting a .10 probability error over two counts once in ten.
* A candidate must also beat C on 241, on each pair omission, when
  B's last two counts differ by ≤1 and under all 81 combinations of
  −15/0/+15 s shifts on second devices (common B minutes, opposite
  relative offsets by direction). These are hypothetical offsets.
  Require add-one upper tail ≤.05 over 1,999 circular rotations of X
  within direction and table hour of t (include zero, NumPy default_rng
  271). A gain failing guards is inconclusive. Give central 95% of
  all 256 ordered whole-pair resamples as sensitivity.
* Challenge the effect size. Find the best hindsight saving over **all**
  fractions 0 ≤ f0 ≤ f1 ≤ 1 by X, versus the best single fraction.
  Quadratic loss permits an exact bound. Do not refit the rule.
  Compare absolute successive stroke changes by X ending before A's
  minute (last B boundary ≤ u−60), at t and at t+60.
* Separately check same-whale tags [248a/b](../../theories/failed/stroke-clock.md)
  (Sep 5–6 2019, [coverage](../stroke-depth-order/README.md#selection-and-calculation)).
  On exact shared minutes with both starting depths ≥100 m and finite
  counts, all phases, how often do counts differ by ≥2? Exclude
  staggered 250. Neither device is ground truth.

Run `python3 -I experiments/stroke-spread/score.py "$D" --details`
on the two external files. Emit all locators, flags, scores, losses
against C and misses outside C's 10–90% empirical quantiles (inverse CDF).
Recompute the primary score independently. Retain failures. The next
biological test needs new nearby pairs, verified arrivals, prey
measurements and independently calibrated stroke times.

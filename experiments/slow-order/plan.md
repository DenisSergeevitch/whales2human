# Does the hunter's click count follow an irregular slow click or the local beat?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory, before new scores. [T-2038](../../discoveries/slow-click-listeners.md)
by @abarsegov found little average change after a slow series
began. The [20-second drop](../../theories/current/slow-click-summary.md)
depended on baseline. [T-2827](../../theories/current/slow-click-beat.md)
by @maxim-k compared the beat with other days. I have read those
outcomes, the [mask](../recheck-slow-click-mask/plan.md),
[interpolation audit](../recheck-slow-click-recorder-loss/plan.md),
[#3723](https://github.com/DenisSergeevitch/whales2human/pull/3723)
on a 20 ms delay, the [listener guide](../../theories/current/listener-summary.md),
faults, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

If a hunter briefly reduces clicks in response to a male's slow
click, the drop may follow its actual time better than the time
obtained by swapping its two neighboring gaps. Test a 2–4 s delay
on the **recorder clock**, beyond the first second of known loss
and within a usual slow cycle. A shared pace can align both clocks.
Their difference singles out the local timing deviation. The next
slow tick defines the comparison, so this is an offline natural
timing contrast. Pulse timing was not randomized. Animal arrival
could have another delay.

## Which marks

Reuse three [T-2827 exports](../slow-click-beat/plan.md) of
[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of
New Hampshire and JASCO, Northeast Channel. No audio or new sample.
Check SHA-256 of the gzip files in `experiments/slow-click-beat`.

| File | SHA-256 |
|---|---|
| trains-2022.csv.gz | `b459c98370799867d469e9363ed50272d5def355b055f42f819ba137210bd2ce` |
| trains-2023.csv.gz | `e84af8395ad67c753463fc17863475c7da119f752bd1844973521724a5347f0c` |
| trains-2024.csv.gz | `9f0632a58603fa148914918e3f6c56a811c26bac0718bfbc718fa5afd4386128` |

2022 and 2024–25 together are primary. Report each separately and
2023 separately because T-2827 developed on 2023. All spent.
Before this plan I saw example rows, counted multi-direction
streams and varied candidate lag and spacing limits using only
slow-time geometry. About 1,893 interior case-ticks meet the chosen
width and gap screens before competing-bout checks. No new hunting
counts, contrasts or planted scores inspected.

Use integer 0.1 ms ticks for comparisons. Cases are exported rows.
The labels are directions, at least 15° apart in the source procedure.
A hunting stream can be missed, split or merged. The export requires
≥15 listed hunting clicks inside the slow bout and directional
selection using later evidence. Zero counts mean no listed marks.
Use all rows on their own clock. A bout is recording, caller bearing
and full slow sequence. Different hunting views of it share the
same tick. Weeks are ISO year/week by recording date in the filename.

For each interior slow tick s with gaps L before and R after in
seconds, set δ=R−L, x=|δ| and s′=s+δ. Keep 0.25≤x≤1, min(L,R)≥5,
then require no tick of a different exported bout of that recording
within 5 s inclusive of **either** s or s′. These current ticks
cannot be cadence fills, which require x≤0.0002 s under rounding.
A neighboring tick can be a fill. No hunter-based filters added.

## A comparison calibrated for overlapping windows

Let P(t) count hunting detections in [t+2,t+4), B(t) in [t−4,t−2).
All four windows are at least 1 s from any listed slow tick.
Actual and swapped windows overlap for 2−x seconds on each side.
Define A=P(s′)−P(s), C=B(s′)−B(s), Y=A−C. A deficit after the
actual tick contributes positively. Earlier activity controls common
drift. Fit by weighted least squares **without intercept**

`Y = β x + γ z + η δ + error`

where z = max(0,2−|R−6|) − max(0,2−|L−6|). This is how much more
of the swapped before window intersects the 2–4 s after the preceding
tick. A constant decrement in detections/s after the actual pulse
contributes βx. A decrement after its predecessor contributes γz.
Constant and linear activity cancel. Common quadratic curvature
contributes a multiple of δ. The coefficients need not describe
a global model of animal behavior.

Weight weeks equally, recordings equally within week, retained
bout-ticks equally within recording, cases equally within bout-tick.
Fit via least squares on square-root weighted rows. Refit omitting each
week, with standard error √((W−1)/W × sum of squared deviations of
the W estimates from their mean). Use ±1.96 SE as a descriptive
range. Same individuals can recur. No formal causal test.

Require ≥400 primary case-ticks, ≥25 weeks, ≥100 of each sign,
full column rank in each required fit and at least 25% of weighted
sum of squared x remaining after regressing x on z and δ. Else
undecided. Predict β≥0.10 listed clicks/s, lower bound >0, estimate
positive in both primary deployments, every week deletion, and in
the raw post comparison (A on x and δ). This is a chosen scale,
roughly one click over five two-second windows if additive. A miss
retires this prediction, **never** a listener response. No claim
about absent behavior or transfer.

## Checks without a vote

* Report A, C, overlap, strengths by sign, deployment and one
  counterexample. Repeat with both immediate neighbors detector-backed
  (first and last are detected, interior as above). Also without any
  bout-tick having multiple cases. Compare counts in [0,0.25) at
  s′ minus s as an immediate detector-loss check.
* Calibrate time specificity using synthetic constant rate dips
  of one click/s in [lag,lag+2) after **every** slow tick in this
  bout. Lags 0 through 10 in whole seconds. Replace counts with
  negative total overlap lengths and refit, including any carryover.
  This is an exact linear response calculation, not animal data.
* Plant additional missing marks at a known rate. In each selected
  case remove each detection in [2,4) after any slow tick of that
  bout with probability 0.25. One draw per exported occurrence.
  Use NumPy default_rng(3799), 200 runs, outer exports in ascending
  order, rows in file order and marks in time order, draws only for
  marks in those intervals, for every row of the two exports. Keep
  the primary panel fixed, then drop rows falling below 15 hunting
  marks between first and last slow tick inclusive. Report both
  mean changes in β, case loss and fractions reaching β≥0.10.
  A local detection stress, no resimulation of source attribution.
* Use a separate implementation for the main result. From root
  run `python3 -I experiments/slow-order/score.py` and
  `python3 -I experiments/slow-order/check.py`.

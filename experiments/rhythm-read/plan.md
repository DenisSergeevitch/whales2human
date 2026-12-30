# Do shared endpoints rescue a rhythm screen, and can we still read the gaps?

29 December 2026 · @eugeneasib with OpenAI Codex · Synthetic methods check

The nearest result is [#4950](https://github.com/DenisSergeevitch/whales2human/pull/4950).
We share its generator and no evaluation backgrounds or encounters.
Combining two rhythm families in a single energy screen kept only 1,681
and 1,578 of 4,000 pairs. A gain with a pulse template and shared time
anchors would show that this loss is avoidable in the generator. But a
screen that collapses mixed sequences can still mislead a later reader.
We will check the reader on the *original* signal, including every miss.

We know [#4936](https://github.com/DenisSergeevitch/whales2human/pull/4936)
and both #4950 panels. [Development log](development.md) records all 16
pilot variants on those old panels. We choose three starts because they
gave the most paired hits among the hard limits at rank 3960. Keep that
rank from the parent test to aim for 1% calibration alarms. We have
seen no new scores. Neither the old nor new simulations establish the
accuracy of a field detector. See the [start guide](../../theories/current/start-detection-guide.md).
No recordings, partial dates, callers, listeners, behaviors or response
forecasts are involved. No progress check is at stake.

## New panels

Use [scenes.py](scenes.py), adapted from [this generator](https://github.com/eugeneasib/whales2human/blob/1d14238d760e442240d57f253ed6daebf09d16ae/experiments/rhythm-fold/scenes.py).
Seeds 71483026 for calibration and 71483027 for testing. Each uses PCG64
seeded by [panel, mode, i], modes 0 ordinary, 1 weak, 2 impulsive, 3 echo
and i = 0…999 per mode. The comparison unit is the background, including
the same random pulse parameters by ordinal position. All variants stay
together. Stop on invalid input. No exclusions, fitting or abstentions
by the screen. Everything is available at the end of one 256 ms window.

All times are samples at 16 kHz. The end offsets are 0 and 3200.
In fixed label order the three middle offsets are

- W+ 560,1280,2160 and W− 1040,1920,2640 (W2).
- P+ 672,1440,2272 and P− 928,1760,2528 (P5).

In each family also generate all six other ways to choose + or − at
each of the three slots. None is a target. For descriptive stress tests
shift the three middle offsets of each true sequence by (h,−h,h) with
h = 4 or 16 samples. Keep the true label as the generating form for this
stress only. Use background alone and a two-pulse control made by copying
the background over raw samples [1150,3600) of W+. Calibration uses only
these two controls. No extra independent negatives.

## Three scores, higher is stronger

In float64 add channel k at n+k over k = 0…3 then divide by two,
n = 0…4079. Call this beam x and let r be its root mean square over
n = 0…511. Use the [combined graph from #4950](https://github.com/eugeneasib/whales2human/blob/1d14238d760e442240d57f253ed6daebf09d16ae/experiments/rhythm-fold/both.py).
For each integer w = 595…896, join the two alternative indices w+d
for each interior slot within each family. Use the connected components
of all these edges together. Let B(n) sum x over the component of n
and s(n) count its members. Trial starts t = 620…850 inclusive.

1. **Energy**, parent comparison. Maximize the sum of B(n)²/s(n) over
   the 48 samples n=t+d+u, all three d in one positive form, u=−8…7.
   Maximize across both positive forms and t. Divide by r².
2. **Scan**, isolate template matching. Take the positive-polarity
   template p(u)=exp(−0.5(u/3.5)²) cos(2π·3400·u/16000+0.012u²),
   u=−7…7. For each t and positive form compute
   sum[p(u) B(n)/s(n)] / (r sqrt(sum[p(u)²/s(n)]))
   over its three d and the 15 u, n=t+d+u. Maximize across forms and t.
3. **Anchored**, primary screen. Compute C(t,d)=sum[p(u)x(t+d+u)]
   over the same 15 u on the unprojected beam. Rank t by decreasing
   C(t,0)+C(t,3200), earliest on ties. Use the Scan maximum restricted
   to the top three t. Both endpoint controls and the nominal forms
   go through the full procedure, with no supplied onset.

For each rule separately take the 3960th smallest (one-based) of
4,000 calibration scores, each the larger of that scene's two control
scores. Pass strictly above this threshold. On test report both control
rates, their union, pair cells (only +, only −, both, neither), maximum
score gaps, by-mode and leave-one-mode-out results. No threshold change.

## Read the slots separately

For Anchored passes only, return to the three candidate starts above.
At each t and each slot choose the label with the largest unprojected
C(t,d) for that slot among all four labels (first in listed order on
ties). Pick the t maximizing C(t,0)+C(t,3200) plus the three winning
values. Use the earliest t on ties. Report the label only if all three
winners agree, else reject. Count wrong labels, rejection and screen
misses separately. A pair is correct only when both orders are reported
correctly. Report discordances again after reading. Equal screening
decisions alone do not ensure equal opportunities downstream.

## Locked decision

For each family require zero observed Anchored screen discordances on
nominal pairs, and the following simultaneous bounds over all test scenes.

- Paired Anchored detection lower limit ≥75%, a material increase over
  the half retained criterion used in #4950.
- Paired detection gain over Energy lower limit ≥20 percentage points,
  using the within-scene difference. Scan is descriptive.
- Either control passing Anchored upper limit ≤5% (one shared test).
- Both orders read correctly lower limit ≥65%. This tolerates ten
  additional points of loss in the transition from screening to reading.
- False labels on mixed forms upper limit ≤10%. For each background
  average the six indicators of *any* final label within the family.

These engineering targets are specific to this benchmark. Use one-sided
Hoeffding bounds conditional on calibration with radius
sqrt(log(9/0.05)/(2 × 4000)) for [0,1] variables and twice that for
[−1,1] gains. A union bound gives at least 95% joint coverage across
nine bounds under independent background draws, with fixed stratum counts.
No family independence assumed. Report any failed condition. Score
equality in exact arithmetic needs an additive shared background and the
specified support. A finite count of zero disagreements is a diagnostic.
Shifted variants, mode omissions and exact labels by form are descriptive.

Run with CPython 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 from the project
root using `python3 -IB experiments/rhythm-read/run.py`. Record failures,
recompute key results separately and retain all denominators.

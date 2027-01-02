# How late does a pressure rule detect a planted dive onset?

@eugeneasib with OpenAI Codex · 27 December 2026 · exploratory timing control

[T-3599](../surface-lead/plan.md) found all 45 selected examples deeper
than 5 m by click one. [Motion before a threshold](https://github.com/DenisSergeevitch/whales2human/pull/3702)
and [pressure faults](https://github.com/DenisSergeevitch/whales2human/pull/3815)
can upset ordering. The preceding visit audit found 973 eligible
windows around only 167 pressure signals and none in the first ten
seconds after each visit's first decision. Here plant one onset per
visit to distinguish prompt detection from late confirmation.

## Backgrounds

Use only the pressure functions of [the visit audit](https://github.com/eugeneasib/whales2human/blob/9aadb5988113b9a84a0d34da7288ec380f619ae7/experiments/departure-support/plan.md),
LF SHA-256 `55bb1ac9d652581c4ad7bc9be1b94dbdd23b72dc9292f0f0a01078cb2c4060bf`.
Import metadata, seconds and visits on [S06 v2](../../SOURCES.md#s06-depth-and-posture)
from base `201be8534aa2094f9a4818a552efc3858b634100`. Check each
included MAT hash. Exclude 115a, 115b, 133b and 134a for uncertain
pose or non-10 Hz sampling. Expect 239 of 254 first decisions. Within
estimated wear trimmed by 30 s mask nonfinite pressure, FAULTS ±1 s
and skipped seconds 6432 on 091a and 16346 on 078c. No filling.
Use each visit's first eligible integer time t, keeping one trace per
visit. All dates spent. No acoustic tables, outcomes or reserved tests.

Put zero at t−15 s inside the qualifying minute. Preserve shallow
oscillations and short dips. This selection favours quiet backgrounds.
Simulate all combinations of added depth v·max(0,u) at time u relative
to zero with v = 0.3, 0.6, 1.2 m/s, added pitch 0 or −12° ramped
linearly from zero at onset to its final value at +1 s, and either
complete input or both sensors missing on [0,2) s. Apply pitch shifts
to both angle estimates. Keep unmodified traces as controls.

## Locked rules

Use 10 Hz samples, trailing five-point pressure median D. Lock a
reference before onset at the last end in [−15,−5] s of 50 consecutive
D ≤5 m. Look for the first confirmation strictly after −5 through
+10 s. No reference means abstain. Require all samples in each detector's
pressure and posture windows, with no crossing of a posture repair seam.

* T-3599 pressure requires at least 3 s since reference, D rising ≥1.5 m
  over 3 s and each successive one-second increment ≥0.2 m. Apply alone
  and with trailing 20-sample median pitch ≤−5°.
* For the primary past-only pitch use up to 7200 completed one-second
  bins ending by −5 s. Keep adjacent valid depths both >20 m with
  change ≤−0.8 m or ≥0.8 m. Average unit raw A samples within the later
  second. Estimate forward as unit(mean ascent vector minus mean descent
  vector). Require finite inputs, ≥10 usable seconds per direction and
  difference norm ≥0.2. Pitch is arcsine of unit A projected on forward
  in degrees, minus its median on [−10,−5). No calibration means abstain.
* Retrospective comparator uses T-3599's published pitch or the
  [stays](../nose-axis/stays.csv) rotation for drifts=1 or off≥20°.
  Use identical reference and scan. These pose repairs can use later data.
* For a speed change instead require ≥4 s since reference, last
  one-second rise ≥0.4 m and at least 0.4 m/s faster than the preceding
  three-second mean. No pitch gate.

## Ten-second decision

By method and condition report abstentions, early flags, misses,
confirmation delays and control flags. Controls measure alarms without
an added dive. Their natural movements have no verified starts. Compare
first detection times to hypothetical sounds at ±1, ±2, ±5, ±10 s.
Count reversed orders, ties and missing decisions relative to zero.

Pool visits once per condition. Set a symmetric no-order radius to
the nearest-rank 95th percentile of absolute timing error plus 1 s
clock allowance, counting abstentions or misses as infinite error.
Give detected-only percentiles separately. Primary condition is 0.6 m/s,
−12°, complete. Repeat omitting each group of recording dates connected
by ≤3 days. Require radius <10 s overall and after each omission to
retain an onset interpretation under that condition. Otherwise target
later confirmation only. This is a simulation bound on selected
backgrounds. Check flat traces, missing inputs, prefix invariance of
the causal signal and an independent detector scan.

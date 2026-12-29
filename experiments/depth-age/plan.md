# Does the newest minute improve a lag estimate beyond the preceding motion?

T-1514 follow-up by @ivanbaluta, 29 December 2026. Exploratory.
This plan precedes the new comparisons. All the outcomes come from
one previously examined encounter. No untouched test or progress claim.

[Recent depths on the same 241a/b encounter](../depth-delay/README.md)
beat readings ten minutes older in [#4406](https://github.com/DenisSergeevitch/whales2human/pull/4406).
If the *latest update* carries useful timing information beyond the
ongoing dive, it should also beat holding the preceding depth gap
and continuing its trend, at **one common horizontal distance**.
Otherwise the ten-minute comparison alone cannot establish freshness.

## What we already know

The primary errors in #4406 were 406.948, 369.249 and 408.245 ms
for fixed distance, recent and ten-minute-old depths. Changing
the fitted horizontal length accounted for part of the contrast.
With the recent fit held fixed the older readings gave 387.429 ms.
The stricter 2 ms check missed an omission criterion.
[#4417](../range-at-click/README.md) used the same recordings and
could not improve the score with interpolated positions.

Before this plan, [@YevgeniyMovsesov's independent review](https://github.com/DenisSergeevitch/whales2human/pull/4406#pullrequestreview-6534156687)
reported that with separate fits 13 of 60 older readings won,
including a low of 309.407 ms at 35 minutes. We also saw the drift
and depth conflicts in that review. Reproduce the age sweep as an
audit. Do not select a delay from it for use in the new test.

## One query per matched rhythm

Follow the [parent protocol](../depth-delay/plan.md) and reuse its
[reader and matcher](../depth-delay/run.py). All views of the two
3S tags sw19_241a (A) and sw19_241b (B) off Norway on 29-30 August
2019 belong together across midnight. No other pair or date.
[Encounter register](../../tools/encounter-register.md) and
[listener limits](../../theories/current/listener-summary.md).

| View | Inputs and use on this same deployment |
| --- | --- |
| [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) | Tiago A. Marques and the field and annotation teams, f35af43. Read tag and exact decimal sss of clall.txt, 168025 and 91942 marks. |
| [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) | Wensveen et al. and the 3S team, 0a36e4c7. Use mtab ind, numeric UTC datetime and depth_first in metres. Require 1406 and 1254 finite minute rows, phases 25 s apart. |
| [S164F](../../SOURCES.md#s164f-double-deployments) | Kvadsheim, Lam and the 3S cruise team, Table 3.8 via [T-505](../../theories/current/pressure-time.md). The pressure convention adds 1.4 s to the two field starts. No additional file. |

Verify [both SHA-256 values](../pressure-time.sha256). No separate
reuse license identified. Keep originals outside the checkout.
These products may share processing. Given the [known faults](../../tools/known-faults.md),
exclude 243a, use actual timestamps rather than row numbers, exclude
rapid trains by the gap rule and infer no silence from missing links.
Both wearers had sonar exposure. Excluding them leaves no test.
Use no buzz or exposure flags.

1. Sort marks on each tag. Add 4230 seconds to B for boundaries.
   Let q be the later first mark plus 10860 s and u = q + 18000 s.
   Calibrate on [q + 60 s, u) and score on [u + 60 s, earlier last
   mark minus 60 s). Hours are one-based from q at adjusted B start.
2. Group A by 13 from the full list start, disjoint. Slide 13 on B.
   All marks must be in the same period and all 12 gaps in [0.3, 2] s.
   Match each gap within 5 ms inclusive with no onset screen. Require
   exactly one candidate both ways, then drop both sides of overlapping
   B windows. Reverse A gaps as a decoy. Require 22 and 20 links in
   three and six hours with zero reversed. Check calibration links
   after removing all clicks from u onwards.
3. Given raw B start x and A start a, estimate y = abs(a - x - 4230)
   seconds. Pick pressure only by x. T = x + 4230 - 10 s must precede
   both starts on the working clock. Matching uses completed trains.
   This is an offline estimate conditional on a match. There is no
   independently identified source, direct arrival, echo separation,
   hearing or listener action. No forecast of the occurrence of clicks.
4. Round seconds since UTC midnight on 29 August to tenths and
   subtract 30765.4 s. At each cutoff T minus k minutes for k = 0..62
   take each tag's last row strictly before cutoff, at most 60 s old.
   At the earlier timestamp use that tag's value and interpolate the
   other linearly between adjacent past readings 60 s apart. Call
   **A minus B** at that time d[k]. Retain its sign through prediction.
   Age means extra minutes withheld. Check the absolute gaps against
   the parent routine and test truncation and the strict boundary.
   Require complete histories for all links. Missing coverage makes
   the comparison inconclusive. Stop on disagreement with the parent
   or a failed input check.

## Compare readings while holding the fit fixed

Set c = 1500 m/s. Fit H once from d[0] on calibration links.
Take sqrt(max(0, (c y)^2 - d[0]^2)) per link, then the median
within each hour and the median across those medians. Average the
central two values for even counts. Keep negative radicands clipped
to zero. H is a fitted parameter. The direct-path interpretation
would require a click from a wearer and accurate timing.

For all three estimates use sqrt(H^2 + g^2) / c. Compare

- latest measurement, g = d[0],
- hold the prior minute, g = d[1],
- continue its signed motion for one minute, g = 2 d[1] - d[2].

The last two see no readings from the final update. One minute is
the native sampling step. The line can cross zero. Average absolute
errors in ms within each occupied test hour, then weight the six
hours equally. Gain is control error minus latest error. Use unrounded
binary64 scores. Print per-link errors in B order, hours, pooled
wins/losses/ties and counts within 100 ms inclusive.

As a time control move the **entire** three-reading comparison
back by k = 1..60 minutes using d[k], d[k+1] and d[k+2]. Leave H,
targets, cases and weights fixed. This preserves paired local motion
at each age. It need not preserve the exact dive phase. Report the
median of the 60 gains separately for each contrast and how often
a shifted gain ties or exceeds the latest one. Overlapping shifts
are dependent. These counts are descriptive.

Require both gains to reach 10 ms (15 m at c, as in #4406), both
to exceed their respective shifted medians, and both to stay strictly
positive after dropping each calibration hour (refit) or each test
hour (rescore). A miss retires this specific added-value prediction
here. For each gain report the 2.5th and 97.5th percentiles (linear
interpolation) of the means of all 6^6 ordered draws of six paired
test hours with replacement, keeping H frozen. This measures hour
sensitivity on one encounter. It cannot quantify population uncertainty.

## Challenges only

- Verify the three parent scores to 0.001 ms. For fixed range take
  medians of c y as above. Across ages 0..60 compare holding H with
  recalibrating separately from d[k]. Report all ages, minima and
  counts strictly beating age zero, without tuning the decision.
- Repeat both primary gains at H fitted to d[1] and to d[10]. Repeat
  with 2 ms matches rebuilt from scratch (expect 21 and 20 links,
  zero reversed). Report mismatches.
- Change only the target to abs(a - x - 4230 - offset - ppm * 1e-6 * x)
  and refit H on early links for each setting. Separately use offsets
  -0.110 and +0.110 s at zero drift and every integer from -50 to
  +50 ppm at zero offset. Report how often both gains reach 10 ms.
  Keep depth cutoffs fixed. These are stresses, not clock estimates.
- Count test lags below abs(d[0])/c, including the count short by
  more than 30 m in range, under nominal timing. Clock errors, a
  source elsewhere, bad links or indirect paths remain possible.
  No sensitivity can rescue a miss. Independently recount the links,
  pressure history, hourly contrasts, shifted controls and decision.

Use [the parent inputs and versions](../depth-delay/README.md#replay).
Python 3.12 with NumPy 2.2.6, pandas 2.3.3, xarray 2025.6.1 and rdata
1.1.0. Run from the repository root with the data directory in D.

```sh
python -I experiments/depth-age/test_method.py &&
python -I experiments/depth-age/age.py "$D"
```

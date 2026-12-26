# T-3063 · Do the two timing links persist?

[Report](../../../theories/current/two-track-minutes.md#checks-on-the-same-recordings) · [Code](check.py) · [Counts by date](result.txt) · [Cases for review](cases.csv)

**Exploratory reanalysis, 25 December 2026.** The 143 full-minute results and related studies were known. We wrote the timing, delay, pulse and depth rules locally before their follow-up scores, then added the direction rule before computing its scores. These were never publicly preregistered. The spacing model and the shortlist for manual review came after seeing results. The [original plan](../plan.md) and its [score](../result.txt) stand.

## Replay

Run the [primary instructions](../README.md) from the root, then continue in the same shell. The same nine files and versions apply. Add the [recorder catalogue](https://github.com/lemonleks/whales2human/blob/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d/experiments/whale-minutes/recorders.csv) from [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986). The script checks the original hashes and the catalogue SHA-256 `637fe5fc14e8ea93b43a0b6aef68ae3355b984a856d78b776a1943786c976da1`.

```sh
curl -fsSL "$base/$w/recorders.csv" -o "$d/$w/recorders.csv"
python3 -I "$p/followup/test.py"
python3 -I "$p/followup/check.py" "$d" "$d/recheck" > "$d/recheck.txt"
diff -u "$p/followup/result.txt" "$d/recheck.txt"
diff -u "$p/followup/cases.csv" "$d/recheck/cases.csv"
```

Expect passing [boundary tests](test.py) and two empty diffs. The test script needs Python and PyArrow but no data. The analysis also writes local per-minute decisions (`windows.csv`), detailed cases (`shortlist.csv`) and summaries (`results.json`, `geometry.json`). There is no manual scoring. Only the aggregate results and ten derived locators are tracked.

## Unit and choice of links

Rebuild the [fixed panel and full test](../plan.md#fixed-panel) on ADEON at Blake Escarpment using A = BLE2018-384 (subtract 51 s) and B = BLE2019-705. Require 570 full windows, 228 A candidates and 143 full successes. See the [source credits](../README.md), [#1600](https://github.com/DenisSergeevitch/whales2human/pull/1600) and [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968). Only clicks labelled non-echo enter. Earlier filtering can remove ambiguous clicks without eliminating all reflections.

The original screen accepts any qualifying pair of links. For the checks below always take the lexicographically first valid quartet of numeric track IDs (A1, B1, A2, B2) with A1 < A2, separately for the early and full tests. Each ID is local to one recording and device. Multiple quartets qualify in 64/143 full windows and 42/114 early windows. Never switch to a different quartet to rescue a score.

Count by corrected UTC start date and distinct A/B recording pairs. For sensitivity, omit each date contributing a denominator and recompute the pooled fraction. Split at 5 November 2019 UTC because of the change in A tilt discussed in [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) and [#2986 discussion](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8073766643). On the two original file dates, tabulate both daily `kind=sperm` and, separately, any positive `jasco_pilot`, any missing if neither positive, or two explicit zeros. These strata can overlap. See [#3035](https://github.com/DenisSergeevitch/whales2human/pull/3035) for species uncertainty.

## Timing in the next 30 seconds

Inspired by [#1612](https://github.com/DenisSergeevitch/whales2human/pull/1612), [#3032](https://github.com/DenisSergeevitch/whales2human/pull/3032) and [#2330](https://github.com/DenisSergeevitch/whales2human/pull/2330). Start with all 228 A candidates irrespective of full success. Preserve whole-minute track activity and directions. Rebuild mutually unique links using only times in [0,30) s on both devices. Use the [same peak and one-to-one rule](../plan.md#confirm-a-pair) with six instead of twelve for both counts. Keep the 15° separation on each recorder and require one common 10 s bin of matched A times. Freeze each chosen link's median A minus B time.

Use [30,60) s on both sides. Match in increasing time, earliest compatible unused partners, within **±15 ms inclusive** of that link's frozen median. Require six matches per link and at least one common 10 s bin on A. Compare with swapping B partners while retaining the two offsets, then separately rolling all B times by +10 or −10 s modulo the second half only. Require at least half the early windows to pass, successes on three or more dates and more successes than each control. Report the full 228 denominator too. Whole-file tracking and minute-wide screening make this a conditional matching check.

## Difference between the two delays

Following [#1600](https://github.com/DenisSergeevitch/whales2human/pull/1600), [#2812](https://github.com/DenisSergeevitch/whales2human/pull/2812) and [#2788](https://github.com/DenisSergeevitch/whales2human/pull/2788), start from the full-window quartet in each of 143 minutes. In each of six 10 s bins on A with at least two matches per link compute

`d = median(A1 − B1) − median(A2 − B2)`.

A constant common clock offset cancels. Require at least three eligible bins, an absolute median of at least 5 ms, three or more bins with the median's strict sign, and median absolute deviation from the median at most 3 ms.

For each link separately, split its ordered matches into odd and even positions, restarting in every bin. Treat the two halves as two links and apply the same rule. Count a sham hit if either evaluable split passes. Compare on minutes with a measurable real difference and at least one measurable split. Require real successes in at least half of all 143 minutes on at least three dates, and at most 5% sham hits on at least 30 comparable minutes spanning three or more dates. This control only tests alternating splits of one path.

## Pulse spacing and depth

Adapt [#2671](https://github.com/DenisSergeevitch/whales2human/pull/2671) and [#2788](https://github.com/DenisSergeevitch/whales2human/pull/2788) to the published whole-track `pulses` values, without alternative peaks. Count each selected quartet once within each file pair. Require all four values in hundredths of a millisecond. Both A/B gaps within the proposed links must be strictly below 0.10 ms and all four gaps across links strictly above 0.30 ms. Repeat at 0.50 ms and with B partners swapped. The four complete quartets are too few to assess identification. Daily classification also uses pulse information.

For depth see [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968), [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), [#3016](https://github.com/DenisSergeevitch/whales2human/pull/3016) and [#3034](https://github.com/DenisSergeevitch/whales2human/pull/3034). Match each A minute to the closest corrected B minute centre within 30 s, earlier on a tie. Use the same IDs and abstain if any depth is missing. Do not search adjacent minutes for missing values. Require both A ranges at most 4 km and an absolute A depth gap of at least 100 m. Score the same depth order with a gap of at least 50 m on B, then swap B partners. Require at least two thirds passing, at least three success dates and at least ten eligible file pairs. Depth estimates share the acoustic observations and depend on echo geometry.

## Can one horizontal bearing explain both paths?

A stationary source and its ideal reflection in a flat horizontal surface share an azimuth. Following [#2591](https://github.com/DenisSergeevitch/whales2human/pull/2591), [#2370](https://github.com/DenisSergeevitch/whales2human/pull/2370) and [#2812](https://github.com/DenisSergeevitch/whales2human/pull/2812), choose one pair of matches in each bin, minimising the gap between the two A times, then the first A time and then the second. Require a gap at most 250 ms. Use their linked B clicks. Count coverage before comparing angles.

For assumed 3D direction error ε and elevation h, the azimuth half-width is `asin(sin ε / cos h)`. A missing direction or |h| ≥ 90° − ε gives no separation. Require the shorter azimuth arc to exceed the sum of both half-widths on each device in at least three common bins. Use ε = 5°, also 3° and 10°. These are assumptions, not measured error bounds. Rough surfaces, bottom reflections, motion and tracking errors remain possible.

The joint counts require late success with exactly the full quartet, a stable delay difference and the angular test at 5° or 10°. For review, intersect the 10° result with the depth-order success. Flag a case as `priority` only if both early and full choices are unique. These filters share observations and cannot be multiplied as independent evidence.

## Geometry after seeing the delays

The 148 ms contrast on 31 October motivated this check. Use all full quartets with three measurable bins (141 minutes), including unstable cases. The catalogue coordinates give 89.037 m by haversine with Earth radius 6,371 km. Compare with acoustic estimates of about 250 m in [#3034](https://github.com/DenisSergeevitch/whales2human/pull/3034) and [280 m in the earlier analysis](https://github.com/abarsegov/whales2human/blob/93a27fa7982a328e0b2499bc7b6176e909a5ec08/experiments/adeon/lander-moved.md#L13). These studies use overlapping material.

For straight direct paths with constant common clock error, spacing L metres and sound speed 1.5 m/ms, each travel-time difference is bounded in magnitude by L/1.5. Their difference therefore satisfies `|d| ≤ 2L/1.5` ms. Count exceedances at 89, 250 and 280 m with both zero and 10 ms extra tolerance. Flag the two minutes beyond the last, most permissive bound as `check_lag`.

For each matched B click with local bearing b and elevation h use the horizontal vector `(cos h cos b, cos h sin b)`. Within each measurable bin take the mean for link 1 minus the mean for link 2. Take componentwise medians over bins for x, and the median bin d in ms for the outcome. Fit `d ≈ β · x` without intercept by least squares with equal total weight per UTC date and equal weights within date. At equal receiver depths in a plane-wave model, `1.5 × norm(β)` is an effective spacing in metres.

Leave each eligible date out in turn. Use the other dates to fit β. Compare its predictions on the omitted date with the same orientation rescaled to 89 m, reversed sign and zero. Pool absolute errors across held-out minutes, reporting the median and the count within 10 ms inclusive. Report the fit on all dates separately. Directions and delays derive from the same matched clicks. The model cannot establish a surveyed position.

In [cases.csv](cases.csv), recording stamps are file keys, minute indices are zero-based, and `start_utc` includes the A clock correction. Depth differences and delay contrasts are signed link 1 minus link 2. Empty depth fields mean unavailable. The forecast is the prediction with that date excluded. The five other depth cases have multiple choices at one or both selection stages.

# The annual profile misses the constant-speed benchmark

@antonakulov with OpenAI Codex, 26 December 2026 UTC. Exploratory audit of spent [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) recordings. [Plan frozen](plan.md) at `1678eee2663e02c30ea4bf4df1a26f37dd907962`. All three reserved deployments are now spent for this question.

**The specified large-artifact prediction failed.** Across three held-out recorders the median angular error was 0.7923 degrees with stratification, 0.7839 at the constant selected on development data and 0.9327 with the gradient reversed. Stratification won at Savannah and lost on both Blake deployments against the tuned constant. Refitting moved many estimates deeper than the recorder. The wide-pair statistic changed substantially, but the model that changed it did not win the fit test.

This narrows one explanation of [shared depth](../../discoveries/shared-depth.md). It cannot validate individual depths, remove the uncertainty in [shared hour](../../discoveries/shared-hour.md), test listening or settle what happens during a moving front. [T-3136](../../discoveries/bent-sound.md) already considered bent rays for whole hunts. Here the unit is a track-minute with a reconstructed return. No new whale encounters were collected.

## What was measured

An unknown depth and range must explain two elevations and one delay. Each model fits the delay by construction, so RMS is the root mean square of the two remaining angular errors, in degrees. A smaller value indicates better internal agreement. Delay is never a second independent win. A common error in both angles can be absorbed by moving the source. Neither elevation has an independently measured source position.

The [#2986](../../tools/whale-minutes.md) single-click release flags echoes without their direct partner. We reconstructed matches from times and bearings by the [frozen rule](plan.md#measurements-and-eligibility). The proxy has different assignments from the original detector. Unique timestamps within a selected delay cluster cannot rule out competing echo trains, aliasing by a click interval, off-axis arrivals or split tracks. The nominal screen already favors the straight model. There was no recording-level audio reprocessing, clock recalibration, species confirmation or claim of coverage outside selected minutes.

| Split and device | Git minutes | Clean | Linked | Height | Nominal | Common | Files | Date groups | Returns kept |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DEV BLE508 | 11,359 | 11,359 | 6,106 | 5,879 | 4,905 | 4,905 | 293 | 18 | 168,373 |
| DEV SAV509 | 1,537 | 1,430 | 554 | 447 | 291 | 291 | 67 | 17 | 9,727 |
| Held BLE501 | 1,313 | 1,313 | 781 | 750 | 592 | 591 | 136 | 29 | 16,404 |
| Held BLE705 | 10,605 | 10,294 | 5,846 | 5,813 | 5,594 | 5,594 | 524 | 46 | 203,938 |
| Held SAV679 | 606 | 606 | 233 | 216 | 157 | 157 | 45 | 17 | 4,362 |

Columns through Common are successive filters. One BLE501 nominal survivor lacked an interior Snell fit. The remaining 6,342 holdout track-minutes represent 705 recording starts and 88 distinct grouped dates across sites, with 224,704 assigned direct-return links. Each link belongs to a local track, not a known individual. BLE384 was inventoried only. The split and start-date ranges are in the [plan](plan.md#prior-knowledge-and-partition).

## Fit and excursions

Use the four speeds in this order throughout the tables of counts: 1500, 1530, Snell, reversed. The constant-speed grid minimized the average of two DEV medians at 1530 m/s, the upper edge (1.06219 degrees, versus 1.12355 at 1500). It is the best tested DEV value, not a measured local speed or a continuous optimum. The velocity profiles run from 1537.90 to 1495.60 m/s at BLE and 1537.96 to 1498.28 at SAV. Reversing the signed gradient around the depth mean preserves its magnitude at each depth.

| Split | 1500 | 1530 | Snell | Reversed | Outside the recorder column, same denominator |
|---|---:|---:|---:|---:|---|
| DEV BLE508 | 0.8541 | 0.8064 | 0.9938 | 1.0444 | 67, 92, 807, 16 / 4,905 |
| DEV SAV509 | 1.3930 | 1.3180 | 0.8646 | 1.6200 | 2, 2, 16, 0 / 291 |
| DEV median | 1.1235 | 1.0622 | 0.9292 | 1.3322 | 69, 94, 823, 16 / 5,196 |
| Held BLE501 | 0.8211 | 0.7839 | 0.8866 | 0.9327 | 22, 26, 72, 7 / 591 |
| Held BLE705 | 0.6327 | 0.6133 | 0.7923 | 0.8338 | 17, 21, 258, 2 / 5,594 |
| Held SAV679 | 1.1172 | 1.0901 | 0.7200 | 1.6262 | 0, 0, 4, 0 / 157 |
| Held median | 0.8211 | 0.7839 | 0.7923 | 0.9327 | 39, 47, 334, 9 / 6,342 |

The holdout Snell loss relative to 1530 is +0.00836 degrees. This is a difference of medians taken separately across deployments. BLE705 supplies the Snell median and BLE501 the constant median. The excursion rate **rose from 0.615% to 5.266%** instead of falling by at least 25% relatively. Depths beyond the receiver can be real on a slope. A mathematical continuation of the lowest gradient is especially uncertain there. Even the reversed profile has fewer excursions while fitting the angles poorly.

| Held nominal range | Track-minutes | Predicted change in direct angle | Snell minus straight depth | Observed minus fitted straight direct angle |
|---|---:|---:|---:|---:|
| Below 2 km | 947 | +1.413 degrees | +42 m | -0.080 degrees |
| At least 2 km | 5,395 | +3.075 degrees | +178 m | -0.494 degrees |

Both prespecified signs passed for the model medians. The last column goes the other way and is only diagnostic. The first angle change is computed at the same nominal location, the depth change after refitting. A predicted sign by itself provides no validation against an external depth.

## Wide pairs above 20 degrees

The excess is a mean product after subtracting the product of two other-date means matched on nominal range. All four use the nominal deployment center and spread. The symmetric Pearson correlation uses each pair in both orders, on deployment-standardized depths for pooling. It includes pairs lacking donors. The excess can exceed one and can rise as correlation falls because depth spread, offsets and their dependence on range change. The nominal controls are held fixed.

| Split | All / supported / supported date groups | Pearson r, four models | Excess, four models |
|---|---|---|---|
| DEV BLE508 | 2,148 / 2,093 / 8 | .485, .485, .205, .507 | .487, .517, .980, .289 |
| DEV SAV509 | 22 / 7 / 2 | .440, .437, .599, .485 | .213, .188, -.556, .395 |
| DEV pooled | 2,170 / 2,100 / 10 | .485, .485, .211, .507 | .486, .516, .975, .290 |
| Held BLE501 | 108 / 100 / 9 | .729, .730, .694, .715 | .932, .974, 1.348, .675 |
| Held BLE705 | 3,486 / 3,458 / 21 | .434, .433, .218, .490 | .189, .203, .646, .089 |
| Held SAV679 | 4 / 0 / 0 | -.971, -.973, -.253, -.780 | No support |
| Held pooled | 3,598 / 3,558 / 30 | .446, .445, .239, .499 | .210, .225, .666, .106 |

The excess shifted **+0.45642**, beyond the 0.03 threshold. All supported holdout pairs came from BLE, 97.2% from 705. Among all 3,598 wide pair-minutes, at least one real estimate fell outside in 41, 48, 351 and 13 respectively. Among 3,558 supported pairs, at least one donor did in 3,228, 3,243, 3,535 and 62. A single donor can affect many pairs. Estimated depths outside the interval stayed in the standardized products. No post hoc clipping.

## A separate check on the actual #3134 tables

The [T-2370 follow-up](../../theories/current/wide-pair-sound-speed.md) used at least 20 degrees on track bearings, different tracks and a fixed-range effective delay. The [six source tables](../recheck-echo-speed/plan.md) yielded 2,538 complete, 2,361 donor-supported, 2,360 corrected after one missing join. **77** had a real excursion, **1,063** a donor excursion, **1,064** either, including 76 with both. Treating 1,064 as pairs with a real source outside would greatly overstate the issue.

Requiring same-deployment controls again removed 8 BLE508 and 9 BLE501 pairs. Two remaining parent pairs outside BLE/SAV are out of scope. No supported BLE/SAV range was lost. The same three-device table below uses the nominal effective delay compared with the delay for a source at recorder depth. A delay beyond that boundary is a diagnostic of the assumed geometry. No angle or independent delay is recoverable from those rows.

| Split | Parent to eligible | Real flags | Donor flags | Either |
|---|---|---|---|---|
| DEV BLE508 | 1,017 to 1,009 | 73, 202, 474, 38 | 905, 952, 1,009, 520 | 907, 960, 1,009, 529 |
| Held BLE501 | 107 to 98 | 3, 14, 30, 0 | 51, 94, 98, 0 | 54, 94, 98, 0 |
| Held BLE705 | 1,234 to 1,234 | 0, 10, 37, 0 | 0, 896, 986, 0 | 0, 899, 990, 0 |
| Held pooled | 1,341 to 1,332 | 3, 24, 67, 0 | 51, 990, 1,084, 0 | 54, 993, 1,088, 0 |

There are no SAV cases in this supported subset. No substitution of new pair IDs into old observations. These reconstructed delays cannot test the fit of an echo.

## Uncertainty and time variation

| Omission | Snell minus tuned RMS | Snell minus reversed | Relative excursion reduction | Excess shift |
|---|---:|---:|---:|---:|
| BLE501 | -.09559 | -.47383 | -14.412 | +.45756 |
| BLE705 | -.13374 | -.47615 | -2.455 | +.41684 |
| SAV679 | +.14083 | -.04378 | -7.462 | +.45642 |
| One grouped date, min to max | -.06529 to +.07333 | -.21406 to -.04742 | -8.517 to -6.308 | +.34706 to +.54125 |

[All deletions](influence.csv) keep donors, learned speed and scales fixed. A negative reduction means an increase. Omitting 8 June 2020 reverses the constant comparison, while omitting 31 March 2018 widens the loss. These are influence ranges, not confidence intervals. Three deployments, two sites and known outcomes cannot establish transfer. The frozen sample gates passed. The strict RMS gate failed even though the sign and absolute excess-shift gates passed.

Daily OLS slopes in m of median estimated depth per m/s of modeled surface minus 500 m speed, with equal matched dates and separate intercepts, were as follows.

| Device | Dates | 1500 | Snell |
|---|---:|---:|---:|
| DEV BLE508 | 15 | -24.62 | -50.90 |
| DEV SAV509 | 15 | +4.60 | +4.95 |
| Held BLE501 | 22 | +13.95 | +15.32 |
| Held BLE705 | 53 | -5.63 | -3.16 |
| Held SAV679 | 17 | -6.77 | -10.15 |

The expected negative slope changes sign across deployments. The dates here are start dates before midnight grouping. HYCOM is a model at two depths, one sample approximately daily, with missing dates and a grid change. These unadjusted associations can reflect prey, range mix, seasonal sampling or habitat. They do not measure six-hour changes. The ray fit uses a fixed climatology throughout. A decisive next check would use independently known source positions and simultaneous profiles, with linked direct and reflected arrivals and enough wide pairs at SAV.

## Validation and corrections

[Primary](snell_audit.py) integrates linear layers with a chord and inverse hyperbolic sine time, using 4,097 slownesses. It solves circular arcs analytically in the deepest layer. [Recount](recount.py) reads source files afresh, indexes echoes by bisection, integrates in vertical slowness using log ratios with 6,001 slownesses and uses eight-point Gauss-Legendre quadrature on the lower arc. It rebuilds donor pools and the historical joins from scratch, without importing the primary or reading its outputs. Both check all 38 SHA-256 values. This is computational verification on the same data.

For each H and both gradient signs, synthetic on-grid (depth, range) pairs (100,800), (450,1500), (650,2000) m round-tripped. The largest absolute check error including the 1500 m/s comparisons to the pinned [place](../whale-minutes/place.py) and [lander](../adeon/lander.py) functions was below 1e-9, against 1e-6 required. The former uses both angles, the latter just one. Their agreement here applies to noiseless common cases. Independent forward delays and angles also agreed within 1e-12 on those cases plus (H,4500) and (H+150,3200). Grid precision is not field accuracy.

No new cutoff or repeat model selection. The first recount used 1.670 rather than 1.675 times 10^-7 on the quadratic depth term and floating comparison at exactly 20 degrees. It returned 0.792315 degrees and 3,599 wide holdout pairs, excess shift +0.456596. Correcting the coefficient and comparing published tenths as integers restored the original 0.792304, 3,598 and +0.456419. The original primary donor-only display mixed boolean objects with missing values and undercounted (3,222, 3,237, 3,529, 58). Integer flags fix that display. Corrected donor counts above are from the independent recount. A synthetic tally checked the repaired aggregation including missing support. Fit, real excursions and excess were unaffected. All 128 primary and recount omission vectors agreed to within 5e-12. No new split was opened.

## Inputs, credit and replay

[Manifest](inputs.tsv) columns are SHA-256, use, filename and URL or git at base `c8df707ac1229b0bf98614b11d9ed48c404cf089`. Accessed 26 December 2026 UTC. No audio or external observations redistributed.

- **SADEON**, University of New Hampshire and JASCO Applied Sciences (2020), [NOAA archive](https://doi.org/10.25921/0ysj-0c90), NCEI terms. @abarsegov derived tracks and geometry, @lemonleks released [#2986](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), release 497422761 revised 25 December 2026. Git contributor code is MIT. No separate redistribution grant assumed for the click tables. Credit @NikitaZhidkov for the wide-pair design and @SeiOkami for [#3134](https://github.com/DenisSergeevitch/whales2human/pull/3134).
- **SWOA23**, Reagan, Boyer, García, Locarnini, Baranova, Bouchard, Cross, Mishonov, Paver, Seidov, Wang and Dukhovskoy (2023), [World Ocean Atlas 2023](https://doi.org/10.25921/va26-hv25), NOAA NCEI accession 0270533, annual 1955-2022 decadal average, quarter-degree analyzed temperature and salinity, February 2024 CSVs. [NCEI citation terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc%3ANCEI-WOA23). [Mackenzie (1981)](https://resource.npl.co.uk/acoustics/techguides/soundseawater/underlying-phys.html) with depth in metres. BLE501 uses the BLE station cell despite blank coordinates in its recorder row.
- **SHYCOM93**, HYCOM Consortium and US Navy Fleet Numerical Meteorology and Oceanography Center, [GOFS 3.1 analysis](https://www.hycom.org/dataserver/gofs-3pt1/analysis), GLBv0.08 and GLBy0.08 expt_93.0 ts3z. Public release, distribution unlimited per [archive attributes](https://tds.hycom.org/thredds/dodsC/GLBy0.08/expt_93.0/ts3z/2019.das). Seven ASCII subsets, temperatures and salinities scaled by .001 plus 20, hours since 2000-01-01. Separate from the earlier [SHYCOM reanalysis](../../SOURCES.md#shycom-ocean-currents-from-a-global-model) ending 2015.
- **SADEONP**, Jennifer Miksis-Olds and Bruce Martin (2018), [EN615 v1](https://doi.org/10.6084/m9.figshare.7406672.v1), inventory only. The [ledger](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) says CC BY 4.0, the [Figshare API](https://api.figshare.com/v2/articles/7406672) returned null license fields. No redistribution assumed. The moored half-hour records do not give a vertical profile. Metadata lists BLE 872 m, we preserve #2986's 868 m. The [Argo Atlantic directory](https://data-argo.ifremer.fr/geo/atlantic_ocean/2019/01/) was reachable, no float selected or used.

From the repository root in a Bash shell, with Python 3.13, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2 and PyArrow 27.0.0 installed, run the following. Rerun only with matching inputs. A changed live subset is a different version.

```bash
D=experiments/ble-snell-refraction
C=/tmp/w2h_wave_3_cache
mkdir -p "$C"
while IFS=$'\t' read -r sha use file url; do
    test "$url" = git && continue
    test -s "$C/$file" || curl -fgLsS --retry 3 "$url" -o "$C/$file" || exit 1
done < "$D/inputs.tsv"
python -IB "$D/snell_audit.py" "$C" dev
python -IB "$D/snell_audit.py" "$C" holdout 1530
python -IB "$D/recount.py" "$C"
```

Expect 5,196 DEV minutes and 6,342 held, 3,558 held supported pair-minutes and 2,360 parent cases. Boundary arrays give parent, supported and interpolable counts then real, donor and either in the stated model order. No manual assignments.

## Post-hoc diagnostics — does not change the pre-registered verdict

These three checks were chosen after seeing the results. They reuse the same 6,342 held track-minutes, assignments, models and donors. No threshold below enters the decision. After fetching the inputs above, run `python -IB experiments/ble-snell-refraction/posthoc_diagnostics.py "$C"` from the repository root. The [script](posthoc_diagnostics.py) checks the input digests and reproduces the frozen counts and contrasts before reporting the pooled diagnostics.

### Why the excess rose

On the same 3,558 supported pair-minutes, change the centering first, then the scale. Compute each mean and population standard deviation (SD) over all retained track-minutes of that deployment. Apply the same transformation to both real and donor depths.

| Depths | Mean used | SD used | Excess |
|---|---|---|---:|
| 1500 | 1500 | 1500 | +0.20962 |
| Snell | 1500 | 1500 | +0.66604 |
| Snell | Snell | 1500 | +0.29251 |
| Snell | Snell | Snell | +0.22794 |

Of the +0.45642 rise, **+0.37352 (81.84%) disappears on recentering alone**. Changing the SD accounts for another +0.06457 (14.15%). With each model in its own units the difference is +0.01833 (4.02%). This decomposition depends on the stated order. BLE705 supplies 3,458 supported pairs. Its mean depth rose by 191.6 m and its SD rose from 190.1 to 215.6 m.

A uniform offset alone need not raise excess. In the real product minus the donor product, the squared offset cancels. The remaining term is the mean shift in nominal SD units times the difference between the sum of the two real scores and the sum of their two donor means. The script verifies that identity. A large change therefore reflects both a shift of origin and an imbalance between focal and donor depths.

### Why pair correlation fell

Across all 6,342 track-minutes, the correlation of depth in metres with **the same nominal range** moved from -0.569 to -0.057. Using Snell's refitted range for Snell depths gives -0.083. The table below counts each wide pair once, uses both orders and keeps the original deployment-standardized depths. Tracks in several pairs contribute several times. Each two-value column gives 1500 then Snell.

| Pair sample | Pairs | Correlation of nominal ranges | Depth with own nominal range | Pair depth r | Pair r after removing linear range trend |
|---|---:|---:|---:|---:|---:|
| All wide pairs | 3,598 | +0.634 | -0.635, -0.052 | +0.446, +0.239 | +0.235, +0.232 |
| Both nominal ranges below 2.5 km | 651 | +0.222 | -0.162, +0.026 | +0.220, +0.229 | +0.230, +0.227 |

For each row and model, fit one least-squares line with intercept to the pooled pair endpoints, predicting depth score from that endpoint's nominal range. Correlate the two residuals in each pair. The original gap of 0.207 falls to 0.003. Nearby pairs also show little gap without adjustment. The new 2.5 km cutoff is separate from the planned 2 km sign check.

Partners tend to be at similar estimated ranges. A strong shared depth trend with range can therefore raise the straight-ray correlation. Snell removes much of that trend here. Both coordinates come from the same arrivals, and true hunting depth could also vary with range. These diagnostics cannot identify which depths are closer to reality.

### What five profile nodes miss

At every native WOA23 level from 400 to 700 m, recompute Mackenzie speed from the original annual temperature and salinity in the same two cells. Subtract the frozen linear segment from 300 to 850 m at BLE or 300 to 800 m at SAV. Average by trapezoidal integration over depth divided by 300 m, since level spacing changes.

| Site | Levels | Native minus linear, min to max (m/s) | Depth-weighted mean (m/s) | Largest deficit at |
|---|---:|---:|---:|---:|
| BLE | 9 | +3.41 to +5.89 | +5.16 | 500 m |
| SAV | 9 | +0.76 to +3.98 | +2.42 | 650 m |

The sparse profile understates speed throughout the sampled layer, more at BLE. A single slope spreads the bending over different depths than the native profile would. This is a plausible contributor to the BLE losses against 1530 and the smaller error on SAV679. The offsets alone cannot establish the sign or size of a ray-fit change. No finer-profile fit was selected or scored here.

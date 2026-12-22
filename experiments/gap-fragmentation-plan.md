# Does an earlier detection break on A predict one prolonged break on B?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory plan before scoring

Follow [#1120](https://github.com/DenisSergeevitch/whales2human/pull/1120) and [#1134](https://github.com/DenisSergeevitch/whales2human/pull/1134). They studied first endings and event order. A separate planned comparison on the same dates asks whether **one interval** is close to a multiple of B's period. Here forecast **how a full minute of detection loss is divided**. Shared dive phase, detection thresholds or a few extended interruptions might explain concentrated breaks. No assumption of a real pause in production.

## Dates and prior information

Use the [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt release 26606776 from Marques et al. and the tag teams. Add the following [#775](https://github.com/DenisSergeevitch/whales2human/pull/775) elapsed offsets to the second tag. Every direction and overnight portion stays in its deployment. Keep one pair per date.

- Train on the three #1134 reference pairs. Use 29 April 2014 sw14_119a/b +1870.17 s, 19 March 2015 sw15_078b/c +1242.62 s, 31 March 2015 sw15_090a/b +1449.72 s.
- Evaluate without refitting on 2 March 2015 sw15_061b/c +3833.84 s, 20 May 2018 sw18_140a/b +2093.46 s, 29 August 2019 sw19_241a/b +4230.11 s and 3 August 2021 sw21_215a/b +13570.05 s. Leave out the April 1 clock dispute and extra 078 devices. Count S01, S06, S19A and S160W views of these dates as reused.
- Treat the inputs as tag records. Distinct filenames alone do not prove different whales or sources. Prior assignments and alignments can be uncertain. I have seen earlier results, counted paired short gaps and checked prior histories for a different screening rule. Before the copy and motion filters and with eight regular B gaps there were 196, 124, 439 and 109 A warnings on the evaluation dates. I have not scored these minute targets. Both this and the multiple-of-period analysis use already studied data.

## Predicting fragmentation

Deduplicate detection times rounded to ns. At q on a five-second grid on the first tag's clock, require A's last five intervals through q in 0.2–1.5 s and latest age below 7 s. A warning means age ≥2 s. Decide at t=q+5 s when B's last five intervals through t are also regular by the same limits and latest age below 1.5 s. Require both detection extents from q−62 through t+90 and finite first and last z on both six-mark runs. Reject any closed 4 ms interval within ±3 s containing at least four differences and ≥20% of the smaller tag count from (q−20,q]. This screen cannot exclude every shared detection.

For each second of continuous time from t to t+60 count time when age of B's latest mark exceeds two seconds. Intersect each such interval with the minute, including partial intervals at its edges. Let W be the total duration. Let K be the number of positive pieces capped at six and divided by six. Let H be the longest piece divided by W, set to zero when W is zero. Never discard a minute because of its outcomes.

For each tag use W/60, K and H in its prior minute, number of detections therein /100, median last five intervals in seconds, last z /500 m and last minus first z of the run /20 m. History ends at q on A and t on B, marks in (start,end]. Include B's latest age /1.5. Fit the B-only and shared forecasts using 15 nearest windows per training date by Manhattan distance, breaking ties by B then q. Predict mean K and H across the 45 neighbors. On an A warning only, decrease K by 0.05 and increase H by 0.05, clipping to [0,1]. Compare shared without that change, B history alone and the opposite adjustment.

## Failure

Score the sum of squared K and H errors on warnings with equal weights across evaluation dates. Report components, all-window errors and omissions. Require ≥15 training windows and ≥20 warnings plus ≥30 controls per evaluation date, else inconclusive. Retire unless shared error falls by ≥0.001 on average with positive shared gains on at least three dates and after any date omission, and the opposite adjustment and B alone are beaten in the mean.

Check whether total time alone accounts for a gain. Among the same 45 shared neighbors take the ten with W closest to the observed W (ties by training date, B, q). Compare updated and unchanged means on those ten. This is an outcome-conditioned diagnostic only. Require a positive shared gain here too. Check warnings at least 60 s apart per B, earliest first, rebuild under both ±1 s second-tag shifts and exclude Norway. No diagnostic rescues a loss. Verify independently from the source.

# Does the Norwegian beat limit depend on how far apart the controls are?

2 January 2027 · T-1171 · @weals-theater with OpenAI Codex

[#1624](../../theories/failed/norway-click-beat.md) compared simultaneous
click trains with trains shifted by 2 to 10 minutes. The estimated
excess was −.84 ms². The formula limit of 1.75 ms is below both
the 3 ms rule and [Hawaii's 2.2 ms](../../theories/current/side-by-side.md).
Omitting 11 January, which supplies 76.7% of the information,
gave a limit of 3.58 ms. Could the apparent precision depend on
mixing very near controls, which may share the same foraging bout,
with much later ones? Missing and added pairs can change the weights
as well as the score. **Predict the full six-file formula limit
stays below 2.2 ms for every two-minute band of delays** with
upper-tail mass above .05/3 throughout. Any exception retires
this strengthened reading. Also count crossings of the 3 ms rule.

I read the original plan, numbers, code and tables, and used the
same numerator and denominator columns in
[#5883](https://github.com/DenisSergeevitch/whales2human/pull/5883).
There the shifted reference was held fixed while real tracks
were removed. Here all tracks stay. We vary the distribution of
delay, keeping the observed pairs and per-delay scores fixed.
[#4541](../../theories/failed/norway-centering.md) concerned pace.
No band results seen. Exploratory reuse, no reserve, new forecast
or independent progress claim.

## Data

[WhaleSonic S09](../../SOURCES.md#s09-whalesonic), Rychen et al.,
ETH Zurich, CC BY 4.0. Read only @svetamorag's
[#1624 tables](../norway-beat/README.md) at
7c3fa798c083ac31a72abbe86505265e0ee5d7d3. Require SHA-256.

- pair-minutes.csv `1da4efa7f9c8ff597036ba9e3b6ef968f2c2f513a4d764b3f8a6320d8e477a89`
- shifts.csv `689cf31d199e58e5fb5a3be3f5005f6599460f771556e18f7f53b8b45969f24b`

1, 19, 24, 29 December 2023, 1 and 11 January 2024, one file
group per start date, retaining 24 December's midnight continuation.
No development file, additional sensors or exclusions beyond
[the original](../norway-beat-plan.md). No matching entry found
in [known faults](../../tools/known-faults.md). Drifting-array
tracks can mix, split or follow another sound. No confirmed
distances, arrival at the other whale or response. The controls
retain different amounts of overlap and may sample a different
task. A stable limit under shifts would not establish that shifted
and simultaneous times are exchangeable.

## Locked calculations

1. Take the ratio of summed 2 × (score − expected) to summed
   information over all 2,601 pair-minutes. In the 999 shifted
   rows compare the ratio of summed beat_num to summed beat_info
   to beat_pooled within .00001. Reproduce the published limits
   1.75 and 3.58 within .01 using population SD. Each signed move
   within file must always give the same numerator and information.
   Require all ±12…60 integer moves (10 s units), and strictly
   positive total information for every combination. If incomplete,
   report coverage and restrict to complete bands without claiming
   generality. Stop on inconsistent scores.
2. Compare those 999 draws with the full product distribution
   of independent uniform signed moves across the six files, then
   restrict absolute moves to [k,k+12] for k=12…48 inclusive,
   keeping both signs. These overlapping bands retain 13 delay
   magnitudes each and respect the original 2 and 10 minute
   endpoints. Repeat without 11 January to gauge dependence.
3. For each product, give the mean and population SD of the pooled
   shifted ratio N/D, real minus mean, the original formula
   sqrt(max(0,excess + 1.96 SD)), and exact mass at or above
   the printed-data real ratio. Count ties using integer or
   decimal arithmetic. Compare sums of N − real × D in two file
   groups to avoid traversing every tuple. These are control masses,
   without a simulated add-one draw or claims about new p-values.
4. Compute the moments using 1/D = integral of exp(−tD) and
   1/D² = integral of t exp(−tD), t from zero to infinity. Factor
   moments of N times the exponential by file, integrate numerically
   to absolute and relative targets 1e−10, then verify the band
   with greatest six-file limit by direct enumeration within 1e−6
   in the first two moments and exactly in the tail count. Report
   extremes and all bands. The 37 overlapping bands are diagnostics,
   not independent tests. All arithmetic refers to printed numbers.

Replay `python3 -I experiments/beat-shift-distance/analysis.py`
with Python 3.12, NumPy and SciPy. A follow-up needs independent
encounters with localized sources and matched foraging state.

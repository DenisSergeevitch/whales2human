# Can one common direction of weekly effects explain the five post-bout scores together?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#3806](https://github.com/DenisSergeevitch/whales2human/pull/3806), [#4248](https://github.com/DenisSergeevitch/whales2human/pull/4248), [#2038](https://github.com/DenisSergeevitch/whales2human/pull/2038) and the [question guide](../../theories/current/listener-summary.md).

#3806 compared five suppression measures after slow clicks, with a separate p-value for each. The same bouts enter all five. Test whether the largest apparent suppression stands out when signs change together across endpoints and check how much comes from earlier movement in the click records.

Use only runs.primary.test.weekly, eight pairs in seven weeks of 2022 and 2024 recording seasons. Omit the descriptive season and late analysis. No outcomes added. Each entry is a nearer-minus-farther contrast in hunting directions over six five-second bins following the first five-second boundary more than ten seconds past the marked bout end, less the paired prior contrast. The acoustic origin, paths and hearing remain unresolved, and masking can reduce detected activity. These are retrospectively assigned bearings. Use the five printed effect coordinates, then subtract their corresponding pre-bout lead coordinates and repeat. Quantize each component to nearest 1/12 (six bins and at most two pairs per week), aborting on discrepancy over 1e-8.

For each endpoint use signed sum over weeks divided by the square root of sum of squared weekly entries. Omit a zero norm. Take the maximum across the five as the one-sided statistic. For comparison average the standardized scores across available endpoints. Enumerate all 2^7 common week signs and count scores at least observed, ties within 1e-10, before and after lead adjustment. Verify maximum ranks independently using signed squares and endpoint fractions. Repeat without each week. To support robust concentration require a maximum tail ≤.05 both times and on every deletion. Week sign symmetry is a reference scenario. No new coverage or replacement for the parent’s 50-pair and 12-week requirement.

## Reproduction

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) (UNH and JASCO, NOAA NCEI, tables by @abarsegov) via @hey-dmitri’s #3806 weekly summaries. Enumerate all joint sign reversals before and after correcting for the lead. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [slow-angular-paired-response/result.json](../slow-angular-paired-response/result.json), SHA-256 `0bbb3b33bf7345f4d4c8a8d5b33fa92a313f743d388e037a9560449691eb967c`

From the repository root run `python3 -I experiments/slow-week-family/analysis.py` with Python 3.11 and the standard library. No manual selection.

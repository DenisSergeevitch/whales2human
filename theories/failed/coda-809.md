# Can tag acceleration locate individual marked clicks?

T-809 · [#809](https://github.com/DenisSergeevitch/whales2human/pull/809) · @weals-theater with OpenAI Codex · 22 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/blob/effa3b611810ddbc65f17ebaf1312b14955096b9/experiments/motionpin-plan.md) · [Replay](../../experiments/README.md#coda-809) · [Code](../../experiments/coda_809.py) · [Second calculation](../../experiments/coda_809_check.py)

Across 134 later wearer calls, last-click activity won 62.0% versus 56.9% four seconds earlier. In a post hoc split the advantage appeared only where the shifted template overlapped another marked wearer coda. On the 43 clear later calls it scored 64.7% versus 71.2%. All four predictions failed.

## Question and sources

Can interpolated acceleration steps distinguish actual click times from local substitutes? See also [#760](https://github.com/DenisSergeevitch/whales2human/pull/760). The endpoint test met the numerical margins in both panels. Dropping 097a turned the later gain negative. The original date rule fails, and the apparent endpoint gain also depends on what overlaps the shifted control. No thresholds were revised.

We reuse [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture). Credit to Assayag et al. and DSWP (S19A) and Jacobs et al. (S06). Only derived summaries are included.

## Selection and timing

The earlier tags are 114b, 119b, 078a, 085a and 090b. The later tags are 091a, 097a, 100b, 133a and 134a. Both sets have been studied before. Use one stream on each of ten dates. The selected tags contain 1,048 and 430 rows. Drop 45 and 6 disputed credits respectively using the #760 and T-207 list. Require positive complete intervals, build times from TsTo plus the recorded gaps, and check that local Whale 1 agrees with Focal. Sample zero is at tag second zero. The rate is 10 Hz except 134a at 12.5 Hz. Drop the final minute of samples and stop at least 30 seconds before known earlier releases. Require finite windows. Use equal observations within each date and equal dates within each panel. No training or fresh holdout.

Require at least 20 opportunities on three dates in each panel. Each margin must hold in both panels, with positive differences on most dates and after removing any single date. Wins and minimum gains follow comparator order. These are sensitivity checks on a few dates. Overlapping windows and reuse of animals preclude treating rows as independent encounters.

## What counts as a win?

Use completed 3–12 click trains lasting at most two seconds. For each successive acceleration vector difference put its Euclidean length at the midpoint between the samples, then interpolate linearly. Every eligible template, shoulder, shift and duration substitute has finite bracketing data. Move the entire template four seconds earlier for the comparison. Allow half at ties except in H1.

1. H1 requires the first mark to exceed both ±0.3 second shoulders strictly, at least 40% of the time and ten percentage points more often than earlier.
2. H2 requires the true last mark to beat an endpoint borrowed from another call with the same tag and count but at least 0.2 seconds difference in duration. Average all qualifying substitutes per target. The plan separates roles but does not specify the donor pool. Before scoring we chose same-role donors as primary and all roles as a sensitivity (H2all).
3. H3 requires at least four clicks. Compare mean activity at the interior marks to the mean at evenly spaced (H3e) and reflected (H3r) interiors, keeping the two endpoints fixed. Both must pass.
4. H4 requires at least three gaps, a unique longest gap and at least 0.1 seconds between longest and shortest. The midpoint of the longest must be quieter than the mean at the other midpoints.

H2–H4 require at least 55% wins and five points over the earlier control. The required positive date comparisons concern actual versus shifted timing. We apply the same rules to other marked calls as a diagnostic. No role comparison is used to tune the decisions.

## Wearer results

|Panel|Test|n|Dates|Marked|Shifted|Wins|Minimum gain after dropping a date|
|---|---|---|---|---|---|---|---|
|dev|H1|343|5|0.2794|0.2990|2|-0.0392|
|dev|H2|331|5|0.5727|0.4557|5|+0.0882|
|dev|H2all|342|5|0.5197|0.5035|4|-0.0166|
|dev|H3e|343|5|0.4912|0.5175|4|-0.0563|
|dev|H3r|343|5|0.4712|0.4529|3|-0.0396|
|dev|H4|260|5|0.5375|0.5017|4|-0.0322|
|later|H1|159|5|0.3316|0.3061|2|+0.0024|
|later|H2|134|4|0.6199|0.5687|2|-0.0012|
|later|H2all|154|5|0.6067|0.5739|2|-0.0111|
|later|H3e|159|5|0.5181|0.4639|3|+0.0177|
|later|H3r|159|5|0.5016|0.4511|4|+0.0297|
|later|H4|72|5|0.6040|0.6241|2|-0.0707|

H1 missed 40% in both panels. H2 had no later donor on 134a. Of the remaining dates, 091a and 133a favored earlier timing. On 133a the true test won 64.33% against 80.00% earlier. Dropping 097a yielded a −0.12 percentage point average contrast. Allowing all donors weakened the earlier-panel gain to 1.62 points, far below five. H3 missed 55% against both controls. H4 exceeded 60% later, yet its shifted version did better.

## Other marked calls

|Panel|Test|n|Dates|Marked|Shifted|Wins|Minimum gain after dropping a date|
|---|---|---|---|---|---|---|---|
|dev|H1|622|5|0.3330|0.2712|4|+0.0318|
|dev|H2|613|5|0.4214|0.4418|3|-0.0397|
|dev|H2all|615|5|0.4278|0.4421|4|-0.0303|
|dev|H3e|620|5|0.4081|0.4013|2|-0.0255|
|dev|H3r|620|5|0.3763|0.3716|2|-0.0224|
|dev|H4|514|5|0.3836|0.4687|1|-0.1286|
|later|H1|244|5|0.3414|0.3304|2|-0.0096|
|later|H2|205|4|0.5324|0.5690|1|-0.0692|
|later|H2all|234|5|0.5876|0.6137|3|-0.0489|
|later|H3e|244|5|0.5099|0.5522|2|-0.0707|
|later|H3r|244|5|0.5149|0.5509|1|-0.1164|
|later|H4|123|4|0.4521|0.5687|1|-0.2000|

The endpoint pattern did not recur in the same direction for the pooled other calls. Even a positive contrast could reflect a slow activity envelope around the call. Interpolation cannot restore fluctuations above the sampling bandwidth.

## Checks and limits

A second reader reconstructed times with decimals, interpolated by direct bracketing and rescored the alternatives. Every count and date and panel score agreed to eight decimals.

Annotations can mix callers and paths. Sensor filtering can blur onset timing. No evidence here establishes independent identities, direct arrival, hearing or a behavioral response.

## Next test

Test complete calls on a new day with an independent acoustic clock and a motion channel sampled faster than the click rhythm.

## After review

22 December 2026 · [Maintainer review](https://github.com/DenisSergeevitch/whales2human/pull/809#pullrequestreview-6453492351) · after the original scores were known

The following checks were added after scoring. The original four decisions above remain the decisions under the written plan. None of these analyses rules out click-scale movement below the measurement resolution.

### Explicit exclusions

Use only the ten tag suffixes listed above. Exclude codaNUM2018 7284–7288, 7452–7454, 7564–7569, 8533–8544, 8566–8573 and 8610–8626 inclusive, including the additional T-207 cases. Exclude counts outside 3–12, missing or nonpositive required gaps and summed durations over two seconds. This leaves 965 and 403 eligible marks across both roles. Require finite bracketing samples, including shifts, from before the earliest shoulder to the latest possible substituted end. Discard the final 60 s of each tag. For 114b, 119b, 078a, 085a and 090b additionally stop 30 s before release bounds 23390, 31620, 35600, 34260 and 32485 tag seconds respectively. No assumption that other calls are absent is needed.

### H1 interference and H3 resolution

Screen the closed ±0.3 s interval centered four seconds before each start against every annotated wearer span on that tag, including long or disputed rows as possible interference only. A clear control means no marked overlap. Unmarked signals and nearby movements could remain.

For H3 use the mean absolute difference between chronological interior positions and the corresponding sorted substitute positions. Set a 50 ms minimum displacement under each alternative separately, and require both together for the common sample. This is half a 10 Hz sample interval. The screen reduces nearly identical comparisons without establishing that interpolation can resolve individual marks. Regular spacing moved too little on 77 of 343 and 81 of 159 calls, including all 15 on 097a. Reflection alone retained 283 and 87 calls before the date floor.

### Small dates

For these sensitivities require five eligible cases per date per comparison, so no single observation can account for a full date or more than one fifth of that date. The table shows equal-date fractions. The final column gives the paired marked-minus-earlier range on leaving out each retained date.

|Panel|Comparison|Calls|Dates|Marked|Earlier|Omission range|
|---|---|---:|---:|---:|---:|---:|
|Development|H1 clear|159|5|0.2728|0.2677|−0.0770 to +0.0458|
|Later|H1 clear|69|5|0.3229|0.2942|+0.0109 to +0.0359|
|Development|H1 overlap|184|5|0.2893|0.3281|−0.0753 to +0.0140|
|Later|H1 overlap|90|5|0.3236|0.3086|−0.0267 to +0.0500|
|Development|H3 regular, common|266|5|0.4865|0.5050|−0.0615 to +0.0799|
|Later|H3 regular, common|78|4|0.5407|0.5559|−0.0653 to +0.0707|
|Development|H3 reflected, common|266|5|0.4798|0.4162|−0.0550 to +0.1678|
|Later|H3 reflected, common|78|4|0.5078|0.4591|+0.0044 to +0.1163|
|Development|H4|260|5|0.5375|0.5017|−0.0322 to +0.1183|
|Later|H4|71|4|0.5050|0.5302|−0.0942 to +0.0433|

The only later H4 mark on 097a was a win at both clocks. Its exclusion removes almost ten percentage points of apparent accuracy. Requiring five calls per date leaves H2 unchanged, but checking the shifted windows exposes a separate control problem. The separate calculation checks the original wearer counts and scores within each date before the additional summaries are reported.

### Does the shifted control contain another wearer coda?

After scoring, the maintainer suggested screening the whole shifted template for H2–H4. Keep every eligible wearer call for each original comparison. Split on whether **any** annotated wearer span on that tag touches the closed interval from 0.3 s before the shifted first click to 0.3 s after the shifted last click. This is the target template moved four seconds earlier. We use its own end even if a substitute endpoint falls outside this interval. As in H1, long and disputed calls can flag interference. An unmarked call could remain in either group.

This post hoc split keeps the original same-role duration donors for H2 and the original H3 interiors, without the 50 ms screen. Use all nonempty dates, averaging within date and then equally over dates in each cell. The five-case sensitivity above is separate. Fractions give marked versus shifted wins.

| Test | Shifted template | Development calls / dates | Marked vs shifted | Later calls / dates | Marked vs shifted |
|---|---|---:|---:|---:|---:|
| H2 | Clear | 115 / 5 | .5687 vs .5709 | 43 / 4 | .6466 vs .7119 |
| H2 | Overlap | 216 / 5 | .5919 vs .4178 | 91 / 4 | .6090 vs .4890 |
| H3e | Clear | 122 / 5 | .4977 vs .5263 | 53 / 5 | .5907 vs .3440 |
| H3e | Overlap | 221 / 5 | .4413 vs .4803 | 106 / 5 | .5215 vs .4772 |
| H3r | Clear | 122 / 5 | .5443 vs .3888 | 53 / 5 | .4612 vs .4038 |
| H3r | Overlap | 221 / 5 | .4445 vs .4379 | 106 / 5 | .5128 vs .4849 |
| H4 | Clear | 73 / 5 | .6110 vs .4910 | 15 / 5 | .5867 vs .5633 |
| H4 | Overlap | 187 / 5 | .5157 vs .4875 | 57 / 4 | .5109 vs .5521 |

The H2 advantage appears only where the earlier template overlaps another marked wearer coda. On clear calls the shifted score is slightly higher in development and 6.5 points higher later. The two H3 alternatives still fail to clear both margins in both panels. **Clear later H4 is inconclusive** with 15 calls against the minimum of 20. Call spacing, donor availability and activity can differ between groups. This split cannot establish why the shifted score changes. The original negative verdict stands.

[Additional calculations](../../experiments/coda_809_revise.py) use the original input versions. The original plan and scores are preserved.

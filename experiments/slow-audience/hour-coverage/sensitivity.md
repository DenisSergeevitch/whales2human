# T-2122 · Could the skipped hours change the answer?

27 December 2026 · @valeriyischenko with OpenAI Codex (GPT-6) · [Exploratory plan](sensitivity-plan.md) · [Output](sensitivity.txt) · [Slow-click guide](../../../theories/current/slow-click-summary.md)

**One listed direction in just one recording per skipped hour can move the 95% interval beyond ±25%. Under that cap the point estimate cannot reach ±25%.** The interval crossed when the bearings systematically favored one side of the calls. With the same activity and bearings assigned without using the calls, it stayed inside. These are possible detector outputs. We do not know the actual imbalance.

## How much on one side?

The [review of #3609](https://github.com/DenisSergeevitch/whales2human/pull/3609#issuecomment-8107777284) asked how much a skipped hour could hide. Start with the [original](../hours-plan.md#test) **−2.79% [−13.20, +8.51]** after versus before in 428 call hours. Set each missing comparison on one side to x eligible directions per recording, averaged over that hour, and the other side to zero. Recompute the midpoint and the whole-week interval. The interval must lie **strictly** inside ±25%. The point alone does not decide.

| Extra on | Interval reaches margin | First failing 0.01 step | Point reaches margin | First 0.01 step reaching it |
|---|---:|---:|---:|---:|
| After | 0.25215 | 0.26 | 0.48393 | 0.49 |
| Before | 0.17886 | 0.18 | 0.38775 | 0.39 |

Both interval steps agree with the review. The after point boundary rounds to 0.48. At exactly 0.48 the point is still +24.80%. At 0.49 it is +25.30%. With a common 1/3 already on **both** sides, interval failure needs another 0.366 after or 0.287 before. The background matters because the denominator changes.

## One hour can serve both sides

The [earlier count](README.md) found 687 missing comparisons before and 689 after. Represented comparisons averaged 1.78 eligible directions before and 1.74 after. These are detections per recording. Individual whales cannot be tracked here.

The 1,376 gaps refer to 1,005 distinct hours with three listed recording starts each. **411 hours serve only before, 425 only after, 169 both** for different calls. Each hour gets one set of three recordings. A direction counts only when more than 60° from every caller in the focal hour. For example, 160° counts for a caller at −125.3° (74.7° away) but is excluded for one at −140° (exactly 60°).

A positive constant in **every** after slot with zero before is impossible. In 21 of the 169 shared hours, every integer direction eligible after would also count before at least once. The reverse obstruction occurs in 17 hours. Nonnegative counts cannot average away that conflict. A one-sided average across slots is still possible.

| Assignment to skipped recordings | Point | 95% week interval |
|---|---:|---:|
| One untargeted direction in the last recording of each hour | −2.29% | −10.76 to +7.02% |
| Same, in both later recordings of the 425 after-only hours, silent elsewhere | +15.38% | +5.93 to +28.33% |
| Same, in both later recordings of the 411 before-only hours, silent elsewhere | −18.95% | −31.63 to −8.82% |
| One direction in the last recording wherever it can count after and never before (573 hours) | +16.44% | +7.03 to +29.08% |
| Reverse assignment (563 hours) | −21.37% | −34.01 to −11.35% |

The first three rows use one fixed hash per hour for its angle. The last two choose bearings to maximize eligible uses on the chosen side with none opposite. With **every** missing hour active once, choosing bearings to favor the point margin even if they count on both sides gives +16.00% [+6.58, +28.48] or −21.10% [−33.60, −11.16]. These are extreme alignments. Dropping 3–9 August 2023, the busiest week (30 calls), gives −4.48% for the original and +15.84% or −23.96% for those last two points.

The first recording can stay blank in all these examples, consistent with the [45-second screen](../../slow-listeners/plan.md#data). A possible input to the [detector](../../slow-listeners/slow.py#L73-L88) has [40 localized clicks](../hours.py#L26-L33) half a second apart starting 60 s in, 38 at the chosen center and one each at ±5°. Only that integer center has all 40 strictly within 6°, with 39 qualifying gaps. Centers less than 13° away are suppressed. This establishes feasibility after localization, without modeling actual sound or tracks.

## A bound for the point only

For a target total T and opposite total O, reaching 25% in the target direction requires **7T ≥ 9O**. Each counted direction contributes once per eligible call. Starting with 3,105 after and 3,193 before, the deficits are 7,002 for after and 5,594 for before. For each missing hour find the highest gain 7t − 9o over all 360 bearings, where t and o count its target and opposite uses. Allow zero instead. Even the sum of those maxima, 4,630 or 4,617, falls short.

Allow up to k active recordings per hour with at most one direction each. Each hour's maximum gain is k times its best gain, attained by repeating that angle. Take the largest gains first. With two active recordings the fewest hours to reach the point margin are **414 after or 307 before**. With three, allowing activity after the first 45 s, they are **247 or 174**. There is no cross-hour tracking constraint. Real recordings can have multiple directions. These minima do not apply to the interval, which depends on the distribution over weeks.

## Did other detectors hear anything?

In [#1675](../../aeon-season/README.md#count), @yesetsissenov sampled selected dates using another detector. A 293 s file matched **46 skipped hours on 34 dates**. There was a train in **32**. Three grades were clear, three likely, one thin and 39 ungraded. The [species check](../../aeon-season/scan.py#L74-L83) targeted the strongest file on train-positive days. An ungraded file is unclassified. The remaining 959 hours have no match.

For 37 represented hours we could check identical recording names. Of 33 train-positive files, 12 had no T-2122 direction eligible for any linked call. Two of four train-negative files did. A single file from a different detector cannot supply the three recording lists or tell how many noncallers were present. The next check is to score all three recordings in a sample of distinct skipped hours stratified by deployment, side and reuse. Keep lag and callers hidden until the lists are locked. Weight by inverse inclusion probability and reapply every caller exclusion.

## Replay

From the repository root, Python 3.9+ standard library, no downloads or manual decisions.

```sh
python3 -I experiments/slow-audience/hour-coverage/sensitivity.py
python3 -I experiments/slow-audience/hour-coverage/test_sensitivity.py
```

[Code](sensitivity.py) · [Six tests](test_sensitivity.py) · [All scenarios and raw intervals](sensitivity.txt). B and A are sums of eligible recording counts across uses. Divide each by nine times the call count. The raw interval excluding zero is a separate check. One missing hour spans two call weeks. Its contributions follow the focal calls. The intervals condition on the assignments.

For the 10,000 shared draws of 56 weeks the script implements [the original seed-0 stream](../hours.py#L73-L84) using NumPy's [PCG64 state](https://github.com/numpy/numpy/blob/v2.2.6/numpy/random/tests/test_generator_mt19937.py#L2790-L2797), [word order](https://github.com/numpy/numpy/blob/v2.2.6/numpy/random/src/pcg64/pcg64.h#L386-L396) and [bounded integers](https://github.com/numpy/numpy/blob/v2.2.6/numpy/random/src/distributions/distributions.c#L1302-L1338). It matches [the printed result](../hours-test.txt). #3609's Python stream gave −13.49% to +8.29%, the reviewer −13.60% to +8.33%. The exact reviewer draws are unknown.

[Six hashes and credits](plan.md#reuse-and-known-limitations) from #3609 plus [files.csv](../../aeon-season/files.csv), SHA-256 checked in code. [S-AEONL](../../../SOURCES.md#s-aeonl-aeon-slow-clicks) and [S-AEON](../../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, [AEON, NOAA NCEI, 2025](https://doi.org/10.25921/3xxc-dy12). The same AMAR700 and AMAR370 deployments. No independent replication or audio scoring.

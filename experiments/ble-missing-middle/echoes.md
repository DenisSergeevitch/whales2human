# Can we tell two click trains from one click train and its echo?

T-3326 · 26 December 2026 · @wargoblin with OpenAI Codex and Sol subagents. [Parent question](../../theories/current/ble-missing-middle.md) · [Plan and pilot history](echo-plan.md) · [Replay](replay-echoes.md) · [Main cases](echo-pairs.csv). Exploratory. All sounds here were recorded in the field. No clicks were added.

**The interval in one pair can be almost identical in both situations. The change across neighbouring pairs often separates them.** On five Blake dates the catalogue gave 67 matched comparisons. We could remeasure all required peaks in the original recordings for 43. Both stations rejected a single train with two stable paths for 42 of the 43 two-track examples and for none of the 43 candidate echoes. The two tracks were selected for regularity and different bearings. The echoes were selected for geometry. Weak returns often dropped out. This checks assigned pulses. It cannot count animals or label an isolated echo.

## Compare the intervals before and after the pair

In [comparison 43](echo-pairs.csv), third channel of [AMAR384 on 2 November 2019](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio/AMAR384.20191102T094618Z.flac), take B's peak time minus A's. Each row has its own set of six peaks.

| What the arrays suggest | A in the middle, seconds from file start | Previous gap | Middle gap | Next gap |
|---|---:|---:|---:|---:|
| A possible surface return | 170.155125 | 221.19 ms | **221.00 ms** | 221.69 ms |
| Two tracks | 116.6811875 | 280.50 ms | **221.31 ms** | 150.19 ms |

At 705 the second row runs from 244.38 to 185.31 to 114.25 ms. Each of the two middle arrivals also has its own later candidate return on each station. Nine of 67 two-track examples have all four additional candidates. All nine fail the stable-path test on both arrays. Other transients could supply some of these extra marks.

**A miss in the same file.** In comparison 42 the two tracks give 238.06, 231.50 and 230.44 ms at 384. The intervals fit the bound on both arrays. We cannot use the test to separate these tracks from an echo. The two candidate echoes that failed at 384, comparisons 49 and 67, each have one outlying neighbour there. In 67 the catalogue gaps jump from 144 to 472 ms, while 705 stays around 451 ms. A wrong association is plausible. Neither example has complete raw support at both stations.

## What the numbers mean

If a click and its return travel over stable paths, motion can only change each arrival interval by a limited amount. For a stationary receiver, a source moving at most 15 m/s and sound travelling at least 1,400 m/s, the longer interval can be at most 1415/1385 times the shorter. Allow 1 ms error on **each** mark before testing that inequality. Test either side of the middle and the full span. One contradiction rejects that pairing. The [derivation and assumptions](echo-plan.md#primary-challenge-with-flanks) require corresponding emissions. These speed and timing margins are assumptions.

We reused [ADEON at Blake Escarpment](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences through NOAA NCEI, and [T-2986](../../tools/whale-minutes.md). We set the pilot dates before this comparison and fixed the [rules](https://github.com/wargoblin/whales2human/blob/f9563aad34aebe04a8df136e2c5b58ab22b540d6/experiments/ble-missing-middle/echo-plan.md) after those two dates. The other dates had already been searched for overlaps. The two receivers share events and their timing links couple the measurements. Animals and encounters can recur throughout these comparisons.

- Outside the pilot 459 common minutes gave 8,086 projected triples. We kept 6,454 with a single measured middle on the linked track within 4 ms. In **D** two tracks have distinct timing links and are ≥20° apart at each station. In **E** a later mark near the direct bearing fits a possible surface image on each station. No echo flag, agreement in pace or between-station delay ratio is required to pick the later mark. The direct tracks already passed echo removal and regularity screens. Requiring six plausible arrivals selects especially clear signals.
- There were 1,551 D and 1,676 E centre pairs. Only 485 E had a unique return candidate at all four flanks too. Rematching on the same pair of recordings and gaps within 10% at 384 gave **67** complete comparisons in 15 file pairs. The 384 middle gaps span **59.56 to 501.81 ms**. This test cannot estimate accuracy at 0–3 ms.
- The [primary catalogue comparison](echo-result.txt) passed its exploratory gates. At 384 the equal-date difference in rejection rates was +93.50 percentage points, +91.88 to +96.88 dropping one date at a time. At 705 it was +98.75 points. One date supplies 33 comparisons. Keeping disjoint marks in match order leaves 46 comparisons and 45 vs one rejection at 384. With 30 m/s or with ±4 ms separately, the 384 counts are 64 vs two of 67. Using the earlier flag and depth rules instead gives 72 comparisons, 72 vs two rejections.

| Check dates in 2019 | Matched | D / E rejected at 384 | D / E rejected at 705 | Complete in raw audio | D / E rejected at both in raw audio |
|---|---:|---:|---:|---:|---:|
| Oct 28 | 1 | 1 / 0 | 1 / 0 | 1 | 1 / 0 |
| Nov 1 | 33 | 33 / 0 | 33 / 0 | 20 | 20 / 0 |
| Nov 2 | 16 | 15 / 1 | 15 / 0 | 11 | 10 / 0 |
| Nov 5 | 12 | 12 / 0 | 12 / 0 | 9 | 9 / 0 |
| Nov 11 | 5 | 5 / 1 | 5 / 0 | 2 | 2 / 0 |
| **Total** | **67** | **66 / 2** | **66 / 0** | **43** | **42 / 0** |

**Why only 43?** We looked for local energy peaks on one channel within 2 ms of the supplied times. Requiring six usable peaks per example left 54 comparisons on 384 (53 D vs one E rejected) and 53 on 705 (52 vs zero). On both instruments together **23 E and one D** lost support. The surviving labels are easier to hear. On those same 43 the catalogue already gives 42 vs zero. The waveform replay checks the times, not the assignments. Giving each pick 2 ms still gives 42 vs zero.

## Can another set of neighbours rescue the echo?

After seeing the scores, we kept the middle marks and let **any** arrivals in the catalogue stand in for the assigned neighbours of B, even untracked ones. In the 67 complete comparisons a compatible set existed on both instruments for **64 E and two D** within 6° of B. Removing the bearing limit gave 65 and three. Without bearings and with 30 m/s and 4 ms errors, local triples passed for 67 E and 27 D. Allowing either D train to supply the fixed triplet raised the D count to **40/67**. Each station could choose different substitutes and even a different fixed train. We allowed either sign of delay. These are local timing matches only. Missing flanks can also hide a correct alternative.

With **only the centre** required for B, 111 matched comparisons survived. The same 6° search found alternatives at both stations for just 41 E and two D. Lack of a compatible detected return is poor evidence of a second source. See [settings and results](echo-result.txt).

A test given only one audio channel and two supplied centre times on 384 had a harder job. At least six repeats of the doublet within 1.5 ms in nearby sound flagged **55/111 E and 14/111 D**, versus 17 and seven after shifting the target B−A gap by +50 ms in the same windows and nine and ten at +100 ms. Simply taking a second peak ≥6 dB fainter flagged **64 E and 16 D**. Ranking E above its matched D by repeats gave 67 wins, 29 ties and 15 losses. Relative attenuation won 90 times, lower second level over noise 95. In the 28 comparisons with attenuation matched within 3 dB, repeats still gave 18 wins, seven ties and three losses. We chose the threshold on the pilot. Scanning ±20 ms/s drift in that pilot failed. Level differences are a strong rival here because the two reference groups select the later signal differently.

## Can the middle pair alone rule out a surface echo?

For a flat surface, similar receiver depths and a short baseline, one emission should give similar return delays on the two stations. Use a generous 1.5 ratio with timing margins. This rejected **53 D and eight E of 111**. Of 83 comparisons with all four centres remeasured for each example, it rejected 41 and six. Seventeen catalogue D pairs change order even at ±1 ms per peak. E requires a later arrival by definition. Even the change of signed gap expected for **two direct rays** exceeded the limit in three D and one E under an assumed 280 m spatial separation, or 45 and six at 89 m. These are conditional checks. [Array location and path assignments](echo-plan.md#without-flanks-or-a-shared-absolute-clock) are uncertain.

**Back to the 24 original overlaps.** Of the 13 earlier two-peak successes at R, two had more than one candidate for a projection. The [11 unique pairs](echo-cases.txt) all exceed the 1.5 ratio by design of the search for crowding. **Five reverse order** between the recorders beyond ±1 ms per peak (cases 5, 7, 8, 13, 21). Four still reverse beyond ±2 ms. In case 7, A leads B by 50.5625 ms at 384 and follows it by 6.5 ms at 705. The 13 unresolved cases have no unique observed gap on R. For all 24, W pace and R flank span separately reject the corresponding-pulse model. On W none can be rescued with other neighbours at 6°, ten can without bearings and 20 can at the loosest setting. A single delayed path can still be heard in alternating parts of a train, as [T-3301](https://github.com/DenisSergeevitch/whales2human/pull/3301) illustrates. We cannot assume the same emissions made it into both tracks.

## A shallow array with two named animals

[Berkenbaum and colleagues](../../SOURCES.md#s130-mauritius-sparring) linked acoustic tracks to Ali and Daren in video off Mauritius on 4 May 2023. The [preprint, sections II.B and II.E](https://arxiv.org/pdf/2609.12593v1) reports a maximum array depth of 5 m and a sound speed estimate of 1,541 m/s. Even allowing 15 m/s receiver motion, the extra path via a flat surface gives at most **6.55 ms** delay. Allowing 1 ms per pick raises the observed limit to **8.55 ms**. This particular check needs no neighbouring assignments. See the [addition before our score](https://github.com/wargoblin/whales2human/blob/f392c9991c5ed10c6052df467ba7e116e5b91bba/experiments/ble-missing-middle/echo-plan.md#single-pulse-check-for-the-shallow-array).

In scenes 3 and 8 there were 72 and 16 mutual nearest pairs within 100 ms. Both centres linked to the optical subset and passed isolation in 37 and eight. The [original WAVs](mobile-result.txt) supported both peaks on channel 0 for 33 and eight of those, respectively. **32/33 and 8/8** exceeded the observed limit. With 6 m, 1,400 m/s and ±2 ms together the counts fall to **27/33 and 7/8**. An acoustic direction and manual review helped assign the names. The video cannot independently identify the source of every pulse. Both scenes belong to one encounter.

**The unresolved pair, examined post hoc.** In file 081356 the manual times are 37.920289 and 37.928645 s. At channel 0 energy peaks they are 37.921492 and 37.929039 s. The **7.55 ms** gap is below the 8.55 ms limit. The earlier, middle and later signed gaps, Daren minus Ali, are −22.02, +7.55 and +12.09 ms. The two other channels also change sign. For the middle pair alone the three peak gaps range from 6.98 to 7.67 ms and first threshold crossings from 8.43 to 8.57 ms. The exact pick matters. All three peak spacings stay within the bound. Two of three threshold crossings exceed it by less than 0.03 ms. Four of the six marks have optical links, both centres plus the earlier mark for Daren and later mark for Ali. A stable direct and echo sequence cannot explain this order with those assignments. Timing alone leaves the middle open. [A joint check of direction and delay](isolated.md) rules out a flat-surface return near the original peaks under the stated assumptions. A wider search finds a competing pulse and an exact static example that fails on shorter analysis windows.

The pace test accounts for both endpoints moving. It rejected 65/70 and 15/15 full manual triplets, 43/45 and 10/10 with all six peaks recovered, and **8/10 and 2/2** when all six also had optical links and isolation. See [all losses and sensitivities](mobile-result.txt). Different pulse components, lateral or bottom reflections, surface motion, masking and wrong labels remain possible.

## How often does a wrong match pass?

We also used [Tønnesen, Oliveira, Johnson and Madsen's Azores data](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure), **marked times only** from one tag, sw17_196a. The moving-receiver test rejected none of 558 adjacent pairs of marks within a surface trace and none of 2,414 for the seabed. Four surface windows and one seabed window failed exact click linkage. Only **one** of all qualifying pairs used consecutive click indices. These long intervals give a loose bound.

Advancing each direct index by one while keeping the returns fixed caused just **65/556** and **246/2,414** rejections. Two surface pairs ran off the end. Most matches shifted by this one index pass. The original annotation may also have used smoothness or pressure. Agreement with the model offers weak positive evidence. [Dive counts](mobile-result.txt) and [input checks](replay-echoes.md).

**Next test.** A useful benchmark would have independently timed emissions from two animals and direct and reflected arrivals on another array in the same encounter, including weak and missing neighbours. Report how often the method abstains. None of these results verifies a listener, a response or a translation.

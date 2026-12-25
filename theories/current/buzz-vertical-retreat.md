# T-1010 · Feeding buzzes during vertical approach and the next depth move

**Insufficient support. The estimated reduction in forecast loss was −0.30%.** We asked whether a start in this minute helps once recent buzzing and both whales' movements are known. Equal-deployment log loss rose from **0.495421 to 0.496884** on 128 held-out minutes. Only one of four deployments met the required balance of starts, zeros and outcomes. The plan requires three. The rule remains open. Even a smaller positive weight could save at most **0.18%** on these same forecasts, below the planned 1%.

@Dmitlaw with OpenAI Codex · [PR #1010](https://github.com/DenisSergeevitch/whales2human/pull/1010) · [T01](dive-intention.md) · [plan before scoring](https://github.com/Dmitlaw/whales2human/blob/7f873f856b2bb5477927cd25e264b9919d9b6648/experiments/buzz-vertical-retreat-plan.md) · [replay](../../experiments/README.md#feeding-buzzes-and-vertical-retreat)

Follow-up checks narrow the interpretation. Only five local timing groups vary in both the cue and B's next move. After checking B's last seconds on enlarged depth plots, only two of those groups still offer a comparison free of detected early motion. Both come from one pair. [Independent dates off Dominica and in the Gulf of Mexico](#can-another-population-test-the-forecast) allow a direct movement check and two exploratory figure tests.

**A retreat can coincide with a shrinking gap.** [Following both depth traces](#did-the-whales-actually-separate-in-depth) found no increase in vertical separation in 13 of 33 Dominica retreats and 4 of 12 covered Norwegian retreats. The distinction matters for interpreting movement. The original prediction and score are unchanged.

## What we forecast

During the cue minute, whale A moved at least 10 m toward whale B's depth. We asked whether an annotated start of a feeding buzz during that minute would improve the forecast of B moving at least 10 m **away from A's earlier depth** over B's next minute. A buzz is a rapid series of echolocation clicks associated with a prey capture attempt. The approach predictions in [#163](https://github.com/DenisSergeevitch/whales2human/pull/163) and [#347](https://github.com/DenisSergeevitch/whales2human/pull/347) tested movement in the other direction.

A's cue minute ended 35–85 s before the forecast in the selected cases. At the forecast, B had moved away by at most 5 m in the preceding minute and 10 m over two minutes. Both tags supplied baseline-period histories and pressure measurements with a 20–200 m vertical gap. The comparison uses the two whales' recent depths, movement and earlier buzz histories. Giving the cue to that same forecast increases the odds of retreat by a factor of 1.5 after a marked start versus an explicit zero at the same history.

Both models were fit on 118 directed minutes from three deployments in 2005 and 2017, with 14 marked minutes and 14 retreats ([Isojunno and 3S field and annotation teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)). The 2019 pairs and both directions stayed out of fitting ([Wensveen et al. and 3S-2019-OPS teams, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)). The 2005 trio can contribute the same B minute with different callers. The unit for comparison across deployments is the entire deployment, including all directions. Previous PRs used these archives for other endpoints.

## Held-out forecasts

Lower log loss is better. A start means at least one annotated buzz start in A's cue minute. A zero is the archive's explicit category for no start in that minute.

| Pair and start date | Retreats with a start | Retreats with zero starts | History loss | Add cue | Loss saved |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b · Aug 29 | 9/33 | 5/32 | .561619 | .560962 | +.000656 |
| 244a/245a · Sep 2 | 0/2 | 2/17 | .372508 | .375448 | −.002940 |
| 255b/c · Sep 12 | 0/10 | 1/21 | .182817 | .199620 | −.016802 |
| 259a/b · Sep 16 | 3/9 | 1/4 | .864739 | .851507 | +.013232 |
| **Pooled counts · equal-deployment scores** | **12/54** | **9/74** | **.495421** | **.496884** | **−.001464** |

Loss also rose with every minute weighted equally (.472592 to .475421). Omitting the largest deployment, 241, leaves a loss increase of .002170. The central 95% of the 256 ordered complete-deployment resamples gives a saving range of −.012438 to +.009189 nats. Four deployments give a descriptive range with limited resolution. Only 241 clears five of each cue value and three of each outcome.

Of 8,774 test recipient minutes, exclude 24 for B's history and eight for missing follow-up at an edge, 1,716 outside B's baseline, 2,856 without an eligible A window and 217 outside A's baseline. The remaining exclusions are 3,226 for the depth or gap, 392 for too little approach by A and 207 for retreat already underway by B. Each exclusion is assigned at its first failing screen. These minute counts include repeated observations of the same whales.

After a buzz at 241b row 29813, the forecast of retreat by 241a rose from 35.5% to 44.0%. Over its next minute, 241a moved 57.9 m in the direction of A's earlier depth and passed it by 14.4 m (rows 28477–28478). In the other direction, a zero at 241a row 28522 cut the forecast from 52.7% to 46.0%, and 241b retreated 27.2 m (rows 29862–29863). Row locators are the original R row names.

### How often was this a fresh start?

In the preceding three minutes A already had a buzz start in **53/54** marked cases and **27/74** zero cases. At the forecast, before the update, mean predicted retreat probabilities were .275 and .128 respectively (unweighted minutes, all history features). The raw contrast mixes different histories. A zero here can follow recent foraging activity.

| A had a start in its prior three minutes | Retreats after a start | Retreats after zero |
| --- | ---: | ---: |
| Yes | 12/53 | 3/27 |
| No | 0/1 | 6/47 |

The lone marked case without a recent start was 241a row 28571. One such case cannot test whether the onset of a feeding bout matters. These are descriptive counts on the original test set. No model or decision criterion changed.

[@siriusfreak's independent review](https://github.com/DenisSergeevitch/whales2human/pull/1010#pullrequestreview-6447133159) reproduced the Norwegian comparison at `cf736aa9` with separate code, pointed out the earlier starts and requested the tie tolerance below. We confirmed both checks. The original placement under failed theories overstated the verdict. The [frozen rule](../../experiments/buzz-vertical-retreat-plan.md#comparison-and-decision) requires adequate support for retirement. Only 241 qualifies. Deployment 245 has two marked cases, 255 has one retreat and 259 has four zero cases.

## Could timing or a smaller weight rescue it?

Four of 999 local rotations of the cue residual matched or beat the observed score. Only 28 minutes were in strata with both cue values. In a post hoc sensitivity, we rotated the marks and held the expected probability of a mark in each case fixed. Seventeen of 999 did as well. The actual cue had a smaller loss increase than most rotations. The history-only forecast still had lower loss, and these local shifts approximate exchangeability within each hour, direction and depth side.

Let *g(w)* be the equal-deployment log loss saved by adding *w* × (mark − *q*) to the history forecast's log odds, where *q* is the expected probability of a start. Binary log loss is convex in the log odds, so *g* is concave and *g(0)* is zero. The observed saving is negative at *w₀* = log(1.5), so concavity makes it negative at every greater weight. Below *w₀*, the tangent gives *g(w)* ≤ *w₀ g′(0)* = 0.000875 nats, versus 0.004954 required. This post hoc bound holds for this update on these exact forecasts.

The [frozen scorer](https://github.com/Dmitlaw/whales2human/blob/da2ebc9f7fb781e442b305fcc986221b1d97f07f/experiments/buzz_vertical_retreat.py) supplied the primary score before the extra rotation. The re-run preserved the case CSV byte for byte. An independent calculation using a caller-first clock join and gradient descent found the same 118 training and 128 test windows, with test probabilities agreeing to 3.23 × 10⁻¹⁰. Both calculations use the same archives.

## What survives a timing check?

The [audit plan](../../experiments/buzz-vertical-retreat-audit.md) followed the original scores. All follow-ups reuse the same cases and keep the original verdict. A timing group contains one deployment, direction, UTC hour of B's forecast and depth side. Of 94 groups, 11 (28 minutes) vary in the mark, 10 (26 minutes) vary in B's outcome and **5 (13 minutes) vary in both**. Only these five can change the number of retreats paired with a mark.

The [exact calculation](../../experiments/buzz_retreat_timing.py) gives each circular offset, including zero, equal weight. For binary marks, constant groups cancel. Gain is history loss minus cue loss in nats. The last two columns count schedules doing at least as well as observed. The scorer stops below a maximum absolute gradient of 10⁻¹⁰. The tie tolerance is 10⁻¹⁴ nats on the mean gain. With this fit the residual numerator is 4,625,239 at tolerances 0, 10⁻¹⁴ and 10⁻¹¹, and 4,625,252 at 10⁻⁹. Both fractions round to .0068. The mark numerator stays at 212.

| Deployment omitted | Gain | Mixed in both, groups / minutes | Rotate mark − q | Rotate mark only |
| --- | ---: | ---: | ---: | ---: |
| None | −.001464 | 5 / 13 | 4,625,239/679,477,248 | 212/18,432 |
| 241 | −.002170 | 1 / 2 | 217/2,048 | 4/16 |
| 245 | −.000971 | 5 / 13 | 285,395/42,467,328 | 106/9,216 |
| 255 | +.003649 | 5 / 13 | 1,066,038/169,869,312 | 88/9,216 |
| 259 | −.006362 | 4 / 11 | 68,523/21,233,664 | 212/4,608 |

With the expected mark probability *q* held fixed, even the best rotation **lost** .000593 nats to history. Actual timing gained .007375 nats over the average rotation. Of that difference .006888 comes from aligning starts with retreats and .000487 from the change in predicted probabilities. This follows by splitting log likelihood into outcome × log odds and the negative log normalizer. Only 576/18,432 rotations matched or exceeded the observed deployment-weighted joint count. The conjecture that probability changes alone explain the small tail fares poorly.

The comparison depends on the clock boundary. Moving it through all 60 minute offsets puts the residual fraction between .0068 and .3262 (18/60 at or below .05), the mark fraction between .0115 and .5345 (11/60) and the joint fraction between .0313 and .4653 (11/60). A separate enumeration using CSV odds and direct log probabilities reproduced the first two counts, omissions and phase ranges. These overlapping partitions are sensitivity checks.

### Can a changed mark preserve the recorded past?

The original residual rotation tests scores without assigning a new binary history. For the mark rotation, 100/128 cue minutes appear in another forecast's three-minute history. For example, swapping 241a rows 27914 and 27923 replaces a start by a zero at 27914. Yet that same minute is B's most recent mark in the reverse forecast from 241b row 29251 to 241a row 27915.

Fixing every history flag leaves only **one** of 18,432 schedules at the original boundary. Each omission also leaves only the unchanged schedule. No mark can move. Across the 60 phases at most two schedules survive, moving at most two marks. None pass .05. Even preserving only the features used by the models fixes at least 99 cues. The latest flag is fixed, so the two older flags must keep their sum. Equal older flags are fixed individually. Fixing either member of a mixed pair fixes its partner. Propagating these constraints already rules out every changed schedule at the original boundary, even if unscored flags could change.

Alternatively, change the mark in **every** appearance and recompute both forecasts from the frozen training fit. Then 858/18,432 schedules matched or exceeded the actual incremental gain, and 25/18,432 gained over their own history forecasts. A separate caller-first reconstruction with the gradient-descent fit gave the same counts. This check also changes B's conditioning history. Neither calculation establishes exchangeability or a reaction to the cue.

## Was B already moving?

We followed [@lazarevtill's #300](https://github.com/DenisSergeevitch/whales2human/pull/300) for the 3 m in 15 s scale. Here the target is retreat during a vertical approach. The [pressure check](../../experiments/buzz_retreat_pressure.py) reads only the black depth curves in [Kvadsheim et al., FFI Appendix B, S300F](../../SOURCES.md#s300f-norwegian-depth-plots). The S160W mask still determines baseline eligibility. Exposure plots also include surrounding time. All starts come from S160W. The plot overlays can include neighbors.

Use the last plotted vertices at or before *t*−15 s and *t*, with gaps of at most 6.1 s including the edges. Flag an outward net change of at least 3 m. The [planned whole plots](https://github.com/Dmitlaw/whales2human/blob/2c799cd7e6d5e1f9dc6e683e8601b9e00e718c38/experiments/buzz-vertical-retreat-audit.md) covered **0/128** at that density. We saw 49 eligible windows in the baseline details, then [specified the additional enlargements](https://github.com/Dmitlaw/whales2human/blob/efe3fc5a1980264e6260afe4a09dd1f28d0344e9/experiments/buzz-vertical-retreat-audit.md#after-the-failed-whole-panel-coverage-check). The enlarged panels cover **85/128**, including 12/21 retreats. Six missing forecasts have 259a as B with no identified panel. The other 37 fall outside usable enlarged windows.

All 21 enlargements passed the clock and depth check against the matching tag. Median absolute errors at minute starts were .01–2.17 m by panel, with 90th percentiles at most 4.45 m. No partner tag passed on the 19 panels with a time overlap. The grid conversion uses the first and last ticks, with no fitted lag. A second reading of the raw PDF drawing commands with pypdf 5.9.0 recovered all five early flags, the outcome counts and remaining gain. Both readings use the same sensors. Minute agreement cannot guarantee the accuracy of a short displacement.

| B's plotted motion | Retreats after a start | Retreats after zero | Total |
| --- | ---: | ---: | ---: |
| Already outward ≥3 m | 2/2 | 2/3 | 4/5 |
| Below 3 m | 5/31 | 3/49 | 8/80 |
| Unknown | 5/21 | 4/22 | 9/43 |

For 241b row 29305, the preceding minute showed 8.3 m **toward** A's earlier depth. The last plotted interval already showed 8.0 m **away** (p. 200). B then traveled 35.1 m outward. The other marked example is row 29417 (p. 203), about 8.1 m outward before and 22.1 m after. Both followed starts by 241a. Conversely, 241b row 29263 showed 7.9 m outward before the forecast and 20.1 m back toward A's depth afterward, with zero starts by A. The other outward flags are 241a row 28574 and 255c row 42759, both after zeros.

On the 80 covered minutes below 3 m, the unchanged forecasts give loss **.389350 → .391362**. Gains by pair in table order are +.000330 (25 cases), −.001008 (18), −.015321 (30) and +.007951 (7). Raising the threshold to 5 m or reading 3 s earlier leaves the counts unchanged. Reading 3 s later can use future data and changes two flags (loss .378451 → .383751 on 78). Dropping only the internal gap check on the whole plots covers 49, with 42/42 agreeing where both views qualify. The two views share data.

Nine uncovered retreats could bring the total with earlier outward motion from 4 to as many as 13 of 21. Across all assignments of the 43 unknown flags, gain after excluding early motion ranges from **−.018371 to +.014683**. For each possible number retained per pair, take the smallest or largest individual savings, then average the pairwise extrema. This is a missing-data bound, conditional on the observed flags being right.

Of the five timing groups with both marks and outcomes, two have no enlarged coverage. One loses its only retreat to the early-motion screen (29305). Only the groups with cue rows 29200/29202 and 29225/29251/29260 retain both contrasts. All five minutes are **241b to 241a**. This links the two checks and pinpoints the lack of independent comparisons.

## Can another population test the forecast?

**The pressure records can test the movement screen. The public acoustic records we found cannot establish both starts and verified zeros.** We kept these checks outside the Norwegian score. [Plan before transfer](https://github.com/Dmitlaw/whales2human/blob/6e300e7298b02ae4e3ea3a3b344056f7db790099/experiments/buzz-retreat-transfer-plan.md) · [replay and local review list](../../experiments/README.md#t-1010-external-recordings).

### Five paired dates off Dominica

We screened the seven dates in [#332](calf-stay.md#selection-and-clock-checks) with both a pressure inventory and a way to look for shared codas. The tags come from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture). The clocks use [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment), including its corrected 133a times. No extra S01 correction. Codas supply time references only. Matching gaps do not identify a buzz, its sender or an arrival. The deployments are separate from Norway. Several wearers can recur across dates.

For each pair we added the median offset of the dominant cluster of matches to the second tag, sampling pressure at or just before whole minutes on the first. The cue ends 60 s before the forecast. We used the original motion screens in both directions, allowing perfect acoustic coverage as an optimistic assumption. The four rejected pairs 106a/b, 078a/b, 078b/c and 100a/b had 0, 0, 4 and 1 links in their strongest one-second bins. We kept [T-297's release limits](../../experiments/pair_range.py) and stayed on the matching side of the [two reported sensor breaks](https://github.com/lazarevtill/whales2human/blob/4bc282693c5733bff0049f198d68748dbe4ec3aa/theories/failed/next-click.md#a-clock-that-is-11-seconds-off) on 078c and 091a.

Across 4,714 directed boundaries, first exclude 30 for B history, 10 for B follow-up and 20 for the A window. Depth or gap removes 3,364, insufficient approach removes 705 and B's prior minute-scale travel removes 438. Each row below is one [deployment date](pair-range.md).

| Date and tags | Links | Add (s) | Retreats / eligible | Within anchors only | B already outward | Remaining |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 · 119a/b | 73 | 1870.1608 | 7/54 | 0/0 | 5/7 | 2/47 |
| 2015-03-19 · 078a/c | 9 | 2466.8383 | 6/24 | 0/0 | 0/3 | 6/21 |
| 2015-03-31 · 090a/b | 182 | 1449.7150 | 11/33 | 8/26 | 2/3 | 9/30 |
| 2015-04-01 · 091a/b | 60 | 2000.2020 | 6/29 | 1/8 | 0/1 | 6/28 |
| 2016-05-12 · 133a/b | 9 | 109.2380 | 3/7 | 1/3 | 1/1 | 2/6 |
| **Total** | **333** | | **33/147** | **10/37** | **8/15** | **25/132** |

The last four columns all give retreats / directed opportunities. The anchor column restricts the entire required window to the interval between the first and last matched codas. **110 of 147 require extrapolating a clock offset.** The decimals let others replay the calculation. Delays in sound travel and drift limit the physical accuracy. Two directions on one date are dependent.

After counting the 147 we [specified the short-window check](https://github.com/Dmitlaw/whales2human/blob/6af53280312037680d517f70a9d48a0c3ac37470/experiments/buzz-retreat-transfer-plan.md#extension-after-the-pressure-census) before inspecting the intervening samples. The last two columns partition the full set by B's outward travel of ≥3 m in the final 15 s. It preceded **8/33** retreats, falling to **3/26** without 119. On 119a → 119b, first-tag second 5340 had both early movement and retreat. Second 20580 had only early movement. Ending the interval 3 s earlier flagged 7/33 retreats and 7/114 others. Requiring 5 m flagged 7/33 and 3/114. In the 15 s ending at the *start* of the candidate minute, 10/33 and 40/114 were already moving outward on the same axis. These are net movements. A late flag could itself follow a buzz.

We shifted the common minute origin by 0–59 s and the second clock by −1, 0 or +1 s. All 180 grids met necessary counts for 120 cases, 20 of each outcome and three dates with ≥10 cases and ≥3 of each outcome. Removing early movement left **73/180** grids meeting those counts (25, 23 and 25 by offset). These are alternative readings of the same records. The additional requirement of five of each cue per qualifying date remains unchecked. The local review list reduces 1,029 uses to **686 distinct tag minutes** needed to label all histories and cues on the nominal grid. It contains no outcomes. Verify clocks and coverage before interpreting any blank.

### Why the click table cannot supply the labels

The [Marques et al. table](../../SOURCES.md#s1010c-click-interval-audit) contains 254,602 entries on nine of these ten tags. There are no rows for 133b. We found **zero** runs of five successive gaps below 50 ms, and one at 100 ms (090a). Even on 133a, with **119 published adult buzz symbols**, neither cutoff found a single run in 29,543 entries. This rules out this detector on this table as a source of reliable starts or absences. A [separate release with 3,686 buzzes](../../SOURCES.md#s1010z-anonymous-dive-clocks) supplies relative times without a shared clock for the two wearers.

### What two figures predict

Use the original 118 training minutes and the same forecast with visible symbols in place of start flags, including in history. A blank means no symbol detected. No waveform resolves echoes or another animal's clicks. Lower loss is better.

| Record | Retreats / marked | Retreats / blank | History | Add symbol |
| --- | ---: | ---: | ---: | ---: |
| Dominica · adult → calf | 1/1 | 1/1 | 1.348215 | 1.207744 |
| Same record, raw centers | 0/0 | 2/2 | .841534 | .851342 |
| Gulf · before 12:16 | 0/5 | 4/27 | .455273 | .457612 |
| Gulf · whole chart | 3/16 | 13/80 | .474921 | .473008 |

**Dominica.** [Tønnesen et al., Fig. 1a,d and Table 1](../../SOURCES.md#s-t18-tag-wearers) identify the adult and calf on 12 May 2016. The authors report no recorded buzzes for calf J. Following [@vezmenov's #305](https://github.com/vezmenov/whales2human/blob/93407a900e05b4e634ba33985040dfabf85ac1ca/theories/failed/jocasta.md), the panels begin at file seconds 1 and 2342. Their mean absolute depth errors against the respective tags are .17 and .19 m. Moving each circle center right and down by the stroke width (0.229 point, about 16 s horizontally) reduces circle depth error from 8.08 to .24 m. The mark at the 2820 s decision changes bins, altering both forecasts. At 9720 s the cue is blank under either reading. Both decisions end in retreat. The third adult-to-calf follow-up extends beyond the common plot. These are two of the seven opportunities above, with no outcome contrast.

**Gulf of Mexico.** [SWSS Fig. 5.7.6, S174G](../../SOURCES.md#s174g-gulf-trio) shows three wearers on 11 September 2002. [T-174](../failed/gulf-ascent.md#one-new-encounter) extracts depths and hollow triangles. A minute spans about three pixels. The symbol key is uncertain. We used all six directions on the common local clock, first through the 12:16 exposure boundary. The five marked cases all have the middle or bottom whale as B. At 11:03, top → middle, the update raised retreat probability from .079 to .107 and B did not retreat. The full trace includes exposure, recovery and the first 32 cases, with 96 forecasts at 88 distinct recipient times.

| Reading | Before exposure, loss saved | Whole chart, loss saved |
| --- | ---: | ---: |
| Original | −.002339 | +.001914 |
| Symbols 1 min earlier | −.014266 | −.001754 |
| Symbols 1 min later | −.005846 | −.002653 |
| Stricter outline (36 of 37 pixels) | −.003825 | −.001017 |

The small gain on the whole chart changes sign in every challenge. Each figure represents one encounter. Recounting pressure by integer sample indices confirmed all 147 decisions, the early flags, 686 requested windows and 73 grids. A caller-first join and gradient-descent refit on the same figure readings agreed within 4.56 × 10⁻¹¹ on probabilities. These checks verify calculations. Exact transfer of the acoustic rule still needs onset and negative coverage labels on both clocks.

## Did the whales actually separate in depth?

**A movement away from A's earlier depth can coincide with a shrinking gap.** After a marked start on 259b (row 43997), 259a travelled **39.2 m** in the predicted direction (43698–43699). Over the same minute 259b moved about **89.9 m** that way. The estimated vertical gap fell from **55.8 to 5.1 m**. The estimated depth order was the same at both boundaries. This example survives moving A's clock by ±3 s and allowing ±5 m at each A endpoint. There is no enlarged 259a panel for the prior-motion check.

[Plan before comparing gaps](https://github.com/Dmitlaw/whales2human/blob/9fd61e6b1f25217d533d3d3d1ce493dc8dd857c6/experiments/buzz-retreat-gap-plan.md) · [later challenges](../../experiments/buzz-retreat-gap-plan.md#challenge-after-the-first-calculation) · [replay](../../experiments/README.md#t-1010-simultaneous-depth-gaps). This exploratory audit reuses the original cases. [#1038](https://github.com/DenisSergeevitch/whales2human/pull/1038) also tests B's directional movement. Here we ask what B's movement means when **both** depths can change.

### Hold B still

Call the original retreat **R**. Let 0 and 1 denote the forecast and 60 s later. Compare the observed vertical gap change with the change obtained by holding B at its starting depth while leaving A's observed motion alone.

- Observed change *g* = |B₁ − A₁| − |B₀ − A₀|.
- Change with B stationary *h* = |B₀ − A₁| − |B₀ − A₀|.
- A **strict event** requires R, *g* ≥10 m and *h* <10 m. B's movement is needed to cross the 10 m threshold given A's observed endpoints. This is a geometric check. It makes no claim about how A would behave if B actually stayed still.

Among retreats, how often does this stricter description hold? The last four columns use only covered R. "Wider" counts increases ≥10 m. "No increase" counts *g* ≤0. Increases between 0 and 10 m fall in neither column. "B fixed" counts *h* ≥10 m even when the observed gap did not widen.

| Date or group | All decisions | R | Covered R | Wider | No increase | B fixed | Strict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica 119 | 54 | 7 | 7 | 4 | 1 | 3 | 1 |
| 078 | 24 | 6 | 6 | 2 | 4 | 2 | 0 |
| 090 | 33 | 11 | 11 | 5 | 3 | 5 | 1 |
| 091 | 29 | 6 | 6 | 3 | 2 | 4 | 0 |
| 133 | 7 | 3 | 3 | 0 | 3 | 1 | 0 |
| **Dominica** | **147** | **33** | **33** | **14** | **13** | **15** | **2** |
| Norway 241 | 65 | 14 | 8 | 4 | 2 | 5 | 1 |
| 245 | 19 | 2 | 1 | 0 | 1 | 0 | 0 |
| 255 | 31 | 1 | 1 | 1 | 0 | 1 | 0 |
| 259 | 13 | 4 | 2 | 1 | 1 | 0 | 1 |
| **Norway** | **128** | **21** | **12** | **6** | **4** | **6** | **2** |

**Dominica.** Use [S06 pressure](../../SOURCES.md#s06-depth-and-posture) on the [S19A alignment](#five-paired-dates-off-dominica). The gap also widened in 41/114 decisions without R. Of the 14 retreats with widening, 12 would still clear 10 m holding B fixed. The two exceptions were 119a → b at 22260 s and 090a → b at 2640 s on the first tag. Both required extrapolating the clock offset and both had ≥3 m early outward motion. Among the 37 decisions bracketed by shared codas, 10 were R, five had no gap increase and **none** met the strict definition. At 133a second 9720 the gap shrank by 77.0 m despite R on 133b.

Omitting any date leaves 1–2 strict events among 22–30 retreats. Rebuilding the five-date census for all 60 minute origins and three second-tag shifts (−1, 0, +1 s) gives **5.9–39.3%** strict among R. No grid reaches a majority. The 180 dependent readings yield **at most 12 strict events**. Even complete acoustic review cannot reach the original 20-event minimum for this stricter target on these grids. The original 33 retreats remain available for the original question pending verified sound labels.

**Norway.** Keep B's [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) minute readings. Interpolate A's [validated S300F depth trace](#was-b-already-moving) at both B boundaries, using bracketing vertices ≤6.1 s apart within one enlargement. These later depths define outcomes only. Checking A here covers **84/128**, distinct from the 85 with B's prior motion. Of 72 covered decisions without R, 47 widened. On 241b row 29260 → 241a row 27924, B moved 65.2 m outward, the gap grew 29.1 m and holding B fixed would shrink it 36.2 m. The second strict case is 259b row 43939 → 259a row 43640. Both follow marks (2/34 vs 0/50 strict). Only the first has B's prior motion covered. Replacing the plots with linear interpolation between A's minute readings changes strict status on 2/12 covered R (cue rows 29202 and 43939). No missing case is filled from these estimates.

### What changes in the forecast comparison?

Keep both probabilities learned for the original outcome. On the same 84 covered decisions their equal-date log losses are .504549 → .500544 for R and **.299711 → .311198** for the strict outcome. Compare within each outcome only. Both models retain their original training target.

**Missing outcomes.** Only nine uncovered R can change the strict labels among all 128. Even making all nine strict gives just 11/21, so the majority question remains open in Norway. For binary log loss the saving is affine in the outcome. Set each unknown in turn to whichever value helps the update most, or least. Across all **512** assignments, equal-date saving ranges from **−.014030 to −.004764 nats**. Even after omitting any one date the upper bound stays below zero (largest −.001436). These bounds describe uncertainty about labels on a fixed sample.

**Measurement challenge.** Shift A by −3, 0 and +3 s. At each shift, ±5 m per A endpoint allows up to ±10 m change in either *g* or *h*. Keep a label only if all three readings and these conservative ranges certify it. This leaves 12 uncertain R. Across the resulting 4,096 assignments saving is **−.019498 to −.003014**. The largest possible slope at weight zero, the equal-date average of (outcome − history probability) × (mark − expected mark), is −.001666. By [concavity](#could-timing-or-a-smaller-weight-rescue-it), **no positive common weight helps the fixed probabilities** under these allowances. Every R has A in baseline during the follow-up. Dropping the stationary-B condition still gives negative saving at the original weight (upper bound −.002070 with allowances), but the slope can be positive. The allowances are sensitivity choices, with no guarantee of physical accuracy.

**Does the update at least put the events in the right minutes?** Both forecasts may overpredict a rarer outcome. In a [post hoc check](https://github.com/Dmitlaw/whales2human/blob/4b12c1f4cb931e34cec251751ad25906a2112cbb/experiments/buzz-retreat-gap-plan.md#can-an-incorrect-event-rate-explain-the-negative-score), condition on each date's strict event count. Give every possible subset of that size weight proportional to the product of its forecast odds. A common shift of all log odds on a date cancels. Divide the negative log probability of the observed subset by that date's decisions, then average the dates. Zero-event dates contribute zero. Conditional saving ranges from **−.002269 to +.006778** across the 512 completions and −.005332 to +.007949 with allowances. Which minutes carry information remains unresolved. This diagnostic uses the count after the fact. Repeated minutes and directions share the same encounters. We make no significance claim.

A second calculation read the raw PDF drawing commands (gap differences below .004 m between readers), indexed the pressure files by integer sample number and enumerated the missing labels with a separate probability normalization. Agreement checks the arithmetic. Neither record establishes horizontal separation, receipt of a buzz or an evasive response.

## What a new encounter needs

The early outward movement precedes the **forecast**. It could still follow the buzz. The plots cannot date a reaction, and a vertical gap leaves horizontal separation unknown. [The pair audit in #401](https://github.com/DenisSergeevitch/whales2human/pull/401) describes why overlapping tags alone provide weak evidence of proximity. Shared prey, dive phase and undetected within-minute changes remain plausible. The next test needs synchronized tags that record the same identified buzz at the receiver, measure relative position and record B's movement before arrival at finer resolution across several new encounters with both cue categories.

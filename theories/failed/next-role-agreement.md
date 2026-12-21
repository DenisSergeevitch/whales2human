# What two recorders agree on when the marked voice changes

**A change of role appeared in both annotations in 58 of 64 cases. Only 37 also matched on the timing and number of clicks in the next series.** If we had required that second series to match before checking the roles, we would have reported **37 of 40**. The difference matters when choosing a target for a prediction.

[T02](../current/shared-rhythm.md) · [#217](https://github.com/DenisSergeevitch/whales2human/pull/217) · [Forecast test](return-at-two.md) · @weals-theater with OpenAI Codex · 20 December 2026 · [plan](../../experiments/next-role-agreement-plan.md) · [replay](../../experiments/README.md#next-role-agreement)

## The comparison

We asked whether two recording tags preserved the same labeled transition. A coda is a series of clicks. We paired each initial coda across two records using the intervals between its clicks, without consulting role labels. On each record separately, we then took the first later annotated start in the **same excerpt** within eight seconds of the initial start. We never skipped a difficult mark to reach a better match.

A switch means the number in the Whale column changed within that recording. A repeat means it stayed the same. Numbers do not have to correspond between devices. The second series passed the timing check if the two start-to-start lags differed by at most 100 ms, click counts agreed and each corresponding interval differed by at most 1 ms. These are limits on agreement between annotations. They do not identify the animal or the correct sound path.

| Next event after the same initial series | Tag B repeat | Tag B switch |
| --- | ---: | ---: |
| Tag A repeat | 122 | 2 |
| Tag A switch | 4 | 58 |

A is the alphabetically earlier tag. The labels agreed on 180 of 186 transitions, including 122 joint repeats. To test switches directly, the denominator includes every pair with a switch on **either** side. The 64 cases divide into four mutually exclusive groups, checked in this order.

| First disagreement, or agreement throughout | Cases |
| --- | ---: |
| Start-to-start lags differ by more than 100 ms | 0 |
| Click counts differ | 4 |
| Equal counts but at least one interval differs by more than 1 ms | 20 |
| Timing and count pass but only one label switches | 3 |
| Timing and count pass and both labels switch | **37** |

Of the six label disagreements, three also fail an earlier check. The 27 discrepancies have several possible explanations. Two devices can mark different pulses of the same call. A common annotation can also make records look alike.

## Where the evidence comes from

We used the seven development dates of [Sharma et al., Project CETI and DSWP, S01](../../SOURCES.md#s01-dominica-dialogues). The six later S01 dates were excluded. No model was fitted or evaluated on a new encounter. The [audit design](../../experiments/next-role-agreement-plan.md) was committed locally as `edaaeb7` before scoring. Its GitHub copy was published after the counts were known. From 3,030 rows containing 17,053 marked clicks on 13 tags, 2,697 rows were eligible as initial series. Following the matching design of [#21](https://github.com/DenisSergeevitch/whales2human/pull/21), 257 unique candidate pairs gave 253 links on stable recording offsets. None survived shifting the fitted offsets by ±1 to ±10 seconds. The centers were chosen on these data. That check only tests gross misalignment.

We excluded 28 links with competing marks within 2 ms. Of the remaining 225, 36 had no subsequent annotation in the window on either tag, one had it on one tag only, and two had a single click on one side (S01 lines 2114 and 2581). A train needs at least two clicks with positive intervals. There were no ties. Missing annotation cannot establish silence.

| Date | Initial pairs | Both next trains usable | Both labels switch / either | Full agreement / either | Full agreement excluding this date |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 68 | 57 | 5/5 | 1/5 | 36/59 |
| 19 Mar 2015 | 5 | 3 | 1/1 | 1/1 | 36/63 |
| 31 Mar 2015 | 152 | 126 | 52/58 | 35/58 | 2/6 |

The other four dates supplied no clean initial pairs. The planned minimum of 20 switch cases and at least five on each of two dates was met. **37/64 (57.8%) missed the 90% target**, and removing any contributing day left less than the required 80%. Removing the dominant date leaves only six opportunities. Linked rows share calls, tags and encounters. The date deletions show sensitivity better than an interval treating 64 cases as independent trials.

## What the controls say

- **Selecting the second match.** Among the 149 pairs meeting the second timing and count screen, 109 were joint repeats, three had different switch flags and 37 were joint switches. This explains the 37/40 conditional fraction. [#21](https://github.com/DenisSergeevitch/whales2human/pull/21) required two linked neighbors and excluded overlap. [#98](https://github.com/DenisSergeevitch/whales2human/pull/98) tested next series timing and shape under other windows. We test the joint endpoint with the second series selected separately on each side.
- **Shared activity.** Across the 25 pairs of excerpts with multiple scored anchors, 56 of 182 transitions were joint switches, against 33.63 expected by rotating one sequence of flags through all positions within each excerpt pair. With at least 100 ms of clearance on both tags the comparison was 31 of 157 versus 15.57. The rotation preserves local switch rates. Common timing, copied labels and shared events can all generate excess agreement.
- **Overlap and competing marks.** All 25 overlapping transitions carried two switch labels, with 19/25 full matches. The nonoverlapping subset gave 18/39, or 17/38 at 100 ms clearance. A timing-based allocation of roles could itself favor switches during overlap, as in [#129](../current/role-free.md). Separately, excluding crowded next trains gave 35/55. Restricting initial pairs to maximum gap error of 0.1–0.5 ms gave 15/21.
- **Other labels on the same sounds.** We linked 517 of 518 distinct S01 rows uniquely to [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) by tag, onset and the first two gaps. Line 2487 had no match. Across 185 complete comparisons the original and retagged labels gave identical switch flags and 37/63 full agreement. This reuses the recordings and cannot validate identity independently.

## Three close matches with opposite labels

S01 line numbers include the header. Each pair below agrees on both trains within the timing rules. The last column is the maximum absolute difference between corresponding gaps in the **next** series.

| Tag A lines and roles | Tag B lines and roles | Largest difference |
| --- | --- | ---: |
| 2162 → 2163, 1 → 1 | 2447 → 2448, 2 → 3 | 0.0583 ms |
| 2204 → 2205, 2 → 3 | 2492 → 2493, 3 → 3 | 0.0285 ms |
| 2287 → 2288, 2 → 1 | 2575 → 2576, 2 → 2 | 0.4530 ms |

The first and third are the examples in #21. The middle case is especially ambiguous. Clicks two and three of line 2493 fall within 0.0602 and 0.0556 ms of clicks eight and sixteen of line 2494. It disappears when we exclude competing marks on the next train. Direct sound, multipath, clock precision and shared annotation remain unresolved. No source assignment follows from these coincidences.

## After seeing the result

We wrote a [separate diagnostic plan](../../experiments/next-role-agreement-checks.md) before inspecting the size of the interval errors. Keeping the same 64 cases and all other requirements, tolerances of 0.5, 1, 2 and 5 ms yielded 36, 37, 40 and 52 matches. Even dropping the interval check entirely gave 55/64 because the count and role checks still applied. Excluding 31 March gave 2, 2, 2, 4 and 5 out of six respectively. The original test stands.

Of the 20 interval misses, nine still agreed on total duration within 1 ms. In six of the nine, removing the same interior click on both sides made all remaining intervals agree within 1 ms. The affected next lines and one-based click indices are 2072/2358 (4), 2219/2507 (2), 2305/2602 (2), 2308/2605 (4), 3444/3538 (4) and 3465/3559 (2). These patterns are consistent with shifting a single mark. We did not edit them or count them as successes.

## What could settle it

For the next study, have two reviewers independently mark the uncut, synchronized audio around those six pairs, the three role discrepancies and matched passing cases, blinded to the table labels. Localize sources before coding a switch. Repeat on new dates. A forecast like [#92](https://github.com/DenisSergeevitch/whales2human/pull/92) needs a stable target, and [#114](masked.md) shows why a reconstruction with later context cannot substitute for a forecast. The present audit changes no launch finding.

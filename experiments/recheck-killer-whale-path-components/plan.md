# Plan · What contributes to the extra displacement during pilot whale playback?

Owner @SeiOkami. Codex designed this exploratory reanalysis. All tracks were already used in [T-2592](../../theories/current/killer-whale-flight.md) ([#2592](https://github.com/DenisSergeevitch/whales2human/pull/2592)).

## Question

The study loudspeaker played long-finned pilot whale sounds or level-matched noise to tagged killer whales. At the first marked playback row, ask about the tagged whale's movement over the next three five-minute steps. The prediction is a positive gain in chord speed, with more of that gain explained by higher course efficiency than by faster steps. The rival is faster movement between sampled positions with similar course efficiency. A 15-minute increase in chord speed can occur by either route. The boat and ongoing activity remain possible explanations.

T-2592 used prior speeds to predict chord speed. It reported a +0.45 m/s mean excess for pilot whale playback, ordinary and playback path-speed averages, and the time profile of individual step speeds. This study partitions an excess from matched windows into two components on the same trials. It also checks each component before exposure. The published direction score addresses moving away from the source and cannot identify this partition. [T-89](../../theories/failed/positive-control.md) and its [#2520 follow-up](../../theories/failed/sonar-fluke-onset.md) illustrate coverage losses and a movement difference already visible before sonar on other animals.

## Inputs and coverage

Use [S2592K](../../SOURCES.md#s2592k-killer-whales-hearing-pilot-whales) from Selbmann et al. 2026 ([paper](https://doi.org/10.1038/s41598-026-35574-7)). Verify the two hashes before processing.

| File | SHA-256 |
| --- | --- |
| 41598_2026_35574_MOESM6_ESM.csv | af1b87edd154a33a6000b469e7d14376f2a5094ab4899617239d11a37fe099c1 |
| 41598_2026_35574_MOESM3_ESM.csv | 973ca45ca6de2f5d9e9ac6f15738161a90bc2938c855ae87433570c532ad4ab6 |

The first file supplies five-minute position rows and playback labels. The second supplies stimulus and order for auditing trial identities. Read source rows in file order within tag. Use the first row of each contiguous run of the same non-OFF playback label as the onset, treating a blank or NA playback label as an upsweep, as in T-2592. Verify the run identities and order against the trial table. Require continuous five-minute-grid rows with finite coordinates. Missing positions cannot bridge an interval. Use source positions in km and convert their differences to metres.

The evaluation panel has up to eight pilot whale trials and five noise trials on the same tagged whales. Two upsweeps lack positions during exposure and are excluded from outcomes. Mask their times for reference selection. Average trials within tag then tags within date for each summary. Use the first eight characters of the tag ID (species prefix, two-digit year, underscore and day of year) as the date key. The seven source date groups are represented by year/day keys 21/184, 21/189, 21/199, 21/202, 22/228, 23/181 and 23/188. Both tags on 23/181 share a group. Wider social overlap is unresolved. Every date is spent. No holdout or training split. Known when writing this plan were the paper and T-2592 summaries, including the per-whale chord changes, speed means 1.46/1.38/0.95 m/s (pilot/noise/ordinary), a pre-onset slowdown, the 29-row tag oo22_228a and the track interpolated between sightings oo23_181b. The component estimates had not been calculated.

## Same-whale comparison

Use integer row anchors. At anchor a the history is three steps from a−4 through a−1, ending one grid bin before a. Match on the three step speeds in time order and the history efficiency. For each playback anchor t score [t,t+3]. The pre-cue placebo uses anchor t−4, matching on [t−8,t−5] and scoring [t−4,t−1]. Check outcomes [t−1,t+2] and [t+1,t+4] as timing sensitivities, using the history fixed at t−1 and identical reference anchors with corresponding outcome offsets. These are grid comparisons. Onset can differ from its mark by about half a bin and actual arrival at the animal is unavailable. The later shift can include time after playback.

Create one ordinary reference pool per tag. A candidate anchor a needs continuous finite rows a−4 through a+4. Reject it if any step within those rows overlaps a masked step. For each playback mark run with first row k and last row p, mask step-start indices in [k−8,k+7) and [k−1,p+4); clip to the track. This keeps the target and placebo rows out of the donor pool and leaves a post-playback buffer. For observed windows, exclude a case if any step from the first history row to the last outcome row overlaps another run's [k−1,p+4), or if it runs out of continuous finite rows between these endpoints or fails the positive-path requirement below. Apply the same test to all placebo steps. This retrospective ordinary pool may include unexposed periods after the trial. The target's selection features use only its pre-anchor history.

Rank ordinary candidates by Euclidean distance from the history features, dividing each speed difference by 0.5 m/s and the efficiency difference by 0.25. Use the closest five within distance 2, requiring at least three and breaking ties by earlier row. Use equal weights. Require a positive history path and positive outcome path for every comparable window. Exclude stationary outcomes from the decomposition and count them explicitly. For the primary and placebo comparisons, apply these requirements before ranking references. In the onset sensitivity, hold the selected references fixed and abstain for a shift if the observed window or any selected reference lacks a positive shifted path. Report the number of distinct donor windows, nearest and farthest selected distance, and coverage including reference or outcome exclusions. Donor windows can overlap. They supply references and do not act as independent observations. Report a local sensitivity restricting ordinary anchors to within 24 rows (two hours).

## Components and decision

Let P be the sum of the three step lengths divided by 900 seconds. Let E be the endpoint chord length divided by that step-length sum. D = P E is chord speed. For each outcome and its reference (P0,E0), the speed contribution is (P−P0)(E+E0)/2 and the efficiency contribution is (E−E0)(P+P0)/2. Their sum is the paired chord-speed difference. Use the same references for both terms. Report P and E beside their reference averages, along with both contributions, total gain and the efficiency-minus-speed contrast. Show individual coded trial results and all exclusions. Run the pre-cue comparison on the same eligible tags, with the placebo's own history-matched references. Report the main panel and complete-case onset-shift comparisons separately. For noise, show the paired pilot-minus-noise components within tag and descriptively by order. There is no stimulus test or randomized inference.

Report equal-date means, leave-one-date-out ranges, and 95% percentile intervals using 20,000 resamples of date-level means with replacement (Python Random seed 259243, sorted draws, linear interpolation at rank q×(n−1)). Intervals describe the small observed set and hold selected references fixed. Repeat after dropping both named weak tracks. A directional-persistence verdict requires a positive average chord gain, positive efficiency contribution, and a 95% interval for efficiency minus speed above zero. It also requires a positive corresponding contrast after subtracting the pre-cue contrast on the same tags and positive contrasts at both onset shifts, in the quality sensitivity and in every leave-one-date-out run. For a speed-led verdict apply the same rule with the components reversed. Require at least five dates on the main and placebo common panel and at least four dates after removing weak tracks and in each shift comparison. If the gain is absent, the components cannot consistently be ordered, or coverage misses those floors, report the limiting observation. Report the local check as a sensitivity without a vote. The study can describe a sampled path geometry difference and cannot establish a receiver heard the playback or responded to a particular stimulus.

## Replay and rights

From the repository root, run these two planned standard-library replays with the directory holding both original supplement files in place of DIR.

```sh
python -I experiments/recheck-killer-whale-path-components/score.py DIR
python -I experiments/recheck-killer-whale-path-components/check.py DIR
```

The second implementation will calculate the components by averaging the two orders of changing speed and efficiency and independently verify trial exclusions, counts and date means. Recheck the additive identity and the equality of decisions. The inputs are CC BY-NC-ND 4.0 and stay private. Publish our code and derived summaries, with no source rows, positions, paths, bearings or location-level details. Course efficiency is sampled straightness and cannot resolve sub-grid motion or movement relative to the speaker.

## Implementation note · 2026-12-25, before scoring

Supplement 6 has the authors' five-minute row grid and no separate timestamps suitable for checking intervals. TS is a categorical field in this release. Consecutive rows refer to the published grid, with missing coordinates breaking coverage. Check the normalized match distance at 12 decimal places for a deterministic distance threshold and tie break in both implementations.

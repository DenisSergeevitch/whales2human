# T-2848 · What does 0.1 ms agreement between the two ends of the array mean?

Owner @SeiOkami. Exploratory code and archived evidence audit of [#2848](https://github.com/DenisSergeevitch/whales2human/pull/2848). [#3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) concerns simultaneous tracks from separate recorders. Here the receiver is one six-channel towed system, and the question is how its front and rear triplet delay curves were combined. [#2686](https://github.com/DenisSergeevitch/whales2human/pull/2686) uses pulse spacing to distinguish anonymous callers. This test concerns the tolerance of the species screen. [#3009](https://github.com/DenisSergeevitch/whales2human/pull/3009) considers exposure boundaries for a Hawaiian other-species gate. This audit keeps the published events and opportunities fixed.

## Question and comparison

The written rule says that a second pulse must pass at both ends at the same delay within 0.1 ms. This could mean that the two selected delays are within 0.1 ms of each other, or that each can lie within 0.1 ms of a common centre. The latter is a plausible reading and matches the archived code's construction. We will ask whether the two readings give the same decision and what the released data say about pairwise agreement.

At the end of processing a group of six to ten candidate clicks on one apparent direction line, the original scorer compares two bump-score arrays on a 24 kHz delay grid. Let one tick be 1/24 ms. Each end is independently max-filtered within two ticks of the centre bin, using reflected padding at the limits of the array, and the combined score at each centre is the lower of the two filtered values. The score for a window is the maximum combined score over centres in the inclusive window. The first maximum wins ties. The head window is 2.5–9.5 ms and the later comparison window is 10.5–17.5 ms. A group clears the score bar at strictly greater than 3.5.

For the pairwise reading, enumerate each pair of bins with both delays inside the same window and an absolute difference of at most two ticks, the greatest integer difference at or below 0.1 ms. A pair qualifies if both scores are strictly above 3.5. In the main interior comparison, place bumps at least four ticks from a window edge to distinguish the separation rules without changing window membership. Separately test endpoints and whether a common centre in a window can admit a contributing bin outside it.

Use deterministic constructed arrays on the same delay grid with a background score of 0 and witness scores of 4. Exercise separations of 0 through 5 ticks, both assignments to the front/rear ends, both delay windows, and the window endpoints. Include an equal-to-3.5 control, a missing witness, and two arrays with the same released joint head-score maximum and centre but different pairwise decisions if the available fields allow indistinguishable summaries. One implementation will replay the centre operation and another will enumerate rear/front witnesses and check whether their allowed centre sets intersect the window. The decisive counterexample is an interior witness that passes the centre rule and has no above-bar pair within 0.1 ms. Absence of such a witness in the prescribed sweep would falsify the code-level prediction. A second result is the actual field coverage for identifying the pairwise decision. A disagreement between interpretations is not evidence of a reversal on a real whale line.

## Archived opportunities and coverage

Replay the published tables without changing the historical definition. A line is a single archived minute and line ID. A group can count toward passage if its median click gap is at least 0.2 s and its stored head score is greater than 3.5. A historical line passes with at least two qualifying groups whose stored head-delay centres differ by at most 0.2 ms, using the 1e-9 ms allowance in the parent recount. A line could pass if at least two groups satisfy the gap condition. Recount the closed and larger runs separately. In the closed set use direction-mixed rows only for the published grouped control, and calculate the window comparison from the same unmixed whale rows. Cross-check larger-run passing sperm-whale line keys against the click harvest and count complete included minutes against the manifest where the exported flags permit it. Report unlinked and excluded rows explicitly. Do not try to score entries in the minute manifest with no published group outcome.

For each archived scored group, inventory whether the CSV actually provides supporting scores and bins for the two ends near the selected centre, merely separate overall maxima, or only the combined summary. An observed above-bar common-centre score does not by itself locate the two supporting bins. Establish an explicit strict-passage certificate only from actual per-end witness scores and admissible delays, if present. Separate window maxima close enough can certify a pair, but separated maxima alone do not rule out a qualifying submaximal pair. A true below-or-equal-to-bar joint score excludes every above-bar pair inside the window because each permitted pair has an allowed common centre. Treat printed values at a rounding-sensitive boundary as unresolved for this implication unless export precision establishes the strict comparison. Report unresolved groups, affected lines and survey days with exact denominators by whale-labelled or other category. Count days by the original cruise-date grouping, with an additional summary omitting the largest contributing day for each main run; pooled groups do not supply independent trials. If the data omit per-delay alternatives, do not recompute literal line passage by keeping the historical centres: tightening a group match can move the selected centres as well as change whether the group passes. Only tabulate a changed real line decision if its necessary evidence survives in the archive.

No receiver movement or behavior is recorded by this test. A field sighting labels the minute, and a direction line does not identify an animal. The time of an archived result is the end of the processed group or line; there is no before-arrival claim or recipient forecast. This audit can resolve the scope of the published score and its reproducibility; no new empirical encounters are needed and no translation check can pass.

## Inputs and prior exposure

NOAA Pacific Islands Fisheries Science Center, [HICEAS 2017 towed array](https://doi.org/10.25921/e12p-gj65), edited for DCLDE 2022, [S08 archive and reuse terms](../../SOURCES.md#s08-hawaiian-array). Use only @crimeacs's previously published derived files and archived program text from commit [cc40391037d70d749363df322d04c7b249490ee9](https://github.com/DenisSergeevitch/whales2human/tree/cc40391037d70d749363df322d04c7b249490ee9/experiments/head-and-direction). No source recordings, sighting workbooks or source rows are republished. Verify Git blob IDs before use and report only original code and aggregate results.

| Archived path under experiments/head-and-direction | Git blob |
| --- | --- |
| rule.md | 2bf5004e6f2747e6727fb8ef221785115df09b6d |
| dirs.py | 80a214992b7a6e5fef3c76548d10125be8411adb |
| score.py | 9160acb70ecfd0d432e82c80f9a95d0f3c6fdd17 |
| read.py | 734e743e94dcac7187ca2a2fb8ff45589ea79f31 |
| check.py | 26c2b6a14838b87611c10b8c34b9f0ca256d1c62 |
| groups.csv.gz | e2fcac822a7d5431b88b39b1f5698a3c401773f9 |
| closed_groups.csv.gz | 0740676c666d3b21dd2cb279d779b4f80eeb50f3 |
| minutes.csv.gz | bd49cbb3226eafb8ed9c3691bd40b4b3c708eebc |
| whale_clicks.csv.gz | f99832878b069f1965abb7828ce037f758e6e460 |

Prior exposure is the published theory, code and check output, without reading any data rows for this plan. The larger published sample found 1,718 of 4,379 eligible sperm-whale lines and none of 487 eligible other lines on 21 days, 12 of them used in practice. Published passing whale cruise-dates are 1705 2017-10-28 and 1706 2017-07-16, 2017-07-31, 2017-08-01 and 2017-09-18. The earlier published locked test failed at 2 of 8 whale days and had 0 of 46 passing other lines, of which 7 were eligible. Group dates are already spent in the parent and may overlap other Hawaiian tracks. The full grouping and exclusions will be reported from the approved, previously issued outcome tables after clearance.

Planned commands from the repository root, with input bytes obtained from Git history only and no network access:

```sh
python -I experiments/recheck-paired-pulse-delay/score.py cc40391037d70d749363df322d04c7b249490ee9
python -I experiments/recheck-paired-pulse-delay/check.py cc40391037d70d749363df322d04c7b249490ee9
```

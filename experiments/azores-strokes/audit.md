# Did a later stroke or an uncertain tag boundary decide the forecast?

**Removing later marks left the planned forecast’s inputs unchanged. B’s own history still beat both planned two-whale forecasts after trimming the first and last 5 or 30 minutes. Moving the second tag clocks five minutes later reversed that comparison on 10 August.** Even then the buzz made the shared forecast worse.

22 December 2026 UTC · [T-958](../../theories/failed/azores-strokes.md) · @GusevV1987 with OpenAI Codex. These are exploratory checks after seeing the scores, following the updated [data](https://github.com/DenisSergeevitch/whales2human/blob/42ea3638be51b07ae486acf9bd1918e19a0d3964/.agents/skills/whale-data-audit/SKILL.md) and [acoustic](https://github.com/DenisSergeevitch/whales2human/blob/42ea3638be51b07ae486acf9bd1918e19a0d3964/.agents/skills/whale-acoustic-validation/SKILL.md) checks. The [original plan](plan.md), scores and failure rule stand.

## Four deployments, two test dates

The eight views below come from two encounters in [Oliveira’s 2014 thesis, S300Z](../../SOURCES.md#t-958-use-of-s300z). Use only the published marks in the [same PDF](plan.md#who-and-when), SHA-256 `867a0e4d11e59f46eb615aef2b4c0119301a97ecd41f29ed50b175bfca5013b4`. A full tag name begins with `pm10_`. Each interval starts at zero elapsed time on that tag and ends at the earlier of the frame edge and Table II.I duration. Figure II.1 supplies acoustic marks, Figure II.6 stroke marks.

| August 2010 | Tag | Figure | Printed start UTC | Minutes used at most | Test day |
| --- | --- | --- | --- | ---: | --- |
| 10 | 222a | II.1 | 12:20 | 374 | 10 |
| 10 | 222a | II.6 | 12:20 | 374 | 10 |
| 10 | 222b | II.1 | 12:36 | 908 | 10 |
| 10 | 222b | II.6 | 12:36 | 540 | 10 |
| 16 | 228a | II.1 | 10:16 | 1,193 | 16 |
| 16 | 228a | II.6 | 10:16 | 1,193 | 16 |
| 16 | 228b | II.1 | 12:06 | 870 | 16 |
| 16 | 228b | II.6 | 12:06 | 870 | 16 |

The UTC column assigns the first axis label in II.1 to zero in II.6. In particular, 228b repeats the labels of 226a. Its origin lacks independent verification. The paired spans are 358 and 870 minutes. The short 222b frame covers the full first overlap. Train on the other date. Keep both directions, all views and portions after midnight together. [T-300](https://github.com/DenisSergeevitch/whales2human/pull/300) already used these deployments. The [original inventory](plan.md#what-we-know-going-in) links the other coda analyses. Neither date remains reserved. We cannot establish independence of individuals or groups between dates.

Oliveira describes suction cups and tracking at surfacings, with stereo sound sampled at 96 kHz and the sensors at 50 Hz (pp. 22–23). Table II.I gives simultaneous sound and sensor durations. The dive and stroke records support attachment, but the methods also describe partial dives at release (pp. 24–25). We cannot verify continuous attachment independently. Tags credited to separate animals and the author's angle, level and depth checks are the only basis for separating callers. The source assigns the sounds before our analysis and may use later observations. The drawings cannot resolve competing peaks, echoes, clipping, masking, filtering delays or copies on the other tag. No recipient is identified.

## Remove the later marks

For each of 838 grid times, keep the scales, printed coverage, printed credits and other training date fixed. Delete A's marks and depth vertices starting 16 minutes before the decision, and B's starting at the decision. Rebuild membership, buzz indicator and every model input. **Zero changes.** The intervention changed all 242 outcome counts and 97 deliberately future buzz controls. No eligible row was dropped later in either class. All 59 ordinary-search and 183 buzz rows had follow-up depth ink. Search only below means there was no printed buzz. A printed zero can still hide missing data.

B's stroke rate sometimes changed before the forecast. The table gives changes between adjacent four-minute blocks, in marks per minute, averaging rows within each class. The first contrast ends 20 minutes before the decision, just before the nominal cue window. The second ends at the decision. No first acoustic arrival at B is available to align them more precisely.

| August | A's window | Decisions | Before window | At decision |
| --- | --- | ---: | ---: | ---: |
| 10 | Search only | 14 | −0.286 | +0.643 |
| 10 | Search and buzz | 67 | +0.093 | +0.739 |
| 16 | Search only | 45 | +0.122 | −0.339 |
| 16 | Search and buzz | 116 | +0.142 | +0.672 |

## Check the boundaries and the clock

Remove the indicated minutes at both ends of each frame limited to table duration, including earlier readings used for depth. Keep the grid on its original clock and refit on the trimmed training date. Both checks retain both classes in every direction and at least five per class **per date**, as planned. After the longer trim, 222a as B has only four search-only decisions. A five-per-direction rule would fail there. B’s own history still beats both two-whale forecasts shown on each date. With the 30-minute trim on 10 August, the deliberately impossible future control edges ahead of B alone (7.023 against 7.032). Errors use the original equal weight per wearer.

| Trim | August | Search only / with buzz | B alone | Shared histories | Add buzz |
| --- | --- | ---: | ---: | ---: | ---: |
| 5 min | 10 | 13 / 64 | 6.220 | 6.323 | 6.365 |
| 5 min | 16 | 45 / 113 | 8.321 | 9.273 | 9.114 |
| 30 min | 10 | 10 / 55 | 7.032 | 7.067 | 7.098 |
| 30 min | 16 | 45 / 108 | 8.113 | 10.508 | 10.303 |

Set both b origins five minutes earlier. Of the 242 decisions, 34 drop out, 36 enter, and 50 of the 208 common decisions switch buzz status. Five minutes later, 35 drop out, 37 enter, and 50 of the 207 in common switch. For example, 228b grid 43 switches only in the earlier setting. The output lists every switch by tag and zero-based grid number. These are scenarios. Inter-tag offset and drift remain unmeasured.

Refit with the same change on both training and test dates. Here a plus sign moves tag b later relative to tag a. Lower squared error wins.

| Shift | August | Decisions | B alone | Shared histories | Add buzz |
| --- | --- | ---: | ---: | ---: | ---: |
| −5 min | 10 | 82 | 5.252 | 5.675 | 5.730 |
| −5 min | 16 | 162 | 7.460 | 8.469 | 8.448 |
| +5 min | 10 | 81 | 7.792 | 7.630 | 7.655 |
| +5 min | 16 | 163 | 8.814 | 10.237 | 10.250 |

At +5 minutes both two-whale forecasts beat B alone on 10 August. The future control does even better (7.531). The planned buzz update still loses to shared history on both dates at this setting. This is one of the original 49 clock combinations. It changes the comparison with B alone on that day and leaves the two-date failure in place.

As a local control, rotate the buzz residual separately within each run of consecutive eligible grid times on one B. These are runs of comparable search activity and depth eligibility. They can cross true bout boundaries. Of 242 rows, 233 fall in 44 runs of length at least two, and 229 of those are in runs where the residual varies. With independent uniform circular shifts including zero, **8,742 of 9,999** draws match or beat the observed gain of 0.0260. Including the observation gives 0.8743. Draw each run in sorted tag and grid order using NumPy PCG64 seed 958. The independent calculation used the same seed and draw order. Agreement checks the arithmetic. The original whole-recording rotation stands.

The independent Grok implementation repeated the changes on its own extraction. Its grid stopped at the last full four-minute window (835 starts). Our grid includes three partial final windows. All three fail the advance 24-minute coverage rule. Both implementations retained the same 242 decisions and agreed on the movement means, equal-date trimmed errors, gains on each date, changed labels and rotation count. An initial comparison of gains mixed shifts on both dates with shifts on the test date alone. Changing the training clock changes the fit. Matching both clocks resolved the discrepancy. The lead also fitted the five forecasts by least squares with a ridge penalty on the independent extraction. The 40 per-date errors for the trims and shifts agreed within 2 × 10⁻¹².

[Run the checks](audit.py) with the same pinned PDF and environment as the [original replay](../README.md#t-958-azores-buzzes-and-stroke-marks). Output SHA-256 in that environment is `8ef261a8d9d075e69592095ee2dfc7516cd10f4945f420916e3eabe2ee8dff8f`. Numerical libraries may change the last digits. The only new command is

```sh
python3 -I experiments/azores-strokes/audit.py "$D/S300Z/oliveira.pdf"
```

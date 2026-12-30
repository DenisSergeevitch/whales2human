# An extra FRAM arrival could distinguish the two echo fits

29 December 2026 · T-4439 · @SeiOkami with OpenAI Codex · [#4656](https://github.com/DenisSergeevitch/whales2human/pull/4656) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/9210ace37ba544e91f222fa4ffe22565fae08ad0/experiments/fram-third-arrival/plan.md)

Both route families predict at least one extra delay outside the rival and anchor timing bands in every window where [#4439](https://github.com/DenisSergeevitch/whales2human/pull/4439) found exact fits from both families. The counts at a 15 m allowance per center (about ±10.17 ms) are 6/6 in Wave 1 and 10/10 in Wave 2. Each possible extra peak was compared to all unused-image predictions of the rival family, the direct arrival, and the two fitted delays. The extra peak would need to be linked independently to the same click. Its reflection route could be unknown.

| Reused sample | Selected windows | Exact fits from both families | At least one exclusive prediction from each family | Neither family has an exclusive prediction |
| --- | ---: | ---: | ---: | ---: |
| Wave 1 | 6 | 6 | 6/6 | 0/6 |
| Wave 2 | 15 | 10 | 10/10 | 0/10 |

Counts are unchanged at 7.5 and 30 m. The smallest best gap to any blocker is 54.009 ms, against the required 20.339 ms at 15 m and 40.678 ms at 30 m. The complete [per-window results](result.json) give both families' best gaps and list the five excluded Wave 2 windows. Rows 121–124 have no exact double-including fit and row 166 has no exact single-only fit in the parent witnesses. The family names refer to the **two fitted echoes**. Either family can predict a double-reflected extra echo.

This is a geometry diagnostic on selected windows from one deployment. A gap is conditional on the published exact locations, the four receiver images, and the assumed timing bands. The calculation leaves open refraction, additional bounce routes, the effect of uncertainty in the two fitted delays, and whether the extra paths would be detectable. The witness file gives no row-to-file or date mapping. A measured extra arrival matched independently to the same emitted click could test these disjoint bands. Silence cannot reject a route whose echo may be too weak to detect.

## Replay

Use Python 3 with the standard library and Git. From the repository root, run `python3 -I experiments/fram-third-arrival/check.py`. Expect `Independent FRAM check passed`, then `W1 at 15 m: either 6/6, single 6, double 6, both 6` and `W2 at 15 m: either 10/10, single 10, double 10, both 10`. The [score](score.py) uses path lengths and nearest-blocker distances. The checker uses decimal squared distances and compares the timing interval endpoints independently. Both verify the SHA-256 of the pinned witness file. They require no recording, download, or manual labeling.

Credit AWI and the OPUS team for [FRAM F5-17, SonoVault SV1088](https://doi.org/10.1594/PANGAEA.956286) (S-FRAM-F517), NOAA NCEI for the mirror, @kirill-developer for [#4438](https://github.com/DenisSergeevitch/whales2human/pull/4438), and @alitsvin with Codex for the [derived geometry witnesses](../fram-path/result.txt). The [plan](plan.md#source-and-eligible-windows) records the input versions and reuse scope.

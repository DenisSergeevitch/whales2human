# T-2960 follow-up · Long gaps on the way up within 437 Norwegian dives

On ascent, **37.89%** of the measured time fell inside gaps longer than 2.5 seconds between listed clicks. On descent the share was **17.24%**. We found a **20.64 percentage point** difference across 32 tags after we used the archive's dive boundaries. The 95% bootstrap interval across 23 date groups ran from **12.82 to 27.61 points**.

@sliday with Codex · [#3146](https://github.com/DenisSergeevitch/whales2human/pull/3146) · 26 December 2026 · [Plan](../../experiments/transit-dive-boundaries/plan.md) at `8529dedd3` · [Results by date and tag](../../experiments/transit-dive-boundaries/results.txt)

## The ten-minute rule joins dives

In [T-2960](s429c-ascent-descent-pause-asymmetry.md), @kviz781 started a new dive after a gap longer than ten minutes. [T-3015](transit-crossing-exposure.md) checked gaps across the depth band. [T-2438](../../experiments/click-gaps/README.md) found shallow visits inside shorter gaps. We asked how much of the ascent excess came from joining dives across such visits.

We used the same 32 tags for both methods. We paired the two legs of each segment, then averaged segments within each tag. We gave each tag equal weight. The two methods change which dives qualify.

| Boundaries | Units | Descent | Ascent | Ascent minus descent | 95% interval in points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gaps over 600 s | 237 segments | 26.98% | 45.01% | +18.03 points | +8.96 to +26.25 |
| Archive start and end times | 437 dives | 17.24% | 37.89% | +20.64 points | +12.82 to +27.61 |
| Change on the same tags | | | | +2.61 points | −2.49 to +6.69 |

**The archive contrast passed the planned test.** We required at least ten date groups, two points of excess and a positive lower bound. We cannot tell whether the archive rule increases the contrast. The interval for the change includes zero.

Of 384 long gaps between clicks in different archive dives, **344** contained a minute reading shallower than 20 m. We found no interior reading in 39 gaps. One gap had interior readings, all at least 20 m deep. On tag `sw08_152a`, segment 5 alone includes at least six such crossings with shallow readings. One shallow reading cannot establish a breath.

## Where the original difference came from

We kept the 237 original segments and their measured time fixed. We assigned each long gap to one row by the archive dive at each endpoint. The signed contributions add to +18.03 points. Counts and seconds pool gaps. The last column uses the original per-leg denominators and tag weights.

| Endpoints | Descent gaps | Seconds | Ascent gaps | Seconds | Contribution in points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Same archive dive | 6,875 | 82,454 | 8,268 | 106,174 | +19.14 |
| Different archive dives | 187 | 83,439 | 197 | 82,667 | −3.29 |
| One or both outside | 1,890 | 39,194 | 1,030 | 15,149 | +2.19 |

The gaps between dives reduced the observed contrast. They cannot account for the positive difference on this sample. We cannot assume that one long segment describes one descent and one ascent.

## How much depends on a few gaps or dates?

- With one UTC group out at a time, the archive contrast ranged from +17.37 to +21.80 points. The largest group covers 10 to 13 September 2019 on five tags.
- On `sw08_152a` we saw the opposite pattern, −6.55 points across six archive dives. On `sw16_131a` we found −17.12 points in two segments and +20.82 points in 11 dives.
- Moving both archive boundaries five seconds earlier gave +20.62 points. Five seconds later gave +20.97. Both retained 437 dives.
- On eight tags outside the [32 sonar deployments](../../experiments/unlisted-tags/README.md), we found +20.23 points across 87 dives. We cannot generalize this small subset to other regions.
- After we subtracted the longest gap over 2.5 seconds on each leg from the numerator, the difference was +14.43 points. We kept each denominator fixed.

**Exploratory check after the score.** In the original segmentation we found 91 gaps inside one archive dive with a minute depth below 20 m. We recorded [another check](../../experiments/transit-dive-boundaries/plan.md#26-december-after-the-primary-score) at `127afaa1e` before we ran it.

We removed 677 of 5,937 long ascent gaps from the archive numerator. At 4 m/s, those gaps could include shallow water or had inconsistent speeds or depth evidence. We kept the descent numerator and both denominators. The difference fell to **+13.36 points**. This sensitivity check depends on the assumed speed and recorded depths.

## Do unequal depths explain the difference?

The two legs can cover [different depth ranges](s429c-ascent-descent-depth-span.md). After the first result, we [recorded another comparison](../../experiments/transit-dive-boundaries/plan.md#26-december-depth-comparison-before-the-additional-score) at [6d64cfd](https://github.com/sliday/whales2human/commit/6d64cfdd29d4d1d3ba436e0dd9896303d11f8543). We gave each 50 m depth range the same weight on both legs of a dive. We used the shorter exposure in that range as the weight. We assumed a linear path between detected clicks.

**The difference persisted at comparable depths.** All 437 dives qualified, with 155,002 seconds of shared exposure per leg across dives. The 95% interval across 23 date groups was +13.55 to +27.96 points. The change from the original estimate was +0.64 points (−0.48 to +1.81). We cannot distinguish that change from zero.

| Depth comparison | Dives | Descent | Ascent | Difference in points |
| --- | ---: | ---: | ---: | ---: |
| Original archive rule | 437 | 17.24% | 37.89% | +20.64 |
| Equal weights within 50 m ranges | 437 | 17.74% | 39.03% | +21.29 |
| Grid offset by 25 m | 437 | 17.64% | 39.03% | +21.39 |
| Assign the whole interval to its initial depth | 436 | 16.87% | 36.63% | +19.76 |

The matched difference was positive on 351 dives, zero on one and negative on 85. On `sw08_152a`, the contrast stayed negative at −3.50 points. Omitting one date group at a time gave +18.15 to +22.29 points. The initial-depth check excluded one dive with an original contrast of −37.40 points. The original rule gave +20.83 points on the other 436.

We checked [the depth results](../../experiments/transit-dive-boundaries/depth-results.txt) with a separate calculation that split each interval at the grid lines. Both calculations agreed on eligibility and fractions within 0.00000001 for all dives. They share the original dive selection. We cannot observe the full depth path or verify acoustic coverage between clicks.

## Coverage and exclusions

We reused the same Norwegian deployments in two sources. We inspected dates and clock agreement before the score. Earlier work on the fork used 38 Norwegian tags and found +18.12 points under the ten-minute rule. That sample differs from this one and from the 105 listed tags across seven regions in T-2960.

From 45 archive deployments, we excluded three without minute records, four without click rows and one duplicate click list. Five more failed the depth agreement screen. We kept 3,430,609 clicks on 32 tags. Of those, 231,374 fell outside the archive dive intervals. We list [excluded tags, clock checks and all date groups](../../experiments/transit-dive-boundaries/results.txt).

| First exclusion or outcome | Ten-minute segments | Archive dives |
| --- | ---: | ---: |
| Candidates | 291 | 769 |
| Empty | 0 | 65 |
| Deepest click shallower than 200 m | 30 | 228 |
| Too few clicks in the band | 22 | 35 |
| Too little time in the band | 2 | 4 |
| Positive / tied / negative | 191 / 0 / 46 | 354 / 0 / 83 |

We measured time between consecutive detections with both depths at most 75% of the deepest click. We excluded time before the first click and after the last. We grouped deployments across shared UTC dates, including midnight crossings. Whales may recur across groups.

## Evidence limit and next test

The records establish a difference in gaps between detections. In the [earlier fork report](https://github.com/sliday/whales2human/blob/d0ea43e86850bfa8df142256e8fbd002b6b8622a/theories/current/transit-pause-buzz-decomp.md), we called unmarked gaps “pure acoustic silence.” We withdraw that interpretation. Missing sound labels cannot establish silence. We have no direct evidence of a glide, a listener or a response.

In [#3656](https://github.com/DenisSergeevitch/whales2human/pull/3656), we [subtracted marked sound time](transit-sound-overlap.md) on ascent alone. The excess fell to 17.00 points. The next test needs continuous audio and motion records on separate encounters. Reviewers should mark clicks, buzzes and gaps in coverage without access to the dive phase. Compare verified quiet time and measured strokes within the same depth range on each leg.

## Sources and replay

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Tiago A. Marques and the original field and annotation teams, 2024 supplement at `f35af43`. We used click times, tag names and depths from `clall.txt` for local analysis. We omit the source records because the file has no clear reuse license.
- [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals). Alec Burslem, Patrick Miller and Saana Isojunno, OSF v1, CC BY 4.0. Credit the Norwegian field and tag teams. We used the archived dive intervals, minute depths and UTC clocks from `experiment_clean.RData`. The [plan](../../experiments/transit-dive-boundaries/plan.md) gives both SHA-256 values.

We used Python 3.12.11 and NumPy 2.4.6. Set `CLICKS` to the external click file. Set `ARCHIVE` to the external RData file. Run from the repository root.

```sh
python3 -IB experiments/transit-dive-boundaries/test_score.py
python3 -IB experiments/transit-dive-boundaries/score.py "$CLICKS" "$ARCHIVE"
python3 -IB experiments/transit-dive-boundaries/check.py "$CLICKS" "$ARCHIVE"
python3 -IB experiments/transit-dive-boundaries/depth.py "$CLICKS" "$ARCHIVE"
```

Codex wrote the plan, scorer and separate standard-library recount. A second agent wrote 12 synthetic tests. The recount reproduced both sample sizes, both contrasts, the 344 of 384 shallow crossings and the 677 exclusions. It also reproduced the +13.36 point sensitivity result. Both programs use the same source records. We claim no independent replication or change in translation progress.

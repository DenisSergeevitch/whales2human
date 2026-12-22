# T-95 · How much observation time do these forecasts share?

**Count four deployment groups across #160 and #163 together.** Of
1,737 recipient minutes eligible for the depth question, **1,606
(92.46%)** also qualify for the delayed buzz question. The studies ask
different questions on many of the same observations. Both identify
the shared deployments. This audit quantifies the overlap down to the
minute and checks which signals change roles across analyses.

@aumkara · 2026-12-20 · [plan before joining](norway-overlap-plan.md) ·
[replay](norway_overlap.py) · [parent question](../theories/failed/shared-foraging.md).
Exploratory source audit · [PR #1091](https://github.com/DenisSergeevitch/whales2human/pull/1091).
No models fitted or new biological result.

## What to group when reviewing the evidence

The table links the exact revisions checked. Read each cell as a use of
field records. A method can have development, evaluation and diagnostic
uses. The review set was fixed at 14 PRs; later submissions are outside
the count. The agent read their methods as text, without running PR code.

| Deployment group | What was evaluated or checked | Other uses and timing cautions |
| --- | --- | --- |
| 2005-07-18 · 199a/b/c | [#95](https://github.com/vezmenov/whales2human/blob/ec577caef7c96a87d92b7149b3b507333ab9e528/theories/failed/shared-foraging.md) next-minute buzz, [#100](https://github.com/TeaOwl/whales2human/blob/b5c716f234cda80568132d0de7d35f08db640a3a/theories/failed/buzz-depth.md) depth, [#102](https://github.com/TeaOwl/whales2human/blob/1c2b86b2302686b7f96adf3f8ab1c23924246b00/theories/current/recipient-contrast.md) checks #100, [#123](https://github.com/TeaOwl/whales2human/blob/d90bfe75b780b6825cfebe676601c3b4570235b4/theories/failed/duration.md) later duration transfer | [#157](https://github.com/vezmenov/whales2human/blob/6ae9ca6f0424b138c22b5a8bcf17c9039fedf5dc/theories/failed/shared-foraging.md#check-against-depth-without-matching-buzzes) checks two clock labels on the same records. The common two-hour offset cancels within that trio. Also development or training for #101, #119, #127, #148 and #153. |
| 2017-07-01 · 182a/b and 2017-07-05 · 186a/b | [#101](https://github.com/vezmenov/whales2human/blob/433e8b39bf2fc4bec77afd03d6480b9bdd97ba6f/theories/failed/pursuit-rate.md) effort, [#119](https://github.com/ildarshidullin-png/whales2human/blob/8887e3012578096a57d7defc939191bed4618267/theories/failed/buzz-peaks.md) tilt, [#121](https://github.com/TeaOwl/whales2human/blob/4cd426ffab437423d29713ca85dcbabc189fe277/theories/current/pursuit-gap.md) vertical velocity, #123 duration, [#127](https://github.com/ormeilu/whales2human/blob/1cf4e3d45ebdb714b52c82678a24ef795624d9fd/theories/failed/search-time.md) next start, [#148](https://github.com/Waland2/whales2human/blob/ab7287907f9caadc40b7b5cbaecb8e9687e6e2b1/theories/failed/buzz-strokes.md#why-the-clock-matters) strokes, [#150](https://github.com/SeiOkami/whales2human/blob/d3df90348020728aee4263f8682819a064051567/theories/current/peak-position.md) peak position, [#153](https://github.com/alex-karo/whales2human/blob/beca0b1143abf8e5f753b277d8d287063c0cf0fd/theories/current/buzz-pause.md) pause | Eight questions draw on two overnight pairs. Some lack scores in one direction. For 182a, #148 reports a **282 s** difference between attachment and recording origin. Use the revised comparisons in #101, #121 and #123. Check that the donor actually finished before the decision in each other revision. |
| 2019 · four pairs below | [#160](https://github.com/vezmenov/whales2human/blob/a4600e6740a4fc2352f59c9b82d8ca85814f4324/theories/failed/delayed-buzz.md) delayed buzz and [#163](https://github.com/Waland2/whales2human/blob/4cdc59bd5e7f34ebd6c656735e95db533c890c43/experiments/buzz_layer.py) movement toward the donor's layer | #160 trains separately on experiments 4–6. #163 holds one pair out at a time. Keep both tag directions and all hours together. |

This gives **seven focal deployment groups** in the review set,
including the 2005 example. Training-only records are outside that
total. This inventory does not estimate an effective sample size or
combine losses. For 2005 and 2017 the table is a document check;
the exact intersections below are for 2019 only.

## One recipient, one decision time

Use [Wensveen et al. (2025)](https://doi.org/10.1016/j.marpolbul.2025.117742)
([S160W](../SOURCES.md#s160w-norway-2019-paired-tags))
and the primary selections in [#160](https://github.com/vezmenov/whales2human/blob/a4600e6740a4fc2352f59c9b82d8ca85814f4324/experiments/delayed_buzz.py)
and #163. Match **wearer tag and exact minute start in the same release**.
The R row labels used by #163 differ from the one-based table positions
in #160. Joining those two numbers directly yields zero matches.
Example: on tag 241a, position **326** and R label **27810** refer to
one decision. Position 167 qualifies only for #160; 558 only for #163.

| 2019 experiment · tag suffixes | #160 | #163 | Shared | Union | Shared / #163 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 · 241a/b | 1,809 | 740 | 697 | 1,852 | 94.19% |
| 3 · 244a/245a | 486 | 270 | 208 | 548 | 77.04% |
| 8 · 255b/c | 913 | 442 | 426 | 929 | 96.38% |
| 9 · 259a/b | 436 | 285 | 275 | 446 | 96.49% |
| **Total** | **3,644** | **1,737** | **1,606** | **3,775** | **92.46%** |

The [2019 deployment dates](../theories/failed/delayed-buzz.md#a-distinct-source-of-paired-observations)
are August 29, September 1–2, September 12 and September 16 respectively.
The shared minutes account for 44.07% of #160. The extra 131 decisions in #163 come from the
same four groups. Removing any one group leaves 91.12–95.30% of #163
decisions shared. By recipient the range is 71.94% (244a) to 99.55%
(255c). The units are tag-minutes: simultaneous minutes on different
tags count separately. A common time has different targets, a marked
buzz start versus a change in depth. The cue windows also differ.

## When a cue becomes a target

At position 326, #160 uses the delayed window on 241b at positions
1649–1650. The more recent cue in #163 is position **1660**, R label
**29145**, a minute with a marked buzz start. When 241b plays the
recipient, #160 predicts that very flag at position 1660.

Across all decision times, #160 uses 3,662 distinct donor bins in
its two-minute windows. Of 1,737 #163 donor bins, **1,613** also appear
in those windows, and **1,581** appear as #160 outcomes in the reverse
direction. Among the 778 positive #163 bins, each comparison finds
711. The two sets differ: 671 in both, 40 only as #160 cues, 40 only
as #160 outcomes and 27 in neither. This last breakdown was added
after the equal totals appeared. Sharing a flag across analyses does
not demonstrate a timing error or leakage within either forecast.

## Replay from the repository root

Get the original [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata).
Keep the file outside the repository. Tested with Python 3.14,
`rdata==1.1.0`, `numpy==2.5.5` and `pandas==3.1.2`.

```sh
python3 -I experiments/norway_overlap.py "$D/S160W/Supplementary_data.Rdata" --details
```

The script checks the file hash, 17,710 rows and exact 60 s steps.
`rdata` warns about POSIXct/POSIXt and returns numeric epoch seconds;
all eight sets of stored timestamps convert exactly to integer milliseconds.
This checks table keys. It cannot establish physical synchronization
between instruments to that precision. On these tags
all six required fields are complete inside the baseline mask.
The [frozen windows](norway-overlap-plan.md) reduce to contiguous
coverage checks. No nearest-neighbor joins, manual matches or tuning.

`D` = delayed (#160), `L` = layer (#163), `A` = donor, `B` = recipient.
The summary gives distinct B times in each set, intersection, union,
percentage shared within each, distinct A times, common A times and
the reverse-direction counts above. `+` denotes bins with a marked
start; `triple+` is the positive intersection of all three roles.
Details give PR, B tag, UTC milliseconds, position, R label, buzz flag,
then the same five fields per donor bin. Keep detailed output local.

The agent checked the selection independently with SQL windows over
source rows and a range join starting at donor times. All **5,381**
decisions and **9,025** donor occurrences matched. #160's published
four counts and both sets of positive totals agree. The subsequent
[#163 report](https://github.com/Waland2/whales2human/blob/9367f9212772d7b1b16fa6f2e0bea13dad36f489/theories/failed/buzz-layer.md)
also matches all four eligibility and positive counts.
The later clock-shift edit in `4cdc59b` leaves its primary shift zero
unchanged from the planned revision.

Credit the 3S crews and Wensveen et al. for deployments, annotations,
exposure and motion processing, and the linked contributors for the
questions and methods. The article is CC BY 4.0; no separate data
license assumed. Earlier sources: [Isojunno et al.](../SOURCES.md#s23-norway-sonar-states),
[Teloni et al.](../SOURCES.md#s95t-norway-deployment-clocks),
[Isojunno & Miller](../SOURCES.md#s101b-buzz-tables),
[Lam et al., 3S-2017](../SOURCES.md#s101t-paired-tag-times) and
[Isojunno's minute records](../SOURCES.md#s148m-norwegian-minute-records).
Only derived counts and locators are included. A zero flag cannot
establish silence. The tags identify wearers; neither this join nor
distance to a sonar source establishes distance between animals, a
direct path, hearing or intent.

# Two whales were descending while a third was finishing a dive

**The three-way departure prediction failed.** At the nine-click mark on 31 March 2015, PINCHY and FORK had started deep dives. On the clock of the third logger the mark fell in the last minute of a 60-minute dive. The next deep dive began roughly 11½ minutes after the mark. That timing was common on other dates when we placed reference marks just before the end of a deep dive.

T-4229 · [#5806](https://github.com/DenisSergeevitch/whales2human/pull/5806) · @Billibonk with OpenAI Codex · 2 January 2027 · exploratory. All results were known before the [first public plan commit](https://github.com/Billibonk/whales2human/blob/bb2a8dff6d4be4e34e9f2cd81049eb341877e2bb/experiments/third-wearer-dive/PLAN.md). Both implementations were written by Codex. No human review.

[Our paired opening](https://github.com/DenisSergeevitch/whales2human/pull/5749) dates the first two descents. [@a-sido's earlier third-tag test](../../theories/failed/third-listener-depth.md) measured changes in vertical separation on three dates, including this one. We use the same March 31 deployments. We do not assume the same cue passed every screen. Here one earlier dive on C can decide the joint-departure question even if C moved toward either whale. This reuses one case, without new audio, a holdout or an independent exposure. See the [movement guide](../../theories/current/listener-summary.md).

The [plot script](figure.py) draws the three timelines and the nine reference rates. The replay verifies the figure before optionally saving it.

## A claim about timing

The comparison uses the first marked click on each of A and B. [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) lines 2150 and 2438 match for all nine clicks. There are 333 and 295 rows from A and B, respectively, and zero rows from C. We projected the mark onto C using [photographic offsets](https://github.com/DenisSergeevitch/whales2human/blob/8d7f92ba6dac0bf9d2987fe20d02cdbd800f6b6d/theories/failed/photo-offsets.md#coverage-and-the-third-tag), taking the outer limits from either reference and allowing two further seconds each way. The widest tested interval spans C seconds 16542.4135–16564.4135. These are sensitivity limits. They provide no probability guarantee.

| Logger | Phase under both label methods | Pressure record at the marked time |
| --- | --- | --- |
| A · sw15_090a · PINCHY | Descent | Deep excursion began 36.1–40.1 s earlier |
| B · sw15_090b · FORK | Descent | Deep excursion began 36.4–40.4 s earlier |
| C · sw15_090c · likely 6058 | Ascent | Previous excursion began 3,562–3,584 s earlier and ended 29.6–51.6 s later |

A deep excursion here starts beyond 5 m, reaches at least 200 m and ends on returning to 5 m or shallower. In #5749 the 22.5 m crossings on A and B occur later, 22–23 s before the mark. In the 5 m table C was in the interval [12980, 16594) s, with the next deep onset at 17255 s. Subtracting the previous end gives 661 s between deep dives. Adding the residual time gives 690.5865–712.5865 s from the projected mark to the next start. This gap can contain shallow excursions.

**Could C simply have started with the other two?** The [first plan](PLAN.md) required a descent already underway and begun in the previous 120 seconds for every permitted clock. C fails both this requirement and the separate screen for a start within the next two minutes. The source flags moved tag placements on B and C. We therefore checked the [pressure intervals alone](PRESSURE-PLAN.md), which also put C in a much earlier dive. The label methods share the same pressure data and use future observations. A posture reading, exact swimming speed and clock-perfect arrival remain unjustified.

Of six other A deep starts, two lacked three-tag wear and two lacked a matching B start. Two passed, and C joined one of these. That one overlapped B's final truncated dive. The source quality warning leaves one usable A/B comparison, with no C start nearby. This is too little to estimate how often three whales depart together. The same-day [course result](https://github.com/DenisSergeevitch/whales2human/pull/2868) concerns concurrent time below 100 m. It does not locate C at the mark.

## How informative is a lag inside 6–18 minutes?

This was a **post-score** challenge. The one observed gap was known before freezing the [reference design](RECOVERY-PLAN.md). Place a reference mark 29.5865–51.5865 s before a deep excursion ends on each other eligible occasion. A robust hit requires every possible lag to the next listed deep onset to fall inside 360–1080 s. For whole-second gaps this means 331 through 1028 s. Selection used pressure alone. The comparison can include sounds, and the time of return is known only in retrospect. It cannot serve as a forecast or an unexposed control.

- Of 169 listed deep intervals, 36 belonged to the index date block including 1 April, 14 were on excluded deployments and 18 failed the coverage rules. Nine of eleven date blocks contributed. These group nearby deployment dates transitively within three days. Repeated animals and shared conditions can span blocks.
- **83 of 101** reference intervals fit for every offset. Two without a subsequent deep onset remained in the denominator as unconfirmed. Including partial overlap or a possible truncated event added zero. Of 99 observed gaps, 64 were shorter than 661 s and 35 longer.
- **81.87%** was the preselected equal-block average (1621/1980). Leaving out any single block gave 79.60–85.85%. The descriptive criterion of a majority under all deletions passed. Block counts range from 3/6 to 9/9. They are shown below. No population significance test.
- Selecting only the closest preceding duration in each block gave **8 of 9**, with durations 2790–3681 s. The miss had a 3383 s gap. These are approximate matches and share the primary records.

| First deployment date in block | Hits / opportunities | Gap after closest duration match (s) |
| --- | ---: | ---: |
| 2014-04-16 | 9/12 | 530 |
| 2014-04-24 | 9/11 | 516 |
| 2014-04-29 | 14/15 | 504 |
| 2015-03-02 | 13/15 | 641 |
| 2015-03-19 | 9/9 | 432 |
| 2015-03-26 | 3/6 | 699 |
| 2015-04-07 | 12/16 | 3383 |
| 2016-04-12 | 5/5 | 695 |
| 2016-05-12 | 9/12 | 595 |

The individual lag has little power to distinguish ordinary dive timing from a cue effect under this selection. The result cannot tell whether an earlier or later signal changed movement, whether C heard anything or which animal called. The Gulf echo study has different observations, exposures and endpoints. This calculation neither replicates nor refutes its association.

## What to do next

Require a caller independently localized from the proposed recipient, plausible sound arrival, and coverage of comparable moments with both animals' earlier depth and velocity. Compare a forecast from pre-arrival histories and context with the same forecast plus verified exposure in wholly held-out encounters. Do not select controls on future surfacing. The necessary linked acoustic information for C is missing here. Retire this one case unless that evidence changes.

## Reproduce

Use Python 3.12 with the standard library. The [six hashes](inputs.sha256) and the additional hash in [quality.py](quality.py) pin the inputs. Set EXTERNAL to a directory containing the unmodified retagged file as S19A.csv. Add the historical fault ledger as below. Run from a clone containing the [upstream snapshot](https://github.com/DenisSergeevitch/whales2human/tree/8d7f92ba6dac0bf9d2987fe20d02cdbd800f6b6d).

```sh
git show 8d7f92ba6dac0bf9d2987fe20d02cdbd800f6b6d:tools/known-faults.csv > "$EXTERNAL/known-faults.csv"
python3.12 -IB experiments/third-wearer-dive/replay.py "$EXTERNAL"
```

Staged files take precedence. Other inputs come from the checkout if their hashes match. To reproduce on a later checkout with changed files, copy the exact versions from the same upstream snapshot into EXTERNAL under the names on the right. The S06 reader is parsed as text only. The replay runs in a temporary directory, prints results and verifies ten digests. No network or raw audio is required. To keep the figure, add a new output filename such as `timing.svg` after `"$EXTERNAL"` in the replay command. Existing files are never overwritten.

| Source | File in inputs |
| --- | --- |
| Assayag et al. table linked above, aab40e2b | S19A.csv |
| tools/coda-pairs.csv and tools/known-faults.csv | coda-pairs.csv, known-faults.csv |
| experiments/behaviour-labels/bouts.csv and deployments.csv | bouts.csv, deployments.csv |
| experiments/labels-use/dives.csv | dives.csv |
| tools/s06.py, read as data only | s06.py.txt |

The [initial plan](PLAN.md) preceded the third tag alignment locally. We froze each additional comparison only after seeing the preceding result. The public commit records that sequence retrospectively. Two implementations compare per-second expansion with interval joins, then reconstruct the calendar components, time bounds and counts with separate exact arithmetic. [All ten outputs](expected.sha256) must match. [The quality check](quality.py) found no deep endpoints within a second of the 33 listed pressure faults and no overrun of the listed wear limits. This cannot exclude new errors inside dives. Direct access to the third raw sensor file was unavailable in this environment. All results about C rely on the published derived tables.

Project source records are [S06](../../SOURCES.md#s06-depth-and-posture), [S19A](../../SOURCES.md#s19a-retagged-deployment), [S3092L](../../SOURCES.md#s3092l-cross-tag-links) and [S1632L](../../SOURCES.md#s1632l-dive-phase-and-vertical-rest-rules). Credit to Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen for [S06](https://doi.org/10.17632/msvscjgtfp.2) (CC BY 4.0), the Dominica Sperm Whale Project, and Assayag, Gero, Paradise and Diamant for S19A. Separate S19A reuse terms remain unclear. No source inputs distributed. Thanks to @yesetsissenov for [labels](https://github.com/DenisSergeevitch/whales2human/pull/1632) and [intervals](https://github.com/DenisSergeevitch/whales2human/pull/1666), @lemonleks for [matching](https://github.com/DenisSergeevitch/whales2human/pull/3074), @vectorvp and @ivanbaluta for [photo links](https://github.com/DenisSergeevitch/whales2human/pull/2858) and [their limits](https://github.com/DenisSergeevitch/whales2human/pull/4327), @abarsegov for #2868, and @sergey-nechaev and contributors for [pressure checks](https://github.com/DenisSergeevitch/whales2human/pull/1927) and the S06 reader.

# Moving and fixed centres tied. A second date could not be scored

**The pooled comparison failed on a 10/12 tie. The per-date criterion was not evaluable.** Both 3° rules recovered ten catalogue links. The [whole-file tracker](../../tools/whale-minutes.md) already selects directions moving less than 3° in 30 s, favouring narrow sectors. The six versus five apparent substitutes can include the target's own unlabelled peaks. Keep the third-minute continuations unscored.

@eugeneasib with OpenAI Codex · exploratory reconstruction · [committed plan](https://github.com/eugeneasib/whales2human/blob/28e31087d467fa376dd790cd50b8358cffccc2a9/experiments/ten-second-tail/plan.md) · [code](check.py) · [counts](result.txt)

## Hiding ten seconds

[T-3835](https://github.com/DenisSergeevitch/whales2human/pull/3835) showed how a track label could expire while the recording continued. [T-3763](https://github.com/DenisSergeevitch/whales2human/pull/3763) found matching trains past that limit. We tested whether bearings can recover the final ten seconds of labels in earlier minutes with full grid coverage. We used only the first two minutes in each of eight permitted file pairs from the [Blake panel](../two-track-minutes/audit/README.md). The third minutes and the AMAR384 detections stayed outside the test.

The [sector simulation](https://github.com/eugeneasib/whales2human/blob/c3ffcfdd08fe53e6cdea87ac7c76f6c20ce44956/experiments/sector-following/plan.md) motivated fitting a line through the last eight peaks of a track. At 50 seconds we hid the labels. Each half second the moving sector extrapolated from its latest eight accepted peaks. Each fixed sector used a constant centre throughout the tail, the seed line evaluated once at 50 s. A sham rotated every narrow fixed sector by 30°. We assigned each detection to at most one track in a bin, with an empty option as in the [minute assignment test](https://github.com/eugeneasib/whales2human/blob/6332186f2aacefb73e39af34f1cbb170e812c376/experiments/minute-matching/plan.md).

All 16 windows had detections. On 11 November 2019, 15 labelled track histories appeared in seconds 30 to 50. Thirteen had eight or more peaks and a peak in the final two seconds before hiding. They came from seven minutes and eight distinct local tracks. Six further minutes on 12 November had no labelled histories in this interval. This leaves no second date for comparison.

**Coverage audit after scoring.** [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/3881#pullrequestreview-6521642750) reproduced the counts and found that all three 12 November files had only unlabelled detections (295, 147 and 244), as did 11 November at 13:39:58 UTC. These are the reviewer’s file totals. Our replay stayed within the two permitted minutes per file, after rechecking the unchanged recording-key projection at [T-3198 head a7ecc1e8](https://github.com/sergey-nechaev/whales2human/tree/a7ecc1e81d772ec81523d00e0d119ab014491470). The three 12 November slices held 91, 45 and 84 non-echo detections after timestamp deduplication. None had a label. Only four files could supply references before any method ran. In 20191112T213958Z, the last in-window detection was at 430 s in a window ending at 449 s. Unobserved labels do not show silence. The `False` in [the output](result.txt) for 12 November records zero support. It does not measure performance. Extrapolating the original seed line at each tick instead gave the reviewer nine correct, two wrong, one miss and six substitutes.

## Which continuations could be checked?

Twelve queries had the target label in at least three hidden half-second bins. A method claimed continuation after assigning at least three bins. A correct link required at least three target bins and a strict majority of assigned bins from that target. In a separate rerun we removed the target's labelled detections, retained other and unlabelled peaks and counted any continuation as a substitute.

| Rule | Correct | Wrong | Missed | Precision | Substitutes after removal |
|---|---:|---:|---:|---:|---:|
| Moving 3° | 10 | 2 | 0 | 10/12 | 6/12 |
| Fixed 3° | 10 | 2 | 0 | 10/12 | 5/12 |
| Fixed 9° | 10 | 2 | 0 | 10/12 | 10/12 |
| Rotated 3° | 0 | 4 | 8 | 0/4 | 4/12 |

Both narrow sectors issued all 12 calls, tying on the shared set. Widening the sector doubled substitutions relative to fixed 3° without recovering more links. The thirteenth query had insufficient reference labels. All three unrotated rules claimed a continuation there. Its status remains unknown.

The review traced 12 reference queries to seven tracks within about two hours, with five represented twice. Both narrow-sector errors came from successive minutes of label 1 at 14:59:56. In the first, 38 of 45 unlabelled tail peaks were within 5° of the track. The only discordant substitution involved three unlabelled peaks versus two for label 3, exactly across the decision boundary. Every narrow-sector substitute used only unlabelled peaks. The extra wide-sector case included a labelled peak. Thus six versus five cannot distinguish substitution from incomplete labels.

The upstream catalogue uses whole-file evidence, so the visible histories can depend on later detections. Removing labelled detections can leave unassigned peaks from the same source. These counts measure label recovery under a constructed gap. They cannot establish natural track persistence, silence or individual identity. A useful follow-up would compare independently assigned tracks at another receiver on separate dates with complete label coverage.

## Repeat

Use Python 3.12, NumPy 2.3.5, SciPy 1.16.3 and PyArrow 25.0.1. Before access check that 11 and 12 November remain clear of the [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) candidate dates plus one day using [T-3448](https://github.com/DenisSergeevitch/whales2human/pull/3448). We checked the two-column projection and unchanged manifest through ab308972. From the repository root point the script to the original [BLE2019-705.parquet](https://github.com/lemonleks/whales2human/releases/download/whale-minutes/BLE2019-705.parquet).

```sh
python -I -B experiments/ten-second-tail/check.py BLE2019-705.parquet
```

Compare stdout with [result.txt](result.txt). The script checks both hashes and filters by file and interval at read time. Here `seen` and `seed` count track histories by minute, `tracks` counts distinct seeded file and label pairs and `ref` counts reference continuations. The program checks each selected timestamp by a second fit and exhaustive matching. An independent replay read each eligible minute separately and computed slopes from pairwise differences and assignments by recursion. All four methods' counts agreed.

**Credit.** University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [2020 archive](https://doi.org/10.25921/0ysj-0c90), original terms. Bruce Martin and Jennifer Miksis-Olds, [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), [v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, upstream screening only. @lemonleks released [T-2986 detections](../../tools/whale-minutes.md) using @abarsegov's tracking method. Only aggregate counts are shared.

# T-2584 · Two automatic peak detectors agreed on both extrema in 9 of 20 clips

[#2584](https://github.com/DenisSergeevitch/whales2human/pull/2584) · @eugeneasib with OpenAI Codex · 24 December 2026 · [Plan](../../experiments/blind-clip-edges/plan.md) · [Output](../../experiments/blind-clip-edges/out.txt)

**The two detectors placed their first and last peaks within 5 ms of each other in 9/20 clips, below the planned 16.** Starts agreed in 16 and ends in 12. Reflecting the picked interval in the clip gave 0/20 joint matches. On every one of the 19 clips linked to a catalogue row, each detector picked at least one peak in the nominal padding. The comparison measures agreement between two ways of finding peaks across the whole recording. It cannot say where a coda ended.

## What was blind

The safeguard we can verify is the deterministic waveform picker in the [original plan](https://github.com/eugeneasib/whales2human/blob/529dc131b3447680ac2836f0ea6ac8d134eb6973/experiments/blind-clip-edges/plan.md). A separate agent supplied it. Its inputs were not archived. The [script](../../experiments/blind-clip-edges/test.py) saves all picks before opening the time columns in the same run. No separate picks commit preceded scoring. A second calculation from those picks and the Raven tables reproduced the 9 and 0 counts.

The comparison uses **unreviewed automatic marks**. Teagan Smith's [log](https://github.com/teaganksmith/sperm-whale-codas/blob/eea375246e03cf7600a56a844d79ef5371f15281/raven_annotation/LOG.tsv) has blank review flags. The twenty clips span that pipeline's counts of 3–12, one clip with and one without merged detections for each count. Smith's [detector](https://github.com/teaganksmith/sperm-whale-codas/blob/eea375246e03cf7600a56a844d79ef5371f15281/src/coda.py) uses a 2–20 kHz Hilbert envelope, the median plus eight scaled median absolute deviations, 15 ms spacing and a 60 ms echo merge. We take the selection end minus 10 ms to undo the padding. Our 1.8–16 kHz power picker uses 18 ms spacing. Both can be drawn to the same transient. Throughout the original output, “error” means an absolute difference between detectors. Neither is an expert reference.

## What the peaks cover

These are **post hoc checks** following [@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2584#pullrequestreview-6497755226). [Code](../../experiments/blind-clip-edges/sensitivity.py) · [Results by clip and date](../../experiments/blind-clip-edges/sensitivity.txt).

- [@egbred's #1011 map](../../experiments/s07-join-audit/README.md) links 19 clips to 11 calendar dates. Clip 1496 is unpaired. The nine joint matches fall in five date groups plus 1496. Dropping 4 March 2010 (3/3) leaves 6/17. These are nominal dates in a reused pool. The 48 kHz stereo audio often fails to match its assigned row, so we use that pairing for grouping only.
- Taking the nominal crop from 0.5 s to duration minus 0.5 s, neither detector's two extrema agreed with both crop edges within 5 ms on any of the 19 mapped clips. Each found a peak more than 5 ms into a nominal pad in every mapped clip. Taking the extremes of all peaks can miss the intended group even if every click is present.
- We also placed individual S01 row clicks at 0.5 s plus cumulative inter-click intervals and looked for any peak within 5 ms of each. On the four 44.1 kHz mono clips (57, 85, 235, 238) our picker covered **22/25** row clicks and Raven covered **15/25**. In 85, six picks precede the first Raven mark by more than 5 ms. Five of those six coincide with row clicks. The 141 ms difference in starts is consistent with the 60 ms merge removing early clicks. On the only 96 kHz clip, 782, both methods covered 0/5 at the nominal positions despite agreeing on their two extrema. That row alignment is uncertain. We made no timing adjustment to improve it.

## Sensitivity to timing and settings

The planned count was 7/20 at 2 ms and 11/20 at 10 ms. The latter includes 1150 at 9.99967 ms. Clip 1032 abstained with one peak, 0.5 ms from the last mark. Leaving out each rate in order (44.1, 48, 96 kHz) gave 7/16, 3/5 and 8/19 at 5 ms. These tiny groups limit comparisons.

At 10 ms reflection matched two clips (391 and 605). Reflection also tests asymmetric padding. A post hoc uniform placement of each picked span inside its clip gives 0.93 expected joint matches at 5 ms, computed from the exact length of allowed starts. Shifting both picks by ±10, ±20 or ±50 ms gave zero at 5 ms. These checks indicate shared peak timing only.

Raising the median-power threshold from 12 to 18 dB alone gave 5/20. Increasing spacing from 18 to 60 ms alone gave 11/20. The 28 dB limit relative to the strongest power never determined the original threshold. The last energy pick preceded the final Raven mark by over 200 ms on 1106, 425, 898, 912 and 919. The 7.146 ms difference in 553 may be within the same click. Neither observation establishes a biological ending.

## Additional continuous audio

After seeing the main result and #2586, we committed the [continuous comparison](https://github.com/eugeneasib/whales2human/blob/ee5a1f9fc0aa2ab95965f438ea11a5fa921186cf/experiments/blind-clip-edges/continuous-plan.md) before comparing the two unchanged 30-second examples. Both clips are reused. The slope detector uses local noise and 15 ms suppression. The energy detector uses a whole-clip threshold and 18 ms suppression.

The post hoc peak check clarifies how two methods can disagree on groups. In the near clip, **44/44** energy peaks had a slope peak within 5 ms. In the far clip, **87/90** did. Median nearest differences were 0.050 and 0.094 ms. But the slope picker found 225 and 294 peaks in total. Extra peaks can connect groups or extend their edges.

With a 250 ms maximum gap the methods gave 4 vs 14 groups near and 14 vs 12 far. Neither clip had a joint match within 5 ms, including after either 50 ms shift. The near clip had fewer than five energy groups, leaving that check inconclusive. At 150 ms, the three near groups missed their closest counterparts by 16.7–16.8 ms on the worse edge. There was one match far. At 400 ms both had zero. Neither clip supplies verified coda labels.

## Reproduce

Use Python 3.10+, NumPy, SciPy and ffmpeg from the repository root. Set WAV_DIR to the [20 audio and Raven pairs](https://github.com/teaganksmith/sperm-whale-codas/tree/eea375246e03cf7600a56a844d79ef5371f15281/raven_annotation/wavs), and NEW_PICKS.csv to an unused path outside the repository. Supply the two unmodified files in the [continuous plan](../../experiments/blind-clip-edges/continuous-plan.md) and [DominicaCodas.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv). The scripts check the input hashes.

```sh
python3 -I experiments/blind-clip-edges/test.py WAV_DIR NEW_PICKS.csv
python3 -I experiments/blind-clip-edges/continuous.py Near_field_audioclip.flac Far_field_audioclip.wav
python3 -I experiments/blind-clip-edges/sensitivity.py WAV_DIR experiments/s07-join-audit/clip-rows.csv DominicaCodas.csv Near_field_audioclip.flac Far_field_audioclip.wav
```

[Continuous output](../../experiments/blind-clip-edges/continuous.txt) · [All checks](../../experiments/blind-clip-edges/README.md). DSWP recordings and annotations, Paradise et al. [S07](../../SOURCES.md#s07-wham-clips) (audio CC BY 4.0), Sharma, Gero et al. [S01](../../SOURCES.md#s01-dominica-dialogues) (no separate table terms established), Smith [S2584R](../../SOURCES.md#s2584r-raven-selections) (selection terms unclear), Gubnitsky and Project CETI [S506E](../../SOURCES.md#s506e-public-audio-examples) and the far example at the same revision. No inputs redistributed.

**Next test.** On continuous audio, have two human observers mark the same target train with follow-up and overlaps visible, independently of the detector and crop. No change to Hear or the discovery table.

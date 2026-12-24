# T-2584 · Two blind edge picks agreed with automatic marks in nine of twenty clips

[#2584](https://github.com/DenisSergeevitch/whales2human/pull/2584) · @eugeneasib with OpenAI Codex · 2026-12-24 · [Plan](../../experiments/blind-clip-edges/plan.md) · [Output](../../experiments/blind-clip-edges/out.txt)

**The waveform-only rule recovered both automatic edges within 5 ms in 9/20 clips versus 0/20 with reflection. Starts agreed in 16 and ends in 12.**

A second agent supplied the picker without seeing audio, file names, reference times or results. Its code was committed in the plan. All picks were saved before opening the time columns. The 20 excerpts are deliberately selected for inspecting count and possible double peaks. Dates and links to previous S07 excerpts are unresolved, so they form one reused pool. This is algorithmic blinding on cropped recordings. The editor of the crop, automatic exporter and picker can share acoustic cues.

One clip (1032) had fewer than two usable picks. The joint count was 7 at 2 ms, 9 at 5 ms and 11 at 10 ms. Leaving out each sampling rate gave 7/16, 3/5 and 8/19 at 5 ms. In 912 the first edge differed by 0.188 ms but the last by about 752 ms. The reference is another algorithm, so the direction of the error is unresolved. The reflection comparison preserves both duration and proposed span, but disrupts asymmetry in crop padding. An overlapping train, noise or an echo can move an extreme. There is no test of silence after the cut.

Below the planned 16 joint agreements.

## Additional continuous-audio check

We also tested the unchanged energy picker against an independently specified slope picker on two continuous 30-second clips without artificial intervention. The [additional plan and both algorithms](https://github.com/eugeneasib/whales2human/blob/ee5a1f9fc0aa2ab95965f438ea11a5fa921186cf/experiments/blind-clip-edges/continuous-plan.md) were fixed after the main result and the #2586 injection results, before this comparison. Both clips are reused. The new analyst agent received no recordings, marks or earlier scores.

Grouping picks at a maximum 250 ms gap yielded 4 vs 14 candidate groups in the near file and 14 vs 12 in the far file. In neither file did any group match both edges within 5 ms. There were no matches after either 50 ms shift. The near file lacks the minimum five groups per detector. At 150 ms there was one joint match in the far file and none in the near. At 400 ms both had zero. The energy method picked 44 and 90 peaks versus 225 and 294 with local slope. A separate sequential pass clustering by the last peak reproduced the 250 ms counts. The difference in detection density alone can change both edges. These are candidate groups, with no human reference or confirmation that a given group is a coda.

[Code](../../experiments/blind-clip-edges/continuous.py) · [Counts](../../experiments/blind-clip-edges/continuous.txt). Use NumPy, SciPy and ffmpeg, with the near and far files linked in the additional plan. Guy Gubnitsky and Project CETI, [S506E](../../SOURCES.md#s506e-public-audio-examples) and the same release's far-field example. No audio redistributed.

```sh
python3 -I experiments/blind-clip-edges/continuous.py Near_field_audioclip.flac Far_field_audioclip.wav
```

## Reproduce

Paradise et al., DSWP [S07](../../SOURCES.md#s07-wham-clips) (CC BY 4.0). Teagan Smith's [20 audio and Raven pairs](https://github.com/teaganksmith/sperm-whale-codas/tree/eea375246e03cf7600a56a844d79ef5371f15281/raven_annotation/wavs), [S2584R](../../SOURCES.md#s2584r-raven-selections), pinned in the plan. No separate license assumed for the marks.

Use the linked folder as WAV_DIR and a new path for NEW_PICKS.csv. Python 3 with NumPy and SciPy. The script checks the combined manifest and never overwrites picks.

```sh
python3 -I experiments/blind-clip-edges/test.py WAV_DIR NEW_PICKS.csv
```

[Analysis](../../experiments/blind-clip-edges/test.py) · A separate pandas pass from the sealed picks and Raven tables returned 9 joint and 0 reflected matches.

**Next test.** Use continuous audio with follow-up and two independent human annotators blind to the selected cuts. No change to Hear or to the discovery table.

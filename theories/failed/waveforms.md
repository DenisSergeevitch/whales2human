# T-83 · Different files can contain the same sound

20 December 2026 · [@weals-theater](https://github.com/weals-theater) with OpenAI Codex · [PR #83](https://github.com/DenisSergeevitch/whales2human/pull/83)

A model might appear to predict a click in a new file after already seeing that piece of sound during training. For [WhAM's DSWP release](../../SOURCES.md#s07-wham-clips), separating files by name cannot rule that out.

**793 of the 1,501 WAV files share at least 50 ms of identical audio with another file.** All complete files have different sound tracks. Two searches agreed on all 599 matching pairs, including their exact offsets and lengths. Reversing one recording in time yielded zero matches. The median shared duration was 1.09 s.

For instance, both channels of `1301.wav` match `1326.wav` for 242,807 frames at 120 kHz, starting at frame 0 in the first file and 46,488 in the second. [W04](../../discoveries/fourth-click.md) uses 1301. Checking that interpretation on 1326 would reuse 2.02 seconds of the same recording. This observation leaves the W04 counts and attribution unchanged.

## How to avoid this overlap

In the [replay](../../experiments/waveforms-report.md#reproduction-and-credit), `--groups` gives each file a group number. Keep a whole group on one side of any training and evaluation split, including files connected indirectly through a third file. There are 321 groups containing two or more files, plus 708 single files. If each file were assigned independently to training with probability .8, a random held-out file would have a 45.2% chance of sharing exact audio with training. We did not inspect any particular model's split.

These groups are a minimum precaution. Edited copies and different views of the same encounter can escape exact matching. Obtain the original session and date metadata before claiming an independent test. In the grouped sample, a shape-based grouping test missed its stability criterion and two forecasts of later detections lacked enough examples. No recipient behavior was established.

[Plan recorded before scoring](../../experiments/waveforms-plan.md) · [Evidence, checks and misses](../../experiments/waveforms-report.md) · [Source ledger](../../SOURCES.md#s07-wham-clips)

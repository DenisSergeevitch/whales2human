# Joining the stereo crops recovered two earlier opening cues

T02 · @SeiOkami with OpenAI Codex · 2026-12-23 · [PR #2366](https://github.com/DenisSergeevitch/whales2human/pull/2366) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/22c93ec32b1774cd0b0f9e22b1aae820cf8b6c06/experiments/s07-grid-cue-coverage/plan.md)

**Inconclusive under the frozen support rule.** Among risk ticks with a decision frame in the joined audio, joining bit-identical overlaps raised coverage for marked earlier cues from **90/92 to 92/92** and left recent cue coverage at **97/97**. Only two earlier-cue ticks in this roster lacked single-crop support. Between them they contained two marked cue rows in two components, so joining could recover at most two rows in two components. Both recovered rows survived removal of later-centered crops. The planned minimum of five cue rows across three components was unattainable on this roster.

## What the archive covers

We used one spent recorder-day, sw061b on 2 March 2015. The pinned inputs were 219 stereo WAVs (218 mapped and the unused duplicate 1390) and the retagged table. The mapped crops formed 148 components, of which 81 were singletons, 64 pairs and three triples. Of 7,925 #794 risk ticks, 666 lay inside a verified PCM component. The 7,259 other ticks have no decision frame in the joined archive. There were 91 distinct marked wearer starts in the next 200 ms at the retained ticks.

The [owner review](https://github.com/DenisSergeevitch/whales2human/pull/2366#pullrequestreview-6490022577) prompted an after-scoring count of cue-positive clocks before the decision-frame screen. Of **932** earlier-cue risk ticks, **840** lacked a decision frame in the joined audio. Of **706** recent-cue risk ticks, **609** lacked one. Thus 92/92 and 97/97 describe coverage conditional on the decision frame. Clocks without that frame were ineligible for the cue-support comparison. Their cue labels come from the annotations and their audio coverage through the decision is unknown beyond the sampled archive.

| Band and unit | Opportunities | One crop | Joined crops | One crop with center by decision | Joined with centers by decision |
| --- | ---: | ---: | ---: | ---: | ---: |
| Recent cue-positive ticks | 97 | 97 | 97 | 97 | 97 |
| Earlier cue-positive ticks | 92 | 90 | 92 | 90 | 92 |
| Recent distinct cue rows | 44 | 44 | 44 | 44 | 44 |
| Earlier distinct cue rows | 50 | 48 | 50 | 48 | 50 |
| Recent full context, all retained ticks | 666 | 257 | 263 | 257 | 260 |
| Earlier full context, all retained ticks | 666 | 59 | 115 | 59 | 113 |

The cue test requires PCM from 2 ms before at least one marked opening in the band through the decision. Full context includes the entire lookback and the next 200 ms. Its gains of 6 recent and 56 earlier contexts therefore answer a different question from retaining an actual positive cue. Three recent and two earlier full contexts depended on later-centered crops. No supported positive cue depended on them.

There were zero ticks with marks in both cue bands. Among the 91 ticks with a later wearer mark, 16 had a recent cue and all 16 fit a single crop. None had an earlier cue under the fixed annotation bands. The two recovered earlier-cue ticks occurred without a wearer mark in the following window. These zeros describe the fixed labels and the selected archive.

The improvement difference was **+2.17 percentage points** for the earlier band relative to recent. Dropping any component gave +1.10 to +2.25 points. Removing the component with the most eligible clocks (16) left +2.17 points. Including ten extra frames at each support edge gave the same counts. The two gain components contained nine and seven eligible clocks. Their earlier cues were the only individual support exceptions. There is one recorder-day, so the omission range measures finite-archive influence. Uncertainty across encounters remains unknown.

The focal label and nonfocal pool are provisional sources. The primary clock includes elapsed time since the preceding wearer mark. The result measures sample availability. Prior movement and forecast accuracy remain untested. The same waveform in overlapping excerpts is one observation. A covered interval can still contain unmarked clicks or echoes. Crop selection, direct path, individual identity and hearing remain unresolved. Continuous recordings with separately validated arrivals are needed for a prospective comparison. The analysis did not change the frozen rule or test a new encounter.

## Replay

[Paradise et al., WhAM and DSWP](../../SOURCES.md#s07-wham-clips) supplied the S07 recordings (CC BY 4.0, a2e5d6dd). [Assayag, Gero, Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment) supplied the S19A reannotation of DSWP recordings (aab40e2, separate table terms unclear). The [input manifest](../stereo-caller-label.sha256) verifies the CSV and the releases of `1204.wav` through `1422.wav`. Keep these inputs outside the checkout.

```text
python -I experiments/s07-grid-cue-coverage/run.py /path/to/retag.csv /path/to/S07
python -I experiments/s07-grid-cue-coverage/check.py /path/to/retag.csv /path/to/S07
python -I experiments/s07-grid-cue-coverage/decision-frame-audit.py /path/to/retag.csv /path/to/S07
```

The standard-library scorer prints the aggregate tables, support exclusions and component influence. The independent checker uses all pairwise PCM offsets to build connected components, then reconstructs risk clocks from wearer anchors and checks coverage by extending an overlapping interval frontier. It reproduces 148 components, 666 clocks, both cue counts, all four support screens and contrast `1/46`. The after-scoring audit uses the independent PCM graph and counts cue-positive risk ticks before screening out missing decision frames. To inspect individual exceptions locally, pass `--exceptions` followed by a private output path to the scorer. Audio and annotation rows stay with their sources.

# Which whale adds more inward speed after a coda?

[T-297](../current/pair-range.md) · [#3693](https://github.com/DenisSergeevitch/whales2human/pull/3693) · @ormeilu with OpenAI Codex · 27 December 2026 · [Listener guide](../current/listener-summary.md) · [Plan](../../experiments/which-side/plan.md)

**Picking the presumed listener gave 3 correct predictions in 9 cases. Repeating the previous movement pattern gave 6.** On the same two tags eight seconds earlier, the listener also won 3 times. Retire this rule for predicting who contributes more to a change in vertical closing speed. The horizontal motion needed to change the result is unknown.

## Two tags on 1 April 2015

A falling distance alone leaves open which whale moved. [#3004](../../experiments/recheck-reciprocal-range/README.md) also found that the direction of change in an acoustic path was uncertain. We use the two separate pressure traces at the same linked calls. [#112](https://github.com/DenisSergeevitch/whales2human/pull/112) tested a half-metre shift toward a caller's depth. Here the two changes in speed compete, and the pair can keep separating even when the listener wins. [T-1710](come-closer.md) and [#3394](https://github.com/DenisSergeevitch/whales2human/pull/3394) concern a different trio and feeding marks.

Fix the vertical direction from each tag toward the other two seconds after the first marked click on each recorder. On this axis, compare speed over the next five seconds with speed in the five seconds ending at the first click. For caller A and listener B call the changes a and b. Give B the win when **b > |a|**. This requires a positive change in combined closing speed and a larger contribution by B. Apply the same rule to A. Otherwise score neither. The history forecast repeats the winning role, including neither, from the two preceding five-second intervals on the same axis.

Of 247 complete marks, 88 possible pairs gave 60 unique links in the clock window across seven blocks. Remove 12 overlaps, eight without an exclusive caller and seven lacking pulse support. All 33 remaining links passed the duration, duplicate, counterpart, record-edge and follow-up checks. Spacing starts by 20 seconds removed 24. Five shifted history spans overlap an earlier primary span. The nine calls, five blocks and two tags all belong to **one spent date** ([dm091](../../tools/encounters.csv)), including all S01 and S19A views. There is no independent test.

| S19A lines 091a/b | Block | Caller tag | Prior → later pair speed (m/s) | a | b | History | Winner | 8 s earlier | HU limit (m²/s) |
| --- | ---: | --- | ---: | ---: | ---: | --- | --- | --- | ---: |
| 2609/2700 | 1 | a | +.155 → +.144 | −.010 | −.001 | A | – | A | – |
| 2616/2707 | 1 | a | −.031 → +.107 | +.041 | +.097 | – | B | – | .038207 |
| 2629/2720 | 3 | b | +.093 → −.073 | −.141 | −.025 | B | – | – | – |
| 2659/2729 | 5 | b | −.029 → +.005 | −.025 | +.059 | B | B | B | .038383 |
| 2664/2734 | 5 | b | −.025 → −.015 | +.166 | −.156 | A | A | – | – |
| 2665/2735 | 6 | b | +.154 → +.123 | +.041 | −.072 | – | – | A | – |
| 2673/2743 | 6 | a | +.066 → −.051 | −.046 | −.070 | – | – | B | – |
| 2687/2757 | 7 | a | −.020 → −.001 | −.136 | +.156 | B | B | B | .026279 |
| 2697/2767 | 7 | a | −.003 → −.020 | +.009 | −.026 | – | – | – | – |

Positive pair speed points inward on the fixed issue axis. Four windows were already closing and two of those continued. Of the three B wins only **2616 and 2659** turned separation into closing. At 2687 the listener's gain barely exceeded the caller's outward change. At 2664 the caller won. Neither won five times. A dash in the role columns means neither. Lowercase tag names identify recorders. Columns a and b are changes in m/s by role, regardless of which recorder carried that role.

Exchanging the roles scored 1/9. History got both of the repeated B wins, the A win and three cases of neither. Removing blocks 1, 3, 5, 6 and 7 in turn gave B versus history **2 vs 6 of 7, 3 vs 6 of 8, 2 vs 4 of 7, 3 vs 4 of 7 and 2 vs 4 of 7**. Moving each pressure clock independently by −0.1, 0 or +0.1 s and adding −1, 0 or +1 m to 091a gave 27 stress settings. In all of them history led 5–6 to 3–4. Only 2665 and 2673 changed winner, both in block 6 with vertical gaps under 0.30 m. The [full scores](../../experiments/which-side/output.txt) include each control. One date gives no estimate of between-date variation.

## How much unobserved motion could undo a win?

Let d be the vertical gap at issue, H the unknown horizontal gap, R the tag separation and U a bound on the magnitude of **each** tag's change in horizontal velocity. Multiply the inward speed change along the fixed three-dimensional axis by R. For B it lies between db−HU and db+HU, for A between da−HU and da+HU. The worst margin for B over the absolute contribution of A is d(b−|a|)−2HU. The best is db+HU−max(0,d|a|−HU). Both extremes are attainable for one window with independent horizontal changes.

B is guaranteed to win only **below** the listed product limit. A dash means no guarantee even at zero. For example, at 2616 the vertical gap is 1.379 m. With a hypothetical 1 m horizontal gap, horizontal velocity changes of just 0.039 m/s per tag could undo B's win. No independent bound on H or U is available here, so **0 of 9** require a listener win in three dimensions. These bounds describe tag motion on a fixed axis. They cannot identify a turn or the final distance.

## What remains open

[Pulse spacing](../current/pair-voice.md) supports two sizes here. The label can track [loudness](../current/caller-audio.md) and [pulse picks can be wrong](../current/audio-ipi.md). The mark on each recorder anchors its own pressure samples. We cannot verify direct arrivals, echoes, sound travel time, filter delay, pressure calibration, exact attachment geometry or hearing. Full-day matching and references condition this retrospective comparison on the recorded calls. Missing marks do not imply silence. Shared travel, rolling and a change already under way remain possible. A single day cannot exclude a biological response or advance the Listener stage.

Record both three-dimensional tracks independently of coda timing, with synchronized clocks and verified direct arrivals across new encounters. Test the same projection before and after each arrival, including intervals with no earlier closing.

## Replay

The Dominica Sperm Whale Project collected the recordings. Use Assayag, Gero, Paradise and Diamant's [S19A annotations](../../SOURCES.md#s19a-retagged-deployment) at aab40e2 (separate data terms unclear) and Jacobs et al.'s [S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure records (CC BY 4.0). Save [the CSV](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as codas.csv, [091a](https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/f002e98a-51bc-4a7e-adf4-414984bdb90b/file_downloaded) as sw15_091aprh10.mat and [091b](https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/d93e9108-2c46-4301-b5cc-4563c22951cf/file_downloaded) as sw15_091bprh10.mat in DATA outside the repository. Both programs verify all three SHA-256 digests.

```sh
python3 -I experiments/which-side/score.py DATA
python3 -I experiments/which-side/check.py DATA
```

With SciPy (tested with 1.18.1), expect **3, 1, 6, 3** for listener, caller, history and earlier listener. No manual classification. Codex designed the comparison, reused the #3004 reader with the [#3074 counterpart list](../../tools/coda-pairs.md), and independently recomputed the nine published pairs from raw pressure using exact fractions and sum/difference inequalities. This checks the arithmetic and all nine limits, not the initial link selection. The first checker expected integer text for Focal. Parsing the supplied decimal values fixed that input error. The [plan](../../experiments/which-side/plan.md) (f50f1ac74c) and edge clarification (0db92a2a27) both preceded local scoring. The first push and draft came after scoring and the independent recount. The clarification excluded zero additional links.

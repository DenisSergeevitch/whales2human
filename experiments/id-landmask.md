# A hidden target can still reject its neighbours

[Plan](id-landmask-plan.md) · [Code](id_landmask.py) · [Daily and omission counts](id-landmask.csv)

**At 15°, five of six avoided substitutions depended on letting the hidden partner screen its rivals.** Removing that partner and its incident edges first left 71 substitutions in 102 queries, down from 72. At the [nested cutoffs](id-landcal.csv), the corresponding change was from nine to seven.

| Mask | Candidates left | Empty lists | Issues at 15° | Issues at nested cutoffs |
|---|---:|---:|---:|---:|
| Target alone | 446 | 0 | 72 | 9 |
| Target and all its immediate neighbours (oracle) | 438 | 1 | 67 | 8 |
| Reject incoming endpoints before hiding | 350 | 1 | 66 | 6 |
| Reject incoming endpoints after hiding | 357 | 0 | 71 | 7 |

The [705-only screen](id-landscreen.md) is pairwise. Deleting incident edges exactly removes the target's contribution to that screen on fixed groups. Seven lists lost an extra candidate when screened before hiding. Four extra refusals at 15° came on October 30 and one on November 1. The difference survived each single-date omission at 15°. The sole extra nested refusal came on October 30, so the planned robustness check failed there. Neither order changed the choice among queries issued under both. Both orders redirected two 15° choices relative to hiding alone.

Among the original 72 substitutes, five were upper neighbours of the target and none lower. Thirteen had a reciprocal timing link to a different 384 group, including one upper neighbour. After hiding then screening, these counts were five, zero and fourteen with one overlap. Among nine original nested substitutes, one was an upper neighbour and two had other links, without overlap. Both counts persisted among seven after screening. These angular and delay criteria are stricter than the [previous timing comparison](id-landchoice-plan.md).

Each issue counts as an error only in the artificial absence test. Another recorded path can remain after a group disappears. The test reuses selected file pairs, timing targets and groups. Removing detections before grouping could change those lists too. No inference about a particular reflection, whale, listener or real absence follows. A separate path measurement would be needed to tell whether a substitute carried the same emission.

## Replay

Follow [roster replay and credits](id-landroster.md#replay) and [the screen](id-landscreen.md) for the local intermediates from [ADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). Run with NumPy in the same environment.

```sh
python3 -IB experiments/id_landmask.py "$INPUTS"
```

The script verifies the normalized roster digest, screen file, beam helper and calibration table. It checks every baseline nearest distance against [beam](id_landbeam.py) and daily nested counts against the published table. CSV losses, gains and changes of destination use target alone as reference unless suffixed `_vs_after`. The latter compare with screening after hiding. Counts of neighbours and other links refer to issued choices only.

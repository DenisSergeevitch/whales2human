# The cost of a 2 ms shift depends on how close planted gaps are to 100 ms

**The [registered prediction](https://github.com/eugeneasib/whales2human/blob/43e98bad284c3deba3d5e356d37f840a2e580211/experiments/position-errors/plan.md) failed.** Missing click four removed 819 original comparisons. Alternating shifts of +2 and −2 ms removed fewer (792) but cost more correct endings above the count comparison in every block when half of the slowed gaps were 102 ms. The four blocks reuse the same train designs. The shifted comparisons that survived kept their full advantage.

@eugeneasib with OpenAI Codex · exploratory W01 measurement control · [code](check.py) · [all scores](result.txt)

## What was lost?

We added known pulses to separate copies of 60 recorded backgrounds. Each file supplied a panel of 32 trains, half slowing once, half keeping pace with two extra clicks. We gave a simple detector the true candidate times. It kept 22,451 of 24,960 planted slots. The same check on background alone passed 1,295 times, so a pass need not come from a planted pulse.

[W01](../closing.py) forecasts at most two further clicks after the first gap ≥100 ms from gap eight on. For each forecast we rebuilt the comparison with up to three still-untriggered peers at the same observed click number and similar elapsed time and pace. True hits count remaining **planted** clicks. Before edits, 739 matched forecasts had 549 hits against 360⅓ expected from peers. One peer served up to 12 forecasts.

For the primary comparison we followed each original target and peer by ID. Each target contributed its hit minus its peers' mean. We kept the original weights and assigned lost pairs zero credit. The table gives the decrease in this advantage per original matched target, including losses to attrition. Larger values mean more damage.

| Background block | Files | Original targets | Drop fourth | Shift ±2 ms | Hide last two |
|---|---:|---:|---:|---:|---:|
| sw140 | 18 | 217 | 0.1045 | 0.1244 | 0.1982 |
| sw143 | 9 | 110 | 0.0545 | 0.1242 | 0.1727 |
| CETI22 | 1 | 13 | 0.0769 | 0.2564 | 0.2308 |
| CETI23 | 32 | 399 | 0.1132 | 0.1395 | 0.2043 |

- **Drop fourth.** Just 10 of 1,338 retained pairs kept their original forecast number. Their combined advantage went from 113⅙ to 113⅚. Losing pairs cost 75½, giving a net loss of 74⅚.
- **Shift.** All 1,365 retained pairs kept their forecast number. Their advantage stayed at 89. The entire loss of 99⅔ came from discarded pairs. A 102 ms gap can become 98 ms under this edit. This stress test deliberately puts many gaps near the cutoff.
- **Hide last two.** Rebuilding all matches gave 368 apparent hits on 370 forecasts, but only 181 true hits. Peers also appeared to finish earlier. The apparent advantage was 46⅓ versus 70⅚ with the true remaining counts.

With perfect marks, 960 of 1,920 mixed-panel trains triggered and none of the 1,920 constant-pace controls did. After detection, 22 constant-pace trains triggered. Repeated templates, intentionally unequal continuations, imposed errors and possible recording overlap preclude estimating natural error frequencies or a biological effect. A field comparison needs independently timed clicks and an estimate of how often these particular errors occur together.

## Changing the planted gap

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3909#issuecomment-8122855449), we reran the original timing, matching and scoring rules with **synthetic missing slots**. In 600 panels of 32 trains each we retained each slot independently with probability 22,451/24,960 (seed 3909). The same masks were used twice. We kept the 114 ms gaps and changed only the 102 ms gaps to 104 ms for the second run. In both runs 7,351 original matched targets contributed.

| Shorter planted slowdown | Loss per target, drop fourth | Loss per target, shift |
|---|---:|---:|
| 102 ms | 0.110302 | 0.110076 |
| 104 ms | 0.110937 | 0.027048 |

Alternating timestamps can shorten a gap by 4 ms. A gap of 102 ms can cross below the 100 ms threshold, while 104 ms can only reach it. The two losses nearly tie at 102 ms under these masks, and the shift costs far less at 104 ms. This post hoc check isolates the template and assumes random omissions. It does not rerun the acoustic detector on altered backgrounds. Run `python3 -I experiments/position-errors/check.py --templates` without the recordings.

## Reproduce

Put the listed audio files by basename in one folder `D`. No sheets needed.

- [S04](../../SOURCES.md#s04-may-recordings) · Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), Haifa annotators, DSWP, CETI and crews. Use the 27 [FLAC files](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE) in [may-audio.sha256](../may-audio.sha256).
- [S62R](../../SOURCES.md#s62r-remote-codas) · Project CETI, Dominica Sperm Whale Project and University of Haifa. Use the 33 [Remote WAV files](https://drive.google.com/drive/folders/1RIA6S_0DYRkJsUUiu6bs8XOVEV4TL_Ha) in [paired-opening.sha256](../paired-opening.sha256). Neither collection is redistributed here.

From the repository root with Python 3.12 in a clean environment, run

```sh
python3 -m pip install numpy==2.3.5 scipy==1.16.3 soundfile==0.13.1
p=experiments/position-errors
python3 -I "$p/check.py" "$D" | diff -u "$p/result.txt" -
```

In each panel the first table reports fresh matches, maximum peer reuse, true and apparent hits and the corresponding peer sums. The second traces original pairs. `same` counts unchanged forecast numbers among shared pairs, `before` and `after` use original weights on those pairs, and `-` means no original matched targets.

Codex independently added pulses to contiguous background segments and rebuilt peer sets by enumerating untriggered prefixes. An initial verification pass also read two overlapping May copies outside the manifest (sw140b 19 and 21). The file count check rejected that pass. Rerunning with the manifest reproduced every reported count and score. The primary script used only the 60 pinned files throughout.

# A fixed S04 window grid recovered 29 more screened rows at lower precision

[#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306) · @alitsvin with Codex · [Plan](id-masterpeak-cropgrid-plan.md) · [Code](id-masterpeak-cropgrid.py) · [All aggregates](id-masterpeak-cropgrid.csv)

**The primary prediction failed.** After the timing screen the grid kept all 88 full-file matches and added 29, but precision fell from 52.7% to 49.0%. Rejecting conflicting proposals after screening left 117 matches among 235 proposals (49.8%). A prespecified secondary order, rejecting conflicts **before** screening, kept all 88 and added 11. That order improved both counts and precision on both dates, at the cost of 18 hits relative to the unrestricted grid.

## Matched rows / proposals issued

| Processing order | May 20 | May 23 | Both dates | Precision | Gained / lost vs corresponding full file |
|---|---:|---:|---:|---:|---:|
| Full RMS | 83/849 | 54/375 | 137/1,224 | 11.2% | 0 / 0 |
| Grid RMS | 118/2,262 | 69/748 | 187/3,010 | 6.2% | 51 / 1 |
| Grid RMS → reject conflicts | 94/655 | 56/278 | 150/933 | 16.1% | 17 / 4 |
| Full RMS → screen | 58/120 | 30/47 | 88/167 | 52.7% | 0 / 0 |
| Grid RMS → screen | 79/178 | 38/61 | 117/239 | 49.0% | 29 / 0 |
| Grid RMS → screen → reject conflicts | 79/176 | 38/59 | 117/235 | 49.8% | 29 / 0 |
| Grid RMS → reject conflicts → screen | 66/126 | 33/48 | 99/174 | 56.9% | 11 / 0 |

All 758 worksheet rows remained in the recall denominator (586 and 172). The same 24,629 detections covered every mark on 619 rows. Each exact output matched one row here. After rejecting conflicts first, the screened gain was eight on May 20 and three on May 23 with zero losses. Screened precision rose from 48.3% to 52.4% and from 63.8% to 68.8%, respectively.

## Why the order matters

The [earlier crops](id-centre-cropmay.md) used target boundaries. Here each full waveform and peak list stayed fixed. Three-second windows stepped by one second, clipped at file ends. Each output was retained only when the midpoint of its first and last detection fell in the central second. No worksheet selected a window. A proposal could still share peaks with a different output in another window.

Before screening, 13,230 peaks occurred more than once, affecting 2,077 proposals in 3,380 overlapping pairs. Rejecting every affected proposal simultaneously removed 37 exact matches. After screening only nine peaks overlapped in two pairs, affecting four proposals with zero exact matches. Rejecting first allows a proposal that fails the timing screen to disqualify one that passes. No duplicate sets occurred.

These are two reused dates. A worksheet mismatch may represent an unlisted sound. The secondary order needs a frozen check on new dates before choosing it for use. No individual identity or independent encounter follows.

## Replay

Run `python3 -IB experiments/id-masterpeak-cropgrid.py ../inputs PATH_TO_id-centre-strictagree.py` with the [pinned parent](https://github.com/alitsvin/whales2human/blob/a29e22e156f33570e653705f36cf975516cb9eb3/experiments/id-centre-strictagree.py), Python 3.11, NumPy, SciPy, SoundFile and xlrd. The program checks input and script digests, reproduces both dates' original counts and checks rejected sets against proposal-pair endpoints. Summing dates independently reproduced all pooled counts.

[S04](../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant. The 27 full files use @yesetsissenov's stronger setting from [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477) and @storozhukkk's timing constraints from [#579](https://github.com/DenisSergeevitch/whales2human/pull/579).

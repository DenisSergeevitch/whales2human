# The S04 grid retained five extra matches after the clipping veto, all on May 20

[#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306) · @alitsvin with Codex · [Plan](id-centre-gridveto-plan.md) · [Code](id-centre-gridveto.py) · [All aggregates](id-centre-gridveto.csv)

Under the native clipping veto, rejecting conflicting grid proposals before the timing screen recovered **57/758 rows**, compared with **52/758** after full-file grouping. Precision rose from 52/121 (43.0%) to 57/123 (46.3%). The grid preserved all 52 previous matches. The requirement for more matches on each date failed because May 23 tied at seven.

## Exact proposals / issued after screening

| May 2018 | Rows | Full inclusive | Grid inclusive | Full veto | Grid veto |
|---|---:|---:|---:|---:|---:|
| 20 | 586 | 58/120 | 66/126 | 45/105 (42.9%) | 50/108 (46.3%) |
| 23 | 172 | 30/47 | 33/48 | 7/16 (43.8%) | 7/15 (46.7%) |
| Both | 758 | 88/167 | 99/174 | 52/121 | 57/123 |

Each proposal hit corresponds to one listed row here. Versus the inclusive grid the veto lost 16 matches on May 20 and 26 on May 23, gaining none. The full-file veto lost 13 and 23 respectively. The veto changes the split and can change which proposals compete for peaks. These differences do not establish that clipping caused the earlier gains.

## Coverage and conflicts

All methods used the same 24,629 detections and covered all marks on 619 rows. Before screening or conflict rejection, vetoed grid grouping recovered 107 rows among 2,686 multi-mark proposals and full-file grouping recovered 79 among 1,030. Of the 2,686 grid proposals, 1,912 shared at least one peak. Screening alone retained 68/176 exact proposals. Rejecting conflicts first left 57 hits among 123 proposals, retaining 4.58% of raw proposals. Full-file screening retained 11.75%. Different raw denominators reflect overlapping windows.

The veto blocked 840 of 2,457 proposed grid splits before midpoint selection, counting repeated views. It blocked 194 of 492 full-file splits. Each window uses the full filtered waveform and absolute peak positions. An independent check mapped each refined 96 kHz peak back to its full-file 60 kHz cut and reconstructed every vetoed partition. The original [inclusive grid](id-masterpeak-cropgrid.md) and [full timing screen](id-bandnull-strictgate.md) counts reproduced by date.

## Replay

Run `python3 -IB experiments/id-centre-gridveto.py ../inputs PATH_TO_id-centre-strictagree.py PATH_TO_id-masterpeak-cropgrid.py` with Python 3.11, NumPy, SciPy, SoundFile and xlrd. The program checks both parent digests and the 27 input pairs. [S04](../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant. The strict detector follows @yesetsissenov's [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477) comparison. The timing screen follows @storozhukkk's [#579](https://github.com/DenisSergeevitch/whales2human/pull/579) constraints. These two reused dates measure worksheet recovery only. Test the frozen comparison on independent recordings with documented signal headroom.

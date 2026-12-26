# A second gap check adds 33 Remote hits and 18 S04 hits at lower precision

[#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306) · @alitsvin with Codex · [Plan](id-masterpeak-strictjoint-plan.md) · [Code](id-masterpeak-strictjoint.py) · [Groups, omissions and rates](id-masterpeak-strictjoint.csv)

Combining the [second pause check](id-centre-strictregap.md) with the [existing timing filter](id-bandnull-strictgate.md) gave **33 exact proposals among 90 additions** on Remote and **18 among 50** on S04. Reviewing the additions costs 57 and 32 unmatched proposals respectively. All S04 gains came on May 20. The expectation of additional hits held on both collections but failed when May 20 was omitted.

| Panel | Filter alone | Added hits / issued | New precision | Combined hits / issued | Listed rows before → after |
|---|---:|---:|---:|---:|---:|
| Remote | 106/226 | 33/90 | 36.7% | 139/316 | 119 → 160 of 925 |
| Exclude both March 13 groups | 41/72 | 12/20 | 60.0% | 53/92 | 44 → 63 of 217 |
| S04 | 88/167 | 18/50 | 36.0% | 106/217 | 88 → 106 of 758 |
| May 20 | 58/120 | 18/42 | 42.9% | 76/162 | 58 → 76 of 586 |
| May 23 | 30/47 | 0/8 | 0% | 30/55 | 30 → 30 of 172 |
| S04 clipping veto | 52/121 | 9/28 | 32.1% | 61/149 | 52 → 61 of 758 |
| May 20 veto | 45/105 | 9/20 | 45.0% | 54/125 | 45 → 54 of 586 |
| May 23 veto | 7/16 | 0/8 | 0% | 7/24 | 7 → 7 of 172 |

Every original screened proposal survived by construction. The filter allows gaps up to 450 ms, below the second cut threshold of 550 ms. It passed 90/560 new multi-mark fragments on Remote, 50/451 on S04 and 28/231 with the veto. Combined coverage among all multi-mark outputs after cutting was 316/1,232, 217/1,492 and 149/1,147 respectively. Combined precision fell from 46.9% to 44.0% on Remote and from 52.7% to 48.8% on S04. Without the March 13 groups Remote precision rose from 56.9% to 57.6%.

Five of nine Remote groups supplied additions. Exact hits per addition were 10/17 for 037+038, 1/2 for 181+184, 2/11 for the group containing 205, 19/59 for 221–225 and 1/1 for 239. Each single omission left at least 14 additional hits. The groups may share dates. Repeated annotations explain why 33 distinct additions recovered 41 listed rows. Unmatched proposals could contain unlisted signals. These reused recordings cannot establish independent transfer or caller identity.

## Replay

From the repository root run `python3 -IB experiments/id-masterpeak-strictjoint.py ../inputs` using Python 3.11, NumPy, SciPy, SoundFile and xlrd. Supply the [pinned parent](https://github.com/alitsvin/whales2human/blob/a29e22e156f33570e653705f36cf975516cb9eb3/experiments/id-centre-strictagree.py) as second argument if absent beside this script. Its digest and input manifests are verified. The timing check was independently recounted by a sequential scan. Both separate baselines matched their earlier counts on shared panels.

Credit [S62R](../SOURCES.md#s62r-remote-codas) to Project CETI and DSWP with University of Haifa annotations by Gubnitsky, Diamant and colleagues, and [S04](../SOURCES.md#s04-may-recordings) to Gubnitsky, Mevorach, Gero, Gruber and Diamant. The detector follows @yesetsissenov's stronger setting from [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477). Only the timing constraints from @storozhukkk's [#579](https://github.com/DenisSergeevitch/whales2human/pull/579) enter the final filter.

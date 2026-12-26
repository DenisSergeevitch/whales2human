# The S04 grid rule gained two distinct Remote matches at the same review volume

[#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306) · @alitsvin with Codex · [Plan](id-masterpeak-gridremote-plan.md) · [Code](id-masterpeak-gridremote.py) · [Group and omission results](id-masterpeak-gridremote.csv)

The [S04 rule](id-masterpeak-cropgrid.md) rejected all shared-peak proposals before applying the timing screen. On Remote this produced **108/226 exact proposals (47.8%)** against 106/226 (46.9%) with full-file grouping. It gained five distinct matches and lost three. Counting repeated worksheet entries, it gained six rows and lost three. Both planned comparisons passed, but the improvement disappeared when one group was omitted.

## Paired results

Counts under changes are gains / losses against the full-file baseline at the same screening stage. Distinct hits count an exact peak set once per file. The 925 listed rows represent 847 distinct pooled sets.

| Method | Exact proposals / issued | Listed rows | Distinct changes | Row changes |
|---|---:|---:|---:|---:|
| Full RMS | 118/866 | 132 | — | — |
| Grid RMS | 145/2,233 | 169 | 28 / 1 | 38 / 1 |
| Grid RMS → reject conflicts | 119/685 | 133 | 5 / 4 | 6 / 5 |
| Full RMS → screen | 106/226 | 119 | — | — |
| Grid RMS → screen | 130/275 | 150 | 25 / 1 | 32 / 1 |
| Grid RMS → reject conflicts → screen | 108/226 | 122 | 5 / 3 | 6 / 3 |

Before screening, 10,583 shared peaks affected 1,548 proposals in 2,896 overlapping pairs. There were no duplicate proposals. After screening, no proposals shared a peak, so rejecting conflicts then changed nothing. Rejecting first removed 49 otherwise screened proposals, including 22 exact hits. An unscreened competitor can veto a screened match. Keeping all screened grid outputs recovered more rows at a higher review volume and 47.3% precision.

## Dependence on recording groups

Excluding both groups containing March 13 left 217 rows and 179 distinct sets. The primary rule recovered 46 rows and 42/72 exact proposals versus 44 rows and 41/72. Unscreened grid RMS recovered 76 rows and 63/398 exact proposals versus 56 and 52/252. Rejecting conflicts before scoring unscreened RMS returned 56 and 52/205.

The primary rule gained one net distinct match in 037+038 and three in 221–225, lost two in the group containing 203 and 205, and tied in six groups. Omitting 221–225 alone tied on listed rows and lost one distinct match. Across all nine omissions the net change ranged from zero to five listed rows and −1 to +4 distinct matches. Precision gains ranged from 0.25 to 1.85 percentage points. Numbered groups can share dates. These are familiar recordings and incomplete annotations. No caller assignment follows. Test the order on a separate collection before adopting it.

## Replay

Run `python3 -IB experiments/id-masterpeak-gridremote.py ../inputs PATH_TO_id-centre-strictagree.py PATH_TO_id-masterpeak-cropgrid.py` with Python 3.11, NumPy, SciPy, SoundFile and xlrd. Both scripts and the input manifests are digest checked. Each 96 kHz file uses the first channel and fixed full-file detections. Three-second windows advance one second. Midpoints select proposals before any worksheet comparison. An independent peak-frequency and interval check reproduced each primary output set. All 20 full screened panels matched the [previous screen](id-bandnull-strictgate.md).

[S62R Remote](../SOURCES.md#s62r-remote-codas) from Project CETI and DSWP, annotated by Gubnitsky, Diamant and colleagues at the University of Haifa. The strict detector follows @yesetsissenov's comparison in [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477). The timing constraints follow @storozhukkk's [#579](https://github.com/DenisSergeevitch/whales2human/pull/579).

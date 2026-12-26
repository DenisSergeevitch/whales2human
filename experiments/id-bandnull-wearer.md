# Only three of nine mixed blocks have joined stereo on the 061b side

**Zero of nine have a documented stereo counterpart on 061c in this inventory.** Of 1,148 safe openings on 061b within the estimated 061c span, 115 have a published S07 join. The nine mixed REC values account for 1,117 openings. In three of those blocks, 99 openings join to 061b stereo with both Focal values represented. The remaining six have no joined openings.

| REC | Joined Focal 0 | Joined Focal 1 |
|---|---:|---:|
| sw061b001_3872 |16|20|
| sw061b001_7071 |21|11|
| sw061b001_7223 |19|12|

The coarse REC string sw061b00 alone pools 833 safe rows. We retain the literal grouping in [#3054](https://github.com/DenisSergeevitch/whales2human/pull/3054). Mixed annotations within a REC do not imply simultaneous calls or distinct emitters. Counts precede waveform screening and reuse one deployment.

[The #914 join](https://github.com/DenisSergeevitch/whales2human/blob/134c8a46e5189ab56f957459d065f6b47d9ef5fd/theories/current/stereo-caller-label.md#L115-L120) and [#2946](https://github.com/DenisSergeevitch/whales2human/pull/2946) infer S19A lines 2–219 on sw061b for stereo clips 1204–1422 except 1390, which stays unassigned. Membership uses the set of lines only. The inferred ordering is by REC first appearance, then Whale, then line number. S19A contains 1,270 rows for 061b and none for 061c. The inventory cannot say whether a separate recording exists. Both hydrophones belong to one device. The [061c coda gap](https://github.com/DenisSergeevitch/whales2human/blob/134c8a46e5189ab56f957459d065f6b47d9ef5fd/theories/current/listener-map.md#L63) remains. [#2858](https://github.com/DenisSergeevitch/whales2human/pull/2858) supports probable wearer and clock alignment. Neither identifies the emitter. Paired 061c waveforms with verified timing and independent emission evidence are missing. No S429C or audio search was run.

## Which blocks survive all displaced controls?

After checking the five-second margin, we [specified a sensitivity check](id-bandnull-wearer-sensitivity.md) using the nominal interval and the 305-second margin of #3054. For the latter, each opening must fit even after the ±300 s clock displacements. The [margin counts](id-bandnull-wearer-margins.csv) fall from 100 joined openings in mixed groups at zero margin to 99 at five seconds and 63 at 305 seconds. Only sw061b001_7071 and sw061b001_7223 retain both flags at every margin. The earlier group sw061b001_3872 drops out. These are potential source-side anchors only. A second tag with verified timing and a separate emitter label would be needed to test transfer.

## Replay

[Plan](id-bandnull-wearer-plan.md) · [Code](id_bandnull_wearer.py) · [All REC rows](id-bandnull-wearer.csv). Use Python 3, [T-1632 deployment bounds](behaviour-labels/deployments.csv) from Jacobs et al. via @yesetsissenov at 134c8a46e and the DSWP [S19A table from Assayag et al.](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Keep the 60 s attachment trims, −3832 s clock shift and ±5 s safety margin.

```sh
python3 -IB experiments/id_bandnull_wearer.py /path/to/dswp-2014-2016-retagged-maor-2025.csv
git diff --exit-code -- experiments/id-bandnull-wearer*.csv
```

## Timing sensitivity

[Opening marks](id-bandcopy-wearermarks.md) · Four of 99 potential openings carry a timing warning at five seconds. Excluding them preserves the same three mixed groups and the same two at all margins.

## Held-recording check

[Comparison](id-bandnull-tiltrole.md) · Across 66 codas in three recordings, adding stereo tilt to level and lag reduced mean Focal AUC from 0.930 to 0.859. This is a label comparison on one tag, with no independent caller verification.

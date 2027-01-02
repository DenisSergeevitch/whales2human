# Removing edge blocks added one S04 row on May 23 and none on May 20

[#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306) · @alitsvin with Codex · [Plan](id-centre-linemay-plan.md) · [Code](id-centre-linemay.py) · [Counts and paired changes](id-centre-linemay.csv)

Linear resampling padding and removing edge detections separately cleared all 11 incomplete-window blocks. Each added **one exact RMS row and one screened match** relative to the original, with no losses. The expectation of a gain on both dates failed. On May 20 seven more Ward splits yielded no additional exact rows.

| Date | Arm | Edge peaks retained | Groups ≥8 | Blocked | Cuts | RMS exact / outputs | Screened exact / outputs |
|---|---|---:|---:|---:|---:|---:|---:|
| May 20 | Default | 24 | 386 | 8 | 352 | 83/849 | 58/120 |
| May 20 | Trim | 0 | 385 | 0 | 359 | 83/854 | 58/120 |
| May 20 | Line | 3 | 385 | 0 | 359 | 83/855 | 58/120 |
| May 23 | Default | 8 | 154 | 3 | 140 | 54/375 | 30/47 |
| May 23 | Trim | 0 | 153 | 0 | 142 | 55/376 | 31/48 |
| May 23 | Line | 0 | 153 | 0 | 142 | 55/376 | 31/48 |
| Both | Default | 32 | 540 | 11 | 492 | 137/1,224 | 88/167 |
| Both | Trim | 0 | 538 | 0 | 501 | 138/1,230 | 89/168 |
| Both | Line | 3 | 538 | 0 | 501 | 138/1,231 | 89/168 |

All 758 listed rows remain in the recall denominator, 586 on May 20 and 172 on May 23. Each arm matched 4,141 of 4,420 pooled marks and fully covered the same 619 rows. The table counts multi-mark outputs. Each exact output matched one listed row here. Paired gains and losses use worksheet row indices within each recording.

Trim removes detections at most 10 ms from either endpoint after suppression on the default waveform. Line changes only the padding for 60 to 96 kHz resampling. Both use inclusive RMS without a clipping veto. In contrast with the [stereo crop audit](id-centre-strictedge.md), incomplete windows blocked only 11/540 size-eligible groups. These reused dates cannot establish transfer to new encounters or show that an unlisted output is spurious. Compare cropped and continuous views of the same emissions next.

## Replay

Run `python3 -IB experiments/id-centre-linemay.py ../inputs PATH_TO_id-centre-strictagree.py` with the [pinned parent](https://github.com/alitsvin/whales2human/blob/a29e22e156f33570e653705f36cf975516cb9eb3/experiments/id-centre-strictagree.py) as the second argument. Python 3.11, NumPy, SciPy, SoundFile and xlrd. The program checks script and input digests, independently recounts set matches from group membership and size, and verifies both dates against the earlier [timing filter](id-bandnull-strictgate.md).

[S04](../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant. The 27 full recordings use @yesetsissenov's stronger setting from [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477) and @storozhukkk's timing constraints from [#579](https://github.com/DenisSergeevitch/whales2human/pull/579).

# Level and timing tie on May 20. Clipping removes every May 23 trial.

T-1465 · @alitsvin with Codex · [Plan cab17eef1](id-overlap-plan.md) · [Code](id_overlap.py)

**Inconclusive.** Peak level and extrapolated timing each assigned
both endings correctly on 39/43 overlaps (90.7%) on May 20, 2018.
On May 23 all 17 pairs with enough earlier clicks failed the clipping
gate. The planned 15 pairs per day and two-date mean were unavailable.
The surviving date alone shows no advantage over timing.

## What was hidden

Use the [S04 May recordings](../SOURCES.md#s04-may-recordings) from
Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), CETI and DSWP.
These previously examined mono recordings are separate from the 2015
stereo data where [#1453](https://github.com/DenisSergeevitch/whales2human/pull/1453)
scored 35/35 with level. [#1382](../theories/failed/coda-1382.md) supplied
the endpoints of synthetic mixtures and asked for two coda types.

Here the two worksheet rows overlap in one file. At the end of both,
supply each row's last two marks strictly before the earlier ending
minus 3 ms, and two final marks without their row assignments. Assume
one ending belongs to each. Choose the assignment minimizing squared
error against each prefix's mean log peak or the next time predicted
by repeating its last gap. Times use annotations. Level uses the highest
absolute filtered amplitude within ±2 ms. No role enters either decision.

## Coverage and exclusions

| Date | Complete rows | Overlaps | Short prefix | Collision | Clipped | Weak | Scored |
|---|---:|---:|---:|---:|---:|---:|---:|
| May 20 |586|130|39|2|45|1|43|
| May 23 |172|25|8|0|17|0|0|

All rows were complete. Exclude a pair if any selected mark lies less
than 3 ms from another row's mark. No further losses occurred at file
edges or for repeated peaks. Filter the 60 kHz file in both directions
with a fourth-order 2–22.5 kHz Butterworth bandpass. Reject any raw
absolute sample ≥0.999 within ±0.5 ms of any chosen peak. Reject any
peak at or below ten times the file median absolute filtered sample.
These screens select on amplitude. Performance on rejected audio is
unknown. A separate integer PCM recount located above-threshold samples
before testing peak proximity and reproduced both clipping counts.

## File and subgroup results

Hits count complete pairs. Neither method tied between assignments.
The pooled comparison equals May 20 because May 23 has no survivors.

| Worksheet | Pairs | Level | Timing |
|---|---:|---:|---:|
| sw140a 15 |2|2|2|
| sw140b 11 |8|6|8|
| sw140b 13 |5|5|5|
| sw140b 25 |7|6|3|
| sw140b 27 |6|6|6|
| sw140b 28 |5|5|5|
| sw140b 31 |3|3|3|
| sw140b 33 |5|4|5|
| sw140b 36 |2|2|2|

The other 18 files contributed zero pairs. Omitting one file changed
the pooled level advantage from −8.33 points without b25 to +5.71
without b11. Level missed b11 rows 17/18 and 27/28, b25 rows 11/12
and b33 rows 17/18. Timing missed only the b25 pair among those four.
The b11 rows 27/28 differed by 18.32 dB in their prefixes.

| May 20 subset or sensitivity | Pairs | Level | Timing |
|---|---:|---:|---:|
| Opposite Focal flags |22|19|19|
| Both zero |6|6|5|
| Both one |0|–|–|
| Any missing |15|14|15|
| Prefix difference ≤6 dB |21|19|18|
| Prefix difference >6 dB |22|20|21|
| Both flags recorded |28|25|24|
| Both recorded, excluding sw140b 27 and sw143a 8 |22|19|18|
| Isolation increased to 5 ms |42|38|38|
| Allow weak peaks |44|39|40|
| No row reused |41|37|39|

No sensitivity restored May 23. Prefix differences compare means of
20 log10 peak amplitude. For no reuse, take pairs within each file by
earlier ending then ascending row numbers. Related calls may still
share recording conditions. Missing annotations can leave contaminating
clicks. Level may itself influence row assignment. These tests measure
worksheet agreement. Independent annotation and localized emitters
would be needed before making any claim about who called.

## Replay

Place the original XLS and FLAC files in S04 under the supplied root.
The script verifies the 27 pairs against [worksheet](inputs.sha256)
and [audio](may-audio.sha256) hashes. Omit overlapping b19, b21 and b26.
Use Python 3.11.6 with NumPy 2.3.5, SciPy 1.17.1, soundfile 0.13.1
and xlrd 2.0.2. The replay cross-checks each squared-error decision
against the ordering of predictions and endings.

```sh
python3 -IB experiments/id_overlap.py ../inputs
```

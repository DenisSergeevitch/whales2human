# The frozen verifier named missing IDs on two later tests

Post hoc after [#1538](id-verifier.md) and [#1535](https://github.com/DenisSergeevitch/whales2human/pull/1535).
Both models kept their original 0.80 gate. Neither passed all three
criteria. These recordings have been studied before.

## Different unit and equipment, 15 February 2007

Fit each model once on all 231 labelled 2005 clips (4,607 same-ID
and 16,813 different-ID cross-date pairs). Use the 13 #1535 outsiders
with its original stereo anchors and polyphase conversion from 96 to
44.1 kHz. Both channels gave identical decisions. Count clips once.

The full verifier named **3/13 (23.08%)** despite all three labels
being absent. Clips 802 and 808 received 5727 and 807 received 5130.
All three were linked to 5981 (3/11). The single examples of 5978
and 5987 were withheld. Peak alone abstained on all 13. Only 12 PCM
components remain because 791 and 816 share audio. No returning
label was available, so this date cannot measure useful coverage.

## Strictly earlier training in 2005

Use every labelled clip on each date with both classes of cross-date
training pairs. Jan 23 and 26 lack two earlier dates (78 and 9 clips).
A known label requires any earlier occurrence. Known counts give
right / wrong / withheld. All missing trials were 5130 on Feb 1.
The full model named 5561 six times and 5727 twice on these trials.

| Date | Train | Missing named full / peak | Full known | Peak known |
|---|---:|---:|---:|---:|
| Feb 1 |87|8 of 12 / 0 of 12|0/0/17|0/14/3|
| Feb 2 |116|—|0/0/11|0/0/11|
| Feb 3 |127|—|3/2/42|0/0/47|
| Feb 7 |174|—|1/0/11|0/0/12|
| Feb 17 |186|—|1/0/15|0/0/16|
| Feb 18 |202|—|27/0/1|0/0/28|
| Mar 2 |230|—|0/0/1|0/0/1|
| Total | |8 of 12 / 0 of 12|32/2/98|0/14/118|

Full known precision was 32/34 (94.12%) and correct coverage 32/132
(24.24%). Removing Feb 18 scores leaves only 5/104 correct. The two
missing-label dates differ in caller mix, gallery size and equipment.
Do not pool them or interpret catalogue agreement as caller verification.

## Local replay

Use the [#1538 environment](id-verifier.md#replay) and S07 files 777–816
from the same revision as clips 1–362. Supply the
[pinned #1535 script](https://github.com/alitsvin/whales2human/blob/1c80172b50854225553da77db2ede1c60be87873/experiments/id_outsiders.py)
in its original tree, including sibling scripts and manifest. Its SHA-256
is `ffd3b22b8e0c073406b1209c2e9c515b286d6e762a2b129bd68e7c3f988a924f`.
The replay checks both script hashes, all 26 converted channel lags
against #1535 and unchanged gallery features after extraction.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_verifier_transfer.py ../inputs ../research-id-outsiders/experiments/id_outsiders.py
```

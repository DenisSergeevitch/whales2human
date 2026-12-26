# The additional Pacific matches all came from a practice deployment

[T-3508](../theories/failed/id-echotail.md) · [Plan](id-echofresh-plan.md) · [Code](id_echofresh.py) · [File audit](id-echofresh-audit.csv) · [Screen and omissions](id-echofresh-summary.csv)

**Still no matched conditional comparison.** On files distinct from
the original [#2975 Pacific screen](id-echotail.md), three of 11 near
pairs aligned at the first three clicks. All three continued at the
fourth. No prefix passed in 136 controls. All three successes came
from Pearl and Hermes A 04, used for practice in [#2994](deep-callers/plan.md).
The [#3086 Gulf catalogue](who-calls-next/gulf.csv) supplied no new rows.

## What was already in the earlier tables?

Every Gulf row matched a [#2871](gulf-fast-start/plan.md) deployment,
file, decimal start and numeric interval vector. The 4,202 rows span
287 files and 110 dates. The [2,820 original rows](gulf-fast-start/calls.csv)
and [another 1,382](gulf-fast-start/whole.csv) already existed. We
excluded these by positive overlap. There is no independent Gulf
manifest in #3086 to confirm a new recording by hash.

The [#3086 Pacific catalogue](who-calls-next/calls.csv) contains all
1,260 original [#2975 entries](distil-echoes/pacific_calls.csv) and
109 other starts on 36 of the same files. All 122 old files matched
by key, size, MD5 and SHA-256. No common start changed intervals.
The [repair table](who-calls-next/mended-calls.csv) separately lists
37 insertions and 29 removals. All 22 [earlier edits](distil-echoes/mended-calls.csv)
recur, comprising 12 insertions and ten removals. We did not add repairs
as independent observations.

| Sequential Pacific accounting | Files | Calls |
|---|---:|---:|
| Catalogue | 884 | 4,947 |
| Excluded old file keys | 122 | 1,369 |
| No unique per-file manifest evidence | 531 | 1,713 |
| Aliased hashes among remaining files | 0 | 0 |
| Old recording or call date | 74 | 388 |
| Clock disagreement over 2 ms | 36 | 143 |
| Repeated starts remaining | 0 | 0 |
| Retained on 79 call dates | 121 | 1,334 |

We normalized the extra 200 kHz suffix on Hawaii K 29 filenames.
The [#3086 manifest](who-calls-next/recordings.py) covers selected
recordings with counted calls or solo runs. The whole-list digest
cannot certify an individual file. We also used the [#2994](deep-callers/recordings.csv)
and [Samoa](deep-callers/samoa/recordings.csv) manifests. We excluded
files if any call clock differed from nominal start plus elapsed time
by over 2 ms. A recorder may rest between segments. Checking listed
starts cannot verify continuous recording or rule out all shared audio.
File hashes establish distinct objects within the checked archives.

## Support and selection

We used [the unchanged rule](id_echotail.py) on all retained annotations
without #3086 voice or echo filtering. Starts less than 0.5 s apart
gave 11 pairs in eight files on five dates. Three prefixes passed the
0.75 ms test and both fourth clicks followed both third clicks in all
three. One match came from 2011-06-18 and two from 2011-07-06.
Deleting either date left all remaining prefixes successful. Deleting
A 04 left no passing prefix. Of the 136 controls starting 1 to under
3 s apart, 120 came from A 04. No pair lacked a fourth mark. Only
three deployment-days had starts in both bands. Their mean joint
match rates were 30.56% and zero. These rates include prefix selection.

A post-result provenance check found 724 retained rows exactly in
[practice.csv](who-calls-next/practice.csv) and 577 in the two #2994
whole tables. The remaining 33 rows from nine files contributed no
near pair. The three non-A 04 near pairs came from American Samoa,
where [#3086](who-calls-next/every-recorder.csv) rejected all 112
inspected examples. We kept these candidates by design. This is a
check of detector annotations, without a verified species, caller
or echo label. It cannot provide independent biological validation.

## Replay

Credit @Tenischev for the catalogues and recording manifests, NOAA
Fisheries and NOAA NCEI for [SPIPAN200](../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
and BOEM, Cornell University and WHOI for [SRHGOM](../SOURCES.md#srhgom-gulf-rockhopper-recordings).
Use Python 3.10+ and the local tables. The first directory contains
the pinned #3508 helper. The second keeps the pair log outside git.

```sh
python3 -IB experiments/id_echofresh.py experiments ../inputs
git diff --exit-code -- experiments/id-echofresh-audit.csv experiments/id-echofresh-summary.csv
```

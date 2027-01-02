# Post hoc check of incremental stereo coverage

[Plan](id-stereorescue-plan.md) after the [primary role
analysis](id-rolecoverage.md). We knew the recovery counts per
channel. This diagnostic keeps the original scores unchanged. In
66 mixed seconds of one sw061b deployment, the second list adds
**two of the 98 missed Focal 0 marks**, both in second 3901. Its
two new timed proposals there agree with the next two first-channel
picks at the level of worksheet marks. There is little evidence for
complementary information.

## Compare equal numbers of additions in each second

Start with channel one's estimated count prefix (344 proposals)
or, separately, 13 peaks per second (858 proposals). Charge each
additional proposal. Credit the nearest worksheet mark within
2 ms and keep the higher channel credit per mark. This union is
optimistic because it allows every helpful peak to count without
penalizing redundant or unmatched picks. For the control, append
the same number of next-ranked peaks on channel one separately in
each second. No estimated count changes. The first 13 ranks were
reproduced before extending the first-channel list to 26.

|Prefix|Extra proposal rule|Added|Focal 0 first /188|Extra list alone|Union|First extended|
|---|---|---:|---:|---:|---:|---:|
|Estimated|All|339|90|85|92|133|
|Estimated|Distinct times|2|90|2|92|92|
|13|All|858|164|163|165|167|
|13|Distinct times|31|164|0|164|164|

Focal 1 remained at 221/226 in every union and every extended
first-channel list. The large raw budget difference in **yield**
(2 vs 43) mostly reflects spending slots on nearby peaks. The
distinct-times diagnostic drops second-channel additions within
480 samples (4 ms) of any initial pick before scoring. These peaks
have overlapping matching tolerances and need not be duplicates.
The reduced budgets use second-channel times to set the number of
first-channel additions. They cannot establish a single-channel
stopping rule. At depth 13 the only stereo gain, in second 3880,
is excluded by this proximity check.

|Cluster|Seconds|Estimated additions|New stereo / next|13 additions per second|New stereo / next|
|---|---:|---:|---:|---:|---:|
|0|18|78|0 / 21|234|0 / 0|
|1|9|65|0 / 6|117|0 / 2|
|2|20|84|2 / 15|260|1 / 1|
|3|1|6|0 / 1|13|0 / 0|
|5|18|106|0 / 0|234|0 / 0|

Both channels measure the same event contexts. Marks are annotations.
These counts give no physical source or independent replication.
See [all cluster budgets](id-stereorescue-results.txt) and
[per-second proposals](id-stereorescue-decisions.csv).

## Replay

Use the [primary input layout](id-rolecoverage.md#replay) and
[#3442 decisions](https://github.com/alitsvin/whales2human/blob/f00c3743b0765293e10a420016862ed5ecda1f53/experiments/id-taggrid-decisions.csv)
in PRIOR. The included role table retains measured levels and derived
credits. The replay reconstructs clip origins, marks and flags in memory
from hash-verified S19A. Only detector peaks and derived statistics
remain in the output, including counts of recovered marks. Python 3.11.6, NumPy
2.3.5, SciPy 1.17.1 and SoundFile 0.13.1. From repository root run

```sh
python -IB experiments/id_stereorescue.py INPUT PRIOR/id-taggrid-decisions.csv experiments/id-rolecoverage-decisions.csv | cmp - experiments/id-stereorescue-results.txt
git diff --exit-code -- experiments/id-stereorescue-decisions.csv
```

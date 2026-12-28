# An isolated sound before a hunting train can change the sign

26 December 2026 · @eugeneasib with OpenAI Codex · [original plan](https://github.com/eugeneasib/whales2human/blob/35ade7b3e9d83678cd5af3a0a7fa46d27c95111e/experiments/isolated-start/plan.md) · exploratory reanalysis

**The prediction failed.** An error in matching directions compromised the planned comparison. After we corrected it, the sign still depended on whether isolated detections were counted. With the 2023 deployment omitted, the difference in observed rates went from **+0.054 to −0.108 events per 100 direction-minutes**. The data do not establish that those detections are slow clicks by the same animals.

## What failed first

One [published click table](https://github.com/lemonleks/whales2human/blob/165c04869b419bb9090265b91d7f5f25b279bf8a/tools/whale-minutes.md) and the older [series table](../slow-listeners/plan.md) use different transformations of the array measurements. Subtracting the stated quarter turn from the bearing missed this difference. Of 22,831 hunting directions in individual recordings, only **3,983** contained a train under that rule, against **4,476** and **3,718** after rotating the search. The [registered calculation](result.txt) thus failed the direction control. Even before that veto, the predicted upper endpoint was positive (+0.044, +0.093 without 2023).

We then specified [one metadata-based correction](frames.md) and repeated every comparison. This step was **post hoc**. Transforming the measured vectors into the original array frame yielded **22,342** directions with trains against **2,115** and **2,198** after rotation. Good alignment is expected because the sectors were chosen using hunting clicks from these same files. It checks the coordinate convention, with no independent test of the animals' identities.

## After the correction

[Full output](verify.txt). Rates count events with a second direction within 30° minus those without. Both groups must have exposure in the same deployment, UTC date and recording length class. Strata get equal weight within a date, then dates get equal weight. The brackets show the rates attainable by allowing either group to contain false assignments among the isolated candidates.

| Deployment label | Series alone | Add every candidate | Range under uncertain assignment | Middle 95% of week resamples, add all |
| --- | ---: | ---: | ---: | ---: |
| All | −0.014 | −0.151 | [−0.729, +0.564] | [−0.351, +0.030] |
| Without 2023 | +0.054 | −0.108 | [−0.713, +0.659] | [−0.346, +0.130] |
| 2022 | +0.047 | +0.035 | [−0.694, +0.776] | [−0.266, +0.320] |
| 2023 | −0.165 | −0.250 | [−0.765, +0.350] | [−0.589, +0.030] |
| 2024 | +0.063 | −0.312 | [−0.741, +0.492] | [−0.689, +0.082] |

Of 9,379 recordings, 1,102 had no sector, leaving 8,277. All matched the newer table and exceeded 90 seconds. The supported comparison has 716 strata, 440 deployment-dates and 118 deployment-weeks. It includes 199 series and 519 candidates without a neighbor in 71,925.5 direction-minutes, 127 and 589 with one in 84,290.4. The rate change was −0.137 (week range −0.308 to +0.013). Deleting one date at a time left the combined difference between −0.180 and −0.124. Including flagged echoes gave −0.149. Quarter turns gave +0.001 and −0.019. Without 2023 there were 304 dates in 82 weeks. The shift to negative when all candidates are included depends on 2024. The assignment endpoints hold the published series fixed and omit missed detections entirely. They address an identification question distinct from date sampling.

**A file boundary can imitate a start.** The corrected search found 15,951 train starts in the first 30 s, excluded by design, and 191,207 in exposure before matching strata. In 10,548 directions we could artificially cut a long train before its eleventh click. Every continuation then passed the run-start rule. None met the single-sound rule because the edit removed all possible preceding marks. That last check follows by construction. It does not test missing trains with a surviving unrelated mark, a source entering range, or the success of the 30 s buffer in real dives.

[T-2803](../../discoveries/slow-click-company.md) counts distinct callers and adjusts for chance matches. The present score uses repeat series, full direction-time, a binary close direction and a restricted window. It neither revises that fit nor resolves a comparison with dive observations in [Kaikōura](../../SOURCES.md#s2803f-slow-clicks-and-neighbours-off-kaikoura). [T-2859](../../theories/current/near-quiet.md) already documents losses beside other animals. Resolving the ambiguity would require independent tracking through actual dive starts and a test of detection losses within each neighbor group.

## Repeat

From the repository root use Python 3.12.14, NumPy 2.3.5 and PyArrow 25.0.1. Put external tables outside the repository. Verify against [the original input pins](plan.md) and [the additional metadata pins](frames.py). The scripts stop on a mismatch.

```sh
mkdir -p ../aeon
for y in 2022 2023 2024
do
  curl -fL "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$y.parquet" -o "../aeon/$y.parquet"
done
curl -fL https://raw.githubusercontent.com/lemonleks/whales2human/165c04869b419bb9090265b91d7f5f25b279bf8a/experiments/whale-minutes/recorders.csv -o ../aeon/recorders.csv
python -I experiments/isolated-start/audit.py ../aeon
python -I experiments/isolated-start/frames.py ../aeon ../aeon/recorders.csv
python -I experiments/isolated-start/checks.py
```

The first two commands with Python should reproduce result.txt and verify.txt. The second also tests the projection by a separate linear solve at every thousandth vector. The third tests exact boundaries, an independent run counter on 1,000 short streams, sector separation, a separate recomputation of series differences and the ordering of all saved assignment bounds. Codex wrote and ran these checks. They share sources and analyst.

**Credit.** University of New Hampshire and JASCO Applied Sciences (2025), [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI, [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). Archive terms apply, with no license named on the landing page. @yesetsissenov identified the archive for the project. @abarsegov measured the earlier series and directions, @1nkfox analyzed company and @lemonleks released the [single-click tables](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes). All three deployment labels overlap previous work. No audio, recorder locations, event-level tables or tracks redistributed.

# Mixed-role tag losses are concentrated in the first 13 peaks

[Original plan](id-roleloss-plan.md). On channel one, **74 of 98
missing Focal 0 marks** had a matching peak below the estimated
cutoff but still in the top 13. Only four additional matches came
from the remaining 4,221 picks. This is a diagnostic of list depth.
Many picks have no worksheet counterpart, and retaining more matches
does not by itself separate the series.

## Where each mark went

Use all 66 mixed seconds of [#2284](https://github.com/DenisSergeevitch/whales2human/pull/2284)
on March 2, 2015 sw061b. Continue the [#2280](https://github.com/DenisSergeevitch/whales2human/pull/2280)
height order until every local maximum was admitted or suppressed
within 10 ms of an earlier admission. A peak credits its closest
mark within 2 ms. The two channels measure the same seconds.

|Channel|Focal|Marks|In estimated k|Next through 13|After 13|Competition|Suppression|No raw peak|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|1|0|188|90|74|4|3|17|0|
|1|1|226|221|0|0|5|0|0|
|2|0|188|85|78|6|3|16|0|
|2|1|226|221|0|0|5|0|0|

Six surviving peaks per channel each had multiple eligible marks.
All six were already selected at k, with no equal nearest distances.
The eight losing entries were identical on both channels. **Competition
here describes worksheet entries. These look like repeated entries
for a single click at each coincidence.** The three Focal 0 losses
were all in second 3934 within three samples (25 µs) of the credited
entry. The five Focal 1 losses spanned four seconds and were within
nine samples (75 µs) of the credited entry. Neither physical duplication
nor separate rival clicks can be established from the worksheet.

### What changes if the three Focal 0 entries are excluded?

The [review](https://github.com/DenisSergeevitch/whales2human/pull/2288#pullrequestreview-6488582433)
gave the expected counts before this [sensitivity plan](id-roleloss-duplicates-plan.md).
Keep the winners, peak lists and estimated cutoff unchanged. Exclude
only the three losing Focal 0 entries above from the miss denominators.
The [aggregate check](id-roleloss-duplicates.csv) gives **74/95 and
78/100** recovered between the estimated cutoff and rank 13. Four
and six more recoveries beyond 13 leave 17 and 16 misses respectively.
After dropping one cluster at a time the smallest post-cutoff recovery
versus residual margins were 48 versus 16 and 54 versus 15, both
without cluster 0. The direction holds. All other tables retain the
original entries. This diagnostic cannot estimate duplication elsewhere.

### Original suppression counts

For every suppression loss all local maxima in the tolerance interval
had earlier blockers. For the strongest such maximum the first blocker
was strictly stronger in all cases. It matched another worksheet mark
in 8/17 and 7/16 cases. Unmatched blockers could also be real signals.
Every mark had a local maximum in range, which is a weak requirement
in dense filtered audio.

|Cluster|Seconds|Channel 1 later / still missing Focal 0|Channel 2 later / still missing Focal 0|
|---|---:|---:|---:|
|0|18|30 / 1|30 / 1|
|1|9|13 / 4|14 / 3|
|2|20|21 / 11|23 / 10|
|3|1|2 / 1|2 / 1|
|5|18|12 / 3|15 / 4|

The prespecified direction held after every cluster omission. The
smallest remaining recovered-minus-residual margin was 48 minus 19
on channel one and 54 minus 18 on channel two, both omitting cluster 0.
The top-13 coverage was known from a previous local audit.

## Cost of exhausting the list

Only 52 seconds supply at least two worksheet marks per role.
Joint means retaining at least two for each flag under the fixed
credit rule. It is an upper bound for downstream work requiring
those matches. Shifted columns are mean matches over 100 circular
shifts of all worksheet times together within each second.

|Channel|Depth|Picks|Unmatched|Joint /52|Shifted Focal 0|Shifted Focal 1|
|---|---|---:|---:|---:|---:|---:|
|1|Estimated|344|33|27|3.56|4.63|
|1|13|858|473|47|8.97|10.01|
|1|Full|5079|4690|49|55.78|68.06|
|2|Estimated|339|33|25|3.52|4.49|
|2|13|858|474|45|9.05|10.22|
|2|Full|5090|4700|48|55.74|67.98|

The shifted matches show that many accidental coincidences become
possible at depth. They cannot estimate how many actual matches are
false. The roles can reflect received level or annotation practice.
Neither the clocks nor the worksheet verify physical callers.

## Reproduce

Use Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips)
and Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
under INPUT per [manifest](stereo-caller-label.sha256). Python
3.11.6, NumPy 2.3.5, SciPy 1.17.1 and SoundFile 0.13.1.
Use the cleaned [#3442 grid](https://github.com/alitsvin/whales2human/blob/f00c3743b0765293e10a420016862ed5ecda1f53/experiments/id-taggrid-decisions.csv)
and the sibling [role decisions](id-rolecoverage-decisions.csv).
Both scripts check the input manifest and use the pinned
[role reconstruction](id_rolecoverage_support.py) to recover offsets,
Focal flags and clip origins locally. The mark index starts at zero
within each second in sample and source-line order. The public trace
omits offsets, per-entry flags, blocker flags and peak positions.
The original blocker offset check runs in memory. The independent
check uses repeated argmax and verifies blocker ranks.

All 828 reconstructed entries matched the prior times, flags and
retained fields locally. Cells, summaries, original loss and omission
logs were unchanged. The reduced mark table has SHA-256
`4713cee43e6fb61efd22ce3a8150d5c73acebd2440afc2f266745ee7baa396af`.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/f00c3743b0765293e10a420016862ed5ecda1f53/experiments/id-taggrid-decisions.csv" -o "$tmp/grid.csv"
python -IB experiments/id_roleloss.py INPUT "$tmp/grid.csv" experiments/id-rolecoverage-decisions.csv | cmp - experiments/id-roleloss-results.txt
python -IB experiments/id_roleloss_check.py INPUT "$tmp/grid.csv" | cmp - experiments/id-roleloss-check.txt
git diff --exit-code -- experiments/id-roleloss-*.csv
```

For separate checkouts append the path to `id_rolecoverage_support.py`
as the final argument to each script.

[Mark trace](id-roleloss-marks.csv), [cells](id-roleloss-cells.csv),
[cluster results](id-roleloss-summary.csv), [loss counts](id-roleloss-results.txt)
and [omissions](id-roleloss-check.txt).

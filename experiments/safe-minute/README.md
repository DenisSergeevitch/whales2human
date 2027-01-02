# Replay one forecast under uncertain clocks

[T-5276 · Interpretation](../../theories/failed/safe-minute.md) · [Plan before scoring](PLAN.md) · [Earlier method](../buzz-window/plans/PLAN.md) · [Clock ranges](https://github.com/maximlafe/whales2human/blob/1019fe39ee9c032ce03d6c3a246d737a59946af0/experiments/sight-times/timing.txt)

Use Python 3.12.3, NumPy 2.3.5, pandas 3.1.2, rdata 1.1.0 and xarray 2026.12.0. Set W to the path of [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) outside the repository. SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`. From the repository root in Bash, with assertions enabled, expect two OK lines and empty differences.

~~~sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
d=experiments/safe-minute
sha256sum -c "$d/repo.sha256"
for f in one verify compare swap width
do
  python3 -I -B "$d/$f.py" "$W" | diff -u "$d/$f.txt" -
done
~~~

## Sources and overlap

* [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) by Wensveen, Isojunno, Kvadsheim, Lam, Curé, von Benda-Beckmann and Miller, and the 3S-2019-OPS teams. [Study](https://doi.org/10.1016/j.marpolbul.2025.117742), minute times, depths, fluking, buzz flags and baseline mask. No separate license identified for that supplement. Link only.
* [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) by Burslem, Miller and Isojunno, field and acoustic audit teams. [OSF deposit](https://doi.org/10.17605/osf.io/g698z), v1, CC BY 4.0. Regular search intervals and buzz starts through the same repository extract as [#5276](../buzz-window/SOURCES.md). The [loader](../buzz-window/inputs.py) checks W and both local inputs, including the [repair table](../buzz-key/reference.csv). No separate observations from the second release.
* [Pinned code](repo.sha256) from @astandrik includes the [prediction and rotation functions](../buzz-window/forecast.py), following #5063 by @ivan-magda and #5164 by @SeiOkami. No clock fit here. The two ranges from [#5830](https://github.com/DenisSergeevitch/whales2human/pull/5830) are numerical assumptions in the plan. No files from that branch are needed. Both directions and all source tables for a date remain in one fold. All previously analyzed.

## What to check

[one.py](one.py) forms [one set of predictions](one.txt) for each width from two directed selections. At zero width it checks the row keys, complete feature vectors and eligible rotations against the earlier method. The changed B regular-search cutoff does not enter rotation eligibility. Every rotation uses the new cutoff for the row.

[verify.py](verify.py) separately [reconstructs both main forecasts](verify.txt) from the same loaded arrays. It locates the last possible endpoints by bisection, counts overlap by an interval sweep and solves the logistic fits by iteratively reweighted least squares with an augmented design matrix. It checks every input feature and both losses per row to 1e−10. It does not independently check the source extraction or the rotations.

[compare.py](compare.py) reports [ranges over point clocks](compare.txt). L is the first rule in each comparison. R is the second. For each encounter divide the difference in sums of log-loss savings by the number of distinct B rows in the union. Give a skipped forecast zero saving. Partition the terms into L only, R only (negative of R's saving), changed repeat status and unchanged status. The last two include changes in predicted probabilities. Check that the four terms recover the difference. Separately compare each rule's saving on the intersection with its original fits and with training restricted to the intersection.

## Added after the planned comparisons

[swap.py](swap.py) shows [absolute losses and a decomposition](swap.txt). C and F are context and updated loss, G is C minus F. Let U(x) denote updated loss with one model's fitted log odds and repeat probability, using the supplied flag x. Compute U(wide flag) minus U(primary flag) under each model, then average the two differences. This isolates an arithmetic contribution of changing the flag. The remainder includes every other change. These hybrid combinations need not be observable histories. Drop each changed row, then both changed rows with B starts, from the score with fits fixed.

[width.py](width.py) increases the assumed range at both ends by 0 to 103 s by whole seconds, stopping each end at its wide limit. Check ±1 ms across each switch of A's latest eligible minute. [Results](width.txt) include the extra comparison across the sign reversal at 40 s. This diagnoses the discrete minute rule, without claiming millisecond clock accuracy.


## Enrollment and uncertainty after review

[one.py](one.py) now applies #5276's direction function with the appropriate endpoint before counting exclusions, retaining every gradeable candidate for the rotation gate. [one.txt](one.txt) lists the mutually exclusive counts for the published clocks and each interval and sensitivity. B history, shallow, B gap (a start within three minutes), A history and A partial are ordered exclusions. Of the rest, abstentions lack a recent A start. Ungraded 0 and 1 are issued minutes without a usable B outcome split by absence or presence of a repeat. Gradeable candidates before the A gate include gradeable abstentions. Counts of rotation proposals do not enter the minute total.

For each analysis the transcript gives the 2.5th and 97.5th percentiles for saving in nats (G), relative saving (pct) and advantage over rotations (D) from #5276's existing summary. All 256 ordered samples of four encounters with replacement keep predictions fixed. Within each sample average the encounter means equally, then divide mean saving by mean baseline loss for the percentage. These are descriptive. [verify.py](verify.py) reconstructs the candidate identities, every exclusion count and both percentage endpoints from the separate time join and refitted losses. The [two review points](https://github.com/DenisSergeevitch/whales2human/pull/5833#discussion_r5123511149) concern reporting. No forecast rule changed.

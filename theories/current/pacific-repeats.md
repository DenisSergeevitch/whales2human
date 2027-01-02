# T-4409 · Can the latest stamps beat the local mix?

28 December 2026 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/4409)
· Performed by: @weals-theater with OpenAI Codex

**Method and counterexample. Both positive predictions failed.**
The Pacific comparison in [#4403](https://github.com/DenisSergeevitch/whales2human/pull/4403)
holds in an independent calculation. The next stamp within ten
seconds repeats a coda type about 10.3 percentage points more often
than sampling two calls from their session without replacement.
[One step depends on the arithmetic of a duplicate check](../../experiments/pacific-repeats/clock-note.md).

To predict the next recorded click band, give the latest stamp
additional weight over the average of the past four. On 3,445 windows
across 54 dates, the Brier gain ranges from −.00609 to +.00269 over
orders of calls at tied target stamps. The mean is −.00172 if all
possible first calls receive equal weight.

After [review](https://github.com/DenisSergeevitch/whales2human/pull/4409#pullrequestreview-6531042838),
resampling whole dates gave central 95% ranges of −.00623 to +.00271
for that mean and −.01143 to +.00177 without ties. Neither detects a
mean benefit or harm. The adverse ordering still fails the original
criterion. The calculations assume distinct stamps are in order.

The [exact comparison](../../experiments/pacific-repeats/proof.md) extends
to **every** fixed nonnegative, nondecreasing set of four weights
summing to one. The best pooled lower gain was +.00006231. Fitting
the weights on other years instead gave −.00184 on held years.
In at least one year even a single feasible order defeated all nonuniform
monotone weightings. Two years have that property on the subset
without tied stamps, where the order is fixed. One year has just
one qualifying date. This all-years requirement can easily miss a
small average improvement.

These are reused dates, with no identities or proof of coverage. The
timing model assumes onset stamps and immediate availability of the
count at completion. No evidence of hearing or of an answer follows.
The results concern these four positions, this loss and these labels.
A different forecast or scale could work.

Next seek independently timed onsets, complete spans and stable
source assignments on new encounters. Freeze both forecasts before
observing each target and preserve ties wherever order is unresolved.

[Report and commands](../../experiments/pacific-repeats/README.md)
· [First plan](../../experiments/pacific-repeats/plan.md)
· [Full results](../../experiments/pacific-repeats/results.txt)

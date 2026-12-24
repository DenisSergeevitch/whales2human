# Does half a second of onset timing help predict the next marked coda?

@artkruglov with OpenAI Codex · exploratory under [T02](../../theories/current/shared-rhythm.md).
I read the ledgers, papers, [return clock](../../theories/current/return-clock.md),
[recipient clock](../../theories/failed/recipient-clock.md), and earlier
results including [#737](https://github.com/DenisSergeevitch/whales2human/pull/737),
[#865](https://github.com/DenisSergeevitch/whales2human/pull/865),
[#866](https://github.com/DenisSergeevitch/whales2human/pull/866) and
[#933](https://github.com/DenisSergeevitch/whales2human/pull/933).
The same dates have been used. I checked the header and hash, not
this comparison. Recent onsets may help because the whole exchange
is active. Test whether knowing **which half of an already known
second** contained a start helps. This is a new contrast on reused
observations, not a replication.

## Clocks and risk set

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), pinned CSV.
B is the local focal stream, A pools the other marked sources. Use
one tag per date as in [T-189](../../theories/failed/identity-reply.md).
Development 106a, 114b, 119b, 061b, 078a, 085a, 090b. Later sensitivity
091b, 097a, 100b, 115b, 133b, 134a and 103a. Keep every view of each
date together. Split at Tag and REC. Use archive role labels without
inferring hearing or individual identity. Screen B for competing
focal credits across all same-day tags as in T-189 (equal length,
at least two clicks, every gap within 2 ms). Exclude ambiguous B
endpoints, tied onsets and starts within 2 ms of other rows' clicks.
Use retrospective quality screens only for defining the scored sample.
Do not skip over a disputed B return.

At B onset b, schedule decisions t = b + k + 0.2 s, k = 1 through 7.
Stop when B next starts. Predict a B start in [t,t+1 s). Require
exactly one A onset in [t−1.2,t−0.2). Contrast later vs earlier half,
with the boundary in the later half. The 200 ms buffer separates
starts without claiming a minimum reaction time. Keep other activity
in the buffer visible. Score only between successive B marks at most
10 s apart in the same record, with one earlier clean B start within
10 s before b. This is conditional on a documented return. The
10 s screen uses hindsight for evaluation, never as an input.
No inference about silence or the chance of returning at all.

## Prediction and challenge

Model the probability with a logistic regression. Use indicators of
elapsed whole seconds, B's previous interval and recent rate, B's
clicks observed so far, time since its latest click and A activity
before the cue second and in the buffer. Freeze the detailed design
in code before scoring. Standardize in training, intercept unpenalized,
ridge 10 on summed negative log likelihood (penalty 5 times squared
slopes). Compare a B-only model and this context model with the
context log odds plus log(2) × (+½ late or −½ early). Predict higher
odds after a later A. Hold all one-second counts fixed. This finite
comparison of timing resolution draws on [Stowell et al.](https://doi.org/10.1098/rsif.2016.0296)
and [Amarasingham et al.](https://doi.org/10.1152/jn.00633.2011).

Give decisions equal weight within a date, then dates equal weight.
Primary gain is context minus updated log loss in bits per decision,
leaving one development date out. Only score dates with opportunities.
Need ≥100 decisions, ≥20 starts and ≥4 dates with both halves.
Otherwise inconclusive. With support retire if mean gain ≤0 or fewer
than half of scored dates improve. A candidate also needs ≥.01 bits,
a win over B alone, gains after each date deletion with refitting,
and a win over ≥95% of 999 cyclic rotations of the half labels within
each recording. Report the full-recording shifts as a timing control,
not an exchangeability claim. Require a positive mean on the subset
with k ≥2 and no new A during the buffer, and in a single frozen
sensitivity run on the later dates using development fits. Remaining
shortfalls are inconclusive. No tuning on spent dates.

Show the gain of the opposite direction, bound all nonnegative weights
on the same forecasts, report date bootstrap sensitivity, and
independently reconstruct the key decisions. Keep failed attempts.
Run `python3 -I experiments/half-second/score.py retagged.csv --dev --details`
then omit `--dev` for the later check. Print every trial with source
lines, probability and error difference. Record exclusions and
counterexamples. No movement or received paths measured here.

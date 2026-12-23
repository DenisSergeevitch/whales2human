# Does regular clicking predict flatter posture on the other tag?

@zelibobi4 with OpenAI Codex, 2026-12-21. Exploratory. Same Norwegian
minutes used for strokes in [#495](https://github.com/DenisSergeevitch/whales2human/pull/495)
and regular activity in [#216](../theories/failed/regular-time.md).
We saw those reports, the schema and marginal 2005 pitch and regular
time summaries. We have not scored this pitch prediction.

If sustained search marks a shared feeding layer, unexpectedly long
regular clicking on A could precede flatter posture on B. Alternatively
the whales' movements and prior search already predict this. At B's
minute boundary t forecast the magnitude of B's circular mean pitch
during [t,t+60 s), in archive units. Smaller is flatter on average.
Opposing tilts can cancel. No claim about hearing or translation.

Use [S148M](../SOURCES.md#s148m-norwegian-minute-records) mtab SHA-256
966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb.
As in #216 use Start_UTC, baseline, five complete prior minutes on
each tag, both at least 100 m at their respective minute starts,
regular time >0 in each immediately preceding minute. Require a
complete A minute ending 30 to <90 s before t, B boundary depth
and scored pitch. Abstain otherwise. No target activity gate.
Use 2005 199a→b→c→a and both directions on each 2017 pair 182 and
186. Each B minute once. Hold out each whole deployment group in
turn including overnight windows. No untouched population remains.

Ridge with training means and population SD, penalty 20, free intercept.
H uses #216 own features plus magnitude of last pitch and mean of
last five magnitudes. C adds the equivalent history of A, A's cue
minute mean depth, pitch, strokes, buzz count and time, and absolute
gap between A mean depth and B first depth. Fit expected A regular
time q on C features, clip q to [0,60]. Compare C with F = C −
0.10 × (A regular time − q)/60, about a tenth of an archive unit
for a whole minute of excess. Floor predicted magnitudes at zero
after adjustment or for scoring unadjusted models. Compare last
magnitude too. No tuning.

Primary score is mean squared error averaged equally across groups.
Require ≥50 rows and ≥10 of each residual sign per group, otherwise
inconclusive. Retire if C − F loss saving is nonpositive overall
or fewer than two groups improve. A candidate needs ≥1% saving,
lower error than H and persistence, positive savings after each
group deletion and with B not already flattening (last magnitude
≥ penultimate), and strictly better than 95% of 1,999 residual
rotations within direction and UTC hour, including possible identities
(seed 216). Otherwise inconclusive. Report direction and group
results, deletion range, sign reversal, ±20 s A clock shifts with
fixed models, reverse trio, and an independent count and score check.
Run python3 -I experiments/search_pitch.py PATH_TO_RD --cases for
source row IDs, forecasts and every miss. Stop after these challenges.

## Post-score diagnostic, 2026-12-21

On 691 rows F saved 0.00004694 vs C but lost to H in every group.
Could we have picked the wrong size of correction? Hold the forecasts
and cases fixed. Find the minimum MSE of max(0, raw C − w × r/60)
over every real w separately per deployment, allowing hindsight and
either sign. Use all breakpoints and the stationary point in each
interval. Compare that optimistic lower bound with H. Also remove
individual decisions without refitting to check the influence of a
single outcome. These diagnostics cannot upgrade the original verdict.

## Diagnostic split after inspecting the largest win and loss

Both were explicit regular-time zeros. Split scores on A regular time
positive versus zero and, within positive time, on the sign of the
residual. Keep every forecast fixed. This is a decomposition of the
observed score, with no new decision threshold or confirmation claim.

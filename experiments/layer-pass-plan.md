# Will the approaching whale go past the other whale's earlier depth?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

B already moved toward a depth previously occupied by A. A feeding
buzz on A's tag may mark a useful search layer where B slows down.
Predict **less** chance that B ends at least 10 m on the far side
two minutes later. B's momentum, prior activity or a shared dive
phase might suffice. The endpoint fixes A's earlier depth. It does
not use A's future movement. This differs from returning toward
a layer in [#347](https://github.com/DenisSergeevitch/whales2human/pull/347),
remaining near it in [#481](https://github.com/DenisSergeevitch/whales2human/pull/481)
and speed convergence in [#617](https://github.com/DenisSergeevitch/whales2human/pull/617).

## Before scoring

Use Norway S148M, Isojunno et al., 2005 199a/b and 2017 182a/b
and 186a/b for training. Preselect just the first two tags of the
trio to give each B one A. Test on S160W, Wensveen et al., 2019
241a/b, 244a/245a, 255b/c and 259a/b. Exclude known double devices.
Use both directions, grouping each deployment intact. Follow
[#577](https://github.com/DenisSergeevitch/whales2human/pull/577)
for masks, identifiers and clocks. These deployments are extensively
reused. No forecasts for this question seen. Require SHA-256

- `S148M/Manuscript_mtab_etab.Rd` · `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`
- `S160W/Supplementary_data.Rdata` · `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`

Require contiguous 60 s grids in tenths of seconds, Baseline rows
in S148M with full minutes ending by 2017-07-01 22:18 UTC for
182 and 2017-07-06 04:12 UTC for 186. S160W uses fitBool_baseline.
At each B boundary t take A's last boundary s at or before t−60 s
and less than 120 s old. Use depth_first at the four boundaries
ending at t for B and s for A, plus the three preceding complete
minutes of known nBUZZ or BUZZ_pres flags (>0) on each. Require
all ten depth readings including B at +1 and +2 minutes valid
under the mask. No requirement of future buzz presence.

Let L be A's depth at s. Require both L and B's current depth
at least 30 m, B currently 10 to 150 m from L vertically and
having moved at least 10 m toward L during its last minute.
Orient all displacements positive toward L from B's current side.
The target is B at least 10 m past L at t+120 s. A nearer miss
remains a negative. Do not infer the exact crossing time.

## Frozen forecast

Baseline inputs are B depth, sign of L minus B depth, absolute
remaining distance, age t−s, last two oriented one-minute depth
changes on B and on A, the absolute difference between twice B's
last movement and remaining distance, B buzz flags oldest first and A's
two earlier flags. Add A's latest completed flag. Fit each model
on historical groups only, equal weight per deployment, then per
B and per window. Use training weighted means and population SDs,
dropping constants. Minimize weighted squared error with .01 times
squared standardized slopes and free intercept. Clip probabilities
to [0,1]. Compare Brier error using the same hierarchy on 2019.
Also score constant training prevalence and straight two-minute
projection of B's latest change with the same 10 m margin.

Require at least 50 training and 50 test windows and both flags
and both outcomes on three test deployments. Otherwise inconclusive.
Retire for nonnegative cue slope or nonpositive gain. Require ≥1%
relative improvement, beating both simple controls, positive gain
on 241 (proximity evidence per #401), positive after dropping any
test deployment and a rotation tail ≤.05 to advance. Otherwise
inconclusive. Report deployment scores, misses, largest help and
harm and a descriptive nonoverlap subset retaining each B's first
eligible boundary then waiting at least 120 s between decisions.

Rotate the added A flag within each ordered pair in t order with
the models fixed. NumPy default_rng(624), draw 9999 uniform offsets
0 to n−1 by sorted (deployment,B), roll forward, use add-one tail
for gains at least observed minus 1e−12. Check separately on the
same records. The flags are field annotations. Neither horizontal
separation, echo rejection nor receipt at B can be verified here.
Run `python3 -I experiments/layer_pass.py DIR` with rdata and NumPy.

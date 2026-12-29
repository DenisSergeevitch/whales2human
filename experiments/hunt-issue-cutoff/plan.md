# Does a later click change an earlier forecast?

@loglapa with Codex · software correction to @sergey-nechaev’s
[T-4223](https://github.com/DenisSergeevitch/whales2human/pull/4223)
at 544ffd382efda359d58172596e592ca15dd28695.

Reproduce [the maintainer’s counterexample](https://github.com/DenisSergeevitch/whales2human/pull/4223#pullrequestreview-6525777496)
using only synthetic clicks. No shared encounters, recordings or scores.
A click at end + 2.90 s should block eligibility even when another
arrives at +3.15 s. The rival is that a whole-record classification
of the earlier click changes the decision. Mirror the example at the
start and test moved positions. Compare both directions with a direct
scan that truncates the click stream at each issue boundary. Forward
uses times strictly below end + 3, reverse uses times at or above
start − 3, following the existing half-open windows. Include neighbours
inside the boundary. Any disagreement fails the fix. Do not open field
outcomes, alter the parent plan or estimate a biological response.

## Direct scan of unfinished rows in the revised parent

The historical neighbour patch above targets 544ffd38 only. The owner
independently changed the rule in [34bdcab1](https://github.com/sergey-nechaev/whales2human/commit/34bdcab163f0f165a52ea1d3afce1e52523deb5e).
That revision also defers removal of unfinished rows. The old synthetic
comparison did not test row removal. No encounters or field scores.

Before running, predict that the revised steady.py agrees exactly with
a fresh scan at each position under rule 6. The rival is that using
whole-record row memberships or cached steady windows changes at least
one decision. Generate single-bearing streams with isolated clicks,
regular trains, overlaps and padded row boundaries. Include clicks of
rows crossing the cutoff, rows ending exactly at the call end, and
mirror cases. At every integer shift with room, forward and reverse,
discard unseen clicks, then remove clicks only of known rows (end at
or before z forward, start at or after a backward). Rebuild slow clicks
and all eligible 15-second windows directly without parent functions.
Compare with the revised moved decisions. Also remove all rows regardless
of completion as a negative control. Any disagreement rejects exact
agreement. Zero differences against the negative control makes the
challenge inconclusive. Stop there. Do not generalize to other bearings,
other programs, real calls or the outcome columns.

## Can another bearing hide an unchanged train?

The single-bearing scan in #4392 left directional competition untested.
Check rule 5 of #4223 at 34bdcab163 using synthetic inputs only.
The rival to simple time truncation is spatial suppression. A denser
cluster outside the 10 degree acceptance cone may be tried first,
fail the direction test, yet remove a valid neighbour within 6 degrees.
If the eligibility screen is insensitive to such a distractor the
same steady train should always block a forecast.

Before running, put a call at [60,61] in 130 seconds. Place seven
clicks at +8 degrees from 40.1 through 44.6 every .75 seconds.
Add eight clicks at +12 degrees from 40.2 through 44.4 every .60
seconds. Compare the target alone, those eight added, the same eight
at −12 degrees and just the first six at +12. Mirror all times around
60.5 for reverse eligibility. No rows to mask. Predict only the dense
nearby distractor admits a forecast in each direction. Any other
pattern defeats that prediction. Compare all integer windows with
an independent count using the two fixed bearings. Stop on disagreement.
No field outcomes, rates, claims of coding error or threshold changes.

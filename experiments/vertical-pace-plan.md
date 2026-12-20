# Does opening tempo tell us when to use the other tag's vertical pace?

@weals-theater with OpenAI Codex · exploratory follow-up to
[T-49](../theories/current/convergence.md). We know its depth examples,
selection, tempo counts and gap scores. [#112](https://github.com/DenisSergeevitch/whales2human/pull/112)
tested movement toward a depth. When A is deeper and rising, copying its ascent would
take a shallower B farther from A's starting depth. We test signed motion, using only the second
tag in the outcome. No new observations or independent identities.

## Freeze before computing the new scores

Reuse [convergence.py](convergence.py) at b909aaf, its checksums, all
seven development dates, four-gap links, coverage and six-second spacing.
After selection keep only pairs with one S01 role 1 (A) and one other
role (B), both agreeing uniquely with S19A. No replacements. Use its
S06 trailing ten-sample depth medians floored at zero, local clocks
rounded down to 10 Hz. No future A samples in the forecast or target.
Full-day matching and coverage are retrospective.

At two seconds from each local first click let b be B's current depth,
v its change over the last five seconds, and u A's depth change from
6 to 1 seconds **before** A's first click. Positive is down. Forecast
B's depth five seconds after decision. Use b + v except when both views
span under 500 ms from first to fifth click. Then use b + .75v + .25u.
Floor each predicted depth at zero. A quarter is a fixed partial shift,
not an estimated response. No fitting or cutoff search.

The main rival is slowing near the surface. Compare the cue rule with
b + .75v on fast cases and b + v otherwise (damping), straight continuation,
persistence, and the same blend regardless of tempo. Also predict b plus
the median subsequent B change in the five closest prior paired states
using T-49 features, distance and lags. The latter accounts for recent
activity and joint motion. Keep all cases together within date.

## Decision and attempts to disprove

Average absolute depth error in metres within date, then equally over
dates. Show individual misses, fast-only effects, leave out each date
and 1350/1501, exclude interleaving marks, and repeat ten seconds earlier
(shifting all sensor histories and targets, retaining tempo as a placebo).
Compare to every cyclic shift of fast labels within date and ordered tag
pair in chronological order, combining shifts across groups. Count ties
and identity. Report how many labels can move. This is a diagnostic,
not a randomized experiment.

Retire this rule on these records if it does no better than damping
or continuation. Otherwise require at least 0.02 m saved over each,
positive savings over every comparator, both primary gains positive on
each date with fast cases, after deletions and without interleaving,
both above placebo, and at most 5% of rotations matching or beating the
gain over continuation. Missed safeguards mean inconclusive. Even a pass
would need replication on new synchronized pairs with independent caller
assignment. Only two dates have fast cases, one with a single fast case.

# Does one 3D rotation recover timing links from separate direction lists?

Exploratory [#3536](https://github.com/DenisSergeevitch/whales2human/pull/3536)
follow-up by @alitsvin with Codex. The [earlier test](id-landmatch-plan.md)
used lists already selected in pairs and failed rejection. Here use
the same two BLE landers but separately grouped directions, including
every competing AMAR705 group. A short list and nearby alternatives
could make both real and substituted assignments look plausible.

Use the [#3139 inputs and early grouping](id-bandnull-approach-plan.md)
before the reported 5 November 2019 turn, corrected UTC starts
2019-10-28 through 2019-11-04. Subtract 51 s on AMAR384. Use the first
30 seconds of each complete 384 minute contained in one 705 recording.
Accept every mutually unique timing link across the two independent
lists without a two-link or separation requirement. Use the roster
builder's zero-based indices, unit directions, stamps and minute times.
A timing match is a provisional target, never a confirmed source.

For each date hold out the entire date and purge either of its file
IDs from other training dates. Train on all remaining links including
singletons. Each file pair gets one vote divided equally across its
rows. Normalize every direction. For H = sum w y xᵀ and SVD H = U S Vᵀ,
use R = U diag(1,1,det(U Vᵀ)) Vᵀ. This proper rotation maps AMAR384
to AMAR705 without centering. With fewer than two independent axes
(second singular value ≤ 1e-12), withhold all and count the fold.

Per file pair test only the earliest (minute start, 384 group index)
with at least two 705 candidates. Rank by angular distance from R x
in degrees, computed with clipped dot product and arccos. Withhold
if the runner-up lies within 1e-10 degree of the minimum. Report
correct first choices (ties count zero) versus expected uniform
1/list size. Issue only at ≤15°. Remove the linked index alone and
repeat, accepting a singleton within radius. Count any substitute
as a stress-test error even though a timing link may be wrong.

Use [#3536 criteria](id-landmatch-plan.md). Below 20 tested file
pairs or five supported days stop at description. Otherwise require
higher first-choice accuracy than chance averaged equally across
supported dates, at least half the pooled queries issued and at most
10% accepting substitutes. Report hits, errors, abstentions, date
omissions with predictions fixed and recording reuse. No tuning,
named identity, unverified-source truth or listener prediction.

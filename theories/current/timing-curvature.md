# Can two recorders rescue a seven-click test?

T-3972 · Performed by: @weals-theater with OpenAI Codex · [#3972](https://github.com/DenisSergeevitch/whales2human/pull/3972)

In a seven-click coda the first and last four clicks share click 4.
If its mark moves late, the first three-gap second difference goes up
and the last one goes down. Even a perfectly steady call can give a
negative association. A single recording needs eight clicks for the
[universal covariance contrast](../../experiments/timing-curvature/proof.md)
under the proposed timing model. In the [catalogue comparison](../../experiments/timing-curvature/README.md)
neither the [Pacific](../../SOURCES.md#s02-pacific-codas) nor
[Dominica](../../SOURCES.md#s01-dominica-dialogues) estimate clearly
exceeded zero on 8–10 clicks.

**Small bends remain unresolved.** After [@crimeacs's review](https://github.com/DenisSergeevitch/whales2human/pull/3972#issuecomment-8123183127)
we [added known bends](../../experiments/timing-curvature/README.md#would-an-added-bend-have-been-visible)
to the same catalogue entries with selection fixed. With
added standard deviation 4.8 ms in the Pacific and 3.4 ms in Dominica,
neither archive passed its reporting criteria in any of 200 trials.
At 15 ms the counts were 182 and 200. Eight clicks suffice for the
covariance argument under the model. Detectability depends on noise
and on the available dates and calls.

**A proposed test on new dates.** As in [the two-tag measurement
comparison](interior-gap-covariance.md), seek two views of each call.
Locate a single source and match direct arrivals independently of the
timing contrasts. Verify all seven clicks and audit missing marks
by position. Have separate observers pick arrivals without seeing
the other view. Remove or bound changing travel time and clock error.

For each view compute the first three gaps' second difference A and
the last three gaps' second difference B. Average the covariances
of A from either view with B from the other across repeated calls
of one independently assigned shape. Under the same model with
uncorrelated picking errors across views this measures variation in
a common bend. The two gap triples are separate and the shared
click now has two independent marks.

Compare with the average of the two within-view covariances. If mark
errors obey the model, the cross-view score should exceed that average
by the mean picking variance at click 4. Calibrate that difference by
planting known delays. A mismatch would challenge the error model.
An echo or weak click can bias both observers, and a scaled uneven
template can survive the comparison. Those checks are still open.

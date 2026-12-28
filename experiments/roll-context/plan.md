# Can the roll comparison isolate one incoming coda?

26 December 2026, @TeaOwl with Codex. Exploratory audit of
[T-2251](../../theories/current/date-weights.md). I saw the published
[recheck](../recheck-belly-projection/README.md) (#2997), including
the unusually influential single control on 31 March. It excludes
other marks during each coda but measures movement over longer
intervals. A sequence, possibly including the wearer's own calls,
could account for the contrast. Test whether even the annotated
timeline permits a comparison apart from neighboring sounds.

## What could this study detect?

This is an exact support audit of the 118 previously scored marks.
No interpretation of absent response or claim on a new date. The
five dates with no support in #2997 cannot gain any by deletion.
Use just the six supported tags sw106a, sw061b, sw078a, sw085a,
sw090b, sw100b. Reproduce counts and both roll contrasts to 0.0001
before interpreting anything. Retain the published exclusions, inputs
[S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S06](../../SOURCES.md#s06-depth-and-posture), same roles within
recorder and bout, equal date weighting and min-class stratum weights.
No fitting. A local nonfocal role >=2 supplies a named five-click
coda. The recorder wearer is the putative recipient. At the last click
the 1+1+3 label is a retrospective cue proxy. Its predicted five-second
roll contribution toward belly down exceeds that after other types.
Subtract the preceding change as in #2997.

Count every other timed coda on that recorder, regardless of attribution
or type, whose closed interval intersects the span from first sample
of the far prior window to just before the end (exclusive) of the
post window. Use #2997 duration fallback. Exclude those rows, rebuild
both arms and compare supported dates, bouts, strata and marks to the
original. Require at least four dates retaining both arms in a stratum
as in the parent's date gate. Below four reject feasibility on this
panel. With support report effect and leave-one-date range, keeping
the direction unresolved unless post minus prior reaches +0.012 and
all omissions stay positive. Even success remains descriptive because
later calls could themselves be responses.

As checks exclude only prior neighbors (through first click), only
later ones (from last click) or only wearer marks throughout. Report
the largest group's influence and identify the 31 March comparator
and competing lines. No inference of silence. Independently enumerate
neighbors and recompute contrasts. Run python -I experiments/roll-context/audit.py S19A.csv S06.

## Coverage bound after scoring

The full span left three unpaired rows, and the prior side alone
also left no comparison. Preserve these outcomes. For design only,
compute the supremum of the interval clear of other recorded codas
that could preserve both arms on four dates. Use prior-only and
symmetric lengths measured from the first and last clicks respectively.
For each row use the closest edge of any other interval on the
recorder. An open end of the list gives infinite annotation clearance,
not verified coverage. Take the maximum per arm, minimum across arms,
maximum across strata per date, fourth greatest across dates. Check
by enumerating pairs. Do not rescore movement at these lengths.

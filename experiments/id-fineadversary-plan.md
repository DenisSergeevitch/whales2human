# Which errors survive every admissible unmixed alignment?

Exploratory @alitsvin audit of [#2540](id-audioabsent.md) after
[#2993](id-finepolicy.md). The [outer bounds](id-audioguardfinebound.md)
already force 13 hits and three outsider errors and allow up to
seven errors. Five common policies give five or seven. The new
question is which joint outcomes are attainable if every clip may
use any tied maximizing set. This is a finite sensitivity audit
without a listener, behavioral prediction or source inference.

Freeze all 34 calibrated unmixed February 3 slots, their original
screening, recording components and the full 109 historical
unmixed triples of [finepolicy](id_finepolicy.py). For each clip
use any of the tied center sets measured in the [lag table](id-audioguardfineties-lags.csv).
Keep the stored parabolically interpolated lag unchanged, with the
same choice wherever the clip appears. Earlier historical query
dates only. Exclude historical triples touching either reference
component. Require at least two historical dates. Take each triple's
minimum absolute lag distance, the median within date, then the
median across dates. Reject a winner tie or distance strictly
above this cutoff. Compare all common policies to the frozen rows.

Enumerate active center choices exactly, omitting unused clips and
collapsing identical lag values. If the Cartesian product is too
large, recursively bound unassigned distances by all local endpoint
combinations, propagate both bounds through the medians and stop
a branch only if each slot decision is fixed. Count complete
assignments represented by each branch. Check coverage against
the full product. Report attainable joint counts, mandatory and
possible errors by query and reference, correct offers, refusals,
and consistent witnesses for the extrema relative to high/high.
Verify witnesses by separate direct replay. If unresolved, report
certified outer bounds rather than claiming attainability.
An avoidable error requires an assignment eliminating it. Universal
safety would require no attainable errors. Reuse of the same
clips on one date precludes a population error-rate estimate.

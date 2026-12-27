# Can external peaks corroborate a proposed 1+6 split?

[#2165](https://github.com/DenisSergeevitch/whales2human/pull/2165)
extended two known pairs using supplied future marks. [#2190](https://github.com/DenisSergeevitch/whales2human/pull/2190)
replaced one mark or withheld all singletons. Here test a fixed
waveform-only check in both flanks of an existing proposal. No
individual IDs or source claims.

## Evidence known before waveform scoring

[Support plan d08c2c085](id-outsidemark-audit-plan.md) · [Counts](id-outsidemark-support.txt).
Every one of 29 Remote and 14 S04 true 1+6 cases has another
isolated mark of the same minor worksheet row outside the window
within 600 ms. All 11 and 12 correctly issued examples do too.
The original selection favors early windows. In 22 of 23 issued cases
the row continues after the window. Fourteen issued singletons are
endpoints versus none of the 34 and 40 issued fourth-position
replacement challenges. Only eight and ten challenges have any other
isolated mark nearby. This confounds a positive result with simple
activity. The 45 Remote and 52 S04 issued contexts are disjoint
within files. File and deployment effects remain.

## Frozen rule and controls

For each issued case use its proposed singleton and six other cuts
from #2190 on channel one. Search both 600 ms flanks, excluding
positions within 10 ms inclusive of the original endpoints. Apply
a fourth-order forward/backward Butterworth 3–20 kHz bandpass to
the continuous interval with 20 ms padding. Keep seven strongest
absolute local maxima per side greedily separated by >10 ms, earlier
ties. Require full seven per side or withhold. No worksheet timing,
position of singleton, side preference, or candidate activity label
used to choose peaks. No clipping gate on new peaks. Report clipping.

Use the #2166 unit spectrum on raw 10 ms cuts from −2 ms. A peak
confirms if its Euclidean distance to the singleton is strictly below
its minimum distance to any of the other six, and at most the median
of the six leave-one-out nearest-neighbor distances within those six.
Require at least one confirming peak. Use identical checks on scalar
log RMS and a non-specific activity control accepting if any candidate
is within that median radius of any input cut. Compare also to the
same spectrum rule without the radius. No fitted cutoff.

Report retained correct proposals out of the original correctly issued
and all true 1+6, challenge calls per original issued and all supported
substitutions. Separately count confirmations within 2 ms of another
isolated mark of the true singleton's row. Require this witness for a
verified recovery, not for the algorithm. Report both-active-flank
opportunity via a separate restriction to cases with any isolated
neighbor in either flank, plus internally placed singleton cases,
files, date or undated blocks and omissions. Small strata descriptive.
Require >=50% verified recovery among originally correct proposals
and <=10% acceptance on issued substitutions on each panel. Require
strictly more verified recoveries than level with no more substitution
calls. Report a miss if either panel fails. Replacement peaks have
unknown provenance. These tests cannot validate physical caller count.

# Can the model order two names on the same waveform?

@alitsvin with Codex. Exploratory reuse of [#1399](id-pulse.md),
[#1414](id-pair.md) and [#1430](id-refine.md). The earlier adult
comparison held out dates but did not require simultaneous codas.
The synthetic mixtures in [#1484](https://github.com/DenisSergeevitch/whales2human/pull/1484)
removed shared sound. Here use it as the matching criterion.

## Support seen before scoring

On all 231 labelled clips from #1399 find candidate pairs with a
nonconstant exact 1102-sample block aligned on one clip's grid. Require
a unique offset and exact equality over the entire intersection of
at least 2205 samples. Of 68 links, 60 have different labels. In 40
the two closed spans of matched anchors intersect for positive time,
26 also share catalogue type. Do not require the six-date test mask.
Hold each whole date out. Include a pair only if both names occur
in training and both tracks have at least four anchors after deleting
from each all anchors within 441 samples inclusive of any opposite
anchor on the common clock. One anchor could otherwise contribute the
same pulse to both inputs. Use only same-type intersecting calls.
Forbid reuse by taking eligible pairs in ascending clip-number order
greedily. Record losses. These are selected crops with assigned clicks,
not independent source labels. Labels themselves use acoustic evidence.

## Frozen comparison

Give the algorithm the unordered pair of true names. Fit #1399 on
all other dates with the original features intact. For each of timing,
timing plus 2–5 ms profile, and timing plus the earlier profile, compare
the sum of the two assigned one-vs-rest decision scores with the sum
after exchanging the names. Half credit within 1e-10. Keep #1399 timing
fixed. Recompute the two held profiles only from surviving anchors.
Also report unconstrained original model top-one joint hits on these
same inputs. Compare a single integer delay by minimizing the sum of
absolute deviations from each label's training median, with half
credit on ties. Use the same clean anchors.

Primary score averages ordering credit equally over dates. Require
at least 12 pairs across at least four dates. Otherwise inconclusive.
Require at least 75% for timing plus profile and a gain over timing
of more than five percentage points, positive after each date score
omission. Otherwise retire. Report adult 5560/5561 separately and
show all dates and pairs. Repeat without deleting close anchors as a
sensitivity check with eligibility rebuilt. This is an oracle two-name
ordering task. It cannot establish recognition of unknown callers.

# Does a peak filter transfer to an unseen receiving station?

#1615 recovered 31/64 with a dense repeated-lag search but missed
90% precision. Test whether a classifier trained solely on SAV can
filter those picks on BLE. #1480 learned a filter on different tag
data. #1435 started from supplied times. No scores under this new
rule have been seen. The 64 forward cases and the clock-screen
subset have been studied extensively. Also test the opposite receiving
direction without fitting on either recorder.

Fit on all 13 SAV evaluation files in #1570 including days with no
qualifying queries. Channel 2 initial peaks by #1615. Positive if
within 1 ms of any four-channel SW mark. Give classes equal total
weight and mean example weight one. Standardize on training only
and fit logistic regression with half squared slope penalty. Use
peak level above local median envelope (two-second block), bandpass
RMS relative to peak at ±4 ms, energy fractions inside ±0.5 and ±2
ms relative to ±4 ms, log RMS contrast to adjacent [-20,-5) and
[5,20) ms cuts together, plus 12 centered log spectral bands as
in #1435. Avoid recording boundaries by edge padding for the
background cuts. Compare identical fit with relative level alone.

Keep the #1615 dense two-interval channel 2 search unchanged.
Filter picks after lag estimation at fitted probability >=0.5.
Keep at least four survivors. Evaluate the original 64, then the
eight screen queries separately. For the reverse test exchange
recorder roles in #1612 with the same corrected clock and windows.
Rebuild all early links using AMAR705 as anchor and use only the 14
transfer pairs. Remove collisions and apply identical late support.
Score AMAR384 channel 2. Report both directions without pooling.
Reverse uses the same recording pairs, not independent animals.

Predeclare >=30 queries across >=3 dates per direction, >=90% mark
precision, >=40% recovered, <=5% shifted issues and >20 points over
interval reversal. Require more correct picks than level alone or
higher precision with at least as many recovered queries. Require
more recoveries than reversal after omitting every date. Report
losses vs no filtering, raw counts by date and unique-pair results.
SW membership shares detection hardware with the inputs and is a
proxy for annotation quality. A selection does not verify a whale.

## Score ranking after the threshold result

Use the identical unfiltered late picks for each query. Freeze each
query's budget to the smaller retained count under the two original
cutoffs, after the four-pick minimum. Rank those raw picks within
that same query independently by each model's logit. Break ties
by earlier time. No query labels or reference count enter the
budget. Compare correct marks, discordant hits and recovered queries.
Also report per-date outcomes and the fraction of correct-vs-incorrect
raw pick comparisons won within each mixed query (half on ties,
equal queries). Separate direction and clock screen. This diagnoses
ordering versus rejection, not an independent fitted model.

## Source-conditioned ranking after both failures

Keep every raw dense two-interval issue in each direction without
relaxing any timing threshold. Construct a spectral prototype from
the median of earlier receiver peaks matched by the same dense
two-interval algorithm. Do not query receiving track labels or the
earlier reference lag. Rank late picks by negative Euclidean distance
to this 12-band shape. Compare the same ordering by absolute deviation
from early median relative level, and the two frozen SAV logits.
Use only extracted channel 2 data. Also compare absolute timing residual
around the median late lag as a non-acoustic comparator.

Primary descriptive measure is mean within-query AUC on mixed raw
queries. Require >=20 mixed queries per direction, >=0.65 AUC and
>0.05 gain over each acoustic comparator in each direction. Require
positive gain over full SAV after omitting each date. As a secondary
measure keep the best 75% of each query's raw picks rounded down
with a minimum of four. Report precision and recovery at this fixed
budget (ties by earlier peak). Compare to timing and the original
threshold results without calling the ranking a threshold replication.
For a mismatched template control use the next issued query in
chronological order on the same date, cycling through all such queries.
This may include repeated sources. Report days, first occurrences
and separate clock-screen cases. This is post-score.

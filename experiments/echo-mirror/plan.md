# Does the echo forecast gain point forward in time?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Prior information and question

A selected call marks a turn toward increasing surface echo delay
in [#4386](https://github.com/DenisSergeevitch/whales2human/pull/4386)
by @Tenischev. I have seen its scores, including the comparison to
other moments, and [#4387](https://github.com/DenisSergeevitch/whales2human/pull/4387)
by @alitsvin, including the 5.20% mean squared error reduction and
the failed lower date limit. No outcomes are reserved. I read the
plans and summaries, not either regression program. Before scoring
I checked hashes, row counts, date encoding, known faults and holes.

Independently reproduce those table results and ask a new question.
A common ascent, rest and descent can make a selected call useful for
**reconstructing the past** as well as predicting the future. If the
gain points forward, an identical predictor on the time reflection
should gain less. This is a challenge to one statistic of a phase
marker. Time asymmetry can also come from the dive cycle, anchoring
or observation. A failure will leave causal effects unresolved.

Use the same [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
Gulf encounters as #4386 and #4387. One bottom recorder, one selected
call versus earlier controls, no identified caller or recipient.
A piece is a fitted minute of echo delay. Time zero is the selected
call midpoint. The outcome is net echo direction 6 to 18 minutes later.
No attribution to a diver. Swimming nearer, moving surfaces, echoes,
source turnover and a dive already underway all remain possible.
See [T01](../../theories/current/dive-intention.md) and
[#4010](https://github.com/DenisSergeevitch/whales2human/pull/4010).
This is a retrospective audit. The cleanest call and echo processing
can depend on later sound. No live or independent listener test.

## Data and replay

Take the encounters, moments and pieces CSVs in both known and new
at [@Tenischev's revision](https://github.com/Tenischev/whales2human/tree/8e0bf6ecb325671a5c2a99b9efc2ce16ecfa004b/experiments/group-turns).
Check the [six hashes](https://github.com/alitsvin/whales2human/blob/9da9740f15fd3b2090e1d6e1416e5451dbb0d892/experiments/gulf-phase/inputs.sha256).
BOEM, Cornell and Woods Hole Oceanographic Institution via
[NOAA](https://doi.org/10.25921/5zsb-7z22), 2023. Only derived
tables, no rerun of search, audio, grouping or labeling. Require
no holes, 280 click bins, and no S9 interval reaching 2 April 2020
([fault #2700](https://github.com/DenisSergeevitch/whales2human/pull/2700)).
Use the call midpoint clock in Unix seconds, UTC, not the file date.
Bind the whole encounter. For both regressions fit only on known.
Exclude a new encounter if any date touched from −4080 to +4320 s
inclusive appears in any such interval from known. Group remaining
encounters by UTC midpoint date. Report deletion of each test date
and deployment as ranges, including the largest. No independent
replication is claimed for any recordings.

Recompute [#4386 rules 4 and 5](https://github.com/Tenischev/whales2human/blob/0211a3a4839a1d5dd1bd859148c96f50f91bc90d/experiments/group-turns/plan.md)
for all new encounters before date filtering. Compare selected
to the mean of other whole moments per encounter then average
encounters, at least five whole controls and whole call required.
Use every 180 s offset from −2880 to −900 and 900 to 3240 inclusive,
plus zero. Count piece centers in (360,1080] seconds after the
moment. Net = (sinking minus rising)/(number of pieces plus 3).
Sinking means slope at least +0.3 ms/s and rising at most −0.3.
Check against the supplied counts, without changing any assignment.

For the [#4387 replay](https://github.com/alitsvin/whales2human/blob/ec8c1a211c2957b4b1ed659a2892326105c1b31e/experiments/gulf-phase/plan.md)
use the supplied net column. Require past_whole for zero and retain
all past_whole controls from −30, −27, −24, −21 and −18 minutes,
at least three. Train with each encounter equally weighted and
test with equal date weights, then equal encounters within date.
Half the weight goes to zero, half divided equally among its controls.
The indicator is one only at zero. Also move it to the earliest test
control, keeping predictions otherwise fixed. Require at least 30
training and 30 test encounters, 20 test dates and 80% of test calls
within both training call ranges for elapsed time and click decline.

History at time t consists of six successive 360 s bins from t−2190
to t−30 s. Include centers at right endpoints only. Each bin supplies
rising and sinking counts each divided by its piece count plus 3,
log(1 + piece count), log(1 + click count). Sum twelve 30 s
click bins from each left edge, first archive bin starts at −4080 s.
Add minutes back to last rising center in that history (36.5 absent),
the penultimate minus last log click counts, and their product.
Compare 27 features with the same plus the indicator. Standardize
each column with weighted train population mean and deviation,
constant columns to zero. Minimize weighted mean squared error
plus 0.1 times sum of squared slopes, free intercept.
Compare to published date losses within 0.000002 and 5.20% within
0.02 percentage points. Repeat the date percentile interval for
the reduction in MSE, NumPy default_rng(4386), 10000 samples
of sorted dates with replacement, linear percentiles 2.5 and 97.5.
Keep discrepancies. Record a correction before a rerun.

## New paired direction test

Use the filtered training and test encounters with all five moments
0, −21, −24, −27 and −30 minutes in each orientation and full
coverage. Drop the −18 minute control because its target reaches
the anchor. Reflect a recording by negating all piece centers and
slopes about zero, reversing click bins with first edge −4320 s,
and using the same oriented moments. Roles of ascent and descent
exchange. For **both** orientations rebuild net from pieces. Use
strictly interior target centers (360,1080) and interior history
centers (t−2190,t−30), omitting the end points to keep their
one-minute support clear of the cue at every tested orientation.
Internal history boundaries go to the earlier bin in oriented time.
Click bins and all other features as above. The comparator and
challenger are each trained **once**, on both orientations pooled
with equal weights. They have no orientation feature. Each training
encounter keeps unit relative weight. Report coverage with the
same gates as the replay using the pooled training call ranges and
requiring both orientations in range per encounter.

For each test date compute the two MSE reductions G+ and G− with
the same weighting in each orientation as above. Primary statistic
is the mean of G+ minus G−. Also give both reductions separately,
call-only and control-only errors, and raw net contrasts. Predict a
forward reduction at least 2% of forward baseline loss and a strictly
positive lower paired date limit for G+ minus G− (same resampling,
seed 6041). Require a strictly positive difference on deletion of any
one test date and of any one deployment. Recompute date weights
after deletion. If coverage fails report the comparison as unsupported.
If any score condition fails retire the directional prediction.
These are sensitivity criteria on reused encounters, with sampling
uncertainty conditional on the fitted rules. Symmetry of an entire
animal or recording process is not assumed.

Verify the key loss calculation independently with a separate
implementation. Verify that reflecting the test encounters exchanges
the gains and leaves training unchanged. No source rows, site-specific
results, animal identities, times or sound in the public output.

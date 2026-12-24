# Challenge the stability veto on natural absences

After seeing four masked false acceptances and 106 known hits with
the stability veto, keep all thresholds. Repeat #1544 earlier-only
and 2007 controls with the same original versus stable decision.
Require at most one false acceptance on each missing set (12 and 13),
90% known precision and 25% known correct coverage on the chronological
replay. Count each 2007 channel separately. The labels and baseline
outcomes were inspected previously. Do not select among slopes.

## After seeing the daily counts

Feb 18 provided 27/28 chronological veto hits. Report omissions of
each scored day with predictions fixed. Separately refit the Feb 18
test without each earlier training day, preserving all queries.
Count any loss of gallery support explicitly. Show results by true
label. Repeat after excluding training clips sharing exact waveform
blocks with another training clip, and tabulate overlap among test
clips separately. This diagnoses dependence, not new replication.

## Separating enrollment from training

After removing Jan 26 left only one Feb 18 hit, cross the training
and gallery choices independently with full, excluding Jan 26,
excluding only 5703 on Jan 26, and excluding other Jan 26 labels.
Use the same stability decision and all Feb 18 queries. Report
number of training dates containing 5703, hits, errors and abstentions.
At full training and gallery also weight reference clips equally
instead of weighting dates equally. This post hoc diagnostic
distinguishes model dependence from a single gallery vote.

## Influence of each training clip

After clip 161 alone reduced 27 hits to two on removing it from
training with enrollment fixed, repeat the same exclusion for every
one of the 202 training clips. Keep the 28 Feb 18 queries and all
202 original gallery clips. Report the full empirical distribution
and count exclusions at least as damaging. Report labels losing
their only cross-date positive support. No independent significance
claim and no selection of a better training set.

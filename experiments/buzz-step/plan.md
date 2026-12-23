# Will B go deeper by its next feeding buzz minute?

@Oyshoboy with Codex. Exploratory T01 extension. Read published results and
T-179 code, no new outcomes. Same [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
deployments as prior work. Unlike #326 (first feeding depth), #481 (stay),
#442 (depth weighting), #498 (including starts and ascent) and #518 (speed),
predict direction between successive marked minutes inside B's dive.

Use T-179 load with 2019 baseline mask, both directions of 241a/b,
244a/245a, 255b/c and 259a/b. Exclude duplicate devices 248/250.
No fitting. Hold all four deployments for one descriptive evaluation,
keeping nights and directions together. Treat a continuous run of baseline
samples at least 30 m deep as a dive segment. Require complete depth and
buzz history over B's last five minutes through t, the end of a marked
minute. Depth proxy is first depth at the following boundary. Predict
whether B's next marked minute ends deeper than t within ten minutes.
Stop at missing flag, missing depth, mask exit or segment end. Count
timeouts and ties separately. Conditional direction only.

Use the latest five consecutive A minutes ending at least 60 s before t
(same coverage and depth rules). Require at least one A mark. Use minute
start depths. No arrival assumption. The rival is shared layer and
momentum. Define s(x)=tanh(x/50 m), positive down. B log odds =
s(last minute change) + 0.5 s(five minute change) + 0.5 s(change
since previous marked endpoint in those five minutes, zero if absent).
Environment adds 0.5 s(mean A depth minus B depth at t).
Cue adds another 0.5 times [s(latest marked A depth minus B depth)
minus s(mean A depth minus B depth)]. Thus a deeper feeding layer
shifts odds downwards in the water relative to ordinary depth.
Control replaces the latest marked index by two slots later modulo
five in that same window. This is a decoy depth, preserving exposure,
not a timing null for buzz occurrence.

Print each case, truth, probabilities and mistakes (>=.5 predicts deeper).
Mean Brier loss within deployment then across deployments. Require
>=10 scored transitions across >=2 B segments per deployment, both
outcomes per deployment, else inconclusive. Candidate requires >=.005
gain over both baselines overall, beating environment on >=3 groups,
positive leave-one-group-out gains over environment, beating decoy
overall and positive gain over environment when B's last minute
movement opposes the cue adjustment (pooled, >=10 such cases or
inconclusive for that guard). Retire on supported failure. Report
deletion range and repeat with equal segment weight within group.
Independently reconstruct eligible transitions from source.
Run python -I experiments/buzz-step/score.py DATA_DIR with S160W
at the T-179 digest, rdata 1.1.0 and --rows for misses.

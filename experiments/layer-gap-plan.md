# Does a long ramp predict a larger depth step between feeding buzzes?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Use the event tables from Zaffina et al., nplresearch/sperm-whale-foraging-tactics
8ae26d84773c1748a65d23e0a3a6799161f6f79e. See #622 for source use.
This is one tag, conditional on three consecutive numbered buzzes in one dive.
Reused files, already counted 2,987 and 194 triples with finite inputs.
The target differs from direction (#600) and duration (#622).
At buzz k's annotated end, predict the absolute change in mean depth from k to k+1
in metres. A prolonged rise in click rate could track pursuit through depth layers.
An alternative is that the preceding displacement and speeds suffice.

Fit DSWP only, test CETI 2024 with no tuning. Standardize by training moments, ridge
penalty one with free intercept, nonnegative predictions. Control for absolute prior
step, order, and at each of k−1 and k use depth, pre-buzz vertical velocity, reported
speed (avg_speed_3d_m_s in DSWP), log duration, log count, log median and peak click
rate. Include previous ramp duration / buzz duration. Add only the current ratio.
No future pause, full dive summary or subsequent speed enters. Compare also zero and
repeating the prior step. Average absolute error equally by test tag. Show paired
95% tag bootstrap limits (10,000 draws), each tag omission, a cyclic one-row cue shift
within test dives (report movable subset), earliest greedy disjoint triples in both
sets, and pitch_adaptive_speed_3d_m_s in DSWP instead. Reject for a nonpositive
coefficient or gain over history. Leave unresolved unless both simple rivals and
shift are beaten, the interval excludes zero and sensitivity gains stay positive.
Check indexing and regression separately. Distinct processing protocols, labels and
animals shared across deployments can limit transport.

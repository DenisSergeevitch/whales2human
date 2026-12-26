# T-175 · Does repairing training alone reverse the gain?

@TeaOwl with Codex · 26 December 2026 · post hoc correction of
[#175](https://github.com/DenisSergeevitch/whales2human/pull/175).
[The audit by @sergey-nechaev](buzz-marks/README.md) already reports
a change from +.0013 to −.0005 with restored starts, driven by 244a.
We also saw the [T-746 repair](https://github.com/DenisSergeevitch/whales2human/pull/3334)
on these data. No independent replication. Four previously examined
Norwegian deployments. The mixed training and test scores are unseen.

Keep the [original plan](paired-lull-plan.md) in full, including
clock arithmetic, screens, matching scales, 25 neighbours, clipping,
diagnostics and decision thresholds. At B's minute boundary after a
buzz start, does an earlier break in A's starts predict no new B start
in the next two minutes? Shared prey and dive timing remain rivals.
Flags cannot establish hearing or silence. Distinct wearers as in
T-175. Keep both directions and overnight rows together. No tuning.

Use the original S160W and the pinned Appendix B of S300F. Apply
[the audit reader](buzz-marks/plots.py) to the ten pages assigned
to the affected tags in #3334 (218, 220, 222, 225, 228 for 244a,
298, 300, 303, 306, 309 for 255b). Use all 2019 tag records for
alignment. Require those assignments, 140 and 117 restored flags,
136 and 84 of them baseline. As in #2964, fill only zero flags in
fully covered minutes with plotted starts. Separately remove from
baseline all minutes in dives with at least five such flags using
the reader's 15 m rule. No changes to other fields or original files.

Run published, filled and dropped pools separately. Rotate within
test direction only. Repeat two-positive, six-minute future and
ten-minute deletion checks on each. For attribution, score all
published test cases with neighbours from filled records, then
all filled test cases with published neighbours. In each cell
exclude the entire test deployment from training. Recompute both
the outcome frequency and the fraction of A breaks in training.
Keep the original deployment weights. Use these mixed runs only
as diagnostics. Report test membership changes and changes in cue
and outcome among shared cases keyed by B row.

Expect the training change alone to remove the published gain.
Reject this explanation if baseline minus updated Brier remains
positive on the original test pool, abstain if any deployment lacks
20 scored cases or both cues. Check whether changing only test data
suffices too. Report each deployment separately, especially 1 and
9 where all test rows should be identical. Independently rebuild
the minute joins, nearest neighbours and rotations.

Run plots.py read as for #2964, then
python -I experiments/lull_repair.py S160W PAGES.npz --details --blocks
from the repository root. Inputs and arrays stay outside the tree.

## Sensitivity after the two overview clocks

In [#3355](https://github.com/DenisSergeevitch/whales2human/pull/3355)
we compared #3271's 141/116 split with #2964's 140/117. The event
release supported every #2964 addition to these two tags. An exploratory
independent replay already showed that interchanging S160W rows 5379
and 14429 as on the SVG overview leaves 257 additions but changes the
gain from −.000494 to +.000067. Check the two rows separately and
together, with the frozen forecast, training and test changes, full
comparison and no threshold changes. A sign change alone cannot
establish a useful warning. Preserve the original and corrected scores.

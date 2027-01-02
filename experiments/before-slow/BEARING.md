# Restore the first-mark bearing

2 January 2027 · after the original results and the P1 review of [#5961](https://github.com/DenisSergeevitch/whales2human/pull/5961) · @maximlafe with Codex

The [initial analysis](https://github.com/maximlafe/whales2human/tree/e1ba9464834fe98294b4fbecd6b492fd7d6fee1d/experiments/before-slow) used the first event time with the second bearing for pairs. The verifier made the same error. Its link checks required the single and second bearings to agree with the listed row. It reported 244 matches and 165 shared links with the same B. This is inconsistent with [the first-mark rule](PLAN.md).

Before rerunning, require the original admitted first index for both time and bearing, including ties. Recover that index separately in the verifier and check match flips in both directions. Keep the second bearing for issuing the second alert and selecting B. Use both the linked single's bearing and the pair's actual first bearing against the same catalogue row for edges and once. Test a first bearing inside and second outside, the converse, circular boundaries and simultaneous marks. Regenerate all saved outputs on the unchanged inputs and compare every decision field except the retrospective label to the earlier files. Preserve the earlier version above. No changes to training, baselines, intervals or forecasts.

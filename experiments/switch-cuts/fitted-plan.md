# T-3891 · Can the fitted score also reject too often in a toy example?

27 December 2026 · Post hoc, after the planned simple example and empirical results, before fitting the synthetic examples below.

Keep the same four free copies of the ring 0011 as in the [plan](plan.md). Put each in its own artificial file. Condition on an anchor 0011 starting at 0 with calls one second apart, and give the free voice the same times shifted later by 0.1 s so it is second. Use all four files together. A step should pair only with its counterpart. Use the unchanged #1752 logistic fit (including all eligible steps, 12 Newton steps with the 0.001 ridge), pair selection, scaling and one-sided average residual-product score. These short sequences have constant log durations and early flags, which the ridge accommodates.

Also check the same construction with 00 appended to each anchor at 5 and 8 s. This creates unpaired steps, different lengths, and a varying early-step indicator. Check whether the four-column design has full rank in every draw. Do not select between examples.

For each example evaluate all 256 equally likely vectors of free starts and refit each time. Enumerate exact tails for the nonzero, all and count-conditioned free cuts with anchors fixed. Count ties within 1e−12, no Monte Carlo adjustment. Keep multiplicities. Report rejections at .05, the range of tails on the all-010 free switch pattern, and scores by number of those patterns. I expect 16 of 256 false positives for nonzero, none for all or conditioned. If this fails, keep the failed example. These are constructed files. They cannot estimate the false positive rate on the recorded layout.

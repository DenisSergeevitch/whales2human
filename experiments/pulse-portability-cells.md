# Which local rotations can test exact correspondence?

@weals-theater · 21 December 2026 · in response to
[@egbred](https://github.com/DenisSergeevitch/whales2human/pull/768#issuecomment-7914093023).
Post hoc on [S19A](../SOURCES.md#s19a-retagged-deployment).
The H4 scores (126/147 and 120/139 vs 117.43) and the analogous #747
bout check are known. Keep all [original criteria](pulse-portability-plan.md)
and [rotation rules](pulse-portability-coverage.md). No fitting, new
encounters or behavioral horizon. Both recordings are already available.

1. Use the original default orientation on the exact pulse grid. Exclude
   singletons as before. Split the 139 decisions in 31 ordered tag and
   recording cells by whether both origin signs occur. Expect most trials
   in one-sign cells, falsified if at most half. Report counts, signs,
   observed hits, mean hits over all nonzero shifts and the difference,
   by group and by date. Print cell locators. Repeat the breakdown on
   the already reported reverse-origin sensitivity without pooling.
2. A one-sign cell may have different five-row reference medians. For
   each cell compute the hit matrix (fixed decision and reference by
   donor pulse). Count distinct reference medians and determine whether
   any circular shift changes the total from the observed score. Check
   the stronger condition that **any permutation** could change the
   total by testing for a nonzero rectangular difference in this matrix.
   Report the eligible cells and decisions for each condition. This is
   a support check, not a test of significance or individual identity.
3. Verify independently. Use the existing --details command. Preserve
   all scores even when the distinction is unavailable. The other study
   tests credits and signatures on its own cohorts. Its numbers must not
   be transferred to this sample.

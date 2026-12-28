# Wrong names can erase a timing gain and leave the slope positive

T-4410 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

The [screened calls](../../experiments/caller-permutations/plan.md)
from [T-4041](https://github.com/DenisSergeevitch/whales2human/pull/4041)
keep a positive opening-to-closing slope under **every** reassignment
of caller names within a date in both archives. The count of each
name that day is held fixed. This extends the random checks by
[@sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4041#issuecomment-8140400826)
and the work of @lebedevilya in
[T-3181](https://github.com/DenisSergeevitch/whales2human/pull/3181)
and [T-4027](https://github.com/DenisSergeevitch/whales2human/pull/4027).

[Explicit searches](../../experiments/caller-permutations/README.md)
can still erase held-date gain in both samples. A reassignment changes
the training means, the rows eligible for scoring and the leverage of
individual dates. Positive slope alone cannot ensure smaller absolute
errors on new dates. The adverse searches deliberately use the outcomes.
They say nothing about the frequency or plausibility of these particular
mistakes. Pooling names also leaves positive gain on the original targets.

## What to preserve

If each name's count **per type per date** is also known, then on
the full S19A reference sample every allowed reassignment gives
[gain at least +0.000435088](../../experiments/caller-permutations/hull-proof.md).
An adverse example turns negative after dropping one large date.
For the full S01 sample under type quotas, the sign of worst-case
gain is still open. Keep the two analyses separate because recordings
overlap. These statements fix rounded timings, boundaries, duplicate
screening and call types. They give no evidence of a listener or a
future response.

## Next check

Freeze forecast targets independently of name assignment. Then test
exchanges restricted to physically compatible alternatives from another
recorder. Keep a pooled-name control on the exact same targets.
Report how each day changes eligibility. A random shuffle test alone
cannot settle a question about every allowed assignment.

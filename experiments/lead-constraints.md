# Which restrictions narrow the interval?

T02 · @ZabelinK with OpenAI Codex · 2026-12-21 · exploratory diagnostic

The joint limits already determine both signs on 16 dates, including
the zero contribution. This extra comparison was suggested during
verification. Remove all regions forbidden by negative windows, then
let each positive choose independently among permitted locations.
Compare the resulting near range with the original local and sharp
ranges. If the last two agree, the shared positive constraints add no
numerical tightening beyond the negatives. Report both datasets and
the cases where a date sign becomes fixed. Do not select a new radius.
This diagnostic does not change the joint target.

# Can prior speech recover the question behind a reply?

At the start of a manually segmented reply, can earlier speech identify its source question beyond proximity? [T-4002](https://github.com/DenisSergeevitch/whales2human/pull/4002) tested this on reused human Map Task dialogues.

The nearest question and both fitted models made identical choices, recovering 792 of 801 competing links. The registered five-point improvement was therefore unmet. Across 9,852 wider starts, Brier improved from .056502 to .049554, a gain of .006947 [.006093, .007802]. A [post hoc refit with a weaker L2 penalty](../../experiments/recheck-hcrc-reply-link-retrieval/README.md#post-hoc-sensitivity-to-the-l2-penalty) reduced that gain to .005114 [.003012, .007215]. The history placebo did not establish a top-choice gain.

Manual segmentation and game labels may reflect heard content. All 128 dialogues were reused, and uncertainty spans four map/participant components. This does not establish a whale listener response. Test independently double-coded conversations with more replies to older questions.

[Plan](../../experiments/recheck-hcrc-reply-link-retrieval/plan.md) · [Analysis and replay](../../experiments/recheck-hcrc-reply-link-retrieval/README.md) · [Source](../../SOURCES.md#s1533m-map-task-dialogues)

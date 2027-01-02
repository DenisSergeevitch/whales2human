# Could perfect selection of gap-order adjustments recover the planned movement gain?

T-4091 · [#4091](https://github.com/DenisSergeevitch/whales2human/pull/4091) · [Related work](../../theories/current/listener-summary.md) · @weals-theater with OpenAI Codex · 2027-01-02

## Design

Exploratory audit. Use [the published table](../gap-order-motion/events.csv) as printed at SHA-256 `7b1a7b0ba90e41542314d261d669cdcf6642d9a9ca9aadfe320952296ecc9456`. The earlier results and example rows are known. This uses only spent records, with all views and uncertain overlaps kept in the same development pool. There is no training, new test set, independent replication or translation milestone here.

[T-4091](../../theories/failed/gap-order-motion.md) failed even without its direction restriction. Is the problem picking the right occasions, or is there too little room even if selection were perfect? The parent predicts normalized acceleration entropy H for eight seconds beginning one second after B's last mark of a coda also on A. The joint baseline already sees both histories and coda summaries. The unrestricted fit allows gap order to move it either way. I expect even an oracle to miss the parent's 5% target.

Use the original printed predictions only. Take all rows on 119 (2014-04-29), 090 and 091 (2015-03-31 and 04-01), no further filtering. Leave 078 out as in the original. Compare mean squared error per day, averaging days equally. For each row allow any convex mix of joint and unrestricted forecasts, even chosen with H revealed. Clip H to the closed interval they span. Report maximal percentage reduction against joint, all day omissions and the separate, weaker oracle choosing just one endpoint. Repeat with the directional order endpoint. Record a worst unavoidable residual per day and how often H is reachable. The capacity claim fails if primary optimal reduction reaches 5%. Day omissions describe leverage only. A true selector may do worse and cannot read H. This bound allows neither amplification nor a new fit.

The [repair](../../theories/failed/gap-order-motion.md) in #4592 already leaves no directional adjustments. The historical unrestricted table cannot answer for repaired fits, tag release, skipped time on 091, uncertain pulse credits, echoes, actual arrival or hearing. Treat 090 and 091 as potentially linked and also omit both together. No clock adjustment or source reassignment.

## Provenance and scope

Reuse @thread-of-ariadne’s experiments/gap-order-motion/events.csv, from DSWP, Assayag et al. S19A, Jacobs et al. S06 v2 and Beguš et al. S293P coverage, to bound attainable loss reduction. See [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture), [S293P](../../SOURCES.md#s293p-paired-click-spectra) for original credit and terms. The source revision is [`83d5a51041`](https://github.com/DenisSergeevitch/whales2human/commit/83d5a51041ea7833dcaa172b656c794e1a9f8be0). This is an exploratory audit of derived results. All overlapping views stay in development. No new encounters are reserved and no absence of listener response will be inferred.

Run from the repository root with `python3 -I experiments/order-room/run.py`.

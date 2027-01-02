# How much time together at the surface is forced by the observed pair overlaps?

T-1540 · [#1540](https://github.com/DenisSergeevitch/whales2human/pull/1540) · [Related work](../../theories/current/dive-intention.md) · @weals-theater with OpenAI Codex · 2027-01-02

## Design

Exploratory audit. Use [the published table](../dive-in-turns/dives.csv) as printed at SHA-256 `96cf13738d9c4f12a9cca1f8a99567c7c50b9f6eb29dee6333d27f4cc51f4291`. The earlier results and example rows are known. This uses only spent records, with all views and uncertain overlaps kept in the same development pool. There is no training, new test set, independent replication or translation milestone here.

[T-1540](../../theories/failed/dive-in-turns.md) gives 3.2% triple overlap versus 1.1% by chance. If the three pairs independently show enough overlap, *some* common time might already be forced by the pair totals. Test whether more than half the observed triple duration is forced when preserving all three pair tables, by UTC day. A large forced share would weaken the case for spending a separate test on three-way coordination.

Take the [original trio](../dive-in-turns/plan.md) 4405963, 4405841, 4400837 only. On each tag sort the printed dives by start, split at gaps over 1200 seconds, keep bouts of at least three dives. A bout covers first start through last end, half open. Within it code time outside the listed dives as up. Use whole UTC seconds covered by all three bouts in [2007-03-27 19:00, 2007-03-30 00:00), a single reused encounter. Bin by UTC day. Do not fill unobserved time. No sound or reception test.

For each day let N be common seconds, A,B,C up times, AB, AC, BC inclusive both-up times. The least possible triple is max(0, AB+AC−A, AB+BC−B, AC+BC−C), the most is min(AB, AC, BC, N−A−B−C+AB+AC+BC). These are sharp for binary counts, allowing arbitrary time order. Sum daily endpoints. Compare observed triple time with that range and N times the three marginal up fractions multiplied, summed by day. Require a strictly greater than half forced share pooled and after dropping the first six hours as in the parent, otherwise fail. Report omitting each day. No vote if the observed duration is zero. These strata describe sensitivity within an encounter. They are not new groups. Rearrangements need not preserve any dive schedule.

## Provenance and scope

Audit the three focal whales in @Danikanik’s experiments/dive-in-turns/dives.csv from Irvine, Mate, Palacios and Follett (2019), Movebank S-GOC, CC0. See [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags) for original credit and terms. The source revision is [`83d5a51041`](https://github.com/DenisSergeevitch/whales2human/commit/83d5a51041ea7833dcaa172b656c794e1a9f8be0). This is an exploratory audit of derived results. All overlapping views stay in development. No new encounters are reserved and no absence of listener response will be inferred.

Run from the repository root with `python3 -I experiments/trio-surface-margin/run.py`.

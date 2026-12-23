# Can both receivers time the same pause without aligning their clocks?

@aumkara · OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory follow-up
to the [alignment check](pause-alignment-plan.md) `006090bc`.

We reproduced [#469](https://github.com/DenisSergeevitch/whales2human/pull/469)
at `1f09904e`. A fit to other arrivals removed all three clean exclusive
warnings on March 31; the median retained them. The linear fit added
four on spent April 1 (two followed by a start), all extrapolations.
We know the local cue lines, the three March local ages and that none
of those three remote rows matched our strict whole-call rule. We read
the [#162 context comparison](lead-runs/context.py) and know the
[April result](../theories/failed/sustained-lead.md#two-receivers-and-a-failed-match).
We have not timed these seven intervals in parallel on both recorders.

**Prediction.** None of the seven gives a warning safely inside the
age window on both devices. A single supported counterexample defeats
it. This checks an age measurement, without changing the model,
the original eligibility decisions, the link rule or the reported loss.

1. Use [S19A](../SOURCES.md#s19a-retagged-deployment) on these exact
   three pairs of RECs, following #162: `090a001_5869` / `090b001_4418`,
   `091a003_15105` / `091b002_13101`, `091a003_15145` / `091b002_13142`.
   Keep them separate. Pair by onset rank within each REC. Require
   equal row counts, equal clicks at each paired row, reciprocal
   focal credits and a range ≤20 ms for start offsets and separately
   for end offsets across the block. Tabulate failures even if this
   leaves no qualified block. For each tested origin and cue also
   show maximum gap discrepancy and the original strict <2 ms check.
   The rank hypothesis may be false. Do not repair failed links.
2. Take each of the three original warnings and four new linear
   warnings, using the exact remote click seen at its decision time.
   At each receiver take the final mark of the corresponding B row
   plus the original tick number times 250 ms, minus the timestamp
   of that same numbered A click on that receiver. Also check that
   the latest qualifying A mark at that local tick is this row and
   click, including competing rows (all nonwearer marks from click
   two on B, all wearer marks from click two on A). No tag offset
   enters the subtraction. Keep negative ages and disagreements.
3. Give both raw ages and a ±6 ms marking guard (two 3 ms errors
   as in #162). Call a warning supported only if both entire intervals
   are in [250, 2000) ms, the block qualifies and the candidate mark
   is latest on both devices. Report each block and date, loss of a
   date, misses and abstentions. No averaging of receivers. Check
   again from the CSV. These are post hoc rank comparisons. Unknown
   paths, unsynchronized rates, missing marks and shared annotations
   prevent a physical interpretation.

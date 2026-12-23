# Can a rhythm library tell a missing click from a marked five-click call?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory annotation check

The [public screen of 50](https://github.com/weals-theater/whales2human/commit/fe888dd707a4eeca0e4e3319fcd95381affeb6ca)
included a simpler question. **Given** one internal removal from a
six-click coda, a nearest historical template located it in 184/184
variants of 46 later calls on six dates. Choosing the longest gap got
138/184. Scores averaged first within each source call and then equally
across dates were 100% and 85.43%. Chance was 25%. Independent arithmetic
reproduced those known scores. Three dates had no gain. Four versions
of one call are dependent. The 817 eligible later five-click rows were
already counted and used in a different clock screen. We have not
scored the mixed question. Both releases have been studied before.

[#654](https://github.com/DenisSergeevitch/whales2human/pull/654)
estimated a hidden time at a known position. [#702](https://github.com/DenisSergeevitch/whales2human/pull/702)
localized a shifted mark. Here one must decide whether to intervene at
all. A genuine long pause can look like two short ones. The input is
four intervals after the last observed click, with no known caller,
recipient, next action, or future time. This tests a measurement tool.

## Freeze the comparison

* Train on [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues)
  DominicaCodas (2005–12). Keep marked fives unchanged (6,383) and
  generate four variants of each six (414) by removing mark 2, 3, 4
  or 5. Require all original gaps ≥10 ms. Use [Assayag et al.
  S19A](../SOURCES.md#s19a-retagged-deployment) as the separate
  evaluation source with the same gates and one tag per date as
  [#743](https://github.com/DenisSergeevitch/whales2human/pull/743).
  Keep focal role 1, excluding competing focal credits on another
  same-day tag of equal count with every interval within 2 ms.
  Reuse the two pinned file hashes from #743. Each released five is
  a no-edit reference, not independently verified audio ground truth.
* Verify date ranges, shared coda numbers and identical full original
  rhythms before scoring. Exclude shared dates and identifiers from
  the library. Repeat after also excluding any historical original
  with the same count and all intervals within 2 ms of any evaluation
  original. Shared animals and repeated rhythms remain possible.
* Compare all five decisions by nearest Euclidean distance between
  log fractions of the four observed gaps. Each decision uses the
  nearest row with that label. Split ties equally across winning
  labels. Rerun the known localization-only screen omitting no-edit
  templates. No other release fields enter the classifier.
* Rival chooses a longest gap (split ties) only if its share of total
  time exceeds a threshold. Choose the threshold from 0.25 through
  1.00 in 0.01 steps, maximizing the same balanced score on historical
  rows alone, breaking ties toward fewer interventions. Also compare
  leaving every row alone. No tuning on later calls.

## Decide what survives

Compute the exact-slot hit rate H among removed calls and false-edit
rate F among marked fives. Give equal weight to dates within each
group and average variants within their source. Score (H + 1 − F)/2.
Report each date, pooled counts, any-edit sensitivity S, misses,
omitting each date and 10,000 paired date bootstrap draws (seed 34).
Resample the union of dates, skipping draws missing either class.
Also report dates supplying both classes separately.

Stress a **hypothetical 1%** deletion rate. Correct edits per flag
equal .01 H / (.01 S + .99 F). This is a scenario, not a prevalence
estimate. Report correct edits and false edits per 10,000 and compare
overall exact accuracy against always leaving all rows alone (99%).
Reject useful transfer if the primary balanced score fails to beat
either rival, if fewer than half the flags at 1% are correct, or if
1% accuracy is ≤99%. No flags cannot pass. Leave open on any omission
reversal, a paired score interval crossing zero, a reversal on common
dates or a failure after close-match exclusions. Never infer a real
missing click from an artificial deletion. Replay the main scores
independently and keep all outcomes.

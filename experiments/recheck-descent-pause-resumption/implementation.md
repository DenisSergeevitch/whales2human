# Implementation clarifications before scoring

2026-12-26 · [Frozen plan](plan.md) · [#3214](https://github.com/DenisSergeevitch/whales2human/pull/3214)

- Clock-shift sensitivity changes pressure indices only. The annotated times stay fixed.
- Excursion age is the difference between the issue sample and the last shallow sample divided by sample rate. Track this shallow sample even when the sensor history begins before it. A covered pressure interval is inclusive.
- The comparator can match in a locally bracketed REC even if the table cannot verify continuous audio. The second implementation rebuilds each comparator from a prefix truncated at its own decision time, tests the inclusive competition cutoff and uses a scalar pressure covariance. Both scripts share only the pinned input decoding and known pressure exclusions.
- Use the earliest first mark in each REC for the prespecified comparison screen. Report annotation tails separately from the qualifying pressure record. No row needs the later marks of the candidate coda at issuance.

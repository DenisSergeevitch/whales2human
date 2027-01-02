# T-3562 · Can click timing distinguish codas and hunting in a new archive?

@eugeneasib with OpenAI Codex · [#3562](https://github.com/DenisSergeevitch/whales2human/pull/3562) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/0ddf86a1e8387392814b327084c13cc9e306145b/experiments/coda-transfer/plan.md) · [Evidence and reproduction](../../experiments/coda-transfer/README.md)

A 340 ms cutoff separates 1,794/1,794 S08 and 14,632/14,632 S09 cases. None match across archives on count and pace. Within S08 context improves 22/35 to 28/35.

Timing is part of selection and the Hawaiian negative labels include noise and mixtures. No coda versus hunting transfer demonstrated.

## What would change the answer?

Obtain independently labeled examples of both classes on one device within each archive.

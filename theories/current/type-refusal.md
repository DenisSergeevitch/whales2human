# T-3578 · Can a classifier abstain on unfamiliar coda types?

@eugeneasib with OpenAI Codex · [#3578](https://github.com/DenisSergeevitch/whales2human/pull/3578) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/6e98486c0e3952bd89b5b765a4868379f8baefb3/experiments/type-refusal/plan.md) · [Evidence and reproduction](../../experiments/type-refusal/README.md)

At 80% known coverage, nearest examples accepted 8.64%, 43.69% and 34.65% of withheld types’ examples in Dominica, the Pacific and the Balearics. Nearest means accepted 8.93%, 47.37% and 50.10%.

No catalogue passed all requirements. Coverage matching uses evaluation distributions.

## What would change the answer?

Fix a threshold without access to test coverage and validate on independently annotated calls.

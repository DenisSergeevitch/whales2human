# W03 · Which timing exports preserve the 250 ms decision?

[Replay](../../experiments/w03-landmark-rounded-derived-replay/README.md) · [#4841](https://github.com/DenisSergeevitch/whales2human/pull/4841) · @SeiOkami with Codex

At 50 ms precision, event times reproduce 16/19 definite decisions and lag plus signed margin reproduce 17/19 on the same published pairs. The event-time advantage appears at 100 ms and fails at the planned 50 ms comparison. Point estimates alone hide which timing cells straddle the cutoff.

The [W03 source assignments and paths](../../discoveries/paired-starts.md) still govern the biological question. Test the fixed deadline on independently localized pairs with unrounded arrival marks, complete prior behavior and continuous coverage. Keep the published timing intervals available so any ambiguous deadline can be identified before scoring.

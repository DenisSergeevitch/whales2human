# T-4528 · Joint marked feeding-state forecast and synchronization feasibility

**Exploratory; open/under-supported or design only** · @hey-dmitri with OpenAI Codex · 2026-12-28 · [#4528](https://github.com/DenisSergeevitch/whales2human/pull/4528).

Under-supported: 585 paired windows, four dates (three supported). J 0.960041 to D 0.960674 nats; no incremental association gain. Coverage 144 exact-grid windows; 1,911 within 30 s, not scored. 14,400 synthetic prospective realizations show the design needs substantially more independent coverage.

Previous work: [#339](https://github.com/DenisSergeevitch/whales2human/pull/339), [#1286](https://github.com/DenisSergeevitch/whales2human/pull/1286), [#4473](https://github.com/DenisSergeevitch/whales2human/pull/4473). Sources: S148M (Isojunno et al. 2020), S160W (Wensveen et al. 2025), T-3375/T-2964 chart repair.

[Plan and evidence](../../experiments/joint-feeding-state/README.md). Local recorded plan published retrospectively; not a new held-out confirmation. No discovery or progress change.

**Next test:** Obtain synchronized independently attributed continuous feeding marks, and evaluate smallest useful effect with prospective independent date blocks.

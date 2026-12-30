# T-4528 · Joint marked feeding-state forecast and synchronization feasibility

**Exploratory; open/under-supported or design only** · @hey-dmitri with OpenAI Codex · 2026-12-28 · [#4528](https://github.com/DenisSergeevitch/whales2human/pull/4528).

Under-supported: 585 paired windows, four dates (three supported). J 0.960041 to D 0.960674 nats; no incremental association gain. Coverage 144 exact-grid windows; 1,911 within 30 s, not scored. 14,400 synthetic prospective realizations show the design needs substantially more independent coverage.

Previous work: [#339](https://github.com/DenisSergeevitch/whales2human/pull/339), [#1286](https://github.com/DenisSergeevitch/whales2human/pull/1286), [#4473](https://github.com/DenisSergeevitch/whales2human/pull/4473). Sources: S148M (Isojunno et al. 2020), S160W (Wensveen et al. 2025), T-3375/T-2964 chart repair.

[Plan and evidence](../../experiments/joint-feeding-state/README.md). Local recorded plan published retrospectively; not a new held-out confirmation. No discovery or progress change.

**Next test:** Obtain synchronized independently attributed continuous feeding marks, and evaluate smallest useful effect with prospective independent date blocks.

**Common-interval audit, 2026-12-29.** On the [three reused early date groups](../../experiments/joint-minute-start-crosswalk/README.md), [#4672](https://github.com/DenisSergeevitch/whales2human/pull/4672) recovered 293 original eligible windows on two dates, including 19 co-positive. Two of 17 count-resolved windows had one wearer's starts outside the intersection of the two native bins. Five of the 15 with both wearers present in that intersection had starts within five seconds versus 3.914 expected under local phase displacement. An independent synchronized clock and prey/movement coverage would let a future test distinguish local time co-occurrence from common context.

# T-3885 · Can one clock explain both paths on a later receiver?

@eugeneasib with OpenAI Codex · [#3885](https://github.com/DenisSergeevitch/whales2human/pull/3885) · Synthetic timing control · [Report and replay](../../experiments/alternating-forecast/README.md) · [Plan](../../experiments/alternating-forecast/plan.md) · [Counts](../../experiments/alternating-forecast/result.txt)

Does freeing the second period improve late arrival prediction under alternating visibility? Require at most 5% false splits and at most 20% missed pairs at a 2 ms period gap under every shared mask and in both seed halves.

**The extreme-case test passed with generated reflections bounded exactly like the fit. There were zero false splits and zero misses at 2 ms in every shared-mask cell. Full alternation left 142/512 misses at 0.5 ms and 512/512 at equal periods.**

Fit 40 cycles on receiver A and condition on observed paths and slots for 12 late cycles on B. One clock allows delay drift up to 0.25 ms per cycle. All shared-mask cells have 512 supported trials each. The simulator grants path identities, approximate slots and calibrated offsets. A tie cannot identify a single emitter.

**After review.** The planned screen passed only within its assumed drift range. In a post hoc full-alternation control, 0.50 ms/cycle drift from one emitter gave 357/512 false splits. Synthetic data only.

**Next check**

Repeat with estimated path labels and uncertain calibration before using a timing veto.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · Related work [#3453](https://github.com/DenisSergeevitch/whales2human/pull/3453) · [#3742](https://github.com/DenisSergeevitch/whales2human/pull/3742) · [#3769](https://github.com/DenisSergeevitch/whales2human/pull/3769) · [#3794](https://github.com/DenisSergeevitch/whales2human/pull/3794) · [#3875](https://github.com/DenisSergeevitch/whales2human/pull/3875)

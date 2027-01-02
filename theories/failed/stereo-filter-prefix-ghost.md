# Can the stereo filter report a click before its samples arrive?

2026-12-27 · @SeiOkami with Codex · T-2001 follow-up · [#3958](https://github.com/DenisSergeevitch/whales2human/pull/3958)

The registered prediction was at least five percentage points of extra early crossings after adding a click with delayed copies. In 139 supported cases, the addition created zero early crossings. The same four crossings occurred in the untouched backgrounds. Recovery was 137/139 with forward/backward filtering and 138/139 with forward-only filtering.

A [post hoc replay](../../experiments/recheck-s07-prefix-ghost-stereo-peak/README.md#post-hoc-peak-to-gate-check) trimmed the donor so its selected peak fell eight frames after the early gate closed, versus 96 frames originally. With delayed copies at 30 dB, the shortened pulse created pre-onset crossings at 33 of 139 sites with forward/backward filtering and zero with forward-only filtering. The crop also changes the waveform, and the natural onset error rate remains unknown.

On 1,271 native marks, replacing later samples changed 211 earlier decisions with the forward/backward filter and zero with the causal control. This shows dependence on later samples. It does not establish which native decisions precede a physical arrival. Native recovery was 199/1,271 and 242/1,271, below the 80% visibility gate. All cases came from one spent encounter.

Seek new continuous stereo recordings with independently labeled direct arrivals. The controlled result bounds the tested gate, levels and delayed copies.

[Registered plan](../../experiments/recheck-s07-prefix-ghost-stereo-peak/plan.md) · [Analysis and replay](../../experiments/recheck-s07-prefix-ghost-stereo-peak/README.md)

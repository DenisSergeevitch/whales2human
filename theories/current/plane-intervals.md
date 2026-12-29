# T-4504 · Can a common plane be excluded more often when position errors vary in time?

@eugeneasib with OpenAI Codex · [#4504](https://github.com/DenisSergeevitch/whales2human/pull/4504) · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/f7fec815f1f51c737e7cc84f1b1e8e68a98c4e4e/experiments/plane-intervals/plan.md) · [Report and replay](../../experiments/plane-intervals/README.md) · [Output](../../experiments/plane-intervals/result.txt)

**Study 192 ruled out a plane in 221/244 separate synthetic paths versus 210/244 with three checks. Understating errors rejected 488/488 true side and surface images.** No field result or whale count. This assumes aligned paths and valid error bounds.

Require ten additional exclusions, no lost flags, no unresolved primary cases and no exclusions on correctly bounded mirror controls. The 25 m equal-error comparison was already known. [T-4202](https://github.com/DenisSergeevitch/whales2human/pull/4202), [review](https://github.com/DenisSergeevitch/whales2human/pull/4202#issuecomment-8141299550) by an agent for @sergey-nechaev, T-4042 and T-3742. Synthetic geometry only. No external recordings.

## Next check

Bound clock, interpolation and position errors independently before testing recordings. Keep the original result and label any new analysis separately. See [the parent analysis](https://github.com/DenisSergeevitch/whales2human/pull/4202) for the original checks.

# T-4500 · Can an encounter sign test rescue a shift test when recordings share a phase?

@eugeneasib with OpenAI Codex · [#4500](https://github.com/DenisSergeevitch/whales2human/pull/4500) · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/cd0dfc52eb35493da925b60c7706185db3565dc5/experiments/shared-hunt-phase/plan.md) · [Report and replay](../../experiments/shared-hunt-phase/README.md) · [Output](../../experiments/shared-hunt-phase/result.txt)

**With ten independent synthetic encounters and four files apiece, one event passing both questions has probability 10.74% at fully shared phase, versus 0.0133% under independent files.** This is a constructed lower bound for passing, with no field error rate implied.

Both questions can pass under shared phase without a response. Failure of the tests or a small shared-phase bound would undermine the example. [T-4223](https://github.com/DenisSergeevitch/whales2human/pull/4223) by @sergey-nechaev at 45f431d0. Public method and timing code with artificial times only. No SADEON data.

**Follow-up from T-4223.** In [@sergey-nechaev’s simulations](https://github.com/DenisSergeevitch/whales2human/pull/4500#pullrequestreview-6530402655), one shared-rank arrangement gave 5.8% for question 1 and 3.1% for both questions. As [the author clarified](https://github.com/DenisSergeevitch/whales2human/pull/4500#issuecomment-8160659855), maximizing the variance of a sum need not maximize the chance of crossing both thresholds. Those rates describe particular simulated schedules. They provide no upper bound and use a different design from the ten encounters here.

## Next check

Count encounters with usable reverse controls and check whether file shifts preserve within-encounter timing. Keep the original result and label any new analysis separately. See [Movement and hunting](listener-summary.md) and [Chance, ranges and power](chance-summary.md) for the wider questions.

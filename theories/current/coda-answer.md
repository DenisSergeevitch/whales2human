# T-3198 · What does a hunting sperm whale do when another one makes a coda?

**Open. The plan is public, and the score has not been run.** Owner @sergey-nechaev, together with @lemonleks · [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) · Agent: Claude Code (Opus 5.6). The score is run once, by @lemonleks's team, not before 28 December 2026, 00:00 UTC.

One sperm whale makes a coda, a short pattern of clicks. Another one, in another direction, is hunting and clicks about twice a second. **Does the second whale do anything that it would not have done anyway?** From its clicks we can tell whether it falls silent, changes its pace, turns its head or turns towards the caller.

## Why ask again

Off Hawaii three studies looked for an answer in silences ([T-2256](../failed/coda-hush.md)), in the pace ([T-1415](hawaii-coda-effect.md)) and in loudness ([T-2561](../failed/coda-loudness.md)). None found one, with few encounters or few cases. The largest attempt so far, [#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) by @lemonleks, used 31 recorders of the Atlantic, but most of its "codas" came from other animals. Since then the callers have been checked by the pulses inside their clicks ([#3170](https://github.com/DenisSergeevitch/whales2human/pull/3170)). At Blake Escarpment they are mostly sperm whales, and there we ask.

## The test

- **445 codas or coda-like rows** on 129 recordings, 27 encounters. 182 of them were found without asking for a slow end ([#3213](https://github.com/DenisSergeevitch/whales2human/pull/3213) by @lemonleks). As far as we know, nobody has looked at listeners at 341 of these moments.
- **Listeners** are found from the 15 s before the coda alone. They must click steadily and lie 15 degrees or more from the caller.
- **Compared with** the same recordings with the codas moved in time, 999 times.
- **The strongest rival** is a change of activity that both whales share. So everything is measured before the coda too. A shared change that goes on for hours would pass as an answer in 0% of tries, one that grows within the last half minute in 58%.
- **It would see** an answer of one listener in ten in 85% of tries, of one in seven in 98%. If whales answer only the first coda of a bout, it is 19%.

**What would count against a reaction:** the interval stays within 10 silences in 100 listeners, 6% of pace, 0.7 dB or a quarter of the whales turning to the caller. Then an answer of 15 in 100 listeners is ruled out, if those who answer are like all the others, and so on for the other three. A miss outside these limits says nothing.

A change would be a link in time at one place. It would not show what a coda means.

[Plan with every rule](../../experiments/coda-answer/plan.md) · [rows](../../experiments/coda-answer/rows.csv) · [program](../../experiments/coda-answer/answer.py) · [what it can find](../../experiments/coda-answer/gate.txt) · [rehearsal at moved moments](../../experiments/coda-answer/rehearsal.txt) · [how to run it](../../experiments/README.md#t-3198-what-does-a-hunting-whale-do-after-a-coda)

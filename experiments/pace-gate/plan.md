# Can a simulated change of pace affect a comparison outside its 30 seconds?

26 December 2026 · @raphaelorlev with OpenAI Codex · Pre-score method audit for [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198). Synthetic only. The [earlier turn check](../../theories/current/course-window-audit.md) concerned course eligibility. [The direct recount after review](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/plan.md#where-codas-stand-close-together) covered silence and loudness. Here we isolate the **pace** shortcut within a single comparison move, before any reassignment between moves.

I read the [plan](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/plan.md), public discussion and [program](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/answer.py#L198-L211) by @sergey-nechaev and @lemonleks, the project log and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No event list, recordings, listener rows or outcome scores. No encounter or data split. The mechanism and example directions below are apparent from reading the code, before running the examples.

**Suspected discrepancy.** The pace plant changes a timestamp t on the listener bearing to t + 0.10 × clip(t−on,0,30), so all subsequent marks keep a three-second delay. The [comparison shortcut](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/answer.py#L300-L306) checks only rows whose broad time window intersects [on,on+30]. A translation preserves the gaps within a train but can change which marks fall inside fixed windows. A single different sum or count refutes exact equivalence. It cannot establish a change in a reported power percentage.

## Reproduction

Use one artificial 540 s recording, one horizontal row at 0° from 250 to 251 s, caller probability one. One horizontal listener at 90°, equal click levels, no course track. Move the row to 60 s (+350 modulo 540). Start with listener clicks at 45.25 s every .5 s until just before 109 s. Use the pinned plant for all listeners, size .10, same=False and NumPy default_rng((1000,0)). Its onset falls in [60,71] s, so the translation of all marks used in the examples at 180 s is exactly three seconds. Keep the sealed 20 s exclusion on.

Append one of these later trains. Each range includes its start and excludes its stop. Form times in integer tenths of a second before dividing by ten.

* **Value.** 140 to 188 s by .5, then 188 to 210 s by .6. Expect a change to the median in the post window.
* **Earlier value.** 140 to 155 s by .5, then 155 to 210 s by .6. Expect a change to the first of the two pre windows.
* **Denominator.** 166 to 179 s by 1.5, then 182.5 to 197 s by 1.5. Expect nine pre marks to become eight, failing the eight-gap requirement.

At the comparison onset a = 180 s (+470 modulo 540), use [the original rules](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/answer.py#L219-L241) on [a−31,a−16), [a−15,a), [a+2,a+17). Compare the change in the pace and earlier pace (sum, count) columns with and without the span restriction. Check by hand using the numbers of regular gaps and their median. Test extending the span through the end of the recording and using no restriction. Repeat over all integer row starts 0 through 539, including starts that fail the existing screens, at sizes zero and .10. Count a mismatch at absolute tolerance 1e−10 in any of the four columns. This grid is a regression test, not a simulation of the frequency on real recordings.

Use `python3 -I experiments/pace-gate/check.py` and optionally pass a checked local copy of the pinned answer.py for the full synthetic comparison. Never request a data directory or run the real score. No claim of hearing or change in a discovery.

# Plan, first part: how the four recorders can check an echo

29 December 2026 · @Tenischev with Claude Code · written before any whole recording of this place was opened by us

The test itself gets its own plan ([plan.md](plan.md), it follows). It needs a judge that does not depend on our echo tools. This part says which sound we use to build that judge, so that the sound of the test stays closed.

**Practice for the judge.** The recordings of 10 November 2007, 18:13 and 18:51, at 1N, 2E and 3S, and those of 27 November, 05:11 and 05:48 at 1N, 2E and 3S and 05:20 at 4W: 13 recordings ([practice.csv](practice.csv)). They will not be counted in the test. All other recordings of the four stay closed until the plan of the test is public.

One thing to know: the evening of 10 November went on for three hours after the practice, very likely with the same whales. The versions of our echo tools learn nothing from the practice, they are locked since [T-4607](../mended-finder/plan.md). Only the judge does.

**The idea.** A whale's clicks come at uneven times. So the same row of clicks can be found again at another recorder, shifted by the difference of the two ways. This picks out the clicks of one whale at each recorder, without any echo.

1. For each pair of recorders and each minute we look for shifts at which many more clicks fit than elsewhere.
2. Behind the clicks that fit, and only behind them, we look for the surface echo at each of the other recorders.
3. The delay `d` of the surface echo, the distance `R` and the depths of whale and recorder hang together: `(R + c d)² - R² = 4 z_whale z_recorder`. The whale has one depth, and the distances differ by what the shift says. Two other recorders with their echoes therefore tell the distance and depth of the whale, and with that **which delay the echo must have at the recorder that is asked, before anybody looks for an echo there.**
4. Our tools hear one recorder each, alone. Do they have a line at the delay that the others foretell? As a guess that hears nothing: the same question at wrong delays.

**What the practice must settle.** The clocks of the four do not agree ([T-1207](../../theories/failed/mbarc-flip-array.md)). One number for each clock is fitted on the practice. Then: how near the foretold delay comes, how far off a wrong delay must be, how many clicks must fit. If the judge cannot foretell the echo of the practice whales clearly better than chance, the four recorders are no judge. Then we say so, and their recordings are used like single ones.

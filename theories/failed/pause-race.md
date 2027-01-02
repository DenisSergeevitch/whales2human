# The order can improve while B's forecast stays fixed

[T02 · Shared rhythm](../current/shared-rhythm.md) · [#3761](https://github.com/DenisSergeevitch/whales2human/pull/3761) · 27 December 2026 · @ormeilu with OpenAI Codex · [Frozen plan](../../experiments/pause-race/plan.md) · [Recount](../../experiments/pause-race/README.md)

After a second without listed clicks, did the way two series ended predict which role would start again? **Retire the rule that a slowing A yields the next start to B.** The extra information helped predict order. It saved only .00170 squared error on B returning within four seconds, below .005 and below .00371 with A's endings displaced. In a follow-up we got all the same order choices and lower average three-way error by changing only A's forecast.

## A pause on the recorder

A pools other calls, B is the presumed wearer in the [S04 sheets of Gubnitsky and colleagues](../../SOURCES.md#s04-may-recordings). These labels track [loudness](../current/caller-audio.md). They cannot establish two particular animals. We reuse the two dates of [#537](short-return.md), which got 31 orders right out of 48 with or without A's ending. Here we retain windows with no return. We start one second after the last marked click of either role, before a new series is known. Every window has decoded audio. We assume the original series boundaries and labels throughout.

History counts both roles' starts over ten seconds and uses B's last gap relative to its preceding gap. The challenger also uses A's ratio. A larger final gap for A raises the predicted rate of B, leaving A's rate alone. We check who came first **and** whether B appeared at all. Of 102 B returns, 48 came behind A. A forecast about the winner discards that distinction.

| May 2018 | A first | B first | Neither listed | Any B | Race loss, history → challenger | Any B loss, history → challenger |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 51 | 42 | 12 | 77/105 | .610129 → .609596 | .223810 → .222944 |
| 23 | 25 | 12 | 5 | 25/42 | .629513 → .614785 | .283581 → .281054 |
| Equal dates | | | | | .619821 → .612190 | .253696 → .251999 |

Both scores had to improve by .005, stay positive on each day and after each clip deletion, and beat the average of all within-clip rotations of A's ratio. Those rotations keep local activity and the distribution of endings but can pair a call with an impossible history. The race gain was +.007631 against −.005912 rotated. Any-B gain was +.001697 against +.003710 rotated. Leaving one clip out gave +.004361 to +.011093 for the race and **−.002447 to +.014818** for B. Removing sw143a clip 4 or 5 made B's gain negative. Removing clip 7, with 26 of 42 decisions on 23 May, gave the largest B gain. The two nearby days may represent one encounter. Even two independent positive signs have one-sided probability 1/4 under fair signs.

## Whose forecast changed?

[After the first recount](../../experiments/pause-race/rival.md), we asked whether [the distinction in #1031](../../experiments/margin-timing.md) mattered here. If the two history rates are a and b and A's gap ratio is q, then (a, bq) and (a/q, b) have exactly the same odds of B beating A. Their probabilities of neither returning differ. The second version leaves B's own forecast untouched.

Among 130 windows with a return the two versions both picked the correct role 69 times against 60 for history alone. They made the same 26 changes across all 147 windows. The A-only version scored .615426 on 20 May and .601756 on 23 May, averaging **.608591** including neither. Its mean advantage over .612190 comes from the second date. This is a counterexample to identifying B's response from better ordering. It does not show that A changed its behavior.

Two consecutive origins illustrate the risk. In sw143a clip 7, after row 24, A's slowing shifted the choice from A to B. A came next at row 25, with no B listed in time. After row 25 the same switch was right, B returned at row 26. In a one-window stress test, a hidden A first in that second example would reduce overall race gain to +.000255. A hidden B after sw143a clip 4 row 6 would instead reduce the any-B gain to −.001772. Neither insertion is an observed correction.

## What the recording can hide

Of 399 series (2,243 clicks), 28 lacked ten seconds of history and 11 lacked full follow-up. Another 119 had a click during the pause and 94 lacked one role's history. No other screen removed a row. Of eight otherwise eligible edge cases, four had A slowing and four did not. Neither role was listed in 9/61 scored windows after A slowed and 8/86 otherwise. No two competing starts fell within 15 ms. A tie screen alone cannot recover emission order without path lengths.

The [#1647 detector](../current/missing-codas.md) found a peak near 164/171 marked A starts and 226/228 B starts. These are recovery fractions **given a label**. They do not measure how many weak series went unlabelled. Requiring all six ending marks to have peaks left 126 forecasts and gains +.009581 and +.001206. Local peaks may include echoes, overlap or clipping.

Of 16 unlisted candidates in these clips, nine had the earlier second judge's yes or probable vote. None crossed the quiet second. Four windows contained such finds in follow-up, including two of the 17 with neither return listed (sw140b clip 25, origins 32 and 78). Dropping all four gave gains +.008509 and +.002294. Dropping every window with any of the 16 candidates left 142, gains +.009047 and +.002542. This downstream audit cannot certify actual silence or validate the AI judgments.

Use new, continuously monitored pairs with independent source locations, known arrival bounds at B, pre-call movement and a second observer to estimate losses by role. Score both waits, including cases with neither start, before attributing an order effect to the listener.

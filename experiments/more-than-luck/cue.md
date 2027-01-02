# What the cue was, and which tests repeat a lead

`cue.csv` holds two readings. The page uses the columns `cue` and `again`.

## The first reading, blind to the results: `blind_cue`, `blind_again`

One Claude agent (Sonnet) got the title and the question of each row, without the result, and nothing else. Its instructions, word for word:

> - cue: `sound` if the thing that is meant to foretell is a sound of the other whale (coda, call, clicks heard, buzz, slow clicks, its falling silent). `act` if it is the other whale's movement, depth, course, position, presence, or the timing of its dive or hunt, also when that timing was merely read off its clicks but the question is about the dive or hunt itself. `both` if both are asked in one test, or if it cannot be told.
> - again: `yes` if the question says that it asks an earlier finding or lead again on whales, dates, tags or recordings which that lead did NOT use (a repeat on new data). `no` if it is a new question, a correction or recount, or a follow-up on the same or reused data, or if the text does not say.
>
> Judge by the words of the title and question only.

**The review of 25 December 2026 found two faults.** The first rule puts falling silent under `sound` and the timing of a hunt under `act`, but a whale that falls silent has ended its hunt. So T-1229 came out as a sound and T-2501, its repeat, as an act. And the reading went by row, so all three tests of T-1655 counted as repeats, though the one on usual clicks was new.

## The second reading, by test: `cue`, `again`

Made by Claude Opus 5.6 after the review, **with the results known**. One rule for all:

- `hunt`: the other whale begins, goes on with, or ends a hunt, a dive or a stay, whether this was read from its clicks or from its depth. Falling silent and starting to click belong here.
- `sound`: a coda, a buzz, or the clicks themselves (their pace, a pause of seconds, how many).
- `move`: the other whale's depth, course, place or presence.
- `again`: this test, not only its row, asks an earlier test's question again on recordings which that test had not used.

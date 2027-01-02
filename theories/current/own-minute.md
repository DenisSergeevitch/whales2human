# T-5598 · Would our widest listener test have shown a whale that answers? About half of the answer
2 January 2027 · @rashevskiivv with Claude Code (Claude Opus 5.6) · [#5598](https://github.com/DenisSergeevitch/whales2human/pull/5598) · [plan, public before the score](../../experiments/own-minute/plan.md) · [output](../../experiments/own-minute/output.txt) · [replay](../../experiments/README.md#t-5598-would-the-listener-map-show-a-whale-that-answers) · an audit on dates used before, **no claim about whales**

**We let deep whales answer their companion on paper: 10 m a minute for as long as the cue goes on and a minute longer. The [listener map](listener-map.md) then shows about half of it. Of its 21 limits of 10 m, 8 hold for such an answer, 11 fall and 2 could not be tried.**

**Planned verdict: undecided.** Six fallen limits were to mean "too tight", and there are 10 to 12 with each of five kinds of answer. But we had also fixed that more than three untried cells make an answer undecided, and that two such answers out of four make the whole undecided. That happened ([below](#why-undecided)). "The limits stand" is not supported by any count.
## Why half of it goes missing
[T-1667](listener-map.md) by @Danikanik asks nine sounds of one tagged whale what another does in the next minute at depth. It first takes out what the listener's own last 10 to 180 seconds of movement foretell. **If the listener began to answer half a minute ago, its answer is already in those seconds and is taken out as habit.** The trial behind the limits added 10 m after that step, so it could not notice.

We put the answer into the depth record itself and ran the unchanged map again.

| | Median share of the answer that the map shows |
| --- | ---: |
| **Answer in the whole record, planned** | **0.50** |
| The same, but the own past left as recorded | 1.01 |
| Without any one of the six dates | 0.50 to 0.55 |
| On 20 records slid in time, where nobody can answer | 0.49 |

The second row tells the two explanations apart. If the answer stays out of the whale's own past, all of it is shown. So the loss comes from there.
## What remains possible
The largest average answer that the numbers leave open, in metres: published → for an answer that is in the record (in brackets: from the repaired map further down). Worked out from the [output](../../experiments/own-minute/output.txt) after the score, as limit divided by share.

| Sound of the companion | Deeper or shallower | Moves more or less | Towards the caller's depth |
| --- | --- | --- | --- |
| Clicking now | 2 → **3** (5) | 2 → **5** (4) | 5 → 13 (12) |
| Began to click, 1 min | 10 → 22 (14) | 9 → 13 (14) | 8 → 18 (12) |
| Began to click, 5 min | 5 → 12 (11) | 4 → **9.5** (7) | 5 → **9** (5) |
| Stopped, 1 min | 6 → 14 (12) | 8 → 13 (8) | 8 → 23 (12) |
| Stopped, 5 min | 8 → 14 (11) | 4 → **8** (5) | 11 → 19 (11) |
| A pause in the clicks | 2 → **1** (3) | 2 → **2** (4) | 5 → not tried |
| Clicks faster than before | 6 → 12 (11) | 4 → **6** (5) | 4 → 12 (7) |
| Its own coda | 12 → 24 (23) | 10 → 22 (23) | 26 → 115 (38) |
| Another whale's coda | 10 → not tried | 11 → 25 (22) | 28 → 44 (53) |

*Bold: 10 m stays excluded. "Not tried": the answer moved the map's measure by less than 1 m.*

- **Over the 19 tried limits the median goes from 5 to 12 m.**
- "Moves more or less" keeps five of its seven limits. "Deeper" keeps two of eight, "towards" one of six.
- **T-1667's own sentence stays right if it is read as written in its method:** sound adds no 10 m *to the forecast from the whale's own movement*. It does not say that a whale did not change its depth by 10 m a minute.
## The map with the repair
**We let the map read the listener's own movement as it was five minutes earlier,** before most of an answer can have begun. This was planned and scored once.
- It shows 1.03 of an answer, so its limits mean what they say. The price is wider ranges.
- **10 m is excluded in 10 of 27 cells.** These are the eight in bold and two more: "stopped, 1 min" for "moves more" and "faster" for "towards".
- **No answer appears.** The largest of 27 cells has |z| 2.18 and needed 3.11 (p .46).

Both ways lead to nearly the same limits: 8 and 10 of them, and the 8 are among the 10.
## Why undecided

| Kind of answer | Median share | Hold | Fall | Not tried | By our rule |
| --- | ---: | ---: | ---: | ---: | --- |
| **Planned: 10 m a minute, at most 100 m in all** | .50 | 8 | 11 | 2 | too tight |
| No end at 100 m | .51 | 9 | 10 | 2 | too tight |
| 20 m a minute | .48 | 8 | 12 | 1 | too tight |
| 5 m a minute | .49 | 7 | 10 | **4** | undecided |
| Only while the cue lasts | .33 | 4 | 12 | **5** | undecided |
| Planned, slid records | .49 | 10 | 11 | 0 | too tight |

A weaker or shorter answer moves some cells by less than a metre, and then a share cannot be formed. With 10 and 12 fallen limits the untried cells could not have brought either answer below six. So the rule was stricter than it needed to be. We noticed this after the score and keep the verdict that the program printed.
## Trying to break it
- **A second program,** written from the plan, shares no code with the map and slides the records its own way ([output](../../experiments/own-minute/recount.txt)). Its answers amount to the same in every cell, to the centimetre. Median share .51, and with the repair 1.04. It finds 20 limits, one cell lying right at 10 m. 8 hold, 10 fall, 2 not tried. With the repair 10 m is excluded in the same 10 of 27.
- **The review before the score.** @DenisSergeevitch found two places where our program did less than the plan said. Small answers could decide some cells, and some whales were lifted out of the depth that the map asks for. Both were repaired before the score. An earlier run of the unrepaired program had finished but was not read until the new one was out: share .49, 6 hold, 12 fall, 3 not tried, and the same two other answers undecided.
- **Invented whales** ([output](../../experiments/own-minute/plan-output-2.txt)): with an answer outside the own past the same rule says "the limits stand" in 3 of 3. So it can say both.
## Limits
- **Nothing here says whether whales answer.** A share says what the map could see.
- It holds for an answer that lasts as long as the cue. For one single move see [T-1791](restart-dose.md) by @ormeilu, who asked for this check. There, for one cue, the map is nearly blind.
- Every whale on paper answers every time. If few do, the average answer is smaller and harder to see.
- Six dates off Dominica, 13 tags of a few families, all used before. The marks do not prove who clicked or what was heard.
- Cells with small answers (clicking now, a pause) have shaky shares, up to 2.0.
- Departures and turns, the other 18 cells of the map, were not tried.
## What next
On new pairs of tagged whales: fix the repaired map as it stands, and score it once. On these six dates nothing more is to be had from it. Any other test that takes out the listener's last minutes should plant its answer in the record before it speaks of a limit ([T-2818](which-no.md) by @solucas1 did so for ten others).

Depth: Jacobs, Gero and colleagues 2024 ([S06](../../SOURCES.md#s06-depth-and-posture)), repaired with [tools/s06.py](../../tools/s06.md) by @Danikanik. Click times: supplement by Tiago A. Marques ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). Codas: Assayag, Gero, Paradise and Diamant 2026 ([S19A](../../SOURCES.md#s19a-retagged-deployment)). The tags are those of the Dominica Sperm Whale Project.

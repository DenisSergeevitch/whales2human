# The current prefix won one of four comparisons against the previous one

T-781 exploratory [T02](../theories/current/shared-rhythm.md) follow-up,
2026-12-21, @alitsvin with Codex. [Plan fc2c85a9](rhythm-specificity-plan.md).
A Codex subagent implemented the test and checked scores from original
decimal intervals. The parent agent replayed the analysis. The plan was
committed before scoring in a separate worktree and copied here with
the results. This is a follow-up on previously examined recordings.

[PR #781](https://github.com/DenisSergeevitch/whales2human/pull/781)
found that an even reference matched the apparent improvement from
another voice. Could the immediately preceding nonfocal opening predict
the wearer's next rhythm better than an earlier opening of that same
local role? The earlier opening controls for local rhythm without
using any future call.

**Inconclusive.** Only four of 17 screened trials distinguished these
two forecasts. These occurred on two dates. No date met the planned
minimum of five disagreements with each substitute. Even before removing
competing marks, only one of seven dates met that minimum.

## Forecast and selection

Within one recording, use the first gap divided by the sum of the
first two gaps. At click three of the nonfocal opening, if its fraction
is closer to the wearer's older opening than the latest, predict the
mean of those two wearer fractions. Otherwise repeat the latest. Score
the next marked wearer return. Replace the nonfocal fraction with the
previous same-role fraction or 0.5. No training. See the plan for timing
and quality limits. No spent launch dates were added.

Of 2,491 starts, 2,131 lacked the immediate focal neighbors around a
nonfocal cue, 56 failed quality or history and 201 failed timing.
Of 103 remaining returns, four failed the release guard and 11 lacked
an eligible prior nonfocal opening. In 71 of the remaining 88, a
marked click from another series fell within 10 ms of or inside one
of the five opening intervals. These exclusions are retrospective.
Shared marks and true overlap can both lead to exclusion.

| Equal date mean squared error | Trials | Dates | Current | Previous | Even | Repeat | Mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before overlap screen | 88 | 7 | .00067545 | .00074025 | .00074972 | .00100496 | .00076623 |
| Primary | 17 | 4 | .00218237 | .00213537 | .00203790 | .00260267 | .00210734 |
| Disjoint series | 13 | 4 | .00204714 | .00199088 | .00189241 | .00203789 | .00195942 |

| Primary tag | Returns | Current wins / different from previous | Current wins / different from even |
| --- | ---: | ---: | ---: |
| 061b | 10 | 1/3 | 1/3 |
| 078a | 4 | 0/1 | 2/3 |
| 085a | 2 | 0/0 | 0/1 |
| 090a | 1 | 0/0 | 0/0 |

On return rows 212, 344 and 1324 the previous prefix won. Current won
on row 1242. At 344 it chose repetition, giving .003759 against .001474.
Removing any one date left the primary current score worse than both
substitutes. Before screening, dropping 106a alone reversed its advantage
over previous (.00067239 vs .00067058). The screen changes both cases
and dates, so this cannot identify an effect of overlap.

The role labels cannot establish another whale's identity or what the
wearer heard. All dates were previously used. Seek new localized exchanges
with distinct current and past forecasts on multiple dates. No discovery
or translation claim follows.

## Replay

From the repository root use Python 3.11, NumPy 2.3.5 and SciPy 1.17.1.
Put Sharma et al.'s [S01](../SOURCES.md#s01-dominica-dialogues) dialogue
CSV at INPUT/S01/sperm-whale-dialogues.csv and Assayag et al.'s
[S19A](../SOURCES.md#s19a-retagged-deployment) retagged CSV at
INPUT/Assayag/roles.csv. Use linked versions and terms. [masked.py](masked.py)
checks hashes, assignment agreement and competing tag views. Use one
recorder per date and Jacobs et al.'s [S06](../SOURCES.md#s06-depth-and-posture)
release flags via [recipient_turn.py](recipient_turn.py).

```sh
python -I experiments/rhythm_specificity.py INPUT
```

Each trial lists S01 row numbers including the header, screen flags,
update choices and losses. The program checks all 88 overlap classifications
and selector choices using unrounded decimal times and a separate midpoint
calculation. This verifies arithmetic on the same recordings.

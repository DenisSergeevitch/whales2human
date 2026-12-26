# How a row is read

One line per test, comma separated, no spaces after commas, in this order:

`row,question,planned,p,limit,sides,direction,recordings,passed`

**Which test.** The main planned test of the row: the one the plan or the row names as deciding. If the row names several deciding tests for *different* questions or outcomes, one line each, at most four. Never a check, a control, a subgroup, a later look, a second program or a repeat with other settings of the same test. If only exploratory values are printed, take the first one that answers the row's question and write `planned` = `no`.

- **row**: the number after ROW.
- **question**, one of
  - `listener`: does a sound or an act of *another* sperm whale foretell or change what a sperm whale *does* next (depth, course, turning, strokes, posture, buzz, start or stop of hunting, leaving or reaching the surface, coming nearer)?
  - `reply`: does a sound of another whale foretell or change when, whether or what a whale *calls*?
  - `alike`: are whales alike or together at the same time or place (moves, hunting, pace, calls), with no claim that one follows the other?
  - `own`: does a whale's own sound, movement, past or state foretell its own next act or sound?
  - `pattern`: how calls are built, vary, end, differ between whales, clans, seas, times or conditions.
  - `method`: a detector, sensor, label, clock, statistic, or recount.
  - `animals`: the subject is not a sperm whale (people, other whales, birds), whatever the question.
- **planned**: `yes` if a plan, rule or threshold was fixed before the score, `no` if exploratory or chosen after, `unclear`.
- **p**: the number as printed, `.032`. For "p < .001" write `<.001`. If the row prints none for this test, write `none`.
- **limit**: the limit on p that the plan set for this test, `.05`, `.025`. If the row names none, `none`.
- **sides**: `one` if small p can only come in the predicted direction, or p counts how often chance does *as well* or *as high*; `two` if said or if either direction counts; `unclear`.
- **direction**: of the effect that was seen: `predicted`, `opposite`, `unclear`.
- **recordings**: `dominica` (tags or recorders off Dominica: S01, S06, S19A, S19B), `norway` (S148M, S160W, any tags off Norway), `clicks` (S429C, tags of several seas), `gulf` (S-GOC, S-GOM, GPS or satellite tags), `moored` (sea-floor or drifting recorders), `pacific` (S02 and other Pacific codas), `other`.
- **passed**: by the row's own words about its own rule: `yes`, `no`, `undecided`.

Read only the row. Do not look anything up and do not judge whether the study is good.

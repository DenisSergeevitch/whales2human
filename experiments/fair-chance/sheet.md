# Coding sheet

Code one row per page. Read the page at the frozen revision, in the order given. **Use the page only.** Do not open linked plans, scripts, pull requests, indexes or other audits. Copy numbers; do not judge whether the idea is right. If the page does not give something, leave the cell empty. Never guess a number.

## 1. Which comparison?

Code the **one comparison that decided the page's verdict**. If several did, take the first in the title or opening summary. If a forecast was scored against several rivals, take the rival the page says it failed against, and the first of those if there are more. Use the main sample, not a subset.

| Column | What to write |
| --- | --- |
| `gate` | `whale`: asks if one thing about whales depends on, predicts or differs with another. `method`: asks how well a detector, label, sensor, tracker or statistic works. `none`: no comparison is scored (a credit, a correction, a list). For `none` stop here. |
| `quote` | The sentence or table row you coded, up to 25 words. |
| `kind` | One of the kinds in section 2. |
| `direction` | For `share` only: `rise` or `fall`, as the idea predicted. |
| `base` | The rival's level: its error, its share, its mean. For `points` and `r` leave empty. |

## 2. Kinds of outcome and what counts as a plausible size

Fixed before any sampled page was coded. The script applies the size; you only choose the kind.

| `kind` | Use it for | Plausible size |
| --- | --- | --- |
| `r` | A correlation or standardized slope | .30 |
| `squared` | Squared error, Brier score, variance explained | 9% of `base` |
| `absolute` | Absolute error in ms, m, degrees or cycles | 5% of `base` |
| `bits` | Log loss in bits per case (nats × 1.443) | .07 |
| `share` | How often something happens: a reply, a dive, a buzz | half as often again: 50% of `base`, or the fall to two thirds if a fall was predicted |
| `points` | Correct answers, hits, matches, accuracy, AUC (as shares of 1) | .10 |
| `amount` | A mean amount, duration, interval, speed or count | 20% of `base` |
| `other` | None of these. Say what in `note`. | none |

## 3. How much was there?

| Column | What to write |
| --- | --- |
| `unit` | The independent unit the numbers allow: `date`, `encounter`, `animal`, `pair`, `group`, or `case` if only cases are given. Clicks, calls and windows are cases. |
| `units` | How many of those entered the coded comparison. |
| `cases` | How many cases entered it. |
| `informative` | How many cases could move the answer: the cue fired, the forecasts differed, the event occurred. Empty if not stated. |

## 4. What did it see, and what could it have seen?

Sign everything so that **positive is the direction the idea predicted**. Use the units of `base`, and shares of 1 rather than per cent.

| Column | What to write |
| --- | --- |
| `effect` | The observed gain or difference. |
| `low`, `high` | Its 95% interval. If the page gives none, take it from `mde.py units` or `mde.py counts`. A range over left-out dates is **not** an interval. |
| `interval` | `yes` if the page itself gives an interval for this comparison, else `no`. |
| `route` | The first that applies: `stated` (page says what size it would find, and how often), `interval`, `units` (a gain per date or animal, three or more), `counts`, `corr`, else `none`. |
| `mde` | The size found 80% of the time, from `stated` or from `mde.py`. For `counts` use the predicted direction. If a statement is for another percentage, copy it to `note` and use the next route. |
| `ceiling` | `yes` if the page's own pass rule could not be met whatever the whales did, for example the smallest reachable *p* is above the limit. Else `no`. |
| `planted` | `found`, `missed` or `none`: was a planted or known effect put through the test? |

## 5. How was it put aside?

| Column | What to write |
| --- | --- |
| `ground` | `result`: the comparison missed. `invalid`: labels, timing or the measurement could not carry the question, whatever the score. `abstained`: the page says the test could not decide. |
| `bound` | `yes` if the page reports some other calculation that rules out the plausible size on these data, for example the best possible setting still gains less. Quote it in `note`. Else `no`. |
| `wording` | `not_shown` if the page says, about this comparison, that an effect may remain, that the sample is too small or too narrow to generalize, or that the test is inconclusive. `no_effect` if it states absence, or retires the idea without any of these. Advice to try new recordings is not enough for `not_shown`. |
| `note` | Doubts, and anything you had to choose. |

Do not write a verdict. The script works it out from the cells.

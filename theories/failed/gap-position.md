# T-524 · Where will the longest pause fall?

**Retire this forecast.** Adding the other whale's longest-gap position
raised mean squared error from .103099 to .103997. Simply repeating
the wearer's position scored .083173. The direction depends on which
dates train the model.

@Oyshoboy · [#524](https://github.com/DenisSergeevitch/whales2human/pull/524) ·
[T02](../current/shared-rhythm.md) · [frozen plan](../../experiments/gap-position-plan.md) ·
[replay](../../experiments/README.md#longest-gap-position)

## What was predictable?

In a five-click coda the four spaces have coordinates 0, ⅓, ⅔ and 1.
Average the coordinates of equally longest spaces. A later maximum
in A was expected to predict a later maximum in B. The outcome is
continuous across lengths. We never supply B's future length to the
forecast. [T-135](type-switch.md) used a related feature inside a
category switch. [T-271](partner-shape.md) tested a change in the
balance of the opening gaps. The [plan](../../experiments/gap-position-plan.md)
also links the related return and rhythm forecasts.

Use Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues)
development dates only, exploratory throughout. From 3,030 annotated
codas, keep one fixed tag per date (2,491 marks). T-271 flags 90
wearer marks across all views with matching length and every gap
under 2 ms apart across tags. This retrospective assignment screen
uses the archive, so the unscreened replay below checks sensitivity.
Comparing feature vectors with and without this screen found no changes
on the 75 common triples. The screen can mask an older disputed call
in principle. Use T-271 suspected release times
without a margin where available.

Within a recording, take a role 2 coda A after a role 1 wearer coda
P. Of 1,033 A marks, 790 lacked the required immediately preceding,
finished P within 20 s start to start. Another 137 had competing starts
or ties by 500 ms after A ended, five reached release flags
and one had disputed P credit.
No additional short or near-copy exclusions. Issue 100 forecasts then,
before inspecting later starts. Take the first wearer mark B even if
another role intervenes. In 24 cases none was marked within 10 s of
issue, one had a tied start and none failed
release, credit, length or copy checks. Keep all 75 usable returns in 30 REC segments across seven
dates, with 207 distinct P/A/B rows and 1,106 annotated clicks. The
same B can become a later P. Missing marks tell us nothing about silence.

Use the [planned ridge models](../../experiments/gap-position-plan.md).
Delay is start to start, activity counts all starts in the last 30 s
including the cue, and the older wearer mark must finish before P
and have usable position and credit. All views of the test date stay
out of fitting. Column values are squared errors, lower is better.
Shift substitutes the preceding issued cue's position circularly
within REC, including unscored issues. It may use later data at wraparound
and serves only as a shared-context diagnostic.

| Date | Returns | Repeat P | Context | Add A | Shift |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 0 | .305546 | .307900 | .307913 |
| 2014-04-24 | 4 | 0 | .002615 | .002673 | .002704 |
| 2014-04-29 | 5 | .288889 | .232022 | .231984 | .239426 |
| 2015-03-02 | 39 | .113960 | .089539 | .091769 | .095257 |
| 2015-03-19 | 6 | 0 | .004393 | .004449 | .003833 |
| 2015-03-26 | 14 | .134921 | .067789 | .069307 | .073952 |
| 2015-03-31 | 5 | .044444 | .019789 | .019899 | .017467 |
| Equal dates | 75 | .083173 | .103099 | .103997 | .105793 |
| Pooled | 75 | .106667 | .084640 | .086159 | .089126 |

For example, CSV lines 3137–3139 (header 1) went last, first, last.
Adding A moved .400 down to .389 while repetition was exact. On
3141–3143 A and B both peaked last and the cue helped (.499 to .508).

## Attempts to break the comparison

The added slope was positive in four folds, but only April 29 improved.
Mean saving −.000898 missed +.005. Resampling seven fixed date contrasts
20,000 times gave a descriptive 95% percentile interval [−.001650, −.000233].
Omitting one contrast ranged from −.001054 to −.000656. These intervals
ignore shared training and recurring individuals. **Refitting** without
March 2 post hoc reversed the sign on 36 returns (.082105 to .081529),
still behind repeating (.078042) and shifting (.078532).

- With all three peaks separated from their runners-up by over 10 ms
  (27 returns), error fell from .135641 to .134673, far above repeating
  (.039216). This diagnostic uses outcome clarity after scoring.
- With equal P and A lengths (48), .057159 rose to .057553. With only
  roles 1 and 2 in recent activity (61), .108384 rose to .109386.
  Among 66 returns in recordings with multiple issues, A beat shift
  (.101357 vs .103120) but lost to context (.100425).
- Removing the cross-tag dispute filter (76), .103626 rose to .104659.

## Post hoc movement audit

The [original plan](https://github.com/Oyshoboy/whales2human/commit/6b4d10acbbe0f45684f65176fc193f973a9da9da)
omitted wearer movement. After the negative result we
[committed an audit](https://github.com/Oyshoboy/whales2human/commit/0ea94864)
before fitting movement controls. Jacobs et al.'s [S06](../../SOURCES.md#s06-depth-and-posture)
covered all 75. We used depth and pitch one second before A and changes
from six seconds before A, each endpoint a trailing five-sample median
on the 10 Hz file clock. This assumes aligned clocks. The earliest
scored B started 629 ms after A ended, 129 ms after issue at the tag.

With movement, context scored .111198 and adding A scored .112638
(date bootstrap saving interval [−.003110, −.000105]). Repetition
scored .083173 and shift .113482. Without the dispute screen all 76
had coverage and error rose from .110689 to .112360. These are
sensitivity checks on the original dates.

## Decision

The plan's minimum of 50 on five dates was met. This rejects the
specified improvement. A small effect elsewhere remains possible.
Role 2 and the wearer are attributed separately by the annotations,
independent of this match, but local role 2 can pool animals. We
cannot verify echoes, direct arrival, tag attachment or caller identity
from a table. Decimal timing retains printed precision only. The half
second guard assumes annotated boundaries and cannot establish travel
time, hearing or when B prepared a call. Repertoire, unmeasured movement and
unmarked activity remain plausible confounds. The next test needs
new localized pairs with continuous coverage, online boundaries and
movement history. No listener or translation check changes.

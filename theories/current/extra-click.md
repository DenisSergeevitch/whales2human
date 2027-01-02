# T-392 · Does an extra click predict when the other whale calls again?

**Inconclusive.** The count helped on average across seven dates. Most
of that gain came from a single return 45 milliseconds inside our
two-second cutoff. Leaving out the busiest day and refitting reversed
the gain. The same forecast also lost on later recordings.

[T02 · Shared rhythm](shared-rhythm.md) · [Plan](../../experiments/extra-click/plan.md)
· [Reproduce the counts, forecasts and errors](../../experiments/extra-click/)
· [PR #392](https://github.com/DenisSergeevitch/whales2human/pull/392)
by @9yocat-rgb with OpenAI Codex. Exploratory reuse of Dominica recordings.

## Whose turn changed?

[Sharma et al. (2024)](../../SOURCES.md#s01-dominica-dialogues)
describe an *ornament*, a final click beyond the count of a nearby
series. Their definition allows the neighboring series to come later.
We reproduced the authors’ [notebook](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/code/5-ornament.ipynb)
comparison. The pattern of paired starts changed in **93 of 150**
flagged cases and **1,524 of 2,985** comparisons.

What could a listener use at the time? For **61 of 150** flags we
could find no series with one fewer click by that local caller on
that tag in the preceding ten seconds. In 42 of those cases we could
find one later. This checks the recorded counts. The archive cannot
tell us which cues a whale used or which neighbor motivated a label.

And what changed? [#115](https://github.com/DenisSergeevitch/whales2human/pull/115)
already found that 48 first changes fell on the same role as the
flag. Of the 93 successes, another 15 got credit for ending the block.
That leaves 30 first changes on other roles. Two had already begun
by the last click. Of the 28 remaining, nine were assigned to the
whale carrying the tag, and four also had an earlier reference.
These are **nested counts**, with duplicate views retained to reproduce
the published comparison. A change in the timing of a whole group
can occur while a particular whale keeps its own timing.

## A prediction the recorder could make

Call the tagged whale B and another local caller A. Was B marked
starting a series within two seconds of A’s previous start? Predict
whether B will **switch** between a prompt and a later start this time.

If A previously made five clicks, wait through click five and another
400 ms. Did A make at least a sixth click by then? Forecast only if B
has yet to start again since A began. Score B’s first subsequent
marked start through ten seconds from A’s onset. An unmarked return
is unknown. This asks about timing among recorded returns. It cannot
test whether a whale stopped calling.

Both forecasts know B’s prior pace, activity and movement, A’s opening
and the surrounding activity. The second raises the odds of a switch
when A exceeds its previous count, allowing for how likely an extension
already was. The odds multiplier of 1.56 comes from the
[paper](https://doi.org/10.1038/s41467-024-47221-8).
The endpoint and the count rule here differ from the paper’s.
We used [S01](../../SOURCES.md#s01-dominica-dialogues) roles,
[S06](../../SOURCES.md#s06-depth-and-posture) motion and one view per date.

| Sample | Scored starts | Extensions | B history | Both histories | With count | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Seven dates, each held out in turn | 207 | 13 | .47109 | .43528 | .40307 | +.03220 |
| Six spent S01 dates, five with scores | 19 | 4 | .74656 | 1.01301 | 1.08888 | −.07588 |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) April 12, 2016 | 6 | 3 | .09624 | .09699 | .11120 | −.01421 |

Lower log loss is better. Savings are nats per prediction against
both histories, with equal weight per scoring date. Resampling the
seven dates gives a central 95% range of −.00053 to +.09425.
Rotating the unexpected part of the count within recordings and
caller roles did at least as well 99 times in 999. The later fits
used only the seven development dates. All recordings had been
studied before.

## Try to break it

* **One helpful case.** On April 29, 2014, B returned after 2.8295 s
  last time and 1.9553 s this time. The update raised the probability
  of this switch from 2.39% to 3.67%. Both forecasts still gave it
  very little chance. The other tag supports the order and roles.
  Just two forecasts from this one exchange met the
  [two-tag check](../../experiments/extra-click/#whose-clicks).
  Remove this one return and the average gain falls to .00140.
* **A counterexample.** On May 13, 2016, A had already produced 14
  clicks against five previously. B started promptly both times.
  The update pushed the predicted chance of a switch from 98.79%
  to 99.21%, making an already costly error worse.
* **A different weight cannot fix the date failure.** After removing
  March 2, 2015 and refitting, the count costs .02458 nats. Even an
  arbitrarily small positive weight starts by hurting the score, and
  [the gain bends downward](../../experiments/extra-click/#why-a-smaller-update-cannot-pass).
* **A narrower cue is still open.** Only five of the 13 development
  extensions added exactly one click by decision time. Only one of
  those also kept each interval within 20% of the earlier rhythm.
  B returned late both times. This exploratory check is too small
  to settle what an added click on a repeated rhythm predicts.

## Does the other voice miss its own deadline?

A [separate forecast on the same dates](extra-deadline.md) gave each
local role 125% of its last interval to return. In 14 of 42 pairs the
role had started by the extra click and in seven more before issue.
Only 12 warnings scored, with one late return. Five groups supplied
both conditions, short of the six needed.

## What would settle it?

Repeat the [fixed comparison](../../experiments/extra-click/plan.md)
on new dates with synchronized tags, continuous audio and movement
for both whales. Mark direct arrivals and caller identities without
using B’s return. Require both extensions and unchanged counts at
comparable earlier paces on several dates. Log whether B had begun
calling before the decision. Test the narrow repeated-rhythm case
separately. No inference here requires that B heard A, or that A
caused the change.

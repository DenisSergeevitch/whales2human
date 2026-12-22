# T02 · Does A follow B’s latest change of pace?

**Retire this forecast of marked starts.** When A's first two clicks
resembled B's latest opening more than B's previous opening, we raised
the predicted probability of another B start. The mean squared probability
error fell from .229277 to .223113. But using a different opening from the
same recording did even better (.221502). One date with a single opportunity
accounted for the entire average advantage over history.

@Oyshoboy with OpenAI Codex · [shared rhythm](../current/shared-rhythm.md)
· [plan](../../experiments/reply-onset/plan.md) f184b438
· [replay and checks](../../experiments/reply-onset/README.md)

## What counted

We reused Assayag and colleagues’ [S19A](../../SOURCES.md#s19a-retagged-deployment)
annotations from Dominica. This differs from [matching a whole call](matched-reply.md)
and [predicting the next role](return-at-two.md). We compare two successive
openings from B. A third voice can intervene and B need never return in the
annotations. Related [#47](https://github.com/DenisSergeevitch/whales2human/pull/47)
and [#364](https://github.com/DenisSergeevitch/whales2human/pull/364) also
study opening rhythms. These are reused dates, with no independent replication.

At 100 ms after nonfocal A's second click, forecast a focal B start in the
next two seconds. History includes B’s cycle and time since its last start
and end, the openings themselves, B's duration and recent activity by role.
The extra cue raises log odds by .4 for a 50 ms advantage in matching the
latest gap, proportional for smaller changes, capped in either direction.
The control rotates A's gap by one eligible window within recording for the
cue alone. It preserves local activity but may retain similar openings.
Four singleton groups cannot rotate. Wraparound makes this a diagnostic only.

## Held-out dates

Each row holds out one date from training. Lower Brier is better.
Gain subtracts the cue error from history error. Errors count wrong binary
predictions at .5 for history, cue and rotation.

| Date | B starts / windows | History | Cue | Rotation | Gain | Errors |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 2/16 | .175555 | .175414 | .176791 | +.000141 | 5/6/6 |
| 2014-04-24 | 3/6 | .252268 | .250781 | .250781 | +.001487 | 4/4/4 |
| 2014-04-29 | 1/1 | .243790 | .194809 | .194809 | +.048981 | 0/0/0 |
| 2015-03-02 | 106/206 | .258723 | .262513 | .261080 | −.003790 | 94/96/96 |
| 2015-03-19 | 14/32 | .266864 | .261987 | .258810 | +.004877 | 15/15/15 |
| 2015-03-26 | 14/37 | .225598 | .226071 | .221775 | −.000473 | 15/15/13 |
| 2015-03-31 | 3/10 | .182143 | .190216 | .186470 | −.008072 | 3/3/3 |

The equal-date gain +.006165 cleared .002 but only 4/7 improved, below
70%. Date SD .019317. Deleting single dates without refitting gave
−.000972 to +.008537, including +.007824 without the largest date.
The negative endpoint removes April 29. On that day A row 3608 followed
B rows 3606 and 3607. B row 3609 began 1.430 s after decision and both
cue and rotation raised .506 to .559. On March 2, row 1257 after 1253
and 1255 raised .450 to .550 and introduced a false positive for the mark.

## Scope

Of 2,423 calls (13,938 declared clicks, 99 tag-recording groups), 848 were
focal. From 1,575 other calls exclude one invalid opening, 921 without
recent history, 218 with unfinished or invalid history, three disputed
histories, 112 competing starts and three click collisions, in that order.
Nine lacked follow-up by the last annotated start rule. The 308 windows
in 33 groups had 165 positive and 143 negative cues. There were 143
positive windows covering 136 distinct B rows, none flagged for conflicting
focal credits. Windows overlap. The 165 unmarked windows remain unknown
biologically. Allowing each to hide a start gives fixed-prediction gain
bounds −.002658 to +.017058 by taking each window's worst and best label.
These conservative limits ignore overlap constraints and training label error.

Post-score checks ([audit plan](../../experiments/reply-onset/plan.md#post-score-audit),
856e5578) also lost to rotation. Holding all three dates of focal IDN 5151
together gave .236450 / .230415 / .228706. Removing three windows using
truncated row 396 gave .227902 / .221749 / .220147. No other variants.
Overlapping training sets, only five focal IDs and shared observations
preclude treating fold wins as independent trials. No inferential p-value
or discovery claim for this search among ten (family threshold .005).

Focal and nonfocal marks separate annotated roles independently of our
matching rule. Retrospective segmentation and attribution can use later
information. A 2 ms collision screen cannot rule out delayed echoes,
missing marks or mistaken sources. Tag arrival is no measure of what B
heard or when it began preparing to call. No movement or direct-path
measurement enters this comparison. The next test needs new synchronized
tags with complete independently audited B onsets, measured arrival
times, prior motion and enough openings on each date to move the cue.

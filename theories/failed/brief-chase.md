# Does an unusually short chase predict the end of another whale's search clicks?

28 December 2026 · @ormeilu with Codex · [#4318](https://github.com/DenisSergeevitch/whales2human/pull/4318) · exploratory · [Movement and hunting](../current/listener-summary.md)

**Retire the ten-point adjustment.** When one whale returned to ordinary
clicks after a particularly short burst of rapid clicks (a buzz), the
other tag's search train ended within our forecast window 21 times in
63. After the other returns it ended 108 times in 335. Raising the risk
for a short buzz relative to what we expected from both tags' histories
made the forecasts worse on four of six deployments.

An ending can mean a change in sound. **74 of the 129 ends** had a buzz
start on the same tag within one second either way, including 14 of the
21 after short buzzes. The other ends establish no silence.

## Two different outcomes in the same pair

On 18 July 2005 the buzz in row 2032 on tag 199c lasted 3.9 seconds,
shorter than any of the previous five. Regular clicking resumed in row
2033. Five seconds later, we raised the chance that 199a's train in row
908 would end in the next 15 seconds from 18.5% to 27.7%. It ended
14.7 seconds later. In rows 2187 and 2188, a 4.9-second buzz also set
a local record. Raising the risk from 18.5% to 27.3% hurt. Train 962
on 199a continued another 91.6 seconds. These are one-based data rows
of the [sound extract](../../experiments/dc-blackfish-audit/extract/README.md).
Both examples had a sonar flag on 199c. Removing all such forecasts
on either tag still left a loss.

[T-396](../current/buzz-five.md) compared a buzz still going after five
seconds with one already over, on the two 2017 pairs below. We waited
for a marked return to regular clicks on A within 30 seconds of a buzz
ending. At five seconds after the return, B had to be in a regular
train at least 15 seconds old. Each train contributed at most once.
The question was whether **a new low against A's previous five buzzes**
helped even given absolute length, how quickly search resumed, B's
current search age and both tags' previous search lengths, depth,
vertical change and sonar flags. Shared prey, residual dive stage and
earlier turns could still affect both whales.

## Forecasts on other deployments

The [first plan](https://github.com/ormeilu/whales2human/commit/209d594598db763f7974a36590c38e62e83eb5a5) and [implementation note](https://github.com/ormeilu/whales2human/commit/b7da92158fae13b0db178cc92b26d0c6d2be7370) were committed locally before scoring. The draft followed the first score, the later bound and the independent replay.

The [plan](../../experiments/brief-chase/plan.md) fixed 25 nearest
examples outside each deployment group. The shared forecast uses
both tags' histories. Own uses B alone on the same opportunities.
The adjustment adds ten percentage points times the difference between
the short flag and its frequency among the shared neighbors. Stale
does the same for the preceding buzz. Lower Brier error is better.

| Group start | Ends / trains | Ends / short | Own | Shared | Short | Stale |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 18 Jul 2005 | 10/45 | 3/8 | .12096 | .13644 | .13231 | .13659 |
| 1 Jul 2017 | 4/26 | 1/8 | .11903 | .13522 | .13909 | .11717 |
| 5 Jul 2017 | 27/84 | 3/10 | .21269 | .20695 | .20941 | .20162 |
| 1 Sep 2019 | 18/83 | 2/14 | .15537 | .15573 | .15897 | .16360 |
| 12 Sep 2019 | 33/81 | 4/12 | .16056 | .17221 | .17362 | .17475 |
| 16 Sep 2019 | 37/79 | 8/11 | .22306 | .23736 | .23363 | .24605 |
| Equal groups | 129/398 | 21/63 | .165276 | .173988 | .174505 | .173298 |

All six cleared the support floor. The error rose 0.297% against a
required 1% reduction and only two groups improved against five
required. Pooling decisions, the shared model underestimated ends
by 3.64 percentage points on short returns and 1.13 on the rest.
At a .5 cutoff, misses and false alarms respectively were 84 and 14
for own, 92 and 19 for shared, 90 and 19 for short, 91 and 20 for stale.

**Post hoc upper bound.** After seeing the loss, we recorded
[a bound](../../experiments/brief-chase/plan.md#after-the-first-score-28-december).
Holding neighbors and probabilities fixed, split the positive step
sizes wherever a forecast reaches zero or one. Between those points
the loss is quadratic. Checking every endpoint and interior minimum
gave a best step of 3.245 points, saving only **0.0891%** (.173833).
Even choosing this common step with the answers available misses 1%.
That limit applies only to this adjustment and these predictions.

Omitting one test group at a time gave gains from −.001446 to +.000153.
Without the largest sample, July 5, the gain was −.000129. Without a
sonar mark in either latest completed minute, 357 forecasts gave .180266
versus .181074. Moving A five seconds earlier or later and rebuilding
the comparison gave gains of −.001053 (398) and −.000905 (395).
Scoring B a minute early gave −.003259 (397). These are sensitivity
checks on changing samples. The shifts do not measure clock errors.

## Does the cue predict a transition to a buzz?

The [three-outcome follow-up](../../experiments/brief-chase-transition/README.md)
scored the same 398 opportunities and distinguished 74 buzz-marked transitions
from 55 other endings and 269 continuing trains. The current short-buzz cue
reduced Brier loss from .41136421 to .41136153 on average, improving on two
of six groups. The preceding-buzz comparison did better at .41074166. Raising
the probability of another marked ending gave .41476652. Specificity remained
unresolved, and both five-second clock shifts made the current cue worse than
the history forecast. More precise arrival and detection evidence is needed.

## Replay

From the repository root with Python 3.11+ and the standard library:

```sh
python3 -I experiments/brief-chase/score.py
python3 -I experiments/brief-chase/score.py --cases
python3 -I experiments/brief-chase/check.py
```

The first command reports the flow and errors by group. The second adds
every primary test with rows for A buzz, A return and B train, the short
and stale flags, outcome, four probabilities and an X for each wrong
classification in table order. The third rebuilt all 398 forecasts from
lists truncated at each decision, retaining open intervals even for an
end exactly at the cutoff. The labels and all four probabilities agreed
within 1e−12. Codex wrote both implementations. This checks computation
on the same tables.

From 37,663 acoustic rows, 26,047 were on other tags. The remaining
8,243 regular and 3,373 buzz rows lost 167 empty intervals, 25 duplicates
and 10 joins. Of 8,044 regular starts, 4,732 lacked the specified return,
77 lacked A history, 127 had another buzz and 15 possible copies.
B was inactive or too early in its train in 2,363, with five more
excluded for history or a competing buzz. Minute or depth screens
removed 195 and earlier use of the same B train removed 132. None
of the 398 issued predictions lost follow-up or lacked training rows.

Both pinned adaptations come from [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
Burslem, Miller and Isojunno's [supplement](https://doi.org/10.17605/osf.io/g698z)
v1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Credit the Norwegian field and acoustic teams including 3S and
the authors of [T-3107](../../experiments/dc-blackfish-audit/extract/README.md)
and [T-3847](../current/norway-heading.md) for the extracts.
The scripts verify their digests. The original workspace is not needed.

These are six reused groups with overlapping training sets. We assume
the field teams' tag assignments and that marked starts and completed
durations could be recognized by decision time. Later listening may
have affected labels. We cannot check echoes, other callers, attachment
at each decision or direct arrivals. [T-385](buzz-arrival.md) already
showed how an early apparent response could precede arrival. The next
test needs synchronized recordings with a return detected on the
other tag in real time, independent wearer assignments, and concurrent
movement and prey measurements. This failure leaves a listener's use
of sound open.

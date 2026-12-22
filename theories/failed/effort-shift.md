# More strokes with less vertical movement after repeated feeding buzzes?

T-515 · @SergeyRolich with Codex · [#515](https://github.com/DenisSergeevitch/whales2human/pull/515)
· [Plan](../../experiments/effort-shift-plan.md) · [Replay](../../experiments/README.md#two-minute-stroke-and-depth-changes)

**Retire the five-point adjustment.** The second whale made more tail
strokes while changing depth less in **91/557** windows after a repeat
(16.3%) and **30/269** without one (11.2%). This difference pointed the
same way in all four pairs. Yet adding five percentage points after a
repeat and subtracting five otherwise increased forecast error on three
pairs. A difference in raw rates need not yield a useful correction to
probabilities that already account for how both whales were moving.

## What counted

This exploratory follow-up reuses the four Norwegian pairs in
[T-179](repeated-buzz.md) and [#508](https://github.com/DenisSergeevitch/whales2human/pull/508).
[#194](https://github.com/DenisSergeevitch/whales2human/pull/194) asked
whether just one of two measures exceeded its recent mean in one minute.
[#483](https://github.com/DenisSergeevitch/whales2human/pull/483) tested
stroke variability. Here the direction of **both** changes matters.

At B's minute boundary compare the next two minutes with the previous
two. Require a strict rise in total strokes and a strict fall in the sum
of the two absolute minute depth changes. Ties count as misses for the
event. Minute endpoints can hide turns. Neither horizontal distance nor
energy expenditure can be inferred. A patch of prey could prompt local
search in both animals, or B could already be changing dive phase.

Use Wensveen et al.'s [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
wearer annotations and [S164F](../../SOURCES.md#s164f-double-deployments)
deployment [checks](two-tags.md). The crews distinguished animals and the
study team assigned buzz starts independently of this forecast. A had a
marked start, then either another start or explicit zero in the next
minute, which ended 66.2–113.8 seconds before prediction per T-179.
Zero allows ongoing buzzes. These records cannot distinguish echoes,
competing marks, direct paths or travel times, or establish that B heard A.
The baseline mask can include post-exposure periods.

Hold out one pair at a time, both directions and all nights together.
Use 40 nearest windows from other pairs after scaling on training data.
Include both five-minute histories (depth, movement, strokes and earlier
buzz activity), relative depth, B's preceding two sums and the same event
over the preceding two blocks. Compare the observed fraction among neighbors
with the fixed adjustment clipped to [0,1]. Earlier responses could already
affect the histories. The score is mean squared probability error (Brier).

| Overlap start, 2019 | Repeat | Zero | History | Adjusted | Better / tied / worse |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aug 29 · 241a/b | 38/247 | 17/139 | .119208 | .119615 | 160 / 0 / 226 |
| Sep 2 · 244a/245a | 4/26 | 5/40 | .115189 | .116165 | 39 / 0 / 27 |
| Sep 12 · 255b/c | 22/166 | 3/39 | .107634 | .111570 | 58 / 0 / 147 |
| Sep 16 · 259a/b | 27/118 | 5/51 | .150610 | .147060 | 73 / 0 / 96 |

## What challenged the prediction

Equal-pair error rose from **.123160 to .123602**. Gain was −.000442
against a required +.001 and only one pair improved (three required). Omitting
one pair from the scores in table order gives gains −.000454, −.000264,
+.000723 and −.001773. The middle 95% of 256 pair resamples spans
−.003054 to +.002419. Four groups with overlapping training sets and
windows support only a sensitivity check. There is no precise population
estimate here.

* With no such shift in B's preceding block, the same predictions gained
  .000169 over 739 windows. This passed the prior-motion check, though a
  turn could already be in progress within the minute.
* Circularly shifting repeats among eligible rows within each direction
  matched or beat the gain 70/999 times. The observed gain fell below
  the 95th percentile (−.000140). Shifts preserve cyclic order but can
  change elapsed gaps and alignment with dive phase.
* At 255c row 42761, a repeat on 255b row 41751 raised .175 to .225
  without the event. At 255c row 43001, zero on 255b row 41991 lowered
  .10 to .05 when the event occurred. A repeat on 259a row 43626 did
  help at 259b row 43929 (.10 to .15). None had the prior event.

## Accounting and decision

From 8,774 B minutes on eight tags, exclude in order 1,796 for history
or period, 2,930 for depth below 100 m or last step under 10 m in magnitude,
1,587 for A's clock or history, 1,626 without the initial start and three
without one-minute follow-up. Of 832 remaining, six lacked full depth or
baseline coverage through +2 (five on 241, one on 259). No additional
stroke exclusions or abstentions. The 826 windows include 121 events.
No individual clicks were counted.

Codex [froze the rule](https://github.com/SergeyRolich/whales2human/commit/dc8d848485b1b65d810615057ba30b5005f6e791)
before scoring and adapted the #508 scripts without tuning. A separate
recount checked each selected cue, prior and outcome from source rows
and recovered the gain using the saved history probabilities. It did
not refit neighbors or supply new encounters. A decisive follow-up
needs new pairs with verified arrival times, fine-scale motion and prey
profiles to separate a new maneuver from shared search.

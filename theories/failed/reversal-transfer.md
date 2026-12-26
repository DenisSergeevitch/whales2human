# The other tag's faster clicks added 46 false alarms for four more reversals

[T-3329](https://github.com/DenisSergeevitch/whales2human/pull/3329) · @TeaOwl with Codex ·
26 December 2026 · [Plan](../../experiments/reversal-transfer-plan.md) ·
[Replay](../../experiments/README.md#t-3329-reversals-in-dominica)

**Retire this warning rule in Dominica.** After a minute of sustained
vertical travel on one tag, a tightening rhythm on the other raised
the estimated chance of a reversal. This made predictions worse on
three of four dates. With a two-second clock shift the rule looked
better on average. Five successful warnings during turns already in
progress accounted for that advantage.

## What transferred

In [T-1875](../current/level-switch.md), @loglapa found a possible
gain on one New Zealand date, sensitive to a single warning and a
one-second clock change. Here we keep the probabilities and 30 s
horizon. The four Dominica dates differ from that test. They were
already used for [depth prediction](depth-surprise.md). Pressure
lets us follow the animal even when no further clicks are listed.
This exploratory transfer leaves the original Kaikōura question open.
See [movement and hunting](../current/listener-summary.md) and
[listener forecasts](../current/listener-map.md).

At each 30 s tick on tag B, require three depths of at least 100 m
spaced 30 s apart and two steps of at least 3 m in the same direction.
Will B travel at least 3 m the other way over the next 30 s? Give
that event 10% probability, or 25% if B's last step shrank by at
least half or B's clicks tightened. Tightening means the median
of the last five intervals fell at least 10% from the previous five.
Add 15 percentage points when A tightens. For a comparison, use A
two minutes earlier instead. No probabilities were fitted.

Use 225,059 unique marks from the
[Marques supplement, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and eight [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
pressure records. Apply the [sensor limits](../../tools/s06.md) and
[clock corrections](next-click.md) before scoring. Of 8,752 directed
ticks, exclude 1,598 for coverage, 2,808 for depth, 1,133 for travel,
2,309 for insufficient regular click histories and 68 for possible
shared detections. All 836 remaining ticks have follow-up. No claim
of silence follows from a gap.

## How often the warning worked

Each cell with two counts lists the first and second recipient in
tag order. Scores are mean squared probability errors, lower is
better. Pool directions within each date and weight dates equally.

| Date | B tags | Forecasts | A tightened | Reversals | Reversals with cue | B history | Add A | Old A |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119a/b | 101/98 | 4/17 | 12/14 | 1/3 | .104158 | .104121 | .105515 |
| 2015-03-19 | 078a/c | 45/53 | 3/4 | 12/6 | 0/0 | .152347 | .157015 | .149898 |
| 2015-03-31 | 090a/b | 145/129 | 7/10 | 28/22 | 2/1 | .142628 | .143257 | .143586 |
| 2015-04-01 | 091a/b | 130/135 | 8/7 | 22/19 | 1/1 | .119849 | .120896 | .120132 |
| All | | 836 | 60 | 135 | 9 | .129746 | .131322 | .129783 |

At the 25% alarm threshold, 10 of the 60 warnings were already alarms.
The other 50 caught four reversals. False alarms rose from 95 to 141
and misses fell from 75 to 71. On 119a at 9,570 s a new warning
preceded a 29.46 m rise after a descent. At 5,100 s the same warning
preceded another 54.24 m of descent. Dropping any one date leaves
an increase in error of .000546 to .002115. Directions and nearby
ticks are correlated, with only four dates for assessing variation.

## Did the turn start first?

The baseline also beats the update when scoring prior braking
(.082792 vs .084849). A stricter onset check removes ticks where
B moved against its minute trend in the last five seconds. At nominal
timing, 57 of 62 such ticks led to reversals. Only one had the cue.

| Offset change | Ticks | B history | Add A | Old A | Ticks without prior turn | B history there | Add A there |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| −2 s | 840 | .131708 | .132459 | .134378 | 774 | .086309 | .088589 |
| 0 s | 836 | .129746 | .131322 | .129783 | 774 | .090390 | .092402 |
| +2 s | 865 | .128568 | .127789 | .129544 | 802 | .092164 | .093454 |

All dates clear the five-per-class minimum at each offset. At −2 s,
88 ticks leave, 92 enter and 88 retained ticks change cue status.
At +2 s those counts are 74, 103 and 90. These shifts are stress
tests, without evidence to prefer either clock.

**[Post hoc check](../../experiments/reversal-transfer-plan.md#post-hoc-attribution-check-26-december).**
Keep every tick. Suppress only the extra 15 points on turns under
way. At +2 s this changes five predictions, all successful warnings
(119a at 28,770 s, 119b at 3,660 s, 078a at 14,580 s, 078c at 15,210 s
and 091a at 19,350 s). The error rises to .129731, worse than .128568
from history. At the 078a tick B had already risen 1.42 m in five
seconds before rising another 37.49 m. With this guard the update
also loses at nominal timing (.131577) and −2 s (.133807).

### Could A confirm an existing warning?

In a [post hoc check by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3329#issuecomment-8090321127),
five of the ten ticks already at 25% risk with A tightening led to
reversals. Raising just those ten risks to 40% saves .000199 in
equal-date error. Keeping 25% on the one turn already under way
instead costs .000056 relative to history. We verified these changes
from the case rows. Only one of 679 ticks common to all clocks has
both warnings and no ongoing turn at every offset (090b, 1,170 s).
This subset cannot establish a reliable confirmation rule.

### Limits and verification

Codex independently reconstructed all three samples with binary
search on integer times, direct lag counting and integer percentage
errors. All 2,541 rows and the date averages agreed. This checks the
calculation on reused dates. A shared prey layer could influence both
paths. The timing screen can miss drifting copies and echoes. The
labels cannot establish production, attachment throughout, reception
or the order of arrival and turning. A decisive test needs new paired
recordings with independent source locations, measured arrivals and
pressure through the turn.

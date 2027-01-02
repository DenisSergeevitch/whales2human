# Which came first, the eleventh click or the turn?

T-3329 follow-up · [#3706](https://github.com/DenisSergeevitch/whales2human/pull/3706) · @ormeilu with Codex · 27 December 2026 · [Plan](../../experiments/reversal-clock-plan.md) at `7c1c7ecd9d` · [Replay](../../experiments/README.md#t-3329-before-the-eleventh-click)

**In all five examples behind the apparent gain, B was already travelling
the other way before the last click needed to measure A's rhythm.** That
holds on the one clock setting where the warning helped. Keep those same
trains and change the clocks, and only three of five keep that order
throughout. We cannot place the sounds at B's ears.

The main plan was committed locally before the replay. The first push
and draft followed scoring and the independent checks, including the
separately planned post hoc prefix analysis.

## The gap between a click and a forecast

[@TeaOwl's T-3329](reversal-transfer.md) asked every 30 seconds whether B,
after a minute of sustained vertical travel, would move at least 3 m
the other way in the next 30 seconds. A shortening of the last five
intervals on A compared with the preceding five raised the prediction
by 15 percentage points. The parent checked B's last five seconds at
the forecast tick. A's eleventh mark could be up to two seconds earlier.
That mark completes the ten gaps needed to qualify the train. Only at
the tick do we know that it is still the latest mark in the list and
that B meets the movement and rhythm criteria.

We took the last 10 Hz pressure sample **strictly before** that mark on
the assumed common clock. Did B travel against its earlier direction in
the second ending there? We walked back through consecutive negative
one-second estimates for up to five seconds. The lead below dates the
first detection in that run. It cannot date the whale's physical decision.
The sign can change again before the tick. Nineteen of the 79 runs at
+2 s reach the start of this search, so their leads are lower bounds.

### The five successful warnings at +2 s

Times are seconds on B's local click clock. The three signs compare the
same train at −2, 0 and +2 seconds added to the second tag's offset.
Y means opposite movement before that mark. Holding a train fixed can
move it past the forecast tick, so these rows test order only.

| B and tick | Lead before click 11 at +2 s | Opposite before 11 | First decisive click given continuation | Opposite before that click |
| --- | ---: | --- | ---: | --- |
| 119a 28770 | ≥5.01 s | Y Y Y | 9 | Y Y Y |
| 119b 3660 | 0.071 s | Y Y Y | 9 | Y N N |
| 078a 14580 | 3.077 s | N Y Y | 11 | N Y Y |
| 078c 15210 | 4.719 s | Y Y Y | 9 | Y Y Y |
| 091a 19350 | 0.666 s | N Y Y | 9 | N Y Y |

**An earlier cue remains possible.** After scoring, we wrote a
[prefix check](../../experiments/reversal-clock-prefix.md) at `9a2f104ad8`.
Once three of the last five intervals meet the cutoff, their median
must meet it too, given valid continuation of that particular train.
At 119b the lead is less than one pressure sample period. At +2 the
ninth click already settles the inequality, and B shows no opposite
travel just before that click. Only 119a and 078c keep opposite travel
before this earlier criterion on all clocks. The check assumes the
eventual train start is known. It does not show what a listener knew.

## Does removing late warnings cost the gain?

Keep every forecast. When B was already reversing before click eleven,
give no extra risk for A's tightening. Compare with B's own braking and
rhythm, and with tightening on the same A two minutes earlier subject
to the same current movement check. Both tags must be active in the
specified windows. This pairs forecasts at identical times and depths
but cannot measure a shared prey layer. Lower mean squared probability
error wins. We average directions together within date and dates equally.

| Shift | Ticks | Reversals | A tight | Withheld (hits) | B alone | Add A | Check before 11 then add A | Check then use old A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| −2 s | 840 | 137 | 61 | 5 (5) | .131708 | .132459 | .134397 | .135112 |
| 0 s | 836 | 135 | 60 | 5 (4) | .129746 | .131322 | .132191 | .130928 |
| +2 s | 865 | 139 | 64 | 8 (6) | .128568 | .127789 | .129834 | .130199 |

At +2 s the withheld updates include the five above, another hit
(090a 2730) and two false alarms (119b 24240 and 090b 9300).
Of 79 ticks with opposite travel before the mark, 63 led to reversals.
Raising B's risk there to 25% gives .122018. Adding A elsewhere raises
that error to .123285, against .123650 for old A. The original five-second
check at the forecast tick gave .129731 with A.

| +2 s date | Ticks | Withheld | B alone | Check then add A | Check then use old A |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 205 | 3 | .109744 | .112305 | .112268 |
| 2015-03-19 | 107 | 2 | .146028 | .148972 | .147570 |
| 2015-03-31 | 291 | 2 | .137792 | .139158 | .139622 |
| 2015-04-01 | 262 | 1 | .120706 | .118903 | .121336 |

Omitting any one date leaves the checked prediction worse than B by
.000708 to .002290 at +2 s. The planned comparison fails. This audit
of four reused dates cannot exclude a response.

## How centering changes the apparent order

The parent used point depths. As a deliberate timing error we moved
the one-second estimate half a second back to its center. That uses
pressure after the mark and, in 699/865 cases at +2 s, after the forecast
tick too. It changed 24 direction flags (16 newly negative), including
three forecasts. At 090a 6510 only centering calls the turn early.
At 119b 3660 and 090b 9300 it hides the earlier movement. Errors nearly
cancel in the average, .129845 versus .129834 without centering.

In 164 noiseless planted turns the trailing estimate detected reversal
0.6 s late at equal speeds and 0.3 s late at triple return speed.
It flagged 62/80 turns before the cue and 0/84 turns at or after it.
Centering gave 78/80 and 4/84 respectively, dating fast returns 0.2 s
too early. Both straight controls stayed clear. The plants check timing
arithmetic. They do not calibrate the released pressure sensor or its
unknown filtering delay.

## Data and checks

We reused 225,059 marks from the Dominica Sperm Whale Project via
Tiago A. Marques [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and eight Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
pressure records. The [plan](../../experiments/reversal-clock-plan.md)
gives the exact [clock repairs](next-click.md), [sensor limits](../../tools/s06.md)
and shared-click veto. From 8,752 directed ticks at +2 s, 1,597 failed
coverage, 2,808 depth, 1,133 trend, 2,288 rhythm and 61 the copy check.
All retained ticks had follow-up and pressure support at each clock.
The three samples overlap. Repeated tags, annotations and adjacent ticks
supply no independent replication. [T-2954](../current/paired-previous.md)
shares the 2015 dates but uses codas. [T-1875](../current/level-switch.md)
has click-linked depths on a different date.

Truncating pressure at the pre-mark sample and marks at their cutoffs
left the corresponding features unchanged. A second calculation from
the source files using rational times, binary searches, sums of ten
increments and exact losses matched all 2,541 rows, date omissions and
fixed-train flags. It checked the prefix by completing missing intervals
with the maximum permitted gap. No scoring thresholds changed.

This is an exploratory [listener](../current/listener-summary.md) timing
audit. Gaps do not establish silence. The labels cannot verify continued
attachment, separate callers, direct paths, echoes or arrival time.
Test a prospectively detectable prefix on new paired dives with located
sources, direct arrivals and measured pressure delay. Compare with B's
movement before the earliest usable cue.

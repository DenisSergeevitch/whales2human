# W03 · How late could the second voice decide?

**At most 16.8 ms remained in the tightest Dominica example** if the
second voice waited for the longest gap in the previous opening to pass.
That budget must cover both excess sound travel and reaction. We do not
know either cost. A shared schedule remains possible.

[W03](../../discoveries/paired-starts.md) rules out waiting to hear click
two in these examples under direct paths. Could B instead notice that
A's second click was late? Start a timer on A's first click. Use the
longest of the first four gaps in A's previous regular opening. If neither
A's second click nor B's start has arrived when it expires, predict that
B's next marked start within 1.5 s of A's start opens a W03 split five
(two long gaps then two short ones, exactly five clicks).

## Two races against the clock

All times are milliseconds from A's first arrival. Lines count the CSV header as 1.

| A / B on 26 March 2015 | Prior A | Timer | B starts | A click 2 | Time left at expiry |
| --- | --- | ---: | ---: | ---: | ---: |
| 1784 / 1785 | 1779 | 164.47 | 235.80 | 284.45 | 71.33 |
| 1917 / 1918 | 1915 | 122.20 | 139.00 | 254.49 | 16.80 |

With direct paths, the recorded start lag equals travel time A→B plus
B's wait and response plus travel B→recorder minus travel A→recorder.
The extra path time is nonnegative. Assuming the same timer at B, subtract
the timer from the lag for the maximum combined cost. A combined cost of
10, 25 or 50 ms leaves 61.33, 46.33 or 21.33 ms in the first case and
6.8, −8.2 or −33.2 ms in the second. These scenarios set no biological
minimum. Relative motion, indirect arrivals or incorrect click assignments
could change the calculation. A ±1 ms perturbation of either decision
margin leaves the primary classifications unchanged.

## How often was the alarm wrong?

Use all 13 [W03 pairs](../../experiments/paired-starts.csv) from
[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues), four
recording blocks on three development dates. The six May pairs use
different annotations and are excluded. Both roles had regular prior
openings by W03 selection. Only two of 13 B calls were split fives.

| Timer from previous A | Hits / alarms | Expected hits rotating B labels within recording | False alarms (A line) | Misses (A line) |
| --- | ---: | ---: | --- | --- |
| Longest opening gap | 2/3 | 0.476 | 1297 | none |
| First gap | 2/7 | 1.048 | 1297, 1904, 1906, 1911, 1914 | none |
| Longest gap anywhere, post hoc | 1/2 | 0.333 | 1297 | 1917 |

At 1297 A did switch to a split five, yet B entered 864.2 ms later with
a regular opening. The timer can flag A's own change without predicting
B's. At 1906 the first-gap alarm precedes A's second click by only
0.592 ms and can flip with 1 ms error.

**Why the sixth click matters.** After scoring, we noticed that line 1915
has a 330.45 ms final gap. Counting that tail makes the alarm 191.45 ms
too late for B and even A's second click has already arrived. This defeats
the whole-coda version in that example. It leaves the opening-only
mechanism possible on timing alone.

| March 2015 | Pairs | B splits | Opening max hits / alarms | First | Whole |
| --- | ---: | ---: | ---: | ---: | ---: |
| 19 | 2 | 0 | 0/1 | 0/1 | 0/1 |
| 26 | 10 | 2 | 2/2 | 2/6 | 1/1 |
| 31 | 1 | 0 | 0/0 | 0/0 | 0/0 |

Remove March 26 and only one false alarm and no positive examples remain.
The rotation mean sums alarms × split fraction per recording. It preserves
local prevalence but breaks alignment with A and does not control for
shared tempo changes. Overlapping histories and one positive date preclude
a reliable across-encounter estimate.

## Does the timer work again on the next call?

**Exploratory follow-up after viewing both sequences.** The original
test concerns the switch only. If B must wait out the longest opening
gap of the latest A call *on every repetition*, the next starts provide
a counterexample without assuming a minimum response time.

In each REC scan the next 16 s from the switch for up to three further
non-overlapping adjacent split-five pairs of the same roles, lag >0 and
≤1.5 s. Advance one row on a mismatch, two on a match. Compare updating
the timer each time with freezing each role's last regular timer before
the switch. Slack is the later start minus expiry, in ms.

| S01 lines | Earlier → later role | Lag | Updated slack | Frozen slack |
| --- | --- | ---: | ---: | ---: |
| 1787 / 1788 | 2 → 1 | 10.1 | −274.35 | −154.37 |
| 1919 / 1920 | 1 → 2 | 140.3 | −128.57 | +18.10 |
| 1921 / 1922 | 1 → 2 | 128.5 | −122.38 | +6.30 |
| 1923 / 1924 | 2 → 1 | 181.8 | −79.71 | +59.92 |

Rows 1786, 1789 and 1790 were unpaired. **All four starts precede
the updated deadline**, even allowing 1 ms timing error. At 1919 and
1921 the same roles continue in the original order, then reverse at
1923. Even keeping 122.2 ms fixed for role 1 leaves only 6.3 ms at
1921. At 1787 both timers fail, subject to the weaker attribution in
that recording. The two annotated first gaps there differ by 25.23 ms,
inconsistent with an exact constant-delay copy, but overlapping clicks
could still have been misassigned.

These are four selected repetitions on the same date, outside W03's
regular-history condition. They rule out using the updated timer on
every pair under the stated assumptions. They cannot distinguish a
one-time cue followed by repetition from prior coordination. No original
score changed. A separate integer-time calculation checked all four lags
and both sets of deadlines.

## Limits and next test

This is an exploratory timing bound on already selected adjacent pairs.
W03 required a future marked B call. We cannot predict whether B enters,
treat unmarked time as silence or establish improvement over B's own pace.
Roles are local annotations, with weaker attribution at 1784/1785. We
did not verify paths, echoes, hearing or identity from audio. No tag views
are added. See [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
on attribution and [#17](https://github.com/DenisSergeevitch/whales2human/pull/17)
on transfer of close starts. Neither is an independent check of this timer.

On a new localized pair, measure excess path time. If it alone exceeds
the budget, even instantaneous reaction cannot explain that case. With
continuous coverage, compare against B's previous intervals and shared
activity before selecting on a return.

[Plan](../../experiments/overdue-plan.md) · [Replay](../../experiments/README.md#overdue-click)
· [T02](shared-rhythm.md). A separate agent independently recomputed both
planned timers and enumerated rotations from S01. Counts and margins agreed.

# T-180 · An early stop was a poor cue to another stop

When one whale ended an echolocation period, would a companion still
clicking stop within about ten minutes? **None of three** early ends
predicted a stop. The second planned date failed the timing check.
Retire this forecast on the available sample. Three misses cannot rule
out coupling. [PR #180](https://github.com/DenisSergeevitch/whales2human/pull/180)
· @vezmenov · [plan](../../experiments/gulf-click-clock-plan.md).

## Can these periods share a clock?

[Hildebrand et al. Figure 8](../../SOURCES.md#s174g-gulf-trio) shows
green tag bars and black echolocation periods. Use the native columns
between the 09 and next-day 08 ticks. One pixel is 1.95 minutes. The
SWSS reports and Miller et al. document three simultaneous instruments
on 11 September 2002 and two on 14 June 2003. The second date is a new
pair for this check, with both animals in the same cluster at tagging
([Year 2 Tables 3.2.6 and 3.2.8](../../SOURCES.md#s180c-gulf-clocks)).
The 2002 animals also occur in [#174](https://github.com/DenisSergeevitch/whales2human/pull/174),
which used a different plot for an ascent test.

Differences in minutes are Figure 8 minus [Miller Table 1](../../SOURCES.md#s174g-gulf-trio),
then minus [Ward Table 1](../../SOURCES.md#s180c-gulf-clocks) for starts.
Check agreement within 15 minutes at both ends against Miller.

| Tag | On | Off | On vs Ward | Black periods | Use |
| --- | ---: | ---: | ---: | ---: | --- |
| 254a | +49.8 | +59.5 | −6.2 | 12 | Stress only |
| 254b | −12.0 | +10.0 | −12.0 | 9 | Paired |
| 254c | −8.2 | +8.0 | −8.2 | 10 | Paired |
| 165a | +142.1 | −17.9 | −8.9 | 10 | Stress only |
| 165b | −7.1 | +7.8 | — | 17 | No eligible partner |

For **165b**, Miller Figure 1 independently depicts five clicking
periods from the same recording. Their ten boundaries match one
sequence of five bars to within 4.63 minutes. Even choosing the best
sequence by maximum error, moving the chart by ±30 minutes leaves
zero of ten edges within ten minutes in those two best sequences.

For **165a**, Miller lists attachment at 13:35 local, consistent
with the field time of 18:35 UTC. Ward reports 16:06. The first
black mark in Figure 8 falls near 19:14. During the 17:01–19:01
experiment there is **no** black period on its row. Yet Miller
Figure 4 shows positive buzz rates for 165a in both the ramp and
full exposure phases (diamond). Buzzes and regular click periods
can be counted differently. Plotting, transcription, different
coverage or criteria could be responsible. None justifies treating
that empty part of the chart as silence or picking a corrected clock.

## The forecast

Use the other 27 green bars for B's baseline. They need no common
clock. At ages 5, 10, 15, 20 and 25 black columns, respectively,
3/97, 3/94, 21/91, 41/69 and 26/28 ended within the following
five columns. Smooth by adding one exit and one continuation at
each age. Omit age 30 (two examples) and one short follow-up.
A blank row without green coverage supplies no data.

On 254b/c intersect green coverage with field times, dropping one
left-censored run. Require a complete B horizon and ten recent
columns of A. Raise the forecast by .15 when A's first nonblack
column after at least three black ones was two to six columns ago.
The guard is nominal. Four minutes is close to the observed edge
uncertainty on 165b. The target is a plotted boundary. No claim
about a last individual click, hearing, or physical silence.

| B | Forecasts | Ends | After cue | Brier by age | With cue |
| --- | ---: | ---: | ---: | ---: | ---: |
| 254b | 35 | 9 | 0/1 | .130161 | .132832 |
| 254c | 38 | 9 | 0/2 | .063727 | .065560 |

At B columns **273, 286, 333** (zero based), the probabilities rose
from .237, .042, .040 to .387, .192, .190. All three bouts continued.
Only the first two had already been running for three columns at the
donor boundary. At a .5 cutoff both forecasts missed the same nine
decisions. Equal-recipient Brier rose from **.096944 to .099196**,
versus .125489 always adding .15. The upper tail for saving against
999 circular donor shifts was .325. Removing the exposure window with
15 minutes of padding left 50 decisions, .069183 versus .071804.
Shared dive phase and disturbance remain plausible.

Changing the ink threshold from 80 to 64 or 100 and shifting donors
by one pixel all retained the loss. [After scoring](../../experiments/gulf-click-clock-plan.md),
move just 254c against 254b to cover the discrepancy seen on 165b.

| Columns | −3 | −2 | −1 | 0 | +1 | +2 | +3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ends after cue | 1/6 | 1/5 | 0/3 | 0/3 | 0/3 | 2/7 | 4/11 |
| Brier saving × 1,000 | −2.96 | −3.34 | −3.02 | −2.25 | −2.25 | −.61 | −.49 |

## Why a timing control is insufficient

Including the two suspect devices, average the available donor
forecasts for each B decision. Weight recipients then dates equally.
On the unchanged chart, 2002 saved .000002 (125 decisions) and
2003 lost .009859 (107). Translating 254a and 165a by the published
start differences of −56 and −151 minutes rounded to columns gave
losses of .000133 (123) and .000270 (108). Different coverage changes
the opportunities.

That last two-date comparison beat most shifted controls (tail .038).
It **still lost** to B's age, .081335 against .081133. Neither clock
choice supplies evidence for the forecast. Seek common event timestamps,
movement and explicit criteria for gaps on new paired days.
[Reproduce and list every case](../../experiments/README.md#gulf-click-clock-test).

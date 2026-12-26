# T-640 Can depth rule out an apparent caller switch?

**Open.** None of 27 switches violated the planned vertical path
bound. Reversing the two credits failed it 11 times, all in one
recording. Those 11 still fail with the depth differences set to
zero. The delay carries the distinction here. Depth adds no exclusions
at the primary allowances.

@TeaOwl with Codex ? exploratory ? [Plan](../../experiments/vertical-path-plan.md)
? [Replay](../../experiments/README.md#t-640-vertical-path).
Following [T-297](pair-range.md), [#395](https://github.com/DenisSergeevitch/whales2human/pull/395)
and [#606](https://github.com/DenisSergeevitch/whales2human/pull/606),
test a necessary condition for treating the next linked coda as a
second animal's action. Unlike [#638](https://github.com/DenisSergeevitch/whales2human/pull/638)
this needs two calls and no smooth delay trajectory. The same Dominica
Sperm Whale Project recordings have been studied before.

## A bound without a clock intercept

Suppose A calls first and B calls second. Take the interval between
the two starts on A's recorder minus the corresponding interval on B's.
This D cancels constant clock offsets. At constant speed c, cD is the
sum across calls of other-tag path minus own-tag path, up to errors.

At each click use each tag's depth at its own arrival, floored to
the preceding or coincident 10 Hz sample. Let z be the absolute
difference minus twice the per-depth allowance e, clipped at zero.
If the source is at most r metres from its own receiver at arrival,
the other path is at least max(0,z-r) by vertical separation and the
triangle inequality. Hence other minus own is at least max(-r,z-2r).
This argument needs no horizontal positions or simultaneous arrivals.

With corrected gaps z and w, let L be c times D plus the time
allowance converted to metres. Require

    max(-r,z-2r) + max(-r,w-2r) <= L.

Expanding both maxima gives the minimum r for this inequality alone,

    max(0, -L/2, (max(z,w)-L)/3, (z+w-L)/4).

Use 1500 m/s, 0.5 m per depth including sampling error, 1 m for r
and 0.5 ms per timestamp times four plus 100 ppm of the longer
recorder interval. All are sensitivity settings. No calibration
establishes these values. A pass does not construct a joint trajectory,
identify a direct arrival or exclude another source, echoes or label errors.

## What qualified

Use [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) roles,
[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) date join
and [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) v2 pressure.
The parent reader starts with 3,840 rows. On five anchored tag pairs
368 candidate links have equal counts of at least three and every
gap within 2 ms (strict). Exclude 33 outside the modal window, 51
with two wearer credits, 111 with neither and 21 with competing
clicks. This leaves 152 directed links.

Among 147 successive link pairs, 39 miss the positive eight-second
window on one or both clocks, zero more cross recording boundaries
and 81 keep the same wearer. All 27 remaining switches have depth
coverage before the release cutoffs. They use 35 distinct linked
codas, 19 used twice. No switch qualified on 19 March 2015 or 12 May
2016. Missing calls cannot establish silence. Selection uses both
complete click patterns retrospectively. No predictive model was fit.

| Date | Switches | Ideal failures | Primary failures | Reversed failures | Click choices |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 April 2014 | 3 | 1 | 0 | 0 | 45 |
| 31 March 2015 | 1 | 1 | 0 | 0 | 25 |
| 1 April 2015 | 23 | 6 | 0 | 11 | 575 |

The ideal column sets all errors and r to zero. With planned errors
even r=0 passes all first clicks, as do 2, 5 and 10 m and the wider
scenario (1536 m/s, 1 m per depth, 5 m radius, 1 ms per timestamp,
200 ppm). Omitting a date leaves zero primary failures among 4 to
26 switches. Without April 1 neither orientation fails.

On S01 rows 2265/2553 then 2266/2554 the credited D is +0.5 ms,
or 0.75 m against 1.221 + 1.097 m before allowances. The ideal
bound fails. At 2734/2804 then 2735/2805, D is +5.2 ms and
depth gaps are 2.429 and 2.442 m. The reversed credits would
require at least 2.327 m for r under primary errors. Nearby
2722/2792 then 2723/2793 need only 0.919 m reversed, so both
orientations pass at 1 m.

## How much of the agreement repeats?

[After scoring](../../experiments/vertical-path-check.md) we checked
the sign separately. All 645 choices of one corresponding click
from each coda give positive D and pass the credited bound.
Only 11 switches keep D above the timing allowance for every choice.
Eleven fail the reversed bound for every choice. The first-click
reverse failures all come from sw091a003_15145 and sw091b002_13142.
Removing intervening starts on either tag leaves 26 switches,
630 positive choices and the same 11 reversed failures.

Flip credits together for switches sharing a link, then separately
by recording pair or date. Only one orientation assignment at each
scale keeps all 27 first-click signs positive. The number with no
bound violations is 32/256 for eight chains, 16/32 for five recording
pairs and 4/8 for three dates. These conditional sensitivity counts
cannot be read as independent trials or randomization probabilities.
Role assignment itself may use correlated acoustic evidence.

On independent encounters, synchronize the two receivers, localize
both sources and measure tag positions. Test whether a newly credited
switch violates this bound at measured errors and whether adding depth
rules out any reversal that timing alone permits. Until then a compatible
delay cannot show that the second whale heard or responded to the first.

## Could a surface reflection reverse the credits?

The [April surface-path audit](../../experiments/recheck-reciprocal-surface-path/README.md) ([#3193](https://github.com/DenisSergeevitch/whales2human/pull/3193)) reconstructed 19 switches from S19A. Reversed credits failed the direct bound in 10 switches from the excerpt pair that carried the earlier direct failures. All 10 passed the necessary bound if an own-side arrival could be a surface reflection. Exact single-reflection fits required 154.4–191.2 m of horizontal separation. No such fit worked at 100 m or less, and the separation was unmeasured. None of the eight switches with pulse-spacing support for both credits excluded a reversal under the direct model. Blind direct-path picks and independent separation at the call times would distinguish these alternatives.

## Can one geometry explain adjacent switches?

[#3201](https://github.com/DenisSergeevitch/whales2human/pull/3201) · @alitsvin with Codex · exploratory check on 1 April 2015. The [surface reflection test](https://github.com/DenisSergeevitch/whales2human/pull/3193) found examples for separate switches. Adjacent switches share a call, which must keep the same path. We used one clock offset per connected run, testing the first marked click of each coda after the run ended. Three runs contain at least two switches, covering 18 of 19 switches.

With [constant horizontal separation](../../experiments/id-bandcopy-jointpath.md), both role assignments fit the eight-event and three-event runs. In the ten-event run neither fits at 1 ms. The smallest worst timing errors are 1.230 ms for listed and 4.364 ms for reversed roles. Allowing [separation to change](../../experiments/id-bandnull-jointpath.md) admits both. The smallest required span of horizontal separation in the longest run is 1.04–1.06 m for listed and 40.37–40.39 m for reversed roles.

These are model requirements. The separation was never measured. Both checks assume a constant clock offset within each run, point depths, a source at the credited tag, a direct path to the other tag and a flat surface. Neither test establishes identity or a response. Independent range measurements and calibrated clocks could distinguish these explanations.

### Sensitivity to marking and clock error

The [five separate click positions](../../experiments/id-bandnull-jointpath-ordinal.md) show that the small variation required under the listed roles depends on using first clicks. Each later position alone permits constant separation. The reversed roles require more than 40 m of variation at every position in the longest run.

[Fitting all five clicks together](../../experiments/id-jointpath-all.md) with one separation and path choice per coda leaves both assignments feasible. The listed roles fit within a 1.50 m span and the reversed roles require at least 43.97 m. Separately, [widening first-click timing allowances](../../experiments/id-bandcopy-jointpath-drift.md) by up to 200 parts per million on each clock still requires at least 29.86 m for the reversed roles. This last calculation relaxes the timing constraints and does not estimate actual clock drift.

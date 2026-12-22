# T-300 · Let the whale set the forecast time

20 December 2026 UTC · @lazarevtill with OpenAI Codex

[The last test](../theories/failed/buzz-origins.md) could associate
two adult marks with one calf peak by moving minute boundaries.
I know those outcomes, the six April events, earlier Gulf matches
and both May examples. I have not counted movement-triggered alerts
or inspected pitch at these alerts. All three dates are exploratory.
No new cutoff will be optimized on these dates.

## Question

Once B begins to slow down, does a previous feeding buzz from A
increase the chance B reverses in the next 60 seconds? The change
may already be predictable from B's motion alone. A common dive phase,
prey or noise can also change both whales. Keep the [previous acoustic
admission test](buzz-slowing-plan.md) for any newly located recording.
Search other public archives, supplements and PRs after #410. Hold
any verified pair apart by date. Without verified pairs no forecast
about actual arrival can be scored.

## A pressure alarm, independent of sound

On the [same three records](../SOURCES.md#s300p-paired-recording-search),
use the previous B/C/A alignment and corrected May clock. Check each
Gulf pressure tick (3 s) and each whole calf second, rounding each
boundary down to the most recent sample. Use full five-minute coverage.
The first time the fraction travelled in the final 15 s of the last
minute falls from ≥.25 to <.25, B has just dropped below its own
minute average. Require the preceding tick to have the same direction
and ≥20 m in its minute. Use the [original guards](buzz-turn-plan.md)
at t (two prior minutes, depth, ongoing motion and extreme) and the
[extra pre-cue minute](buzz-slowing-plan.md). No crossing on a tie
at t. Use no sound or outcome to trigger. Suppress further alerts on
that recipient for 60 s so the forecasts do not overlap. Also try
300 s for disjoint histories. The extra minute could exclude nearly
every change of dive phase. Separately drop just that guard at 60 s.
Do not let either diagnostic replace the first result.

At each retained t score the same 60 s reversal from all pressure
samples. Flag a visible mark during [t−180,t−120) on exactly one
companion. Exclude two marked companions from prediction. A blank
is an unmarked plot window. Preserve April (recorded on calf, adult
uncertain), May (adult tag only) and Gulf (candidate creaks) separately.

## Predict every alert

Match motion across dates without using any outcome from the test
date. Take the ten closest alerts from the other two dates combined,
or all if fewer, with the same travel direction. Include all donors
regardless of labels. Use summed absolute differences in depth / 100 m,
prior two signed minute changes / 40 m each, last 15 s change / 10 m,
final fraction / .10 and pre-cue fraction / .10 (omit the latter if
dropping its guard). Break ties by date, recipient, time. Base risk
= (turns + 1) / (donors + 2). Abstain if there is no donor. Compare
with multiplying odds by 1.5 on marked alerts. Score mean squared
probability error by date over all scorable alerts and on marked
alerts alone. Give every marked locator and every missed reversal.
No selective conditioning on discordant outcomes. This is a new
forecast on examined dates. The old matched results stand.

Break timing by shifting the marks together within the observed span
of each date, every nonzero 60 s multiple less than that span, wrapping
at the ends. Keep pressure and forecasts fixed. Include ±5 minutes
explicitly. Check exclusions, omissions, gain against these controls,
and whether any apparent support stems from one animal or known
examples. Controls can change the number of marked cases. Require at
least 10 marked alarms with ≥2 marked turns across ≥2 recipients and
≥2 dates to judge proxy performance. Nonpositive equal-date saving
with support retires this adjustment. A candidate would need ≥.01
saving, positive after dropping any date and better than 95% of
within-date shifts on each supported date. Otherwise inconclusive.
No pooling for a claim about hearing.

## Look for a response already underway

On both calves use the median released pitch in the last 10 s ending
at t. Check radians and sign against actual sustained travel without
fitting. Count how often B is already tilted in the opposite direction
on marked turns, and compare marked turns to alerts without plotted
marks. Independently of donor availability, trace alarms whose next
minute contains the [known 2727.52 s peak](../theories/failed/buzz-origins.md#inspect-the-turn).
Check which adult proxy, if any, the fixed alarm admits. Inspect the
same timing around each of the six adult buzzes on calf A's tag.
A released pitch trace may be smoothed and is diagnostic only.
Recount the alarm times, cue labels and turns independently from
the original files. Keep dates separate and show uncertainty through
timing controls and omissions. There is no independent replication.

Replay from the root with the same pinned environment and external inputs,
`python -m experiments.buzz_braking GULF DOMINICA`.

## Challenge the apparent May gain

[First plan](https://github.com/lazarevtill/whales2human/commit/e5eb162c7d59e5cc6f31f6f64712d751916a6e2a)
· [first scorer](https://github.com/lazarevtill/whales2human/commit/ca6226465df6f8439bb1b1eaa03440d7926bfa5c).
Of 97 scored alerts 22 were marked. Gulf and April worsened,
May improved and the equal-date saving was .008837. Two of four
marked and one of two unmarked May windows turned. The apparent
gain could simply come from raising forecasts that are too low
throughout that date. The following checks are post hoc on the
primary 60 s alerts only. They cannot rescue a discovery.

1. Raise odds everywhere by 1.5 without reading a mark. Also
   spread the original total increase in probability equally over
   the date's scorable alerts. This latter diagnostic knows the
   day's total and is no prospective rule. Enumerate all ways to
   place four marks on the six May alerts, then restrict to keeping
   the same number at each base risk. Measure the fraction matching
   or improving on the actual gain. The alerts are correlated. This
   is a count of rival assignments, not a probability of chance.
2. The 2728 s alarm came just after the previous maximum at
   2727.52 s, and 11935 is near file minute 199, also seen. Exclude
   each marked May hit and then both from scoring, without refitting.
   On each date vary all cue times together from −20 to +20 s in
   whole seconds, retaining the original plot and pressure coverage.
   Exclude alarms whose shifted cue windows are not covered. Count
   alerts with the same single source on every shift. This is a
   sensitivity scale as before, not an error bound.
3. At each marked turn measure the largest previous 15 s excursion
   beyond the alarm depth and the time and excess of the next
   extreme relative to that earlier one, oriented along travel.
   Require a strictly new extreme in the future as a diagnostic of
   a fresh turn. Keep the original forecasts unchanged. Also ask
   what remains after requiring a further 2 m (same scale as the
   pre-turn guard). Count changes on both sides, score both. Inspect
   the last few seconds of relative motion and assess the assumption
   that pitch sign is reliable on the published recording interval.

## How much timing uncertainty actually matters?

None of the 11 always-marked alerts turned under the ±20 s check.
This stress scale may dwarf the timing error. Do not treat it as
an estimate. For every identified change in a marked turn print the
nominal proxy time and margins to both cue boundaries. Count the
same supported labels and outcomes at ±1 s and ±5 s for scale.
Check May's two hits under the measured coda clock differences
(109.24–109.38 s instead of 109) and the earlier literal symbol
centres. Those two clocks are not equally plausible. Give all six
May outcomes and scores with both readings. For the three nominal
marked hits show whether the interval between the **earliest**
and **latest** visible dot or symbol stays inside the cue window
where such a duration exists. No inferred pulse matches.

## A ranking check independent of the size of the boost

The May alarms were assigned just two probabilities from motion.
Both higher-risk alerts turned and were marked. At the lower risk
neither marked alert turned and one blank did. Thus the gain may
only correct low base probabilities. I have seen all five reversals
and the forecasts. This final challenge is retrospective.

Enumerate all pairs of primary alerts on the **same recipient**,
same direction, same risk from movement, with exactly one mark and
one turn. Count the winning side and the maximum number without
reuse. Repeat with ≥300 s separation and, as a diagnostic, allowing
all recipients on a date. Do not pair across dates. Test whether
**any** fixed conditional probability above .5 for the marked
member could beat a fair tie on each date. Report undefined cases.
For May also measure every turn vs non-turn rank at the original
1.5 multiplier with half credit for ties, including unequal risks,
and check how any upward boost could change the ordering. These
are bounds on this finite sample, not population claims or a
new probability model. Independently recount the ranks.

## Decision and independent replay

[Calibration plan](https://github.com/lazarevtill/whales2human/commit/149a7e12e7c279330d424be8f38c3a0956208ea7)
· [Timing plan](https://github.com/lazarevtill/whales2human/commit/28efb0e4a7811f0d58e436dd523931893f1127b0)
· [Ranking plan](https://github.com/lazarevtill/whales2human/commit/541a21f7e8f0c2758c2bf171f002a1b692123c79)
· [Report](../theories/failed/buzz-braking.md).
Keep the proxy result inconclusive. The probability gain of .008837
missed .01 and depended on May. Every positive odds boost breaks two
May ties against a turn with no offsetting ranking gain. Do not choose
a new weight or call it a test on verified arrivals.

Codex independently reconstructed the input series from PDF operators,
the [other Gulf detector and depth reader](buzz_turn_check.py) and
the original pressure files. Build vectors at absolute seconds,
check signed displacements and quarter-minute inequalities before
sampling the history and outcome intervals. Apply the refractory
period sequentially. Sort the city-block distance matrix from an
independently ordered table to find the reference outcomes. Test
membership by reducing the elapsed time since a mark modulo the
record length. All 101, 57 and 181 alarms, nominal cue labels, turns,
base forecasts to six decimal places and nine shift tail counts
agreed. The later extensions left those log lines unchanged.

Recomputed the three primary scores and all 15 May assignments
with rational probabilities. Counted every turn versus non-turn
pair, checking the ordering by odds. Enumerated subsets of all
tied-risk edges to check the sparse matching bounds and read the
May extrema again by integer 25/2 indexing. No discrepancies.
The independent arithmetic used the same observations. A clean
export in the pinned environment reproduced the final log byte for byte.

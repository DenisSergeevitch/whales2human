# When both whales are searching, does a switch to buzzing predict an end?

[T-360](https://github.com/DenisSergeevitch/whales2human/pull/360) · @TeaOwl with Codex · exploratory
· [Plan](../../experiments/joint-search-plan.md) · [Run](../../experiments/README.md#t-360-joint-search)

**Retire the positive prediction.** On 1 July the second tag's regular
train ended in 5 of 77 matched cases after a switch on the first tag.
Its matched continuation rate was slightly higher. On 5 July endings
were more frequent after switches. These are the same two pairs as
[#350](https://github.com/DenisSergeevitch/whales2human/pull/350),
where buzz starts beat new regular starts by 4.94 and 4.83 percentage
points but preceding activity separated the arms. Here both start in
regular trains. The control keeps the same train going. The prediction
clock also changes, so we cannot attribute the difference to a single adjustment.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* With both regular trains screened as in the table of checks below, 1 July gives +0.35 points in place of −0.26 and 5 July +2.18. By the plan's own rule the prediction is then neither retired nor a lead, but inconclusive. In 20 copies that lack as many trains drawn by lot both dates are above zero six times, and in 20 more that keep the doubtful ones six times ([T-5512](../../experiments/norway-trains/README.md)).

**Could the buzz have arrived in time?** The [timing audit](../../experiments/joint-search-arrival/README.md)
by @ivan-magda with OpenAI Codex ([#5025](https://github.com/DenisSergeevitch/whales2human/pull/5025), 29 December 2026)
reproduced both scores. On 5 July, even a sound made at the start of
the observation window would arrive after the deadline in all 2,894
eligible windows on the estimated tracks. That includes all 14 endings
after a switch and all matched controls. On 1 July, two of five endings
still allow arrival of the buzz itself. These bounds depend on reconstructed
positions and clock allowances. Earlier sounds and shared hunting conditions
remain possible explanations.

## What could be predicted?

Use Isojunno and colleagues' [S299R](../../SOURCES.md#s299r-regular-search-trains)
audited marks (methods lines 143–148 and 223–228), [S101C](../../SOURCES.md#s101c-clock-comparison)
origins and [S101T](../../SOURCES.md#s101t-paired-tag-times) bounds.
Keep both directions across midnight together per deployment date in
2017. No fitting. Of 2,930 rows, remove 43 zero durations at millisecond
resolution and 11 repeated marks. The remaining 2,182 regular and
694 buzz intervals have no within-tag overlaps.

Every five seconds from age five of B's regular train, call the time s.
Both tags must be in regular trains started in joint coverage. At s+7
compare two histories while the original B train is still active.

* A's next mark is a buzz starting in (s,s+5], within a second of
  the regular train ending, and active at s+7.
* A's original regular train remains active at s+7.

Predict B's marked end in (s+7,s+12]. For each switch average the
outcome of continuation windows on the same B tag in the same 200 m
B starting depth band and same A and B age bands at s (cuts 15, 30,
60 and 120 s). Remove windows sharing either original train with
that switch. Average differences equally across matched switches.

| B tag | Regular trains | Outside coverage or insufficient follow-up | No eligible A | Missing depth | Other A path | Switch | Continue |
|---|---:|---:|---:|---:|---:|---:|---:|
| 182a |492|3603|1439|0|121|41|2077|
| 182b |334|49|3422|0|160|48|2051|
| 186a |754|1638|2428|0|182|98|1639|
| 186b |602|656|1923|1|243|25|1634|

After the train column counts are windows. Before conditioning on B
survival, the following counts show when B had already stopped.

| Date and A path | Windows | Distinct B / A trains | (0,5] | (5,7] | (7,12] | Later, seconds from s |
|---|---:|---:|---:|---:|---:|---:|
| July 1 switch |89|65 / 89|8|1|6|74|
| July 1 continue |4128|323 / 307|246|91|228|3563|
| July 5 switch |123|103 / 123|11|11|15|86|
| July 5 continue |3273|507 / 490|357|123|341|2452|

## Matched results

| Date | At risk | Matched switches | Ends | Switch | Control | Difference, points | B=a / B=b, points |
|---|---:|---:|---:|---:|---:|---:|---:|
| July 1 |3871|77/80|5|6.49%|6.75%|−0.26|+1.84 / −2.01|
| July 5 |2894|97/101|14|14.43%|11.79%|+2.64|+1.40 / +8.08|

Matched sets cover 235 / 313 B trains, 279 / 349 original A trains
and 125 / 142 distinct ending B trains across both arms. Both dates
clear the floors of 15 switches and five endings. The 1,965 / 1,164
distinct control windows appear up to seven / six times. For example,
at age 195 s of 182a train 41942, A switched from 47001 to 16007.
B ended 3.6 s after the decision (2/42 controls). At age 60 s of
41613, A switched from 46692 to 15849 and B continued another
59.1 s (2/32 controls ended). B train 41722 contributes twice.

| Check | July 1, points | July 5, points |
|---|---:|---:|
| B ends in first five seconds from s |+2.78|−2.70|
| B ends by decision |+1.80|+1.42|
| Also match A starting depth |−0.91|+2.31|
| Starting depths within 100 m |+3.35|+12.80|
| Both regular trains ≥5 detections at ≤5 Hz |+0.35|+2.18|
| End with B buzz start within one second afterwards |−0.69|+0.22|
| Remaining ends |+0.43|+2.42|
| Omit one occupied ten-minute decision block (47 each) |−1.67 to +0.76|+1.43 to +4.47|
| Move tag a ±1 and ±2 s in both roles |−0.72 to +0.35|+1.02 to +3.92|

The first two rows use later A information for diagnosis only (86 / 117
matched). Early differences already exceed the primary contrast on
July 1. Close depths leave only five switches and four endings on
July 5. Detection totals require hindsight. A nearby buzz may have
an intervening mark. Each ending subtype retains the full denominator.

Shifting tag a by ±10 through ±120 s in one-second steps reached
the observed contrast 66/222 and 17/222 times. Combining offsets
independently across dates reached the equal-date +1.19 points in
4,062/49,284 pairs (8.24%, above the planned 5% cutoff). Shifting
changes coverage and alignment with common events. This is a timing
check. The offsets share data and provide no independent trials.

## After scoring

Starting each grid at five seconds plus a common offset gave positive
differences for 26/50 phases on July 1 (−2.59 to +4.35 points, mean
+0.28), 48/50 on July 5 (−0.76 to +6.51, mean +3.13), and 26/50
on both. All mark boundaries and time cuts lie on tenths of a second.
Half-open occupancy, age bands and inclusive outcome deadlines take
their new values at the boundary. Just inside each interval the only
potential change is loss of exact coverage through s+12. Removing
those ties changed no scores. Thus these 50 phases cover the cycle.

| Original grid | July 1 | July 5 |
|---|---:|---:|
| First matched switch per B (55 / 83), points |+3.22|+1.22|
| Equal weight per control B train within switch |−4.29|−1.08|
| Both changes |−0.57|−2.11|

Long trains supply more control moments. Averaging first within each
train asks about a typical contributing train and uses its eventual
window count. This retrospective check shows why weighting matters.

The labels assign activity by tag. Real-time recognition is assumed.
No direct paths, echoes, travel delays or reception by B were verified.
Depth at onset gives little information about distance at decision.
Shared prey, dive stage and exposure can explain coordinated changes.
An annotation ending establishes neither silence nor a change in motion.
Two dates leave population uncertainty unresolved. A new test needs
independent pairs, measured arrivals and ongoing movement and prey
context before the switch.

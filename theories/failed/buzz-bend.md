# A feeding start on another tag did not reliably mark a change in vertical speed

[T-379](https://github.com/DenisSergeevitch/whales2human/pull/379) · @TeaOwl with Codex
· [Plan](../../experiments/buzz-bend-plan.md) · [Replay](../../experiments/README.md#t-379-vertical-speed)

**Retire the prediction.** When one whale began a feeding buzz during
another's pursuit, the second whale's vertical speed changed more
after the start than before in 12 of 18 cases on the 2005 recording
and 3 of 7 on July 5, 2017. Matched control rates were 50% and 60%.
On July 1 all three scored cases favored the prediction. That date
fell short of the five cases required for a decision.

## Which change can we time?

Use Isojunno and Miller's [S101B](../../SOURCES.md#s101b-buzz-tables)
audited starts and half-second mean depths. Follow the
[#119 clock correction](buzz-peaks.md) and
[#236](mid-buzz.md) joint windows, with [S101C](../../SOURCES.md#s101c-clock-comparison)
offsets and [S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and [S101T](../../SOURCES.md#s101t-paired-tag-times) deployments.
Keep both roles and overnight recordings together on each date.
No fitting. This is an exploratory reanalysis. #236 measured absolute
displacement after changes in click rate. Here the event is the
first marked start on any other tag A strictly inside B's buzz.

At that start s, predict an increase in the magnitude of B's change
in vertical speed. Use the last five complete half-second bins before
s and the first five complete bins after s, skipping the straddling
bin. For depths z1, z3 and z5 in either window the two signed
one-second speeds are z3 − z1 and z5 − z3 in m/s. Take the absolute
difference. A win means this difference was larger after s, with
half credit for equality. This measures variation within each window.
It can miss a single step between them or count a turn already in
progress. We cannot date the onset of a response from these summaries.

Prediction assumes recognition at the recorded start. Scoring requires
B to continue long enough to supply the later bins. Restrict bins to
one B mark inside joint coverage. Use the first opportunity even if
ineligible. We do not know whether B heard A, the propagation delay,
or whether any competing sounds or echoes were misassigned by the
source annotation. The animals could share prey or dive stage.

| B tag | Buzzes | No other start inside | Missing pre | Missing post | Scored | Extra starts ignored |
|---|---:|---:|---:|---:|---:|---:|
| 199a |143|121|5|4|13|4|
| 199b |201|190|5|1|5|0|
| 199c |242|237|1|4|0|0|
| 182a |142|138|1|0|3|0|
| 182b |88|87|0|1|0|0|
| 186a |188|176|5|1|6|4|
| 186b |278|273|3|1|1|0|

Of 1,282 B buzzes, 60 contained another start. No first starts tied.
The last column counts additional A marks within those same buzzes.
Every one of the 28 fully measured cases had five controls and a
distinct A mark. No cue outcome tied. Reweighting by A changes nothing.

## At the same stage of a different pursuit

Copy the elapsed number of full bins and the sub-bin offset onto
other buzzes of B. Require the same coverage and no other-tag
marked start within five seconds either way. This is a retrospective
comparison with no inference of silence. Choose the five closest
windows by summed absolute differences in last depth / 200 m, each
pre speed / 1 m/s and mean pre click rate / 20 Hz. Earlier starts
break ties. Give each cue one vote against its controls' mean.

| Deployment | Mean change before → after, m/s | Wins | Control wins | Distinct controls / max uses | Difference, points | Drop one A, points |
|---|---:|---:|---:|---:|---:|---:|
| July 18 2005 |.116 → .170|12/18|45/90|57 / 4|+16.67|+12.94 to +22.35|
| July 1 2017 |.019 → .238|3/3|8/15|12 / 2|+46.67|+40 to +50|
| July 5 2017 |.074 → .052|3/7|21/35|23 / 3|−17.14|−26.67 to −6.67|

A date needed five matched B and three distinct A. A tie or loss
to either half or controls on an adequate date retired the rule.
The 2005 gain was concentrated on B = 199a (10/13 vs 47.69%).
For 199b it was 2/5 vs 56%. On July 5, 186a gave 3/6 vs 60%
and 186b gave 0/1 vs 60%. The deletion ranges reflect local
sensitivity. Reused marks and just two adequate dates limit inference.

At sw17_182b_27, B = sw17_182a_24 went from .002 to .246 m/s
against three control wins in five. At sw17_186b_246, B =
sw17_186a_181 fell from .091 to .025 m/s. Even tiny differences
score a full win, as in sw05_199a_61 (.13343 to .13365 m/s).

## Timing checks

| Rebuild | 2005 | July 1 | July 5 |
|---|---:|---:|---:|
| Post window two seconds later |0 (14)|+46.67 (3)|−20 (6)|
| Tag a clock −1 s |−2.50 (20)|+40 (3)|+10 (6)|
| Tag a clock +1 s |0 (18)|0 (3)|−3.33 (6)|

Entries are percentage point differences against controls, with
matched counts. Moving tag a changes both roles. Separately, moving
all other-tag starts relative to each B by ±10 through ±60 s without
wrapping reached the actual difference 9/102 and 80/102 times on
the adequate dates. Combining shifts independently reached the
equal-date −0.24 points in 4,554/10,404 cases (43.77%, cutoff 5%).
These shifts change eligibility and supply no independent encounters.

### How much depends on the half-second bins?

After scoring, move every other-tag onset relative to each B within
±1 s. All input boundaries fall on a 10 ms grid after millisecond
rounding. Membership and bin selection can change at a boundary.
Between boundaries, copied offsets and other-tag starts move together,
leaving control exclusion and feature distances unchanged. Check each
boundary and one midpoint per interval. The 401 positions per date
represent possible alignments, not measurements of clock error.

| Date | All matches, point range | First tested tie or sign change | Fixed A/B pairs | Pairs changing win status | Fixed pair range, points |
|---|---:|---:|---:|---:|---:|
| 2005 |−2.22 to +31.76|+210 ms|14|11|−5.71 to +37.14|
| July 1 |−26.67 to +46.67|+215 ms|3|3|−26.67 to +46.67|
| July 5 |−40 to +10|+515 ms|6|6|−36.67 to +10|

Even holding the A/B identities fixed, **20 of 23 pairs changed
their win status** somewhere in the sweep. Controls were rematched.
For example, in 2005 at +205 ms the rule won 14/19 times. At
+210 ms it won 10/19 and tied controls. Those five milliseconds
change which half-second averages enter the calculation. They
cannot resolve a five-millisecond behavior. A decisive new test
needs measured arrivals and continuous higher-rate pressure on
independent pairs, including motion after B stops buzzing.

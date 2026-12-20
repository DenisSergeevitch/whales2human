# Does a longer buzz predict a longer pursuit on the other tag?

## Recording origin results

**Use these scores in place of the attachment-clock forecasts below.**
The [#148 audit](https://github.com/Waland2/whales2human/blob/ab7287907f9caadc40b7b5cbaecb8e9687e6e2b1/theories/failed/buzz-strokes.md#why-the-clock-matters)
reports that 141 of 141 covered 182a starts match minute counts on
recording time versus 21 on attachment time. I used its offsets
([S148M](../../SOURCES.md#s148m-norwegian-minute-records)) as inputs,
without independently rederiving them. Apply -282, 0, 0 and +5 seconds
respectively to the starts from the 182a, 182b, 186a and 186b attachment
calculation. Keep coverage bounds fixed. Minute agreement cannot resolve
subsecond order, travel time or identity. No independent encounters added.


Seven of 15 old July 1 cues ended after target onset. For example,
sw17_182b_83 ended 248.5 s after sw17_182a_77 began. One of 27 on
July 5 led by only 25.4 s. The original distant-case improvement on
both dates no longer beats rotation on both days. The 2005 transfer
remains reported because it was run in response to the earlier result.
A common two-hour clock difference cancels from 2005 relative times
including the coverage bounds.

Of 696 starts, 178 failed B history and 479 failed cue timing. The
39 remaining leads were at least 30 s to microsecond precision.
A decimal reconstruction matched all assignments and losses at this
precision, including six guard cases and the 86 movement forecasts
across three dates.

| July | Layer | n | History s | Cue s | Rotated s | Wins vs history |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | near | 6 | 2.425 | 2.627 | 2.252 | 3 |
| 5 | near | 5 | 11.080 | 12.870 | 12.840 | 1 |
| 1 | far | 8 | 7.300 | 6.266 | 6.017 | 5 |
| 5 | far | 20 | 12.2925 | 11.219 | 11.388 | 13 |

**The near rule failed both days.** Removing any one near donor
left losses against history of .048 to .313 s and .716 to 4.153 s.
The three trend-guard cases per day lost .171 and 3.508 s. Each
guard has a singleton direction without a rotation. For sw17_182a_4
the cue increased error from .200 to 1.175 s.

Movement MAE (history, cue, rotation) was .44965, .49251, .50679 m/s
on July 1 (14 cases) and .24285, .23518, .25170 on July 5 (25).
Guard gains were -.07143 and +.01419. Dropping each recipient gave
history gains from -.06667 to -.02500 and -.03131 to +.05728.
The movement rule still fails on July 1.

**Boundary sensitivity added after replay.** The CSV decimals give
29.9999999999985 s from sw17_182b_65 end to sw17_182a_64 start.
The original floating calculation accepts this nominal 30 s lead.
Dropping equality at microsecond precision gives July 1 near MAE
2.925 vs 2.620 history and 2.620 shifted (five), and movement MAE
.50252 vs .46405 history (13). The verdict holds.

## Historical analysis using attachment times

**T-123 failed on these two pairs.** When the last recorded depths
were similar, using the intervening buzz beat the recipient's own
history on July 1 only. Replacing it with other buzzes from the same
animal gave slightly lower error on both dates.

## Frozen plan

[First commit](https://github.com/TeaOwl/whales2human/commit/aa1466e).

@TeaOwl with Codex. Exploratory extension of
[#121](https://github.com/DenisSergeevitch/whales2human/pull/121)
and [#101](https://github.com/DenisSergeevitch/whales2human/pull/101).
Same previously examined recordings and timing fields. New duration
forecast, no independent holdout, no training or tuning.

Use S101B Data Sheet 1 (SHA-256
2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5)
coarse-filtered btab and S101T Tables 3.7-8 UTC offsets. Both directions
of sw17_182 and 186, one group per deployment date across midnight.
At each audited B buzz start forecast its duration to the annotated end
(seconds, proxy for pursuit time). Require the two preceding B buzzes,
each gap positive and at most 600 s. Require latest A buzz ending at
least 30 s before target to have started after prior B ended. All four
complete within tag overlap. Use published tag assignment, no silence
inference. Abstain otherwise.

Predict B's last two durations averaged. Shared prey layer rival:
when latest B and A mean depths differ by at most 100 m, move that
forecast 25% toward A duration. Compare on these near cases against
history and against the same adjustment with A durations cyclically
shifted by every nonzero offset within recipient (mean error across
shifts). Also score distant cases separately and near cases where
B was not already changing toward A (last minus older B times A
minus last B nonpositive).

Require mean absolute error at least 0.1 s lower than both comparators
on each date (pool directions within date), with positive history gain
in the trend guard. A loss rejects this rule, smaller gains or fewer
than two near cases per direction inconclusive. Report date range,
drop each distinct donor, show misses and exclusions. Independently
rebuild assignments and errors. Run python3 -I experiments/duration.py ZIP.


## Test and counterexamples

[Replay](../../experiments/README.md#buzz-duration) with
[Isojunno and Miller](../../SOURCES.md#s101b-buzz-tables) and
[Lam et al.](../../SOURCES.md#s101t-paired-tag-times). Dates below
are deployment starts in July 2017. Mean absolute errors in seconds.
The gain range drops one cue at a time from history minus cue error.

| Date and subset | Targets | History | Cue | Rotated | Cue beats history | Gain range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 similar depth | 6 | 1.483 | 1.271 | 1.208 | 3 | +0.060 to +0.292 |
| 5 similar depth | 5 | 11.080 | 12.870 | 12.840 | 1 | -4.153 to -0.716 |
| 1 trend guard | 4 | 1.338 | 1.341 | 1.122 | 1 | -0.121 to +0.058 |
| 5 trend guard | 3 | 6.633 | 10.142 | unavailable | 0 | -4.756 to -2.431 |
| 1 greater depth difference | 9 | 7.700 | 6.525 | 6.730 | 4 | +0.625 to +1.661 |
| 5 greater depth difference | 22 | 12.820 | 11.984 | 12.220 | 14 | +0.068 to +1.607 |

For sw17_186b_248, using sw17_186a_185 increased error from 0.550
to 6.638 s. Conversely sw17_186b_248 itself helped predict
sw17_186a_186 (34.950 to 27.288 s). Roles reverse and histories
overlap. The eleven target gaps contain eleven distinct selected cues,
but only two date groups. Dropping either date leaves a loss to shifts.
The larger depth difference group gained on both dates. This secondary
result cannot rescue the similar-depth rule. Test it separately on fresh
dates before attributing it to shared prey or acoustic information.

Of 696 marked bouts, 178 failed history, then 476 lacked the required
intervening timing, zero further failed overlap. All 42 retained targets
had ends. Similar-depth counts by recipient a/b were 3/3 and 2/3.
One July 5 guard direction had just one target. Rotations preserve
the selected sequence circularly within each recipient and subset,
breaking alignment, potentially crossing dive stages. They are offline
controls. Codex independently checked all 42 assignments and seven
guard repeats using decimal times, direct gap scans and explicit
rotations. Errors agreed within 1e-8 s.

This forecasts duration conditional on an annotated start. Detection
in real time and movement during the bout remain untested. The
[original study](https://doi.org/10.3389/fevo.2018.00200) uses audited
buzzes as proxies for capture attempts and reports possible contamination
of automated detections by other whales. We inherit per-tag assignments
without checking raw clicks, echoes or direct paths. The 30 s margin
separates marks but cannot establish clock accuracy or sound arrival.
Depth averages come from different times and give no horizontal range.
Shared dive phase, exposure to experimental trials and changes in
movement before the start could all affect durations. Seek fresh
pairs with localized sources, synchronized clocks and continuous motion
to test whether pursuit movement changes after cue arrival.

## Transfer plan, before calculating the 2005 duration result

@TeaOwl with Codex. The secondary >100 m result in a2ad1e4 motivates
a single transfer to S101B sw05_199a/b/c. This is a different encounter
but already studied for other endpoints in #100, #101 and #102.
No tuning. One deployment date through midnight. S95T Table 1 starts
13:05:47, 14:43:15, 16:57:12. Require all four bouts within simultaneous
coverage from last attachment to earliest nominal release minus six
minutes (durations 17.7, 13.6, 13.1 hours reported to tenths).

Use the frozen B history, timing, duration update and trend guard above.
Take the latest eligible end across the other two tags before testing
depth, so each B start counts once. Exclude exact ties. Primary subset
absolute difference >100 m. Rotate only within ordered tag pair and
depth subset. Exclude singleton cells from all paired comparisons,
list them separately. Also replace A duration with the mean of other
eligible durations in that cell as an offline check for shrinkage
toward ordinary durations. Report similar depths separately.

Require >=0.1 s MAE gain against both history and mean shifted error,
positive gain against the mean-duration control and history in the
trend guard, and gains over history and shifts after dropping each
recipient. Require all three recipients and at least ten primary
targets. A loss fails the rule given support, otherwise shortfalls
are inconclusive. No date-level inference. Check the effect of
dropping each cue (remove all its targets from fixed paired errors).
Rebuild independently. Run python3 -I experiments/duration_transfer.py ZIP.

## The larger depth difference result did not transfer

[Plan 48224c2](https://github.com/TeaOwl/whales2human/commit/48224c2)
used a third deployment date. The [three clocks](../../SOURCES.md#s95t-norway-deployment-clocks)
and [buzz records](../../SOURCES.md#s101b-buzz-tables) give 586 marked
starts. We excluded 99 for history, 37 without an earlier qualifying end,
398 where that latest series started too early and four outside coverage.
There were no tied latest ends or missing ends among selected bouts.
All 36 larger differences had controls (12, 15 and 9 targets for a, b, c).
Of 12 similar-depth cases, sw05_199b_163 alone lacked a rotation.

| Subset | Targets | History | Cue | Rotated | Other durations averaged |
| --- | ---: | ---: | ---: | ---: | ---: |
| Greater than 100 m | 36 | 3.993 | 4.146 | 3.843 | 3.639 |
| Trend guard within those | 21 | 5.107 | 5.315 | 4.819 | 4.635 |
| At most 100 m | 11 | 3.518 | 3.782 | 3.005 | 2.918 |

Errors are mean absolute seconds. The cue beat history on 15/36.
For sw05_199a_84 the two previous durations predicted 28.9 s.
The 45.8 s series sw05_199c_166 pulled the prediction to 33.125 s
when the target lasted 16.3 s. Conversely sw05_199c_201 reduced
error on sw05_199a_101 from 17.450 to 11.713 s.

Omitting a, b or c as recipient left the cue worse than rotations by
0.128, 0.381 or 0.399 s respectively. Dropping any one of 36 distinct
cues left losses of 0.037 to 0.321 s against history and 0.034 to
0.368 s against shifts. The mean control can use later observations.
It tests whether pulling extreme forecasts toward typical values
could help without correct timing. It cannot serve as a live forecast.

**Assignment correction.** The first run searched only fully intervening
series. It scored 37 with errors 3.932, 4.068, 3.759 and 3.561 s in
table order. Independent decimal reconstruction flagged sw05_199b_54.
The latest qualifying end was sw05_199a_96, which started before
sw05_199b_53 ended. Following the original two-tag rule we abstain
instead of substituting sw05_199c_191. Explicit rotations and decimal
times then agreed on all 47 scored cases within 1e-8 s.
[Replay both versions](../../experiments/README.md#duration-transfer).

This single encounter challenges transfer of the rule. It cannot
establish why the two 2017 estimates differed from 2005. Three tags
also change the choice of donor. Before testing another duration rule,
seek independent locations and direct-path arrivals to distinguish
acoustic exposure from coincident hunting.

## Movement check planned after duration scoring

The same S101B bouts also have vertical velocity. Test one exploratory
alternative on the three previously examined dates. A longer buzz than
the average of B's previous two might precede less net vertical travel
per second during B's next pursuit if both animals linger in a prey
layer. The strongest rival is ongoing slowing by B. No arrival times
or new encounters. Related velocity work in
[#121](https://github.com/DenisSergeevitch/whales2human/pull/121)
examined signed velocity with a different cue and timing.

Use both depth groups in the existing primary selections (no backfill).
At B start predict absolute value of mean vertical velocity through its
marked end, m/s. Start at the average of the last two such magnitudes.
Subtract 0.1 m/s for a longer A duration, add 0.1 for shorter, ties
unchanged, floor at zero. Compare MAE with history and mean loss over
all nonzero A duration rotations within date, ordered pair and depth
group. Exclude missing velocity triples and cells below two after
filtering. Report each date, omit each recipient and restrict to cases
where B's last change was not already in the forecast direction
(including flat, excluding cue ties). Keep rotations fixed for subsets.

Require at least 0.01 m/s saved against both on every date, positive
history gain in each trend check and after dropping each recipient.
A loss on any date with at least ten targets fails the rule. Smaller
gains or insufficient support are inconclusive. No tuning or training.
Recount independently. Run python3 -I experiments/duration_motion.py ZIP.

## Movement result

[Plan 46237b1](https://github.com/TeaOwl/whales2human/commit/46237b1)
failed on July 1. This secondary outcome uses the same assignments
and exclusions as above. All 90 selected triples of B measurements
were complete. The same single unpaired 2005 target was excluded.
The 89 forecasts share histories and represent only three dates.

| Deployment | Targets | History MAE | Cue MAE | Shift MAE | History gain in guard (n) | History gain after omitting one recipient |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2017 July 1 | 15 | .49366 | .55488 | .53811 | -.07500 (8) | -.07500 to -.04546 |
| 2017 July 5 | 27 | .22889 | .22546 | .24817 | +.00507 (14) | -.03589 to +.05258 |
| 2005 July 18 | 47 | .37021 | .35875 | .37573 | +.02065 (23) | -.00336 to +.02403 |

All values in m/s. Positive gain means lower error. Only July 18
cleared both .01 thresholds. Removing recipient 199b reversed its
gain against history. For example, at sw05_199a_75 the predicted
slowing raised error from .1624 to .2624 m/s.

After scoring we separated longer and shorter cues. The slowing
adjustment improved 1/5, 7/8 and 13/22 longer cases in date order
above. All eight on July 5 belonged to recipient 186b. Shorter cues
improved 2/10, 7/19 and 13/25. No ties. Splitting by the observed
cue changes the comparison, so these are descriptive counts.

[Replay](../../experiments/README.md#duration-and-motion) uses
[S101B](../../SOURCES.md#s101b-buzz-tables) vspeed_mean.
A decimal calculation on the previously checked assignments reproduced
all 89 losses and guard flags with explicit shifts (errors within
1e-9 m/s). Opposing vertical movements can cancel in a bout average.
This cannot reveal instantaneous slowing, horizontal speed or motion
on arrival. The guard only checks earlier marked bouts. A stronger
test needs continuous movement and verified received pulses.

## Recording origin correction plan

Exploratory correction after reading [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
and before rescoring. Preserve the original scores and thresholds.
Apply its independently reported recording offsets relative to the
attachment table (-282, 0, 0, +5 seconds for 182a/b and 186a/b) to
S101B starts only. Keep the original conservative attachment overlap
and exposure windows. Check old selected cues for less than 30 s lead
and for endings after target onset. Rebuild all 2017 assignments, controls
and exclusions. Compare the same outcomes under the original criteria.
A common two-hour shift on the three 2005 records cancels when all times
including coverage bounds are expressed on the same relative scale.
No new encounters or acoustic validation.

# Do buzz flags and marked starts give the same gap forecast?

@TeaOwl with Codex. Exploratory transfer stress test of
[#175](https://github.com/DenisSergeevitch/whales2human/pull/175).
I saw its four 2019 results and previously used the 2005 trio for
#100, #102 and #123. I saw the phase counts (no baseline on the trio),
not this crosswalk or transfer result. No biological replication.

## Check the premise before scoring

On sw05_199a/b/c from S23 (Isojunno et al., 2016), align S101B
(Isojunno and Miller 2018, coarse-filtered btab) by tag and elapsed
time only. Round elapsed times to milliseconds to absorb numerical
residue. Use half-open 60 s bins. Count positive minutes with a
marked start and with any overlap including carry-in. Report both
directions of disagreement and +/-60 s shifted start controls on common
interior bins. One disagreement rejects exact interchangeability of
the released flags and binned starts. A longer series can cross a
minute boundary, or filtering could omit short events. Neither archive
is ground truth. Empty btab bins mean no retained start only.

## Freeze a common forecast

On 2019 S160W reproduce #175 eligibility. Drop stroke counts from
neighbor distance because 2005 has no equivalent measure. Show the
reduced forecast on 2019 first, leaving whole experiments out. Train
the 2005 comparison only on all four 2019 experiments. No fitting in
2005. In 2005 align relative times with S95T as in #95. Common UTC
label shifts cancel. Require measured S23 coverage in the post SON 05
phase throughout. Use all six ordered directions, average within B
then equally across recipients. Never count two donors as independent.

At B minute start t require a positive previous B minute. For A take
the last scheduled minute ending at least 30 s before t-60. Require
the preceding A minute positive. The cue is a zero in that last A
minute. Forecast two consecutive zeros for B starting at t. Require
three complete B history minutes, t and t+60 and both A minutes.
Use measured flags and finite depths through t (A through its cue).
Abstain on gaps or missing follow-up. Score S23 flags and retained
S101B starts separately, including shared eligible cases and changes
in eligibility, cue and outcome. No inferred silence or hearing.

Use the closest 25 training cases by summed scaled absolute differences,
ties by B table position. Compare B depth at t and A depth at cue start
(scale 200 m), both B minute changes ending at t-60 and t and the A
change between its starts (50 m), and B flags three and two minutes
back (1). Predict the peer outcome frequency plus .10 times (A zero
indicator minus peer zero frequency), clipped to [0,1]. Compare Brier
loss to peer frequency alone and all nonzero rotations of cues within
ordered pair, keeping fits fixed (singleton unchanged). Check B with
two prior positive minutes and omit each recipient. Shared phase,
exposure and common prey could explain either sequence.

Require at least ten forecasts per recipient and both cues per recipient
for each coding. Otherwise inconclusive. Retire transfer if covered and
either coding loses to history or rotation. Require >=.001 saving over
both controls in both codings and positive history gain for every B
and the two-positive subset to retain as a candidate. Other outcomes
inconclusive. Report errors, exclusions, counterexamples and a second
calculation. The archive comparison stands regardless of coverage.

## After seeing the two discrepancies

Rows 1792 and 1796 of S23 were positive without a retained S101B
start. Both intersected ongoing events. I saw the effects on row
2756 and the recipient-level signs. For attribution change just one
discrepant flag at a time to the retained-start indicator. Then mask
both rows from any history, cue or outcome and rerun. Compare individual
history gains with the original flags, especially for 199b. Keep the
same 2019 neighbors rule. This sensitivity cannot promote a transfer.

## Correction plan after reading the S23 article

The S23 paper (Isojunno et al. 2016, p. 79) explicitly scores starts.
The earlier interpretation based on the archive field name was too
broad. Preserve both scores. The two disagreements are between start
records. Carry-in is an observation, not the known reason.

I saw both disputed btab events, aggregate agreement on 199a/b/c,
coverage, ltab header and an example on 196a. Before inspecting local
rates or crosswalking other tags, freeze the following exploratory
diagnostic. Does either disputed minute contain a new run of fast
clicks inside an event spanning the boundary? Compare with the 43
other carry-only minutes. Within a retained event use contiguous ltab
bins (elapsed seconds rounded to milliseconds, adjacency within 1 ms,
no filling gaps). Require two consecutive bins at <=5 Hz followed by
two >5 Hz with the first fast bin beginning in the disputed minute.
Require an earlier pair of fast bins in the same uninterrupted segment.
Use complete positive-duration bins up to 0.51 s and finite rates.
Report unscorable boundaries, locators and counts. A missing signature
in either disputed minute defeats this particular split explanation.
Even a match cannot establish a separate audited start or its source.

Check whether 199a is unusual by repeating the start and overlap
comparison on the remaining nine S23 deployments, grouped by tag,
with +/- one bin controls. Also report baseline-only S23 and the
interior of the retained event span to expose mismatched coverage.
No S101B absence is evidence of silence. No changes to the forecast.

## Other-tag rate check

Both 199a cases have the signature versus 0/37 scorable carry-only
negatives (six unscored). Longer carry-ins allow more restarts. I have
seen aggregate minute disagreements and overlap error counts for all
tags and 196a example bins. Before reading the remaining carry rates,
apply the exact same screen to carry-only bins on all nine other tags.
Require positive scorable bins on at least two other dates, enrichment
over negative carry-ins on each such date, and at least half of positive
scorable bins with a hit. Otherwise do not generalize. Also compare
opportunity counts and report negatives with at least 27 opportunities
(the shorter disputed case). Summarize nonoverlapping positive flags
without retained starts separately. Never infer an unmarked call.

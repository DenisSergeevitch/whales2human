# Can click timing predict the shape of the next five seconds?

26 December 2026 · @loglapa with Codex · exploratory · 20 planned tests

[The signed forecast](https://github.com/DenisSergeevitch/whales2human/pull/3336)
and [depth range](https://github.com/DenisSergeevitch/whales2human/pull/3346)
on these same three dates can miss when a change occurs. A pause
followed by recovery and a late slowdown can finish at the same
depth. If timing distinguishes these paths, a selective correction
should beat both continuing the last pace and applying the same
path after every call. Compare all 20 predictions on one target.
See the [listener guide](../theories/current/listener-summary.md).

## What could this study detect?

Previous signed movement, range and interval outcomes known.
No panel scores seen. Group simultaneous views, excerpts and S01
by date. No fitting or holdout. Three dates give at best 1/8
one-sided for one sign test. Rotations below measure sensitivity
to alignment within these tags. They cannot provide independent
dates. Before scoring, plant baseline and cue predictions as truth
for each test. Require mean absolute error gains equal to minus
and plus the average absolute correction within 1e-10. These bound
the possible gains. No inference about absent responses.
## Frozen cohort

Use [T-2670](paired-context-plan.md) and [helpers](paired_context.py)
with the same pinned S19A CSV and six S06 v2 prh10 files.
Copy [#436](paired-swing-plan.md) linkage. On 2015 March 19 (078a/c),
March 31 (090a/b), April 1 (091a/b), second minus first tag offsets
are −2466.838, −1449.715, −2000.202 s respectively. Use every S19A
row per tag across RECs. Start at TsTo, end after the first nClicks−1
ICIs. Require equal counts 3–41, positive gaps each agreeing within
.002000000001 s, and both endpoint differences within .5 s of offset.
Require degree one both ways across all roles. A has Focal 1 and Whale 1,
B Focal 0 and nonblank Whale other than 1. Both tags need an A credit
somewhere. Reject A matching any opposite wearer by count and gaps
even outside the clock window. Keep five clicks.

These are retrospective labels and whole-record clock screens. Neither
continuous paired audio nor independent verification of attachment,
speaker, direct arrivals, echoes, masking, drift or sensor delay is available.

Use repaired 10 Hz pressure via tools/s06.py (faults and end).
Keep half-open seconds from zero through upper bounds 35538, 36143,
36851, 32423, 31504, 29500 in listed tag order except 091b starts
at 5373. Mask tick 163460 on 078c and 64320 on 091a.

## Twenty cycles frozen together

Use one common set. For each call write the four gaps as a,b,c,d.
Require both tags agree on all four strict flags, ties false.
Each division of the gaps tests a distinct timing explanation.
All four survive uniform tempo changes and share gaps.
Before freezing, an annotation-only count rejected a duration
under .50 s (both classes on only one date) and a longer second
half (zero positives). These four alternatives all varied within
each date. They are correlated, not independent replications.

* O (01–05) means b > a, an opening slowdown.
* L (06–10) means d > c, a closing slowdown.
* M (11–15) means b+c > a+d, a longer middle.
* E (16–20) means b+d > a+c, alternating emphasis on even gaps.

Issue at t = floor(10 × (B end + 1 s)). Use four consecutive
50-tick windows ending at t−100,t−50,t,t+50. Require complete
data. Within B tag keep first eligible then t at least 50 ticks
beyond last retained, ties by B line. Record subsequent B marks
in (t,t+50] after scoring. Check past features on data cut at t.

Each window gives five consecutive one-second medians of depth.
Using the window ending at t, forecast five depths relative to
its last median. Baseline at second j = j × v where v is last
minus first median divided by four (metres per second, positive
down). Target is the five next medians relative to that same
anchor. Use zero correction if v is zero. For each flag in order,
apply each of these offsets in order only if flagged. Multiply
each vector by .10 metres times sign(v).

| Path | Relative offsets over seconds 1 to 5 | Prediction |
| --- | --- | --- |
| Brake | −.2 −.4 −.6 −.8 −1 | Travel more slowly throughout |
| Delay | 0 0 0 −.5 −1 | Continue then slow late |
| Hold | −.5 −1 −1 −1 −1 | Fall behind early then resume |
| Recover | −.5 −1 −.5 0 0 | Lose ground then catch up |
| Surge | .5 1 .5 0 0 | Gain ground then settle back |

The peak adjustment matches the earlier 10 cm test. The first
three end together. Both transient paths finish on baseline.
No adjustment to template size or sign after scoring.

## Comparisons and decisions per cycle

Score mean absolute depth error over the five seconds per call,
then average calls within date then dates equally. Gain = baseline
minus selective score. Compare the same path always, only without
flag, with flag rotated forward one retained call per tag (wrap),
and gated by motion alone (absolute v smaller than in preceding
window). Earlier control uses the window ending t−50 to predict
the window ending t using the same flag. It includes the call.
Report equal-call gain, by date and tag, wins/ties/losses
(tolerance 1e-10), case errors, histories, times, flags, exclusions,
and examples. Omit each date and retained case without refilling.
Rebuild separately with means, t ±5 ticks, spacing 100 ticks,
.10 s link tolerance and peak .05 and .20 m. Report gains and
membership changes. No tuning.

For each of 999 rotations draw one uniform integer offset from
0 through n−1 per B tag in sorted order (NumPy default_rng(3353),
replicate outer loop). Roll all four labels together within each
tag. Record maximum gain across all 20 and compare to each observed
gain using (1 + count at least observed)/1000 with 1e-10 tolerance.
This checks the cost of selecting the best result. Temporal trends
may invalidate exchangeability.

Insufficient if fewer than three dates with two cases each, fewer
than ten calls in either class overall or both classes on fewer
than two dates. Otherwise retire if selective fails to beat baseline,
always, opposite or motion. Candidate requires ≥5% relative gain,
beating shifted, above earlier gain, positive on every date, every
deletion, equal calls and every rerun and rotation fraction ≤.05.
Else inconclusive. Treat differences ≤1e-10 as ties. Independently
verify. Replay with python3 -I experiments/paired_panel.py "$D".
Confirm only on unused paired dives with continuous raw sound,
synced depth, verified callers and arrivals and both cue classes.

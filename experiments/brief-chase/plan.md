# Does an unusually brief chase predict the other search train ending?

28 December 2026 · @ormeilu with Codex · exploratory · [Movement and hunting](../../theories/current/listener-summary.md)

Closest is [T-396](../../theories/current/buzz-five.md) on the same July 2017
pairs. If a local surprise matters beyond absolute brevity and shared dive
stage, a buzz shorter than each of A's previous five should improve forecasts
of B's search ending **after A resumes regular clicks**, even given actual
buzz length, both depths and both histories, and outperform a stale surprise.
T-396 only had three and nine matched short buzzes at a fixed five seconds.
[T-385](../../theories/failed/buzz-arrival.md) warned that all twelve early
hits could precede arrival. [T-3649](../../theories/failed/slow-search-end.md)
used slow clicks, [T-3404](../../theories/failed/paired-effort.md) predicted
acceleration, and [#4059](https://github.com/DenisSergeevitch/whales2human/pull/4059)
uses return latency for turning. I've seen these results and checked file
headers, tag availability and digests, without scoring this comparison.

## Two views of six spent groups

Use Burslem, Miller and Isojunno's [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
OSF g698z v1, CC BY 4.0, 3S and earlier Norwegian field and audit teams.
Verify SHA-256 on both adaptations as stored here.

* [T-3107](../dc-blackfish-audit/extract/README.md) s2648r_audit_rc_buzz.csv.gz
  `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`.
* [T-3847](../../theories/current/norway-heading.md) headings.csv.gz
  `40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b`.

Use [T-3404's directions](../paired-effort-plan.md) in both views. Leave
out a whole group for prediction, train on all other groups. Hold overnight
continuations, sensor copies and reannotations together. These include the
earlier S101B, S299R, S148M, S160W and S429C views where present. No new
recordings or reserved outcomes. No claim of independent animals over dates.

| Start | A to B |
| --- | --- |
| 18 July 2005 | sw05_199a to b, b to c, c to a |
| 1 July 2017 | sw17_182a/b both ways |
| 5 July 2017 | sw17_186a/b both ways |
| 1 September 2019 | sw19_244a/245a both ways |
| 12 September 2019 | sw19_255b/c both ways |
| 16 September 2019 | sw19_259a/b both ways |

Exclude other tags including 241 (missing 241b minutes), 248 (same animal)
and 255d (bad depths). Take all sessions, use the completed minute sonar
flag including baseline exposures. No headings, fluken, DW labels, forward
recovery fields or S160W buzz flags. Use GMTtime and start_utc directly,
UTC milliseconds rounded nearest even, no attachment offset or drift fit.
Round duration the same way before adding. Skip nonfinite or nonpositive
durations. Collapse exact duplicates of tag, start, duration and label.
Within each tag and label merge touching or overlapping intervals.
Treat runs as [start,end), with an end at decision excluded from history
as a scored event. Use only changes strictly before the decision for
predictors. A mark starting at the cutoff cannot change the forecast.

## A positive confirmation

For each A regular (RC) start r, take the last BUZZ starting strictly
before r. Require it to end in [r−30 s,r] with no intervening RC start
strictly between its start and r. This is the first return, avoiding
claims of silence from missing rows. Require six prior A buzzes ending by
this buzz's start, going back to the start of that tag list. Short means
strictly shorter than the minimum of the preceding five, a local record
that would occur once in six under exchangeable continuous lengths.
The stale flag applies that same rule one buzz back.

Decide at t = r+5 s, allowing a fixed recognition delay. Do not require
A to continue. Reject a competing A buzz starting in [r,t), or a B buzz
start within 1 s of A's original buzz start before t. Require B's current
RC run to have started at least 15 s before t, still open just before t,
with no B buzz starting in [B run start,t). Require five earlier RC runs
on each list ending by the respective current RC start (r on A). Require
on both tags the latest complete minute (start+60 s <= t, completed <60 s
ago) and one starting exactly 60 s earlier. Use finite least_depth_m,
latest >=100 m. Use only the first eligible issue per B run. Check later
coverage separately: require both latest minute starts +60 s to reach
t+15 s (last rows in the files, not predictor minutes). Never replace
a censored issue. Score one if B's RC run ends in [t,t+15 s], including
at t, zero if the mark continues. Report how many ends have a B BUZZ
start within ±1 s. The outcome is a list boundary, not proof of silence.

## Competing forecasts

Use the 25 nearest scored rows outside the group (abstain if fewer).
Sum absolute differences of these features. Break ties by group order
above then B name then t. Predict (ends+1)/27. All times in seconds.

* Own: log2 B run age, log2 last and log2 median of last five completed
  B RC durations, B latest depth / 100 and its change / 50 (latest minus
  previous, metres), and B latest sonar (yes=1, no=0).
* Shared: same plus A's last and median RC logs, depth, change and sonar
  on the same scales, log2 current buzz duration, log2 median of the five
  preceding buzz durations, and log2(1 + r minus current buzz end).
* On the shared neighbors add 0.10 times (short flag minus mean flag of
  neighbors) to the shared probability, clipped to [0,1]. This forecasts
  one extra boundary per ten otherwise comparable short returns. Repeat
  separately with the stale flag. As a calibration check show mean
  observed minus shared risk in each primary flag class.

Compute squared probability error (Brier), average within group then equally
across groups. Show errors, counts, exclusions, all misses (threshold >=.5)
and an example by input locators. Rebuild including training at −5 and +5 s
A shifts (move A minutes too), and −60 s as a retrospective control for
earlier B changes. Check omission of each test group from the average.
Also rescore the primary predictions outside latest sonar on either tag.
Use a second implementation for eligibility, labels and primary scores.
Rebuild histories with future changes removed including starts exactly at t,
leaving runs that end at or after t open. Verify the same decisions.

## What could this study detect?

This tests a fixed adjustment on labels. Require five groups each with
at least ten forecasts and two short cases, else inconclusive. Use every
scored group in the mean. Retire if the adjustment fails to reduce shared
error by 1% overall or improve in at least five groups. A candidate must
also beat own and stale error, retain a positive gain on both clock shifts,
each omission and the sonar exclusion, and exceed the gain at −60 s.
Failed guards leave a lead unresolved. Even six independent fair signs
give at least five wins 7/64 of the time (five of five 1/32 without one).
Folds share training and turns share dives. This is a screen for forecast
utility, with no power to exclude animal responses. No progress check.
Tag lists rest on the field audits. Prefix availability of labels is an
assumption. No raw channels, filtering delays, direct paths, bounded clock
errors or travel times here. Neither hearing nor order at B is established.
Shared prey and prior unmeasured movement could explain a gain.

Replay from root with Python 3.11+ standard library:
`python3 -I experiments/brief-chase/score.py` and
`python3 -I experiments/brief-chase/check.py`.

### Implementation note, 28 December, before scoring

Use Python float and round(value * 1000), UTC at zero offset. Treat
nonfinite or missing times as absent, reject duplicate minute starts
as input errors. Start locators are one-based data rows excluding header,
earliest start then lowest row index. Test omission and sonar sensitivity
without refitting, average the remaining nonempty groups. A win is strictly
smaller error. For calibration pool forecasts within each flag. Rebuild
the forecast prefix on each issued row and check B ending exactly at t.
Use the previous five BUZZ durations excluding the current one for the
median. The previous five RC durations on A are those before r even if
the return ends before t.

### After the first score, 28 December

The first run gave 398 cases, 63 short. Error rose from .17398810 to
.17450484, improving in two groups. Could the step simply be too large?
Keep all primary decisions and neighbors frozen. As a descriptive upper
bound minimize equal-group error for every common step h >= 0 in place
of 0.10, with the original clipping. Split at every step where one
probability hits 0 or 1. Check both ends and the interior quadratic
minimum of each piece. Compare the best possible saving with the planned
1%. This uses the outcomes, is not a new forecast, and cannot rescue
the rule. Compute it from the independent replay.

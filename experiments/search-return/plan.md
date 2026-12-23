# When A resumes regular clicking, does B turn more?

2026-12-21 · @Waland2 with OpenAI Codex · exploratory. Follow
[T-13](../../theories/failed/recipient-turn.md) on turning and
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429) on paired
clicks. [#472](https://github.com/DenisSergeevitch/whales2human/pull/472)
tested vertical progress and [#480](https://github.com/DenisSergeevitch/whales2human/pull/480)
tested heading alignment. Here a break and return in A's recorded
search rhythm predicts **more change of direction** in B, irrespective
of which way. A shared change of foraging activity could affect both.
A simpler rival is that the gap marks a maneuver by A alone.

## Freeze before scoring

I read those results, archive documentation, headers, clocks and
coverage information. No gap-to-turn outcomes examined. Reuse the
[click table](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377)
and [S06](../../SOURCES.md#s06-depth-and-posture) v2 [files](files.sha256)
on four development dates, one pair each, both directions. Add
1870.17, 3833.84, 2466.84 and 1449.72 s to the second tag on 14_119ab,
15_061bc, 15_078ac and 15_090ab respectively
([retrospective clocks](https://github.com/lazarevtill/whales2human/blob/bf7fda791578f0b717482478ec27681b58f63890/experiments/next_click.py#L18-L26)).
Check median absolute click-depth disagreement ≤2 m on each tag.
Score 15_091ab (+2011.47 s, disputed clock) once separately after
development, fit on development only. All dates previously studied.

- On tag one's 10 s grid issue at t. Close both click histories and
  A's movement at u = t − 5 s. Travel and clock allowance only, no
  verified reception. Both tags must be ≥100 m down at u, each with a
  mark in (u−2,u] and ≥3 regular gaps (0.2–1.5 s) ending in (u−10,u].
  Use distinct marks. A return flag means a 2–20 s gap between marks
  followed immediately by two regular gaps. The second regular gap
  ends in (u−10,u]. Compare with all other eligible windows. Flag B
  identically. Neither a long interval nor a missing mark proves silence.
- Use wearer credits provisionally. Veto a match of five successive
  clicks on both tags (starts within 3 s, each gap within 3 ms)
  completed on both in [u−60,u], dated at the later finish. Check
  missed copies separately. Use [release buffers](../recipient_turn.py),
  complete sensor history and full future movement even if clicks stop.
- At each time use the last 10 samples through that instant at 10 Hz.
  Take median depth and normalized mean forward axis from heading and
  pitch. Turn over 10 s = sum of angles from start to midpoint and
  midpoint to end. Predict log(1 + degrees) from t to t+10 for B.
  Report exclusions, missing outcomes and every forecast with locators.
- Ridge baseline for each whale through u includes depth, absolute
  pitch, signed and absolute vertical speed and log turn in each of
  three preceding 10 s windows, latest log median regular gap and
  previous 30 s return count (exclude latest 10 s). Add absolute depth
  gap, B's own latest flag, and B's movement through t (latest 5 and
  10 s turn, signed and absolute vertical speeds). Compare adding just
  A's latest flag. Also omit B's flag to measure its value for itself.
  Center and scale on training dates only. Minimize equal-date mean
  squared error plus 0.01 times squared slopes, free intercept.
- Leave one whole date out. Require ≥10 flagged and ≥50 other forecasts
  per date on at least three development dates, otherwise inconclusive.
  Require ≥0.5% reduction in equal-date mean squared error, positive
  flag coefficients, gains on ≥3 dates, gain after every date omission
  with refitting and fewer than 50 of 999 seeded within-direction,
  ten-minute-block circular flag shifts doing as well after refitting.
  Failure retires this rule here. A passing candidate must also improve
  on 091 with positive slope and survive the checks below.

## Challenges

Compare B's turn *before* the flag window, assess existing turns at
issue, widen the duplicate screen and allow 10 s propagation. Check
whether any common increase on flagged cases could meet the target
given the frozen baseline. Plant a doubling of 1 + degrees after
the flag to test sensitivity. Inspect whether removing intervening
detections could construct apparent returns. Recount flags and scores
separately from source. No threshold search or use of 091 for tuning.

From the root run `python -I experiments/search-return/score.py DATA`
with the pinned files outside the clone, then add `--later` for 091.
Preserve decisions, counts and failures here or in the linked report.

## Implementation decisions before scoring

Grid from the first common 10 s tick through the last shared sensor
tick after release buffers. Count two directions. The most recent
return in the window supplies the locator. Both recordings must have
recent positive marks. Use click times rounded to nanoseconds and
sensor indices floored on each local clock. Use depth and absolute
inclination of the mean axis at each 10 s endpoint, a single angle
for the final 5 s, and five-second steps in every turn sum. Count
prior returns by confirmation time. Compare errors without either
current flag, with B's, then with both.

Shift within the same directed pair and fixed 600 s block of issue
times, including zero shifts, seed 496. Broaden the shared-run veto
by 30 s each way as a diagnostic only (looks ahead). Compare turns
over [u−20,u−10] and [t−10,t] by cue. Fit the best one-sided increase
on the log scale with the original history forecasts held fixed.
The planted check adds log(2) to flagged outcomes before refitting.
For a detection check, count controls where omitting intervening
marks in an otherwise regular run can create the flag while retaining
the required recent clicks. This is a vulnerability check only.

## Development decision, before opening 091

[Plan](https://github.com/Waland2/whales2human/commit/0bb64ff2eae234f9ef86d6cbf0a786cf6c86830b)
and [scorer](https://github.com/Waland2/whales2human/commit/49abe5dce254d766b89294e81466237c4ad98911)
preceded scoring. Retire the increase. On 1,035 returns in 6,278
forecasts the fitted cue reduced error from 0.27468404 to 0.27463586
(0.01754%). All four slopes negative, 112/999 shifts at least as good.
At 10 s lag the gain was −0.16561%, with wider veto +0.03165%.
Keep the planned 091 check unchanged. No replacement hypothesis.

Post hoc diagnostics on development, specified here before 091:
also allow a uniform decrease in the fixed-forecast bound, report
pre-window, recent and target turns for A and B by A flag, and ask
how often omitting **at most three consecutive marks** from regular
gaps could manufacture a flag. For missed copies, flag ≥half the
smaller 10 s mark set aligning one-to-one within 3 ms of a common
lag up to 3 s. On 091 also rerun the fixed comparison moving the
second tag by ±11.27 s ([#488](https://github.com/DenisSergeevitch/whales2human/pull/488)).
Neither perturbation resolves the clock.

## After scoring both sets

April worsened from 0.27281730 to 0.27311264 on 1,564 cases, also
worse under both shifted clocks. The separate implementation recovered
all 7,842 primary rows. The missed-copy screen flagged 30 development
intervals and 15 in April. The [wearer inventory](../recipient-sex-plan.md#before-scoring)
also shows two repeated animals. As diagnostics, refit without the
possible copies, then separately drop the unverified 061 pair and bar
training on a known repeat of either test whale. Neither changes the
decision rule or provides new observations.

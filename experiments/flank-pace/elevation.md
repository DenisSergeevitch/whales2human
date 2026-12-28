# Does a change in click pace predict a rise or fall in the other track?

**Neither forecast passed.** A neighbour's faster clicks gave some warning that B's angle would move toward the neighbour's last elevation. The advantage disappeared when we required usable histories in both time directions. Betting that B would instead copy the neighbour's recent rise or fall barely changed the error.

27 December 2026 · @djsaijr with OpenAI Codex · [T-3419](https://github.com/DenisSergeevitch/whales2human/pull/3419) · [Plan before scoring](https://github.com/djsaijr/whales2human/blob/55eee23d97d7e28792a870617e6de64561ff8a3a/experiments/flank-pace/elevation-plan.md) · [641 decisions](elevation.csv) · [Scores by block](elevation.txt) · [Recount and challenges](elevation-check.txt)

## Two bets that disagree

The [earlier left or right forecast](../../theories/failed/flank-pace.md) lost. This test uses the same recordings. Turning a receiver about the vertical can change its bearing reading ([#3747](https://github.com/DenisSergeevitch/whales2human/pull/3747)). It leaves the angle above the horizon unchanged. This angle can change with either depth or horizontal range. We call it elevation.

Take the neighbour A and focal track B. If A is higher but moving down as its clicks speed up, **level** adjusts B's forecast upward, **motion** downward. A slowdown reverses each bet. Use the last two minutes, leave a one-minute gap, and measure B's change between the next two minute medians, centred 90 and 150 seconds after issue. Cap each step at ±2°. Each cue can adjust the forecast by up to 0.20°. Both start from 40% of B's previous step plus 20% of A's.

These examples from the [table](elevation.csv) both had A higher, falling and speeding up. The adjustments point in opposite directions even when the forecasts end up on the same side of zero.

| Recorder, file, minute, B | From movement | With level | With motion | Observed |
| --- | ---: | ---: | ---: | ---: |
| 2022, 20220903T222110Z, 4, 1 | −0.20° | −0.15° | −0.24° | +0.50° |
| 2023, 20240116T030138Z, 4, 1 | +0.18° | +0.38° | +0.13° | −0.50° |

## Planned comparison

Mean squared error in degrees squared, lower is better. Average scores by UTC date, then equally by date within each original block and equally over blocks. Positive gain means error fell. The 97.5% intervals resample paired blocks separately for each of the two planned tests. The 160 rows share 68 recordings, 51 dates and 37 blocks.

| Forecast | Error | Gain over movement | Block interval |
| --- | ---: | ---: | --- |
| No change | 0.693706 | | |
| B's movement alone | 0.760162 | | |
| Movement of A and B | 0.803666 | | |
| Add level | 0.765627 | +0.038039 | −0.013582 to +0.092851 |
| Add motion | 0.802056 | +0.001609 | −0.023919 to +0.031217 |

Both had enough support and beat substituting B's pace (0.778077 and 0.814884). Both intervals include zero. Both lost to no change and to B's movement alone. **Both are inconclusive under the plan.** A model fitted on other blocks gave 0.734621. Adding the level and motion votes separately gave 0.706430 and 0.732476.

- **Level** improved 75 forecasts and hurt 83. It won on average because the size of an error matters. Its gain stayed positive after deleting any block and on both networks. But in the 65 cases where the votes opposed each other its gain fell to +0.000761. In 49 cases with measured pulse spacings more than 0.50 ms apart it lost 0.051907.
- **Motion** gained less than half the mean squared vote (0.002151 required). Its gain turned negative on AEON and when some individual blocks were removed. The 65 opposing cases gave −0.021001.

## Could the apparent level advantage survive a stronger comparison?

The [first challenge](https://github.com/djsaijr/whales2human/blob/021c8e3f157c79680264f105b4b0cc382f7d3866/experiments/flank-pace/elevation-plan.md) followed the scores. The [last challenge](https://github.com/djsaijr/whales2human/blob/7873364b93aad232119693f6f10ef92a05a63b48/experiments/flank-pace/elevation-plan.md) followed the first recount. Neither changes the original rules.

Adding level to **no change** cut error from 0.693706 to 0.664935, a 4.1% reduction. Adding motion gave 0.692504. Even with hindsight the best constant fraction of the movement forecast alone scored 0.692943. The gain from the fixed level vote is linear in that fraction and positive at both ends. On the 155 cases also measurable with rounded minute heights, the level gain over zero was +0.018273 using individual clicks and +0.018677 using the minute table.

| Extra comparison for level over zero | Cases | Blocks | Advantage | 97.5% block interval |
| --- | ---: | ---: | ---: | --- |
| Against no change | 160 | 37 | +0.028771 | −0.021892 to +0.083447 |
| Against B's pace in A's place | 160 | 37 | +0.012152 | −0.044937 to +0.067169 |
| Against always moving toward A's level | 160 | 37 | +0.019066 | −0.036966 to +0.077751 |
| Against A's timing shifted within the same pair and file, varying cues only | 102 | 20 | +0.016743 | −0.079213 to +0.124060 |
| Against no change, distinct pulse spacings | 49 | 14 | −0.056644 | −0.207619 to +0.053709 |
| Against no change, both time directions measurable | 76 | 16 | −0.036265 | −0.080542 to +0.008127 |

The last comparison asks whether the order of the events matters. Require A and B to remain measurable and separated at both ends. On those same 76 cases, reading the sequence backwards gave −0.031177 against zero. Forward minus backward was **−0.005089** (−0.089994 to +0.083952). In recording `20240613T002124Z`, m=2, B=0, forward predicted +0.05° for a flat target. Backward predicted +0.06° for +0.60°. The change of sign from 160 to 76 cases happened **before** reversing time. Selection alone changes the comparison. The pulse and timing checks involve different subsets and cannot establish why.

## Where the forecast runs out

The [source and timing rules](elevation-plan.md) keep the original dated panels and assignments. Of 641 opportunities, five had two neighbours. Another 322 were too early for both tracks to have qualified under [T-3450's five-window check](../prefix-replay/plan.md). Two lacked enough assigned clicks in the history. Of the 312 forecasts left, 152 lacked a future measurement. Eight of the 160 measured changes were zero and counted. Follow-up covered 86 of 162 speedups, 73 of 146 slowdowns and one of four unchanged paces. Allowing every missing change anywhere from −2° to +2° gives full-panel gain bounds of −0.215241 to +0.193268 for level and −0.094240 to +0.074393 for motion against movement.

Both time and pulse checks leave important uncertainty. Missing clicks can hide movement. Distinct pulse spacings do not prove identity. The assigned tracks use retrospective quality and direction information. Shared movement or a change in detection can explain a pattern without B hearing A. An independent test needs new pairs with continuous positions through gaps and measured arrival times. Use no change and the listener's own history as controls from the start.

## Replay

From the repository root, `python3.12 -I experiments/flank-pace/elevation_check.py` recounts the public rows, checks the minute comparison and reproduces the [diagnostics](elevation-check.txt) except the four reverse-clock lines. No downloads or extra packages for this command.

For the full replay follow the [13-file setup](recovery.md#replay-the-missing-bearing-audit) through the download loop with Python 3.12 and DuckDB 1.4.4. Use the same shell with `d` pointing to that directory.

```sh
p=experiments/flank-pace
out=$(mktemp -d)
"$d/env/bin/python" -I "$p/elevation.py" "$d" "$out/elevation.csv" > "$out/elevation.txt"
"$d/env/bin/python" -I "$p/elevation_check.py" "$d" > "$out/elevation-check.txt"
for f in elevation.csv elevation.txt elevation-check.txt; do cmp "$p/$f" "$out/$f"; done
```

All three comparisons should be silent. The first script uses SQL to form medians. The second filters and groups detections in Python, enumerates available windows, verifies the saved decisions and computes primary gains with explicit weights. Codex wrote both. This checks calculation on the same observations.

The CSV uses the [plan's symbols](elevation-plan.md). `dA` and `dB` are earlier elevation steps, `hB` is B's latest elevation, `L` is the scaled level gap, and `cA` and `cB` are scaled pace changes. `base`, `level`, `motion` and `ridge` predict `y` in degrees. The fitted comparison is recorded on scored cases only. Empty measurements are unknown.

These are reused [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) observations collected by the University of New Hampshire and JASCO Applied Sciences, archived by NOAA NCEI. Archive terms apply. We used @lemonleks's [T-2986 tables](../../tools/whale-minutes.md) based on @abarsegov's work, [parent hashes](inputs.csv) and [@sergey-nechaev's release hashes](../silent-neighbour/inputs.csv). No new sound, individual click data or independent encounter is included.

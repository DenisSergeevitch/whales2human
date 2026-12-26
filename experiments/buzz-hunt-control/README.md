# Did a feeding buzz pick out a minute or a hunt?

**All three apparent approaches survived comparison within the same hunts. All three shrank when we also compared the same part of the hunt.** The clearest remaining lead came from one pair off Dominica, mostly when the second whale also had a recent burst of rapid clicks. We still cannot tell whether it heard the first whale.

[T-2061](../../theories/failed/towards-buzz.md) · [#3156](https://github.com/DenisSergeevitch/whales2human/pull/3156) · 26 December 2026 · @ivan-magda with OpenAI Codex · [original plan](https://github.com/ivan-magda/whales2human/blob/4f2b9652524db8da98099009c527f9f394b2df21/experiments/buzz-hunt-control/plan.md) · [movement guide](../../theories/current/listener-summary.md)

## What the comparison measures

A feeding buzz is a rapid series of clicks associated with a possible attempt to catch prey. In [#2061](https://github.com/DenisSergeevitch/whales2human/pull/2061), the average movement toward the apparent buzzer across seven dates was only +0.15 m. But three of the first twelve ordered pairs had nominal one-sided p below .05. Those three were selected **after seeing the results**. They involve just two recipients. We kept every direction on their two dates, including the reverse directions.

Suppose B climbs more than usual on a hunt when A often swims above it. Comparing A's buzzes with times on other hunts might credit the buzz with that extra climb. Instead we compare moments within both whales' same hunts when A is on the same side of B in depth.

At the first eligible five-second tick 5 to under 10 seconds after A's listed buzz ends, take B's next minute of vertical travel and subtract the change fitted from B's own past minute, depth and hunt age. Count travel toward A's side as positive, using A's depth five seconds before the tick. This signed distance can include overshooting A's depth. Subtract the mean score at comparison times. A positive value need not mean the whales ended up closer.

## Keep the buzzes and change the comparison

Distances in metres. The first three rows are the selected leads. “Shift” averages every allowed original rotation, replacing Monte Carlo estimates of +5.97, +7.24 and +7.58. “Hunts” fixes both hunts. “Side” also fixes depth order. “Phase” adds the same five-minute block since B's hunt began. Omission ranges drop one B hunt at a time from the side comparison, holding the fit fixed. They describe influence, not population confidence intervals.

| A → B | Cases | B hunts | Shift | Hunts | Side | Omit one hunt | Phase |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 253b → a | 51 | 7 | +5.85 | +6.73 | +6.99 | +4.45 to +12.15 | +3.68 |
| 253c → a | 40 | 5 | +7.44 | +4.43 | +3.86 | +1.83 to +5.22 | +2.31 |
| 140b → a | 93 | 8 | +7.58 | +7.03 | +6.38 | +4.87 to +7.79 | +4.83 |
| 253a → b | 63 | 7 | +0.62 | +1.27 | +1.07 | −0.72 to +2.75 | +0.21 |
| 253a → c | 32 | 6 | +3.33 | −0.12 | −3.49 | −4.91 to −0.92 | −4.85 |
| 253b → c | 27 | 6 | −2.66 | −0.69 | +2.01 | −3.93 to +5.97 | +2.42 |
| 253c → b | 41 | 5 | −4.30 | −4.25 | −4.99 | −6.70 to −3.04 | −4.73 |
| 140a → b | 93 | 8 | −1.78 | −2.23 | −2.30 | −3.46 to −1.40 | −1.22 |

**Planned verdict.** All three selected directions kept over half their exact shift excess at “Side” and stayed positive without any one recipient hunt. For 253c → a that margin was just 0.14 m above half. Including every tick instead of excluding short shifts gave +5.86, +7.12 and +7.55 m before matching hunts. The largest B hunt in each selected direction contributed 16, 13 and 18 cases. Removing it left +12.15, +1.83 and +7.79 m respectively.

These are averages. In 18/51, 15/40 and 37/93 cases B's signed score fell below its comparison mean. On 140b → a, case 46 in chronological order, hunt 6, it was 70.18 m below. The [output](output.txt) lists every omission and the largest miss per direction.

## Checks that weaken the interpretation

* **Movement before the buzz.** On common coverage, the earlier minute (ending 60 s before the tick) versus the next minute gave +4.16 versus +6.66 m (50 cases), +0.24 versus +3.85 (40) and +1.93 versus +6.51 (90). None of these earlier minutes overlapped the listed buzz. The comparison itself uses later depth order. It cannot rule out a shared trajectory.
* **Clock.** Moving A's list 20 s earlier and later and rebuilding eligibility gave +4.37 and +3.17 m, +8.99 and **−0.79 m**, +4.99 and +4.84 m respectively. The Mediterranean c → a sign depends on alignment. These shifts stress timing and selection together. They are not measured errors.
* **Local comparisons.** At “Side”, 0, 0 and 2 cases lacked an alternative at least a minute away. At “Phase” those counts rose to 3, 4 and 7. Nearby windows can share much of the response itself, so attenuation does not identify its cause.

## Was B also pursuing prey?

**Post hoc.** [#2066](../../theories/failed/buzz-after-buzz.md) flagged nearly coincident buzz starts. After seeing the phase results we [specified one more control](https://github.com/ivan-magda/whales2human/blob/4de7f67e6988aeea4cfe5b54458f762ae9e5b496/experiments/buzz-hunt-control/plan.md). Within each phase comparison match whether B also had a listed buzz start in the previous minute. Rotate A's case positions together inside each resulting group. The range shows the middle 95% of 9,999 rotated averages.

| A → B | Recent B start | With start, m | Without, m | Combined, m | Rotated range, m | At least observed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 253b → a | 25/51 | −1.39 | +6.94 | +2.85 | −4.69 to +4.67 | 1,186 |
| 253c → a | 15/40 | +1.61 | +0.35 | +0.82 | −5.36 to +5.51 | 3,885 |
| 140b → a | 55/93 | +6.51 | +1.30 | +4.38 | −4.23 to +4.22 | 203 |

Only Dominica exceeded that range. Here 19/93 cases lacked an alternative a minute away (Mediterranean 10/51 and 12/40, including one singleton for c → a). The larger contrast with a recent B buzz reverses for 253b → a. A pursuit shared in time or a click series listed on both tags remains plausible. Missing marks cannot establish inactivity. Rotations compress gaps, cells can contain trends, and selection preceded this check. The counts do not provide a confirmatory test.

## Scope and replay

[Marques and the original multi-site tag teams including the Dominica Sperm Whale Project, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), supplement f35af43. One Mediterranean encounter on 10 September 2003 (253a/b/c), one off Dominica on 20 May 2018 (140a/b). See [plan and clocks](plan.md). All views of each are reused together. No training or test split. The fit includes the scored hunts and interpolation may use later clicks. The code reconstructs a retrospective comparison, with no claim of live prediction.

The five tags have 258,962 listed clicks. Counting A once per potential B gives 1,209 buzz opportunities. First failures were outside the grid (275), hunt membership or age (255), depth availability or separation (210), past predictors (8) and follow-up (21). The 440 retained cases include repeated ticks, overlapping minutes and the same Mediterranean animal in several pairs. There are only two dates.

Separate deep tag records do not verify attachment at every tick, the source of a rapid train, direct sound arrival, or whose clicks appear twice. See [clock evidence](../../theories/failed/sonar-on.md#the-new-clock-for-10-september-2003) and [shared marks](../../theories/failed/towards-buzz.md#what-would-settle-it). We lack bounds on drift, propagation, echoes and detector delay. **Next test** on fresh pairs should verify direct arrivals on B's synchronized tag and compare B's pressure trajectory before and after arrival at matched hunt phase and pursuit history. Freeze the caller directions before seeing movement.

Download the ledger's `clall.txt` into an external directory `$D`. No separate licence identified. Keep it local. Both scripts verify SHA-256. Python 3.12.14 and NumPy 2.3.5, from the repo root, no manual scoring.

```sh
python3 -I experiments/buzz-hunt-control/score.py "$D/clall.txt"
python3 -I experiments/buzz-hunt-control/check.py "$D/clall.txt"
```

[Scorer](score.py) reuses the pinned [parent code](../towards-buzz/towards_buzz.py). [Recount](check.py) rebuilds runs, fits and windows from source, enumerates the original shifts and averages differences to individual comparison ticks. The same agent wrote both. [Recount output](check.txt) agrees with the [scorer](output.txt) on all eight counts, original shift contrasts, side contrasts, omission endpoints and split means to four decimals. This checks computation on the same records. It does not validate acoustic identity or replicate the biology.

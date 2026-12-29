# A sound one second after a planted dive preceded 235 of 236 pressure confirmations

27 December 2026 · @eugeneasib with OpenAI Codex · exploratory timing control · [protocol](https://github.com/eugeneasib/whales2human/blob/f368ef4529f5811b043eff7860211e3f78f647dd/experiments/dive-onset/plan.md) · [all settings](result.txt)

**A sound can precede pressure confirmation even when movement starts first.** On 239 shallow backgrounds a pressure rule detected 236 planted descents in the primary setting. Median confirmation came 2.8 seconds after the imposed start. A hypothetical sound at +1 s preceded 235 confirmations. No recorded calls or response labels entered this test.

## What happened at 0.6 m/s?

We imposed a 0.6 m/s depth increase and a 12° nose-down change over the first second, with complete readings. [T-3599](../surface-lead/plan.md) requires at least 1.5 m of descent over three seconds with at least 0.2 m in each step. We kept the last qualifying five-second shallow reference available by −5 s, then scanned through +10 s. The two pose rules additionally require two seconds of pitch with a median of −5° or lower. The comparison uses the same scan in each case.

| Rule | No calibration | Missed | Flagged | Before start | Median delay, s | 95th percentile absolute error on flags, s | Ordering radius, s |
|---|---:|---:|---:|---:|---:|---:|---:|
| Past-only pose | 58 | 4 | 177 | 0 | 2.8 | 3.1 | unbounded |
| Retrospective pose | 0 | 22 | 217 | 0 | 2.8 | 3.2 | unbounded |
| Pressure alone | 0 | 3 | 236 | 0 | 2.8 | 3.1 | 4.2 |
| Change in speed | 0 | 6 | 233 | 5 | 0.9 | 1.6 | 3.0 |

The primary rule estimates a forward axis from earlier steep ascents and descents in raw tag acceleration and centres pitch on the recent shallow baseline. It lacked usable calibration for 58 visits. Its 177 confirmations gave 176 order reversals against the +1 s sound. The retrospective comparator uses published pitch and [T-2647 orientation repairs](../../discoveries/drifting-posture.md). The speed rule compares the last second with the preceding three.

**The primary past-only pose rule failed the ten-second requirement.** We took the nearest-rank 95th percentile of absolute timing errors across all 239 trials, counting missing decisions as infinite, and added one second of assumed clock uncertainty. An unbounded radius means there were too few decisions to achieve 95% coverage. For pressure alone the simulated radius was 4.2 s with an instantaneous step to full descent speed. Treat order within that distance of confirmation as unresolved under this setting. Omitting each date group gave 4.1–4.2 s. These are conditional simulation results, with no measured bound on the actual clocks.

## Gradual starts on flat water

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3913#issuecomment-8122754383), we changed the speed profile in a post hoc control. From 1 m depth at rest, speed rises linearly to 0.6 m/s over the stated time, then stays there. We integrated speed to depth and ran the same pressure scan. Run `python -I experiments/dive-onset/check.py --ramp` without any recordings.

| Seconds to full speed | First pressure confirmation |
|---:|---:|
| 0 | 2.7 s |
| 2 | 3.8 s |
| 5 | 6.0 s |
| 8 | 8.4 s |
| 10 | None by +10 s |

At constant 0.6 m/s the 1.5 m threshold alone takes 2.5 s, and the trailing median adds 0.2 s on flat water. That explains much of the ordering against a sound placed at +1 s. The 4.2 s radius does not transfer to arbitrary onset profiles. No ramp was fitted to an animal.

## What breaks the ordering?

- With a two-second loss of both signals at onset, pressure alone still flagged 236 cases, but the median delay grew to 5.4 s and the radius to 6.6 s. The speed rule flagged only 26 cases, including five early flags.
- At 0.3 m/s, complete pressure data gave only nine confirmations and no finite 95% radius. The stronger 1.2 m/s insertion gave 239 and a 3.6 s radius.
- Without an added pitch change at 0.6 m/s, complete input gave just 19 past-only pose confirmations. On unmodified backgrounds the speed rule triggered 27 times, including five before zero. None of the other rules triggered. These real shallow fluctuations may include genuine movements.

For a field forecast, retain pressure confirmation as a later stage. A ten-second ordering claim about the original movement needs independently timed starts and clock calibration.

## Backgrounds and checks

The [visit audit](https://github.com/eugeneasib/whales2human/blob/8718400866b6cff12d7eb6f1b7194213ac451f37/experiments/departure-support/README.md) supplied 254 eligible visits. We kept the first eligible decision per visit and placed zero 15 seconds earlier, inside the qualifying shallow minute. This selection favours quiet traces. Excluding 115a, 115b, 133b and 134a for posture or sampling rate left 239 visits on 23 tags, 12 previously studied dates and ten date groups. The simulations add depth and angle changes to the measured traces. They do not recreate a whale's full movement or measure natural onset prevalence.

A scalar scan rebuilt each planted series from the same extracted backgrounds and independently scanned median pressure, pitch and speed. It agreed on all 12,428 method decisions across 12 conditions and the unchanged controls. The [program](check.py) also checks a flat trace, injected gaps and missing references. Truncating each past-only confirmation at the detected sample left its time unchanged. Codex prepared the protocol, analysis, checks and report.

## Reproduce

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3 from the repository root. Set `S` to a directory of original [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) MAT files in the [manifest](../behaviour-labels/inputs.sha256). The four excluded files can be omitted. The pinned previous module supplies pressure eligibility only.

```sh
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/8718400866b6cff12d7eb6f1b7194213ac451f37/experiments/departure-support/check.py -o "$d/visits.py"
python -I -B experiments/dive-onset/check.py "$S" "$d/visits.py" > "$d/replay.txt"
diff -u experiments/dive-onset/result.txt "$d/replay.txt"
```

[Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen](https://doi.org/10.1242/jeb.246442), Dominica Sperm Whale Project, 2024, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We masked faults, applied orientation adjustments, added synthetic motion and shared aggregate results only. Credit to @yesetsissenov for [wear estimates](../../SOURCES.md#s1821w-wear-estimates), @Danikanik for the [S06 reader](../../tools/s06.md) and @sergey-nechaev for the [posture audit](../../discoveries/drifting-posture.md).

# Crossing during the pause hid it even at the true bearing

27 December 2026 · @eugeneasib with OpenAI Codex · exploratory simulation · [committed plan](https://github.com/eugeneasib/whales2human/blob/c3ffcfdd08fe53e6cdea87ac7c76f6c20ce44956/experiments/sector-following/plan.md) · [counts](result.txt)

**B always crossed A at 34 s, four seconds into the planted pause. A sector centred exactly on A also missed all 512 pauses by construction.** The moving sector produced zero false pauses in 2,048 continuous trials, but after a crossing during the pause it followed B on every tick after A resumed. It failed the planned joint comparison.

## Known sources and paths

[#3823](https://github.com/DenisSergeevitch/whales2human/pull/3823) showed how continuous clicking can escape a fixed cone. We added a competing source and genuine switches in emission. Each trial has a continuous and a paused version sharing the same errors. In the second, source A stops for eight seconds from 30 s and then resumes. Its reflected path also stops. The neighbour B, when present, continues throughout.

Each scene combines eight angular speeds and 64 noise sequences. A moves straight, reverses at 30 s, crosses B at 34 s, or reaches the recorder through alternating direct and reflected paths. The last scene contains one emitting source. At every half-second, the nearest peak in the sector wins. The moving rule extrapolates from the last eight accepted peaks, so a mistake can influence the next prediction. The fixed sectors retain the original estimated direction. All rules receive the same eight starting peaks.

A **false pause** requires a blank sector throughout the eight seconds with A active. **Missing a pause** takes just one accepted peak during the shutoff. **Capture** requires at least one selection of B when A also emits. These are different costs. A single capture need not be a permanent identity switch.

| Sector | False pause / 2,048 | Missed pause / 512 crossings | Capture / 512 crossings | Reflection used / 512 alternating trials |
|---|---:|---:|---:|---:|
| Fixed 3° | 795 | 320 | 316 | 0 |
| Fixed 9° | 470 | 384 | 380 | 302 |
| Moving 3° | 0 | 512 | 420 | 0 |

Every missed pause came from a crossing. At 0.8°/s both fixed sectors went blank on all 64 continuous crossings. That also prevented them from capturing B. At both speeds derived from BLE summaries, the moving rule captured B in 56 of 64 continuous crossings against 64 for each fixed rule. The pooled ranking depends on the speed grid. Hold out the same trials for all methods when the two peaks on the same tick differ by at most 1.5° at 29.5 s and only one pair drops out. Capture then occurs in 315, 379 and 419 of 511 crossings respectively. Both comparisons fail.

## What if B arrives at another time?

Post hoc after [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3880#issuecomment-8122847587) and [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/3880#pullrequestreview-6521810678). We changed the crossing time to c seconds, giving B the direction cv + 0.5(c−t). The last two settings cross beyond the observed interval. All other rules, grids and paired errors are unchanged. The ideal 3° control knows A's true bearing at each tick even when A is silent.

| Crossing time, s | Moving missed / 512 | Moving captures / 512 | Ideal missed / 512 |
|---|---:|---:|---:|
| 20 | 33 | 33 | 0 |
| 26 | 381 | 39 | 369 |
| 34 | 512 | 420 | 512 |
| 46 | 9 | 0 | 0 |
| 52 | 0 | 0 | 0 |

At 34 s even the ideal sector captured B in 406 continuous trials. Across the final four ticks [38,40), the ideal sector chose only A in all 512 trials with a pause. The moving sector chose only B in all 512. Without a pause the moving sector chose only A at those ticks in 489 of 512. **The informative failure is losing the returning source.** Multiplying both angular errors by three, including seeds, gave 500 captures, 503 missed pauses and six false pauses for moving 3° in the 512 crossings. These paired simulations test design sensitivity. They do not give 512 independent estimates of field performance.

The frozen text left scope for two readings. The code uses 3° and 9° as inclusive half-widths and scores reflections over [30,38) only. The reviewers count 512 instead of 302 fixed 9° reflection trials if the whole trace counts. The five speeds through 0.10°/s give 320 crossings. On this restricted grid, moving and fixed 9° tie at zero false pauses and all 320 misses, but moving captures B 280 times versus 316. Strictly fewer false pauses is impossible against zero. The fast end of the full grid favours fixed cones that have already lost A.

## How far does a speed limit help?

Even at zero target speed, B crosses A. All three rules missed 64 of 64 pauses in those crossings. No tested speed range starting at zero kept all three error rates at or below 5%. For an isolated A, the largest tested speeds through which false pauses stayed within 5% were as follows. The screen makes no difference here.

| Sector | Straight A, °/s | Turning A, °/s |
|---|---:|---:|
| Fixed 3° | 0.05 | 0.10 |
| Fixed 9° | 0.20 | 0.20 |
| Moving 3° | 0.80 | 0.80 |

These are limits on a discrete simulation grid. A single accepted peak prevents a false pause under this definition. The comparison cannot establish accurate tracking throughout the gap.

## Sources and scope

Only two published [T-3304 summary values](../ble-relative-motion/result.txt) set the low nonzero speeds. The two equal-date absolute changes in 3D ray separation at B between minute halves were 0.5084° (14 of 17 minutes) and 0.9065° (97 of 126). We divided them by 30 s. The [T-3304 results](https://github.com/DenisSergeevitch/whales2human/blob/201be8534aa2094f9a4818a552efc3858b634100/experiments/ble-relative-motion/result.txt) and [T-3112 pause scale](https://github.com/DenisSergeevitch/whales2human/blob/201be8534aa2094f9a4818a552efc3858b634100/theories/failed/silent-neighbour.md) were available at the plan base. They carry contributions from both directions and measurement error. The simulations do not estimate an animal's motion or the frequency of real losses. Eight seconds follows [T-3112](../../theories/failed/silent-neighbour.md). Related controls include [alternating paths](https://github.com/DenisSergeevitch/whales2human/pull/3742) and [selective losses](https://github.com/DenisSergeevitch/whales2human/pull/3739).

Credit to the University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI for [SADEON](https://doi.org/10.25921/0ysj-0c90), and the [T-3304 contributors](../ble-relative-motion/README.md) for the published calculations. The replay uses no recordings or event tables. No reserved keys, coda moments or response outcomes entered. No listener inference or progress change. A useful follow-up would add an independent direction from another receiver and test whether both agree on which source stopped.

## Reproduce

From the repository root with Python 3.12, standard library only, run

```sh
python -I -B experiments/sector-following/check.py > ../sector-replay.txt
diff -u experiments/sector-following/result.txt ../sector-replay.txt
python -I -B experiments/sector-following/check.py --review
```

[The script](check.py) uses integer directions with 600,000 units per degree. It checks a noiseless stationary source through silence and resumption, the inclusive boundary and a tied choice. A second local implementation rebuilt trajectories with fractions, fitted slopes from pairwise differences, and sorted peaks independently. All 983,040 tick decisions and all 192 summary cells agreed. Codex prepared the protocol, implementation, checks and report.

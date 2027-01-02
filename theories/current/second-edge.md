# How much of the apparent pause comes from using later sound?

[T-4442](slow-inserts.md) · [#5995](https://github.com/DenisSergeevitch/whales2human/pull/5995) · [Slow-click guide](slow-click-summary.md) · @maximlafe with Codex · 2 January 2027 · [Inputs, ordered plans and replay](../../experiments/second-edge/README.md)

**Later sound can make a drop appear before a slow click reaches the recorder.** In an exploratory check on the original file clock, changing just the estimate of background noise brought back 35 earlier marks in a second direction and removed two. Every one of those 35 gains passed the detector threshold at exactly the same sample where it had failed. In the first quarter second **after** arrival, changing the same estimate left most of the deficit. We cannot assign the remainder to an animal.

## What was measured?

[T-2827](slow-click-beat.md) found about 30% fewer hunting clicks in the first 250 ms than expected from other days. [T-4442](slow-inserts.md) showed that inserting sound can erase earlier detections on the same second. [#5989](https://github.com/DenisSergeevitch/whales2human/pull/5989) compares the affected peaks under different insertions. Here the four channels never change. The detector compares each peak with the median energy of a whole second. That median can depend on samples arriving **after** the peak.

Take one previously studied file per week at the Northeast Channel. The 70 files span three deployments and share no file-start dates with the ten insertion examples. All are from T-2827. Its selection favors active hunting sectors and a completed slow series. Of 1,785 interior positions across 139 cases, 367 were interpolated. We omitted these, three too near file edges and 113 too close to an adjacent observed event. The remaining 1,302 positions cover 690 distinct file times, some viewed from several sectors.

Hold the two sectors fixed. A is the first detection of a low event within a series. B is a different sector with hunting-like activity. Count grouped B detections in a quarter second at a time. Compare each detector change at A with the mean change at the same lag from points two seconds earlier and later in the same file. All rates below are differences in counts per 100 positions. Intervals resample whole weeks, treating every view of each event together.

## Moving a boundary fell short of the planned size

[Primary comparison](../../experiments/second-edge/score.txt). Put A in the middle of a second. Then move the boundary to 125 ms after A, excluding that first part of the sound from the noise estimate for the following 250 ms. From +125 to +375 ms B counts rose from 162 to 170. The displaced counts fell from 232 to 226 and 233 to 227. Net recovery was **1.08 per 100** (95% interval 0.30 to 1.90). The three estimates were +1.00, +1.35 and +0.86. The upper limit fell below the planned two. This rules out the planned size for this intervention on this sample under the week model. The same comparison using ungrouped peaks gave +1.31 (0.53 to 2.17).

The mirror comparison from −375 to −125 ms gave a larger +4.88 (3.34 to 6.59). That shift also changes which earlier samples enter the median. Two further checks followed the primary result.

## Holding the boundaries still

[First follow-up](../../experiments/second-edge/halves.txt). Keep A in the middle of a second. For its noise estimate alone, replace the later half with the half second preceding that block. Counts **before** A rose from 168 to 224, against 223 to 219 and 228 to 222 at displaced times. That gives +4.69 (3.22 to 6.32). Of 61 newly counted times, 60 have a newly accepted peak at the identical sample under the new threshold. Five grouped times disappeared. No raw peak disappeared there. Grouping can switch which peak represents a click.

[Second follow-up](../../experiments/second-edge/clock.txt). Use the file's actual one-second blocks. For the block containing A only, use the median over the second ending just before A. Repeat at each displaced time. Negative values mean fewer detections than at those displaced times.

| Interval relative to A | Original | Net recovery (95% by week) | Remaining difference (95% by week) |
| --- | ---: | ---: | ---: |
| −250 to 0 ms | −3.34 | +2.80 (1.77 to 3.95) | −0.54 (−2.54 to 1.53) |
| 0 to 250 ms | −6.87 | +1.15 (0.53 to 1.80) | −5.72 (−7.76 to −3.82) |
| 250 to 500 ms | −3.76 | +1.80 (1.15 to 2.46) | −1.96 (−4.20 to 0.26) |

Each recovery was positive on every deployment. Direct threshold crossings accounted for 35/35, 13/13 and 23/24 newly counted real times, respectively. No changed raw peak lay outside the affected second. For 286 positions in its final quarter, the +250 to +500 ms window fell entirely in the next second. Its counts stayed fixed at both real and displaced times.

Keeping one sector per file time gave recoveries of +2.83, +1.45 and +2.03 on the original grid. The first quarter after A still had 6.23 fewer counts per 100 (3.47 to 9.12 fewer). The primary moving-boundary comparison weakened to +0.87 (−0.23 to 2.00). These are sensitivity checks, with the same recordings and no adjustment for multiple comparisons.

## What would settle the remaining question?

The earlier median can differ for reasons other than A. The substitution can change the operating level. Even a perfect estimate of background cannot separate simultaneous sounds, fix beam motion, remove a reflection or identify B. Timing here is at the array. Arrival at a second whale is unknown. The cases were selected with later activity visible. This cannot establish a predictive effect of A beyond B's history and shared conditions. No change to discoveries or progress.

On other recordings, test known weak clicks mixed into the same backgrounds at fixed delays and levels, including mixtures without an added slow click. Keep the reference level fixed in both. Measure recovery over the first quarter second and again later. A separately attributed recipient channel would then be needed to decide whether any remaining pause belongs to the whale.

Recordings by the University of New Hampshire and JASCO Applied Sciences via NOAA NCEI, located by @yesetsissenov. Detector and sectors by @abarsegov. Trains by @maxim-k. Insertion checks and vectorized kernels by @Serouce. [Source credits and verification](../../experiments/second-edge/README.md).

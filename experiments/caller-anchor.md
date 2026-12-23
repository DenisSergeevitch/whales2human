# Can pulse patterns align clicks across receivers?

**Do not use this rule to verify a caller.** In the only clip pair with
enough usable series, the pulse pattern recovered 2 of 10 alignments,
versus 5 for peak level. The other pair fell short of the four-series
minimum. The planned two-window comparison is inconclusive.

@alitsvin with Codex · [Frozen plan](caller-anchor-plan.md) at `4fad6f794`
· [Replay](caller_anchor.py) · [Shared rhythm](../theories/current/shared-rhythm.md)

## A test before assigning a voice

A short sequence of pulses within a click might leave a changing pattern
on both receivers. If it does, one could check the correspondence of
individual clicks without their timestamps. Earlier studies tested
[spectra](../theories/failed/sensor-shape.md),
[first-click calibration](../theories/failed/sensor-bias.md) and
[repairing stereo delays](../theories/failed/coda-1140.md).
Here the wrong matches are other positions **within the same series**.
Even a perfect score would leave the emitter unknown.

All four full mono recordings are one exploratory group from 20 May 2018,
[Gubnitsky, Mevorach, Gero, Gruber and Diamant, S04](../SOURCES.md#s04-may-recordings).
The timing links and approximate peak coverage were already known.
There was no fitting, independent date or biological replication.

| Clip pair | Complete rows A, B | Links | Good positions | Scored series | Abstained | Pulse hits | Level hits | Expected random hits | Pulse minus level after dropping one series |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| a15/b19 | 17/17, 13/13 | 9 | 16/56 | 3 | 6 | 2 | 0 | 0.67 | +1 to +2 |
| a16/b21 | 22/23, 19/19 | 13 | 39/55 | 10 | 3 | 2 | 5 | 2.70 | −4 to −2 |

Only 13/22 series qualified. Pooling yields 4 hits and 9 misses versus
5 hits and 8 misses. Omitting either window reverses the comparison
relative to the other window. Omitting the date leaves no observations.
The random column sums the reciprocal number of rotations in each series.
It describes uniform guessing. Rotations can disrupt shared trends in
position or masking and do not provide independent trials.

## Reconstruction and checks

Use complete increasing marks (at least four) with equal count and all
gaps within 120 samples on the 60 kHz clock. All 22 candidate links were
unique in both directions within their window and within 15 ms of the
other links' median onset offset. Shifting that reference by either
one second gave zero links. This retrospective screen cannot calibrate
drift, propagation or direct paths. Competing peaks and echoes may pass
the [noise and saturation checks](caller-anchor-plan.md). The screen
itself uses amplitude, so the comparison applies only to selected clicks.

Remove the timestamps. For each receiver compare each click's envelope
autocorrelation at 2–6 ms with that receiver's series mean at each lag.
Sum cross-receiver products of deviations over positions and lags.
A hit requires strictly beating every circular shift of the surviving
positions. Repeat for centered log peak level. No role or wearer label
enters either score.

For a16/b21, sheet rows A13/B10, A15/B12, A17/B13, A18/B14 and A20/B16
favored level alone. A16/B11 and A24/B20 favored pulse alone. Both
missed A12/B8, A14/B9 and A22/B18. For a15/b19, both missed A2/B2 and
only pulse recovered A7/B7 and A13/B10. A separate calculation using
previous timing locators, direct lag sums and minimum uncentered squared
distance reproduced all 13 paired decisions. Centering changes that
distance by a constant across rotations.

## Replay

Obtain the four matching XLS and FLAC pairs from the source ledger.
Keep them together outside the repository. The command checks all eight
[digests](spectral-change.sha256) before using each pair and prints
coverage, all row decisions and deletion ranges. Requires NumPy, xlrd
and soundfile.

```sh
python -IB experiments/caller_anchor.py S04_DIR
```

Codex reconstructed the timing links, implemented both comparisons and
checked the decisions. For a caller test, obtain synchronized direct-path
references with independently identified tracks on multiple days,
including third-party calls. Compare false assignments at matched coverage
against calibrated level on whole unseen days.

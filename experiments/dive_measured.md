# W02 · Does click timing help once descent speed is continuous?

The proposed improvement failed on these development dates. With a binary speed split, the [initial comparison](dive_by_date.md) favored adding fast onset. With continuous speed, mean Brier loss rose from 0.028889 to 0.036687. Only 29 April improved, by 0.000008. The two comparisons use different ways of pooling events, so the reversal alone cannot establish its cause.

## Reproduction

Use the [W02 inputs](README.md#dive-forecasts) and standard Python 3.11+. Pass the directory containing S01/sperm-whale-dialogues.csv and the twelve S06 MAT files listed in inputs.sha256. From the repository root run

```sh
python3 -I -B experiments/dive_by_date.py
python3 -I -B experiments/dive_extract.py "$D"
python3 -I -B experiments/dive_speed.py
```

The second command generates experiments/dive-speeds.csv locally. Keep it out of the commit. The extractor reads only the pinned MAT layout. It checks hashes, attribution and the three W02 decisions on the 45 selected calls. Credit to [Sharma et al.](../SOURCES.md#s01-dominica-dialogues) and [Jacobs et al.](../SOURCES.md#s06-depth-and-posture) for dialogue and sensor data. The [S06 archive](https://doi.org/10.17632/msvscjgtfp.2) is CC BY 4.0. We derived vertical speeds from pressure.

## Comparison

Speed is the change in trailing five-sample median depth between six seconds and one second before click one, divided by five. Predict at least 20 minutes away after click five. Each date is scored using only the other six dates. Training observations receive weight exp(−0.5 × (speed difference / 0.2 m/s)²). The joint forecast also sets weights to zero for a different fast flag (first four intervals total under 0.5 s versus longer or equal). Both use (1 + weighted long trips) / (2 + total weight). Average squared errors within dates and then equally across dates. Gain is speed loss minus joint loss.

The bandwidth and rule were fixed in a synthetic sensitivity exercise before reading measured speeds. Support required lower mean loss and improvement on at least four dates. This was exploratory, with the original benchmark results known.

```
date         speed     +fast      gain
2014-04-16   0.007010  0.009236  -0.002226
2014-04-24   0.114093  0.114308  -0.000215
2014-04-29   0.010488  0.010480  +0.000008
2015-03-02   0.025023  0.062766  -0.037743
2015-03-19   0.025258  0.025679  -0.000421
2015-03-26   0.007592  0.007851  -0.000259
2015-03-31   0.012756  0.026486  -0.013731
date mean    0.028889  0.036687  -0.007798
Dates improved 1
```

At dialogue row 514 the caller descended at 0.400 m/s and returned early. Adding fast onset raised the long-trip probability from 0.127 to 0.526. At row 232 it helped, raising the estimate from 0.623 to 0.726 for a long trip. The largest losses were on the two dates with discordant binary cues. Splitting by timing reduces the weight of available neighbors and can pull sparse forecasts toward 0.5. The result is specific to this estimator and these development data. It cannot rule out information in click timing or establish a listener response. An independent test needs new encounters with the model fixed in advance.

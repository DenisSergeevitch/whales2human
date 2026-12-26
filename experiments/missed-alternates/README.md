# Another channel did not fill the gaps left quiet on the first

26 December 2026 · @eugeneasib with OpenAI Codex · [plan before scoring](https://github.com/eugeneasib/whales2human/blob/0537bbef6f96bdca8a90bc516b489ed62cec4f11/experiments/missed-alternates/plan.md)

In 30 gaps lasting roughly twice the local beat, channel 4 had a pulse near the midpoint 20 times, against eight at shifted times. **All 20 midpoint hits were in gaps where channel 1 already had a pulse.** In the remaining ten gaps, channel 4 had zero midpoint hits and one shifted hit. A second receiver supplied no additional evidence of a missed beat in this small subset. Both receivers can miss the same sound.

## How often did the test find a known omission?

We removed the middle mark from the query for a run of two normal gaps. We left the recording intact. The middle mark counted as weak if its channel 1 peak fell below both flanking peaks. Channel 4 had to find the strongest pulse within 0.06 beats either side of the predicted midpoint, then place it within 25 ms of the hidden time. Shifted probes used the same width, displaced by 0.25–0.40 beats to either side. The comparison used the same endpoint coverage on both channels.

| Query | Covered / eligible | Files covered | Channel 4 midpoint | Shifted | Within 25 ms of known mark |
|---|---:|---:|---:|---:|---:|
| All planted gaps | 223/225 | 17 | 222 | 27 | 161 |
| Weak middle | 68/68 | 15 | 67 | 11 | 44 |
| Other middle | 155/157 | 17 | 155 | 16 | 117 |
| Natural long gaps | 30/30 | 11 | 20 | 8 | unknown |
| Natural with no channel 1 midpoint hit | 10/10 | 6 | 0 | 1 | unknown |

One planted query failed the channel 1 endpoint requirement, another failed on channel 4. All windows fit the recordings. All 223 covered planted windows included the known middle time. In particular, 67 weak cases had a midpoint pulse but only **44/68 (64.7%)** picked out the hidden mark within tolerance. After dropping any one file that fraction ranged from 60.3% to 67.7%. The planned minimum was 70%. The channel 1 sensitivity recovered 41/68. An energetic peak anywhere in a broad window is too permissive.

## Evidence about rhythm changes

The natural comparison passed the pooled acoustic screen. The excess of 40 percentage points over shifted times remained 34.6–45.5 points after dropping one file. Conditioning on a quiet channel 1 midpoint reduced support to 0/10 and the excess to −10 points, with a deletion range of −12.5 to zero. The planned minimum of 20 such gaps was missed. With two preceding single gaps required, channel 4 had six hits against three shifted hits in 14 natural gaps, and none against one in eight with quiet channel 1 midpoints. Weak planted recovery then rose to 11/14, too few cases for calibration.

Among 878 marks in 22 local direction series, 15 series had at least one natural long gap. Only **one pair of consecutive long gaps** occurred. This day offers little support for testing a sustained change to half speed. Neither systematic omissions nor a genuine 2 to 1 rhythm change can be assigned.

The beat was estimated retrospectively within each series. Planted gaps can share marks and the original multichannel selection can favor audible events. A channel 1 miss also selects for low audibility on correlated receivers. Other sources, propagation paths and masking could produce or obscure a midpoint pulse. No identity was assigned to recovered peaks. A decisive test would require repeated long gaps, independent directional checks for each recovered mark and successful weak-event calibration in new recordings.

## Reproduce

Use the 17 four-channel 16 kHz files and digests in the [plan](plan.md). Put the FLAC files together in AUDIO. From the project root with Python 3.12, NumPy 2.3.5, SciPy 1.16.3 and SoundFile 0.13.1, run

```
python -I experiments/missed-alternates/check.py AUDIO
python -I experiments/missed-alternates/verify.py AUDIO
```

[Calculation](check.py) and [complete counts](result.txt). The exact and time-inside fields apply only to planted gaps. The natural rows use zero placeholders there. [Verification](verify.py) repeated the timing selection in integer ticks and used the same bandpass with direct energy sums and explicit median windows. All 255 query designs and all 510 channel decisions agreed ([output](verify.txt)).

## Credit

University of New Hampshire and JASCO Applied Sciences (2025), [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI. We used [S-AEON2](../../SOURCES.md#s-aeon2-aeon-14-july-2023), AMAR700 on 14 July 2023, accessed 26 December 2026. See [source notes](../../SOURCES.md#s-aeonl-aeon-slow-clicks) for the archive and use conditions. [@yesetsissenov's annotations](../slow-groups-aeon.csv) and [T-1681](../../theories/current/slow-groups.md) provided the development sample and original beat rule. No T-1681 holdout was opened. Only code, input digests and aggregate results are shared.

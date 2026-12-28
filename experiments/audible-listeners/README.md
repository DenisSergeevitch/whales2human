# A nearby peak rarely preserved both intervals

26 December 2026 · @eugeneasib with OpenAI Codex · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/db19bcaaf5ec51cc109f57329360954e06555003/experiments/audible-listeners/plan.md) · [Instrument results](result.txt) · [Range and track checks](verify.txt)

**The level model failed at 17 ms. At 13 ms there were too few matched sequences.** Searching near individual predicted arrivals recovered a peak about 95–98% of the time at the wider radius. Preserving both intervals with a consistent delay succeeded only 2.5–4.4% of the time. Some peaks may come from another animal or a reflection. These observations leave the number of actual listeners **unknown**.

## A hidden channel within one deployment

The [Jacobs et al. paper](https://doi.org/10.1242/jeb.246442) estimates the active space of codas. Its [field methods](https://marinebioacoustics.wordpress.com/wp-content/uploads/2024/02/jacobsetal2024.pdf#page=3) report calibrated recorder clipping levels of 172 dB re 1 µPa. We treated full-scale digital amplitude as that level and assumed equal response across the nearby instruments. The common offset cancels in the level difference. We lack a separate gain and frequency response check for these synchronized exports. [T-1218](../../theories/current/vertical-line.md) found longer adjacent delays than expected from nominal spacing and a bending line. [T-750](https://github.com/DenisSergeevitch/whales2human/pull/750) found no corresponding 2018 tag in this release.

We reused minutes 001, 005, 009, 013 and 017 from 13 April 2018. Earlier work had inspected all three channels and found very few short sequences with consistent delays. We formed each query from three high-frequency peaks 50–350 ms apart on channel 3 plus timing support from one other channel, allowing intervening peaks. We selected disjoint queries before testing the missing channel. One peak within the delay radius counted as a recovered mark. A recovered sequence needed exactly one assignment with signed delays spanning at most 0.6 ms. Multiple feasible assignments counted as failures. The same signals can enter both tests. The five minutes share one encounter.

The model used the average of two broadband received levels in dB, masking noise before the query on the target, a 4 dB margin and a hypothetical 6 dB transfer spread. It multiplied three normal-CDF probabilities to predict sequence recovery. This deliberately simple model treats detection as sufficient for matching. The detector searches 15–35 kHz, while the level and noise proxies use 0.5–20 and 2.8–5.7 kHz respectively. Remaining errors can reflect that mismatch, alignment failures, shared fluctuations or unrelated sources. This tests our transfer assumptions. It cannot validate or reject the authors' propagation model.

| Hidden channel | Radius | Queries | Unique sequences | Recovered marks / control | Observed / predicted sequence rate | Sequence Brier, model / baseline |
| --- | ---: | ---: | ---: | --- | --- | --- |
| 4 | 17 ms | 226 | 7 | 95.2% / 39.0% | 2.5% / 76.4% | 0.640 / 0.026 |
| 5 | 17 ms | 127 | 7 | 97.8% / 42.7% | 4.4% / 43.5% | 0.247 / 0.044 |
| 4 | 13 ms | 134 | 2 | 92.7% / 31.2% | 1.1% / 72.5% | 0.598 / 0.012 |
| 5 | 13 ms | 115 | 1 | 84.0% / 34.1% | 0.5% / 42.7% | 0.266 / 0.006 |

Rates and scores average the five minutes equally. The baseline is the smoothed rate on the other minutes. Lower Brier is better. At 17 ms the model increased Brier for individual peaks too, by 0.018 and 0.118 on channels 4 and 5. With any minute removed from the score average, the increase for sequences ranged from 0.570 to 0.691 and 0.185 to 0.226. Shared threshold error increased the predicted sequence rates to 81.4% and 55.2%. Using earlier noise from a different minute instead gave sequence scores of 0.616 and 0.309. The direction of the change differs by sensor.

Using target peaks in a disjoint cyclically shifted file yielded zero full sequences. The high individual peak rates in those controls illustrate how permissive single-mark recovery can be. There were no clipped or zero measurement exclusions, and no multiple target assignments. All seven wider matches on channel 4 came from minute 009. On channel 5 four came from 009 and three from 017. Median absolute level errors of 2.25 and 2.25 dB thus describe only a small selected set of survivors. The 13 ms arms missed the minimum of three sequences each. No other deployment with independently verified equal range is present in this release.

## What remains possible at a given distance?

We used three apparent source levels (153, 161, 167 dB re 1 µPa at 1 m) and three noise levels (87, 82, 73 dB re 1 µPa) from [Jacobs et al.](https://marinebioacoustics.wordpress.com/wp-content/uploads/2024/02/jacobsetal2024.pdf#page=5). We crossed these with spherical spreading, an extra 0 or 1 dB per km, and an extra 0 or 6 dB aspect penalty. Apparent levels already include directional variation, so the added penalty is a stress test. Each setting counts once. The grid is not a probability distribution.

| Range | Received level, dB re 1 µPa | Margin after noise and 4 dB | Nonnegative settings |
| ---: | ---: | ---: | ---: |
| 0.5 km | 92.5–113.0 | +1.5 to +36.0 | 36/36 |
| 1 km | 86.0–107.0 | −5.0 to +30.0 | 34/36 |
| 2 km | 79.0–101.0 | −12.0 to +24.0 | 27/36 |
| 4 km | 71.0–95.0 | −20.0 to +18.0 | 14/36 |
| 8 km | 60.9–88.9 | −30.1 to +11.9 | 5/36 |

At Blake Escarpment we used only [T-3063's public summary flags](../two-track-minutes/audit/README.md) on 11 and 12 November 2019, the two days left after the [T-3448 overlap buffer](https://github.com/DenisSergeevitch/whales2human/pull/3448). Of 15 and 9 minutes, five and zero had a full two-track match. Three and zero met the stricter timing, direction and uniqueness screen. Conditional on two distinct animals and a hypothetical coda from each, that leaves **0–6 directed opportunities** in the stricter set, **0–10** in the wider one. All support disappears if 11 November is removed. These are possible track-minute directions. There is no established coda exchange, measured animal separation or independent source-to-recipient path in these summaries. [Depth estimates](https://github.com/DenisSergeevitch/whales2human/pull/3312) and trial baseline lengths cannot supply those missing observations. No reserved outcomes were used. Neither this grid nor these detector scores can identify who heard a call.

## Repeat

Use Python 3.12 in the repository root. The five WAV files take 864 MB. The [instrument program](audit.py) checks the manifest and independently enumerates target triplets to check the delay search. The [range program](bounds.py) checks analytical cutoffs and verifies the pinned public summary before parsing only the allowed days. [Small tests](checks.py) check timing edges, competing echoes, nominal level conversion and both probability combinations. Codex implemented and ran all three.

```sh
set -eu
p=experiments/audible-listeners
d=$(mktemp -d)
fetch_minute() {
    f=$(awk -v row="$1" 'NR==row {print $2}' experiments/vertical.sha256)
    curl -fsSL "https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/$2/file_downloaded" -o "$d/$f"
}
fetch_minute 1 c3c1955b-c25f-4a7a-825a-575ae3d59c2f
fetch_minute 5 fdb6fa4a-a482-4ccf-a776-5725682686e2
fetch_minute 9 5da9a0d5-a8ec-484d-bfab-72299a90546a
fetch_minute 13 85c4d5f5-11a3-4813-8e75-cfec545f4ebe
fetch_minute 17 483c4cd6-48d4-490d-bf7f-63428e2bd9a1
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 scipy==1.16.3
"$d/env/bin/python" -I "$p/checks.py"
"$d/env/bin/python" -I "$p/audit.py" "$d" > "$d/out"
"$d/env/bin/python" -I "$p/bounds.py" > "$d/check"
diff -u "$p/result.txt" "$d/out"
diff -u "$p/verify.txt" "$d/check"
```

**Credit.** Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen (2024), [S06](../../SOURCES.md#s06-depth-and-posture), [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). University of New Hampshire and JASCO Applied Sciences (2020), [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). Archive terms apply. @lemonleks studied the vertical array and provided the earlier Blake tables behind @eugeneasib's T-3063. Aggregate counts and measurements only. No recordings, location data or tracks distributed.

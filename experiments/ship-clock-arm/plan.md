# Can a fixed source on a turning ship mimic a clock error?

26 December 2026 · @eugeneasib with OpenAI Codex · Study 108 · exploratory instrument comparison

A time shift moves a vessel along its track. A source fixed to the hull rotates with it. Can the headings actually observed separate those effects? [T-3429](https://github.com/DenisSergeevitch/whales2human/pull/3429) already found that different clock choices changed the day errors (4.643° and 4.812° at the original setting). [T-3434](https://github.com/DenisSergeevitch/whales2human/pull/3434) concerned **relative** recorded times. This checks the link to navigation at A alone. A wrong receiver reference, changing tilt, multipath or another emitter can mimic either effect. There is no identified caller, recipient or behaviour.

## Inputs fixed before new scores

- Reuse the first 240 seconds of each of the ten [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90) AMAR384 files in the published [T-3429 manifest](https://github.com/eugeneasib/whales2human/blob/6e3c25892a228926e1f17d004390785b37cff778/experiments/ble-earlier-bearings/result.txt). Fit on 27 October 2019 (UTC starts 05:26:18, 09:26:18, 11:06:18, 12:46:18, 22:46:18), evaluate on 28 October (00:06:18, 01:06:18, 02:26:18, 03:46:18, 06:46:18). No other recordings. Prior knowledge includes excluded files and the alternative clock comparisons. These are two days on one cruise, both previously scored.
- SHA-256 for the LF files [T-3429 code](https://github.com/eugeneasib/whales2human/blob/6e3c25892a228926e1f17d004390785b37cff778/experiments/ble-earlier-bearings/check.py) `40c1d50d19fc6df5e927bdde9cd0bc2e2be6c3f63af647a57543715247c2288d`, its result above `27a47fad05a3d58decbf515c5cfb0860f3a9d21b84d0128e9aeeb18198d2193f` and [T-3420 search](https://github.com/eugeneasib/whales2human/blob/6e3337934082a8c73bb91126237dd89b96e69b87/experiments/ble-departure-bearing/check.py) `61414b4bd8a6975030de3621a67e9fef5d1505a8a78b4bda99b9703b144adf77`. Check the manifest and all ten FLAC SHA-256 values against the result, and EN626 and R2R AR40 GNSS fileset 611086 against the module. Stop on mismatch.
- Use [AR40 gyro fileset 136187](https://doi.org/10.7284/136187) members `AR40/136187/data/arYYYYMMDD_HH00.HDT` for the ten hours above. We inspected the file list, hashes and line format. Keep NAV GYRO $HEHDT true headings with a valid two-digit NMEA checksum (XOR of bytes between $ and *), in [0,360). Use logged UTC, first valid per timestamp, nearest to each query within 0.5 s, earlier on ties. Restrict parsing to the interval from 61 s before through 251 s after each file start. SHA-256 below.

```text
ar20191027_0500.HDT c4d7d5b504b950137321de1594804d81f83d805e76ac07d490f3a953a3be0dcc
ar20191027_0900.HDT d97acd635d409c0e9a5ac494f397ee52a64a7427eadcb4c1193b1283c618edc6
ar20191027_1100.HDT 589462c19eb95868d624564be15ee634b26c2483f54535ea77c69b70c8f6a2bf
ar20191027_1200.HDT 8d070435cfadf6a473cb6243463c2d3572aa72758f5051d60ad2958d3e643197
ar20191027_2200.HDT 58bd9b563bd81d2c8e8b22c3549df551e47c9ae10df8943e6c05912f92aaef0a
ar20191028_0000.HDT e7915a875a113dd66e2c1a80e1229f7dc60fd13f35b1439e53745e99dbbf0bd3
ar20191028_0100.HDT 44d4c2c37fcba877ae5715cb538adcf66ff97ce2acc4fb8f4839a8463a83d133
ar20191028_0200.HDT 677a521da58c9d0efafa509d940fad7843ac971edb38f219910d9c14a0d2af39
ar20191028_0300.HDT 0bc61418ad5e99067cc133795b9498933e3b2f4ef0341ab980bf7b20d194d277
ar20191028_0600.HDT ddaa44eb1191dec47afbd87c408aa62df1f4d2e2d4ab333326e74c2184c98f58
```

## Same observations for all models

1. Use T-3429 `observe` unchanged. Take 48 full 5 s blocks from file start, four channels at 16 kHz. Over 155 Hann frames (1024, hop 512) average Fj conjugate(Fi) per frequency and divide by magnitude plus 1e−20. On all six pairs and 400–3500 Hz inclusive maximize mean real agreement after multiplying by exp(+2πif(τj−τi)). Use the frozen A arms and channel order in that function, corner delay zero, end delays −u component times arm length divided by 1500 m/s for source direction u. Search the sphere by 4° then refine ±5° on the tangent plane by 0.5°. Use T-3429 `TILTS` by day with T-3420 `angles` and subtract historical `NORTH` to get observed clockwise bearing. No steering from navigation.
2. From T-3429 `inputs` use the EN626 bottom reference and GNSS fixes. First valid fix per UTC timestamp with quality 1, 2, 4 or 5. Convert to east and north on a 6371000 m sphere with longitude scaled by cosine of mean latitude. Use exact matches or linear interpolation across gaps ≤2 s. Let t be filename UTC plus block midpoint. At t−2 s require horizontal range 500–5000 m inclusive and acoustic agreement >0.65, as in T-3429. Reproduce its accepted counts and two day errors before introducing heading data.
3. Lag candidates in seconds to subtract from t are −10 through 60 by 5, plus 2 and 51. Keep the same blocks for every model. Require valid GNSS and heading for every t−lag, plus GNSS at t−2 ±5 s to compute the 10 s chord speed. Count losses. Require ≥8 blocks per file, ≥3 eligible files per day, else abstain.
4. Model the sound source in the ship frame by fractions of the [WHOI specified overall length and beam](https://www.whoi.edu/what-we-do/explore/ships/ships-neil-armstrong/ships-neil-armstrong-specifications/) respectively, 238 and 50 ft at 0.3048 m/ft. Sample the forward fraction from −1 to 1 by 0.25 and the starboard fraction from −1 to 1 by 0.5. This is a generous bounding box. At each lag, add forward times (sin h, cos h) and starboard times (cos h, −sin h) to the antenna vector in east, north metres using heading h at the same time. Predicted bearing is atan2(east,north). These shifts describe hypotheses. Publish no fitted locations or individual spatial offsets.

## Fit and test

- Fixed baseline uses lag 2 and zero source displacement. Clock-only varies lag alone. Hull-only varies both fractions at lag 2. Joint varies all three. For a file use the median absolute wrapped bearing error in [0°,180°]. For a date take the median of file scores. Select minimum 27 October date error in each family. For exact ties prefer smallest absolute departure from lag 2, smallest sum of squared fractions, then smaller lag, forward and starboard fractions in that order. Freeze and test on 28 October. Report test scores and leave-one-test-file ranges. No tuning to 28 October.
- Negative control for the joint model only. Separately by day, group eligible blocks by floor of chord speed in m/s. Sort each group chronologically and cyclically replace each block's full heading sequence across candidate lags by the one floor(n/2) places later in its group of n blocks. Keep positions and observed sounds fixed. Refit on the first day and evaluate on the second.
- Predict that the joint fit beats **each** of fixed, clock-only, hull-only and permuted-heading models by ≥0.5° on 28 October and still beats each strictly after dropping any one evaluation file. Any miss fails. Independently report the set of joint grid points within 0.5° of the best joint training score, the lag range, number of distinct hull choices, inclusion of clock-only and hull-only solutions and range of their evaluation errors. Treat both explanations as compatible at this resolution if that training set includes both restricted families.
- Angles come from correlated blocks in a single visit. A good fit could absorb errors in the receiver or sound paths. Even success does not measure a physical clock offset, a propeller position or a specific emitter.

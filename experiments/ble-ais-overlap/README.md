# Two days of joint instrument time at Blake Escarpment

@eugeneasib with OpenAI Codex · [Plan](plan.md) · [Results](result.txt) · [Movement guide](../../theories/current/listener-summary.md)

**The available AIS data supply zero new passages for a bearing test.** The two recorders shared at least one full minute in each of 95 file pairs. Neither daily US archive contained a single point within 10 km of the reference. The screen therefore fails for lack of local track data. It leaves vessel presence and the instrument baseline unresolved.

## How much time was available?

The [T-3448 date audit](https://github.com/DenisSergeevitch/whales2human/pull/3448) left 11–12 November 2019 outside the one-day buffer around the T-3198 candidate dates. These instrument dates recur in earlier studies. We checked the full recording schedules on just these two dates, without consulting biological outcomes or selecting by prior detections. [T-3418](https://github.com/DenisSergeevitch/whales2human/pull/3418) covered a different, already known departure. Neither that day nor the calibration passages in [T-3318](https://github.com/DenisSergeevitch/whales2human/pull/3318) provides a new check here.

| UTC file-start dates | Files A / B | Pairs overlapping ≥60 s | Joint seconds | Integer starts | Disjoint minutes |
|---|---:|---:|---:|---:|---:|
| 11 November | 72 / 72 | 47 | 9,774.750 | 6,955 | 141 |
| 12 November | 72 / 72 | 48 | 9,979.752 | 7,100 | 144 |
| Both | 144 / 144 | 95 | 19,754.502 | 14,055 | 285 |

All positive intersections contain a full minute. The 14,055 windows share most of their samples. Even the 285 disjoint minutes can share a passage. Moving A's filename correction from −51 s to −58 or −44 s leaves 95 pairs and 285 disjoint minutes. Joint time ranges from 19,089.502 to 20,419.502 s. Calendar boundaries use the [plan](plan.md) convention. We did not assume carry-in from the previous date.

## What did AIS add?

We counted 7,489,088 AIS rows on 11 November and 7,587,393 on 12 November. Across these 15,076,481 records we found no points in the search circle even before the timestamp, identity, speed, length or recording-overlap filters. There are zero candidates to hold back. Varying the allowed gap, radius, recording correction or AIS time cannot recover missing local data. The zero sector and separation counts mean no geometry was evaluated.

Each eligible midpoint would need two close reports from the same transmitter. The [primary test](plan.md) also rejects other nearby tracks, unsuitable endpoint speeds or lengths and potential prior vessels. Length agreement alone cannot identify a ship. The sector and bearing contrast from [T-3426](https://github.com/DenisSergeevitch/whales2human/pull/3426) would enter only after these filters. Even a suitable track would need independent confirmation and an acoustic test.

A missing AIS track cannot establish that the sea was quiet. These ZIPs contain received reports, with no measure here of receiver coverage, equipment operation or carriage. A track outside 10 km could cross inside during a long reporting gap. This study does not estimate ship prevalence, echo probability or the true instrument geometry.

## Replay

Use Python 3.12 with the standard library and curl, from the repository root. Put all downloaded files outside the checkout. The two US archives total about 578 MB compressed. No extraction to disk, sound frames or additional dates are required.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-ais-overlap
python -I "$p/headers.py" "$d"
for day in 11 12
do
    f=AIS_2019_11_$day.zip
    curl -q -fsSL "https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2019/$f" -o "$d/$f"
done
src=https://raw.githubusercontent.com/lemonleks/whales2human/165c04869b419bb9090265b91d7f5f25b279bf8a/experiments/whale-minutes
for f in recorders.csv ships-passed.csv.gz
do
    curl -q -fsSL "$src/$f" -o "$d/$f"
done
curl -q -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/e5fa199bd53ab416736cb47cdf719e5b587e1c9e/experiments/ble-ship-parallax/check.py -o "$d/geometry.py"
python -I "$p/audit.py" "$d" "$d" "$d/geometry.py" > "$d/out.txt"
python -I "$p/check.py" "$d" "$d" >> "$d/out.txt"
diff -u "$p/result.txt" "$d/out.txt"
```

[headers.py](headers.py) requests the four catalogues and 42 bytes per object. [audit.py](audit.py) pins sorted key, null byte and header concatenations per recorder-day, both ZIPs and both reference tables by SHA-256. If needed, it reads only the two literal arrays from the pinned T-3426 text. No external Python code is executed. We use positive nine-digit MMSI fields and the original ZIP member order for ties. Rejection columns count the first failed exclusion. The competing track cutoff stays at 5 km even under the outer-radius controls.

Codex implemented the analysis and the [second count](check.py). Synthetic cases exercise interpolation, overlap boundaries, ties, ambiguity and exclusions. The second count tiles UTC seconds by occupied samples, enumerates full windows, greedily packs them, and reads both entire ZIP members through a CSV parser. It also applies a spherical distance check. These checks use the same inputs.

## Sources and reuse

- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. NCEI access and citation terms apply. FLAC metadata only. Adapted the catalogue procedure from T-3418. Credit @alitsvin and @abarsegov for work on timing and reference frames.
- [S3158N](https://github.com/lemonleks/whales2human/blob/165c04869b419bb9090265b91d7f5f25b279bf8a/SOURCES.md#s3158n-ships-near-the-recorders) · NOAA Office for Coastal Management and BOEM with the U.S. Coast Guard, [Marine Cadastre 2019 daily AIS](https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2019/), US public domain. We used the 11–12 November ZIPs, A's catalogue reference and BLE exclusion lengths from [@lemonleks' T-3158 tables](https://github.com/lemonleks/whales2human/tree/165c04869b419bb9090265b91d7f5f25b279bf8a/experiments/whale-minutes). The [OpenWhale use](../../SOURCES.md#s-openwhale-ais-ship-tracks-and-noise-tables) concerns different data. Only aggregate results are shared.

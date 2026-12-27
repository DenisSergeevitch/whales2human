# Permuted ship headings predict the next day at least as well

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory instrument comparison

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/ce90a3ac27a0e066f339b37edd526407e00f684e/experiments/ship-clock-arm/plan.md) · [Program](check.py) · [All scores](result.txt)

**A joint fit of time lag and source displacement gave 1.982° median bearing error on the next day. Permuting the ship headings within speed bands gave 1.705°.** A lag alone gave 2.029°. The joint fit failed to beat each alternative by 0.5°, and its ranking changed when we dropped individual evaluation files. This passage cannot establish a physical clock correction or a stable source location on the hull.

## One ship visit, two dates

[T-3429](https://github.com/DenisSergeevitch/whales2human/pull/3429) had already examined these ten early BLE AMAR384 recordings and some clock alternatives. We kept those files, the same acoustic directions and the dated orientation assumptions. We fitted each model to 27 October 2019 and fixed it before evaluating 28 October. These days share one cruise and one receiver.

The [R2R gyro logs](https://doi.org/10.7284/136187) give true heading, distinct from the direction of motion over the ground. We treated the logged dates and times as UTC and used the nearest checksum-valid heading within half a second. We did not independently establish the logger's timing accuracy. The [plan](plan.md#same-observations-for-all-models) specifies the lag grid and the hypothetical hull sources scaled to [WHOI vessel dimensions](https://www.whoi.edu/what-we-do/explore/ships/ships-neil-armstrong/ships-neil-armstrong-specifications/). Some grid corners may be physically impossible.

All five training files qualified with 203 of 240 blocks. On 28 October the 00:06:18 file lost 17 blocks to the distance screen and 28 to low acoustic agreement. Its three remaining blocks fell below the eight required. All four other files qualified with 192 of 192 blocks. Requiring navigation and headings at every lag cost no further blocks. Each file contributes one median absolute wrapped bearing error in degrees. Day scores are medians of file scores.

| Model | 27 Oct fit | 28 Oct test | Drop one test file | 01:06 | 02:26 | 03:46 | 06:46 |
|---|---:|---:|---:|---:|---:|---:|---:|
| T-3429 fixed | 4.643 | 4.812 | 4.528–5.096 | 7.496 | 5.096 | 0.610 | 4.528 |
| Lag only | 4.622 | 2.029 | 0.646–3.411 | 3.411 | 5.100 | 0.646 | 0.595 |
| Hull source only | 4.381 | 3.891 | 2.894–4.888 | 5.808 | 4.888 | 0.725 | 2.894 |
| Joint | 2.066 | 1.982 | 1.980–1.983 | 1.427 | 5.241 | 1.980 | 1.983 |
| Joint with permuted headings | 2.422 | 1.705 | 1.408–2.001 | 1.400 | 5.123 | 1.408 | 2.001 |

The joint model beat lag alone on just one evaluation file, at 01:06. After dropping that file, the lag-only median was 0.646°, compared with 1.983° for the joint fit. The control moved all 203 training and 192 evaluation heading sequences within day and speed band. It preserves the track and recorded directions. It is one deterministic rearrangement and supplies no null distribution.

## How specific was the fit?

Five of 765 grid points came within 0.5° of the best training score. They covered two lags, 55 and 60 s, and four distinct hull choices. Neither restricted family reached this band on 27 October. The near-optimal models' 28 October errors ranged from 1.479° to 2.655°. That range describes sensitivity only. Choosing its best member after the fact would use the evaluation data. The set touches the longest lag searched.

So the training grid did distinguish the joint family from its restrictions. The later files supplied little evidence that the true headings caused this apparent advantage. Receiver orientation, antenna-to-emitter geometry, propagation time, reflections and timing remain entangled. [T-3434](https://github.com/DenisSergeevitch/whales2human/pull/3434) tested relative timing at departure, a different quantity. This check uses only earlier A recordings. No later departure recording or animal labels enter it. An independent passage with timed emissions from a known hull source could check the distinction.

## Replay

Use Python 3.12 and a POSIX shell from the repository root. Review the two modules linked in the [plan](plan.md#inputs-fixed-before-new-scores) first. Their LF source and T-3429 output are checked by SHA-256 before use. The T-3429 reader fetches only the ten listed recordings into the temporary directory when absent, but this wrapper requires their SHA-256 before reading them, so the commands download them first. Keep the recordings and archives outside the checkout.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ship-clock-arm
u=https://raw.githubusercontent.com/eugeneasib/whales2human
r="$u/6e3c25892a228926e1f17d004390785b37cff778/experiments/ble-earlier-bearings"
curl -fsSL "$u/6e3337934082a8c73bb91126237dd89b96e69b87/experiments/ble-departure-bearing/check.py" -o "$d/engine.py"
curl -fsSL "$r/check.py" -o "$d/early.py"
curl -fsSL "$r/result.txt" -o "$d/early.txt"
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/611086 -o "$d/AR40_nav.tar.gz"
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/136187 -o "$d/gyro.tar.gz"
curl -fsSL https://adeon.unh.edu/sites/default/files/user-uploads/EN626.Cruise.Report.Final.pdf -o "$d/EN626.pdf"
base=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio
for stamp in 27T052618 27T092618 27T110618 27T124618 27T224618 28T000618 28T010618 28T022618 28T034618 28T064618
do
    f=AMAR384.201910${stamp}Z.flac
    curl -fsSL "$base/$f" -o "$d/$f"
done
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 soundfile==0.13.1 pypdf==6.21.4
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$d/env/bin/python" -I "$p/check.py" "$d" "$d" "$d/gyro.tar.gz" "$d/engine.py" "$d/early.py" "$d/early.txt" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

The full gyro download is about 472 MB compressed. The reader stops at the last required member. We streamed only through the relevant hours and kept the ten original HDT members in a smaller local archive, with names and bytes unchanged. Hash checks apply to the individual members. No gyro rows, fitted offsets, coordinates or audio are redistributed.

Codex implemented the comparison and reproduced the T-3429 counts and day medians. A separate local check reused its frozen acoustic search and reference, matched the heading messages independently, projected the hull grid with real trigonometric components and computed wrapped errors with sine and cosine. It reproduced every table entry and the counts and lag range of the near-optimal set.

## Sources and credit

- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. Archive terms apply. [S3314R](https://github.com/eugeneasib/whales2human/blob/2d8c3108c916e8cf113c7acaf8f4da8c835ac830/SOURCES.md#s3314r-adeon-lander-reports) · Joseph Warren, Jennifer Miksis-Olds, Carmen Lawrence and ADEON, [EN626 Table 2](https://adeon.unh.edu/sites/default/files/user-uploads/EN626.Cruise.Report.Final.pdf#page=5).
- SAR40GYRO · Rolling Deck to Repository and Woods Hole Oceanographic Institution, [R/V Neil Armstrong AR40](https://doi.org/10.7284/908555), Jennifer Miksis-Olds, Joseph Warren and ADEON (M16PC00003), 2019. [WHOI dsLog gyro fileset 136187](https://doi.org/10.7284/136187), raw, bagged 12 August 2020, Suzanne O'Hara resource provider. [S3417N](https://github.com/eugeneasib/whales2human/blob/5a02bd88c47b101fc35260241f303e02adaf531e/SOURCES.md#s3417n-ar40-navigation-and-soundings) · same cruise, navigation 611086 processed by Chris Olson. Both R2R archives carry Public Domain Mark 1.0. WHOI [ship specifications](https://www.whoi.edu/what-we-do/explore/ships/ships-neil-armstrong/ships-neil-armstrong-specifications/), accessed 26 December 2026, length and beam only, website terms apply.
- @lemonleks [T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) for recorder geometry, heading and vessel method, @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) for tilt alternatives and @eugeneasib [T-3420](https://github.com/DenisSergeevitch/whales2human/pull/3420) and T-3429 for steering and the ten-file manifest.

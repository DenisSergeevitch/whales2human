# Moderate masking fell well short of the observed duration gap

@eugeneasib with OpenAI Codex · exploratory detector audit · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/39bd6d745dacd8c343611f589de53f9375126963/experiments/noise-shortening/plan.md) · [Program](audit.py) · [Scores](result.txt) · [Start detection guide](../../theories/current/start-detection-guide.md)

**The test failed.** With the prespecified 16 dB ratio of median click peak to added noise, average first-to-last span fell by **8 ms on May tags and 31 ms in Remote**. The benchmark from the separate noise-label table was **178 ms**. All 988 clear trains retained at least two detected marks. At 10 dB the surviving trains shortened by more than the benchmark but fewer than 27% remained measurable in either collection.

[Diamant and colleagues](https://doi.org/10.1016/j.ecoinf.2026.103881) report shorter codas with vessel noise. [T-2495](../../theories/current/ship-noise-classifier.md) found competing explanations involving recording stretches, depth and speed. We asked how far a simple threshold detector could move the measured duration without any change in the emitted train. We added noise from recordings during a vessel passage to previously recorded waveforms. This isolates one measurement mechanism. It cannot determine what the animals experienced or whether they changed their calls.

## Counting the difference

In the [S82R](../../SOURCES.md#s82r-recording-identifiers) table, the [T-2495](../ship-noise-classifier/plan.md) comparison has 922 focal rows without and 476 with the acoustic noise mark. Requiring positive finite duration left 920 and 476, with means 0.985334 and 0.807350 s. Averaging within-date differences equally over the ten dates with both labels gave a smaller 0.095777 s. Neither value adjusts for animals, depth, movement, annotation or repeated calls. These are descriptive scales. We did not use the click counts with [known timing problems](../../SOURCES.md#s82r-recording-identifiers).

We verified all 60 audio and sheet pairs and used the original marks as possible times for detection. Of 1,942 rows with numeric times, 28 failed the train shape rule, zero lacked the required audio margins, 914 had a mark within 60 ms of another and 12 failed the unmodified signal screen. The 988 remaining rows supplied 5,087 marks. Four Remote files had no clear row, all because of nearby marks. This selection favors easy, isolated examples. [T-1647](../../theories/current/missing-codas.md) describes missing annotations and [T03](https://github.com/DenisSergeevitch/whales2human/pull/3275) addresses uncertain endings. A detector given true search windows cannot assess missed whole calls.

At each mark, the largest 1 ms RMS within 5 ms of the supplied time had to exceed four times the median over the 10–30 ms flanks. The [plan](plan.md#marks-and-detector) gives the full mixing, phase and frequency rules. We retained a span if two or more marks survived, using the original annotated times of the outer surviving marks. Deleting the last central window always removed exactly its own mark. That shortened the average span by 154 ms in May and 144 ms in Remote.

| Block | Supported files / total | Clear trains | Marks | Change at 16 dB, ms lost | Phase randomized, ms lost |
|---|---:|---:|---:|---:|---:|
| May 20, 2018 | 18/18 | 330 | 1,752 | 13.3 | 11.5 |
| May 23, 2018 | 9/9 | 131 | 655 | 2.9 | 3.7 |
| CETI22 | 1/1 | 43 | 215 | 46.0 | 27.3 |
| CETI23 | 28/32 | 484 | 2,465 | 16.0 | 14.1 |

We gave each supported file equal weight within its block, then both blocks equal weight within each collection. In May, 2.00% of first marks, 0.17% of interior marks and 1.51% of last marks failed at 16 dB. Remote losses were 7.21%, 2.08% and 1.43%. Omitting any file that left both blocks measurable gave reductions of 7.0–8.5 ms and 28.9–31.3 ms respectively. Losing the one CETI22 file would remove a whole block. CETI23 alone gave 16.0 ms. The years are coarse reuse groups because exact encounter dates are uncertain. These sensitivity ranges describe the material at hand, without assuming independent rows.

## What happens with stronger noise?

| Sound added | May measurable | May ms lost | Remote measurable | Remote ms lost |
|---|---:|---:|---:|---:|
| None | 461/461 | 0 | 527/527 | 0 |
| Oct 27 at 22 dB | 461/461 | 0 | 527/527 | 0 |
| Oct 27 at 16 dB | 461/461 | 8.1 | 527/527 | 31.0 |
| Oct 27 at 16 dB, randomized phases | 461/461 | 7.6 | 527/527 | 20.7 |
| Oct 28 at 16 dB | 461/461 | 10.0 | 527/527 | 9.1 |
| Oct 27 at 10 dB | 120/461 | 509.2 | 108/527 | 468.6 |
| Oct 27 at 10 dB, randomized phases | 113/461 | 501.8 | 104/527 | 524.2 |

Counts pool the rows. Span changes average over the files and blocks that still supply spans. At 10 dB even the phase control produces a large change. On the original rows, giving each unmeasurable train either zero or its entire original duration as loss bounds the Oct 27 reduction at 139–807 ms for May and 109–752 ms for Remote. Those ranges cover the benchmark. The primary decision used 16 dB alone. The second sound comes from the same cruise. Both recordings may include clicks, reflections or unrelated sounds. The mixing ratios apply after filtering and need independent field calibration.

The next check would replay the actual annotation pipeline on known calls, with measured background levels from the same recorder and a blind review of missed trains, including overlaps. Our test cannot rule out detection bias or identify a behavioral cause.

## Replay and credit

Run from the repository root with Python 3.12 and the releases below. No source audio, annotations or altered excerpts are distributed. Keep the following files outside the repository, with original names directly inside one directory D.

- [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), the Haifa annotators, DSWP, CETI and field crews. Take the 27 [sheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K) and [FLACs](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE) matching [inputs.sha256](../inputs.sha256) and [may-audio.sha256](../may-audio.sha256). Use [T-1132's reader](../s04_biff.py).
- [S62R](../../SOURCES.md#s62r-remote-codas), Project CETI, DSWP and the University of Haifa annotation team, 2022–23. Take the [33 WAVs](https://drive.google.com/drive/folders/1RIA6S_0DYRkJsUUiu6bs8XOVEV4TL_Ha) and [sheets](https://drive.google.com/drive/folders/1NJU28rnhKiCd9mpvk9QwfXN3_TN_geH9) matching [paired-opening.sha256](../paired-opening.sha256). No separate dataset license identified in these or the S04 listings. The article license does not establish permission to redistribute audio.
- S82R, Roee Diamant, David F. Gruber, Shane Gero and Gašper Beguš (2026). [Project CETI Results.xlsx](https://github.com/Project-CETI/Database-for-ship-noise/blob/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx), SHA-256 pinned in the script. No separate license identified.
- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI, [2020 archive](https://doi.org/10.25921/0ysj-0c90), archive terms apply. The following two early files were previously screened in [T-3429](https://github.com/DenisSergeevitch/whales2human/pull/3429). The [plan](plan.md) pins their hashes. No T-3198 file or response was examined.

```sh
set -eu
: "${D:?point D to the input directory}"
p=experiments/noise-shortening
d=$(mktemp -d)
base=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio
for stamp in 20191027T110618Z 20191028T034618Z
do
    f=AMAR384.${stamp}.flac
    curl -fsSL "$base/$f" -o "$d/$f"
done
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 scipy==1.16.3 soundfile==0.13.1 openpyxl==3.1.5
"$d/env/bin/python" -I "$p/audit.py" "$D" "$d" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

The file table reports exclusions, then clean and primary scores. The block and collection tables report all variants. First, interior and last are fractions lost. Lost is the mean count of missing marks per original row, retained the measurable fraction, and short_s the average duration lost among measurable rows. Lower and upper include abstentions. The deletion range excludes omissions that remove a block.

Codex implemented the audit and separately re-read all 60 sheets with xlrd 2.0.2, checked isolation by adjacent ordered marks, added the primary noise to complete train windows before cutting and scored bins by summing sample squares directly. This reproduced 988 clean rows, 5,087 marks, 0.008104 and 0.031010 s shortening and the 0.177984 s benchmark. This verifies calculations on the same sources.

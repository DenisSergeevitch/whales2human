# Sources and replay for T-5018

Performed by: @weals-theater (with OpenAI Codex)

See [the result](README.md) and [the original question](plan.md). Use
the original files outside the repository. We distribute derived counts,
case locators and waveform measurements. There are no new animal contacts,
recordings or manual judgments. All three dates were used by T-748.

## Data

* [S07](../../SOURCES.md#s07-wham-clips) · Orr Paradise, Pranav
  Muralikrishnan, Liangyuan Chen, Hugo Flores García, Bryan Pardo, Roee
  Diamant, David F. Gruber, Shane Gero and Shafi Goldwasser,
  [WhAM](https://arxiv.org/abs/2512.02206) (2025). Audio collected by
  the [Dominica Sperm Whale Project](https://www.thespermwhaleproject.org/)
  (DSWP), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Put `1204.wav` through `1422.wav` from
  [revision a2e5d6dd](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
  in `$D/S07`. All 219 stereo files at 120 kHz must match
  [the individual checksums](../stereo-caller-label.sha256). We infer
  the March 2, 2015 sw061b links by order and length, using the original
  S19A cues, then measure pulse intervals on each channel.
* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant,
  [Exploring statistical relations between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665)
  (2026), DSWP recordings. Save the
  [retagged table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  as `$D/S19A.csv`. Use all durations for the uniqueness screen and
  the full input for each repair. Score lines 2–219 only, header is
  line 1. Use recorder, local whale number, role, onset, click count,
  gaps and per-click pulse intervals. Separate dataset terms unclear.
* [S01](../../SOURCES.md#s01-dominica-dialogues) · Pratyusha Sharma,
  Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba
  and Jacob Andreas, Project CETI and DSWP,
  [Contextual and combinatorial structure in sperm whale vocalisations](https://doi.org/10.1038/s41467-024-47221-8)
  (2024). Save the
  [dialogues](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
  as `$D/S01.csv`. Same observations, alternative onsets for the split
  rows via `mend.py --s01`. Separate table terms unclear.
* [S04](../../SOURCES.md#s04-may-recordings) · Guy Gubnitsky, Yaly
  Mevorach, Shane Gero, David F. Gruber and Roee Diamant,
  [Automatic detection and annotation of eastern Caribbean sperm whale codas](https://doi.org/10.1038/s41598-025-97009-z)
  (2025). DSWP fieldwork, collection and annotations, with CETI
  collection and manual annotation and the authors' processing.
  May 20 and 23, 2018. Put all 30
  [worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K)
  and the 22 matching mono 60 kHz
  [FLACs](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE)
  with binary roles in `$D/S04`. Read first sheets as data only.
  Skip audio for `sw140b_Coda_` numbers 7, 8, 28, 30, 31, 33, 36 and
  38. Include 19, 21 and 26 and the two disputed sheets in the
  [caller guide](../../theories/current/caller-label-summary.md).
  This reconstructs T-748's sampling order including overlaps. We use
  click times, size, Focal and IPI only to count pools. The checksums in
  [inputs](../inputs.sha256), [May audio](../may-audio.sha256) and
  [sensor shape](../sensor-shape.sha256) cover the 52 inputs.
  Separate file terms unclear. No S04 case judgments needed.

## Dependencies

Use LF bytes from the linked revisions. [pins.sha256](pins.sha256)
gives checksums for S01, S19A, the S07 manifest, scripts, readings,
overload list and the three complete temporary repaired tables
(`clicks`, `both` and `s01-time`). [may.py](may.py) also verifies
the three S04 manifests. No data, code or tables from a third party
are copied into this directory.

* Set `E` to the [experiments directory at 6cf836a0](https://github.com/DenisSergeevitch/whales2human/tree/6cf836a0a6c264a38bd74a035e24f185d0324cce/experiments).
  [T-748](../../theories/current/audio-ipi.md), @egbred, supplies
  `caller_audio.py` for the joins, `audio_ipi.py` for the waveform
  estimator, `audio_ipi_audit.py` for sampling and adjudication, and
  `audio-ipi-readings/{sample-s07,census}.csv` for the two readings
  sheets. [The renderer](../audio_ipi_cases.py) documents what the
  reader saw. There is no need to render new images. Keep
  `coda-two-listeners/letters.csv` from
  [T-3608](../../theories/current/coda-two-listeners.md), @crimeacs,
  for the independent overload flags and the four manifests above.
* Set `M` to [T-4592 at 9e9b5eaf](https://github.com/sergey-nechaev/whales2human/tree/9e9b5eaf65ec86cfd3a466a3d534e61078825874/experiments/s19a-rows),
  @sergey-nechaev, `mend.py` and `rows.csv` in the same directory.
  These implement the proposed click and row repairs. This replay
  leaves the source table unchanged.

## Run

From the project root with `D`, `E` and `M` set as above. Tested with
CPython 3.12.14, NumPy 2.3.5, SciPy 1.16.2, SoundFile 0.13.1 and
xlrd 2.0.1. Leave assertions enabled. The sampler depends on CPython's
`random.sample` implementation.

```sh
P=experiments/pulse-repair
set -- "$D/S07" "$D/S19A.csv" "$D/S01.csv" --experiments "$E" --mender "$M"
python -I -B "$P/replay.py" "$@" --may "$D/S04"
python -I -B "$P/replay.py" "$@"
python -I -B "$P/check.py" "$@"
python -I -B "$P/channel.py" "$@"
```

1. Full run reproduces [result.txt](result.txt). The S04 pool sizes
   should be 61, 90, 33, 121, 17, 39. The full S07 key must match
   the original combined sampler. The script stops before transfer
   on failure of the selected key's numerical checks.
2. Short run takes these six counts as given. Results from
   `Confirmed-only first sample` onward matched the full run.
3. [check.py](check.py) runs T-748's own join restricted to the 219
   stereo files, the sequence join, waveform measurement, sampler
   and scorer, using dummy S04 records of the six specified sizes.
   Compare [check.txt](check.txt). The key digest covers 38 lines
   `CASE,S19A:LINE:clipCLIP` in numeric case order, no header,
   one LF after each line. The script creates intermediate view
   tables and case keys only in a temporary directory.
4. [channel.py](channel.py) runs the separate [channel check](channel-plan.md)
   and prints [channel.txt](channel.txt). The two channel records
   refer to the same event. Differences in the last printed digits
   of floating-point quantities may occur on other platforms.

# Post-coda surface departures across two oceans — replay guide

[Report](../../theories/current/postcoda-departures.md) · [Frozen plan](plan.md) · [Score](score.txt) · [Independent recount](recount.txt) · [Summary figure](figure.png)

## 1. Offline replay from committed derived tables (no audio download, < 5 s)

Requires Python 3.10+ with `numpy` (and `matplotlib` to regenerate `figure.png`).

```sh
cd experiments/postcoda-departures

# Recompute primary confirmatory test, controls, and secondary diagnostics (reproduces score.txt byte-for-byte)
python3 score.py --moments moments.csv --surface-key surface_key.csv \
  --surface-words surface_words.txt --voice-pairs voice_pairs.csv

# Regenerate summary figure.png
python3 figure.py

# Re-run encounter-clustered Monte Carlo power / Type-I error simulation (reproduces power.txt)
python3 power.py
```

Expected primary output (`score.txt`):
- `N = 16` whole encounters (`2` Atlantic, `14` Pacific)
- `obs = 2`, `exp_all = 0.93` (`2.14x`, 95% CI `0.00 to 7.50`, `p_all = 0.264`), `exp_pre = 1.00` (`p_pre = 0.2939`), `exp_since = 1.57` (`p_since = 0.4876`), blind-eye `3 call vs 0 control` (`16` pairs, `p_eye = 0.2509`)
- `PRIMARY VERDICT: UNDECIDED`

## 2. Full end-to-end replay from public NOAA GCS audio

Requires `numpy`, `scipy`, `soundfile`, `numba`, `matplotlib` and network access to `https://storage.googleapis.com/noaa-passive-bioacoustic/` and Zenodo `10017459` (`SpermWhale_5minBin.csv`, SHA-256 `b21add8d0d98d1f9cd00e453a188bb0a32eeb8faf6b4f330037fd206a8e71cfd`). Raw audio is streamed transiently into `$WORK` outside the repository and never stored in Git.

```sh
cd experiments/postcoda-departures
WORK=/tmp/postcoda_replay

# 0. Pre-freeze DEV synthetic planted-dive validation on phr_a_04 (reproduces planted.txt: 8/8 recovered, 0 null FP)
python3 planted.py

# 1. Stage A blind coda scan across all 22 continuous 200 kHz deployments (~11-12 h on 100 Mbps link)
python3 scan.py --out "$WORK/stageA" --shapes "$WORK/shapes" --s2854c-cache "$WORK/s2854c.csv" --procs 16 --stop-readable-encounters 90 --min-order-before-stop 7
python3 cards.py call --calls "$WORK/stageA/calls.csv" --shapes "$WORK/shapes" --out "$WORK/call_cards"

# 2. Stage B 140-min extraction around blind-verified anchors (~15 min) + blind surface echograms
python3 extract.py --calls "$WORK/stageA/calls.csv" --call-key "$WORK/call_cards/key.csv" --call-words call_words.txt \
  --shapes "$WORK/shapes" --cache "$WORK/cache" --out "$WORK/stageB" --procs 8
python3 cards.py surface --moments "$WORK/stageB/moments.csv" --arrays "$WORK/cache" --out "$WORK/surface_cards"

# 3. Confirmatory scoring and second Stage-B implementation recount (reads cached L,t,s; matches 19/19 forward departures)
python3 score.py --moments "$WORK/stageB/moments.csv" --surface-key "$WORK/surface_cards/key.csv" \
  --surface-words surface_words.txt --voice-pairs "$WORK/stageB/voice_pairs.csv"
python3 recount.py --anchors "$WORK/stageB/anchors.csv" --cache "$WORK/cache" --departures "$WORK/stageB/departures.csv" \
  --surface-key "$WORK/surface_cards/key.csv" --surface-words surface_words.txt --procs 4
```

## File inventory

- `plan.md`, `deployments.csv`: frozen pre-registered specification, 22-deployment continuous 200 kHz roster, and dated pre-scoring technical notes.
- `core.py`, `scan.py`, `cards.py`, `extract.py`, `score.py`, `recount.py`, `planted.py`, `power.py`, `figure.py`: pipeline, Stage-B recount verifier, synthetic/power checks, and figure generator.
- `effort.csv`, `calls.csv`, `call_key.csv`, `call_words.txt`, `anchors.csv`, `departures.csv`, `moments.csv`, `voice_pairs.csv`, `surface_key.csv`, `surface_words.txt`, `recordings.csv`, `decisive_audio.sha256`: compact derived tables, blinded visual-review logs, 442-file Stage-A-tile / Stage-B `200 kHz` GCS manifest, and 64-character SHA-256 pins for all 18 original `200 kHz` audio files covering the four decisive encounters (`E10` `hawaii_k_28` `2018-08-06`, `E23` `kauai_a_02` `2010-07-17`, `E29` `wat_bp_02` `2018-06-01`, `E30` `wat_bp_02` `2018-06-04`; zero raw audio redistributed).
- `planted.txt`, `power.txt`, `score.txt`, `recount.txt`, `figure.png`: validation outputs, confirmatory results, independent recount, and summary figure.

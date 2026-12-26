# Dual-viewpoint sperm whale pulse spacing across two oceans

[Discovery page](../../discoveries/dual-viewpoint-ipi.md) · [Frozen Wave 1 plan](plan.md) (`1728be289`) · [Wave 2 plan](wave2/plan-wave2.md) (`f098f6032`) · [Wave 3 final plan](wave3/plan-wave3.md) (`f0a21c072`)

No raw audio, click times, or whale coordinates are committed (public NOAA HARP mooring coordinates appear in `plan.md` and `wave2/plan-wave2.md`). All 517 Stage-B `.x.flac` recordings from NOAA NCEI (`gs://noaa-passive-bioacoustic/`) were streamed one at a time, hashed with SHA-256 (`processed.tsv`, `wave2/processed.tsv`, `wave3/processed.tsv`), and deleted immediately after extracting derived track summaries.

**Post-review note (2026-12-26):** Following independent `xhigh` cross-family review (`Anthropic claude-opus-5-6` and `OpenAI gpt-6.3-astra`), `score.py` and `check.py` were updated to enforce `plan.md` Rule 19 (`different ISO week in the same ocean`) inside the `Combined` summary panel (fixing cross-ocean pairing that had depressed Combined decoy from `15.7%` to `9.4%`; **every Atlantic and Pacific number is 100% unchanged**), and `check.py` was expanded to cross-check co-primary panels, key subgroups, stratified decoys, seabed/noise controls, and UTC-midnight DEV-week boundaries. Unstated `pipeline.py` constants (`10` anchors, `8` candidates, `8` bin hits, `1.8 ms` grow-gate, `10` seed pairs, `5` fit points, `10` min cuts) and the `10 s` sub-block refractory seam are documented on the [discovery page](../../discoveries/dual-viewpoint-ipi.md#method-and-post-review-notes-on-implementation).

## 1. Instant offline replay and derived-table verification (pure Python stdlib, no downloads)

Requires Python 3.11+ only (zero third-party packages, zero network). Note that `check.py` independently recounts derived tables and checks recorded SHA-256 manifest consistency; it does not re-download or re-hash the original 517 NOAA FLACs.

```sh
# 1. Score the full 3-wave blind corpus (recomputes full-results.json)
python3 -I experiments/dual-viewpoint-ipi/score.py experiments/dual-viewpoint-ipi/full-tracks.tsv

# 2. Score each wave individually
python3 -I experiments/dual-viewpoint-ipi/score.py experiments/dual-viewpoint-ipi/tracks.tsv
python3 -I experiments/dual-viewpoint-ipi/score.py experiments/dual-viewpoint-ipi/wave2/tracks.tsv
python3 -I experiments/dual-viewpoint-ipi/score.py experiments/dual-viewpoint-ipi/wave3/tracks.tsv

# 3. Independent zero-shared-code verifier (5/5 self-tests + Wave 1/2/3 + full 3-wave union)
python3 -I experiments/dual-viewpoint-ipi/check.py --self-test \
  --dir experiments/dual-viewpoint-ipi --results-json experiments/dual-viewpoint-ipi/results.json
python3 -I experiments/dual-viewpoint-ipi/check.py \
  --dir experiments/dual-viewpoint-ipi/wave2 --results-json experiments/dual-viewpoint-ipi/wave2/results.json \
  --cap-atlantic 8 --cap-pacific 3 --disjoint-from experiments/dual-viewpoint-ipi/schedule.tsv
python3 -I experiments/dual-viewpoint-ipi/check.py \
  --dir experiments/dual-viewpoint-ipi/wave3 --results-json experiments/dual-viewpoint-ipi/wave3/results.json \
  --cap-atlantic 99 --cap-pacific 3
python3 -I experiments/dual-viewpoint-ipi/check.py --verify-full experiments/dual-viewpoint-ipi

# 4. Post-hoc stress audit ("Tried to break it" — reproduces posthoc.txt)
python3 -I experiments/dual-viewpoint-ipi/posthoc.py

# 5. Pre-freeze week-clustered Monte Carlo power simulation (seed 20261225; 300 inner perms)
python3 -I experiments/dual-viewpoint-ipi/power.py
```

Expected headline output from `score.py full-tracks.tsv` and `check.py --verify-full`:

- **Atlantic:** `PASS (GO)` — `129/154 = 83.8%` (`95%` wk-CI `73.3–89.6%`, `14` wks, `2` deps, `eq-wk 86.6%`, decoy `15.3%`, excess `+68.5 pp`, `LOWO 81.2%`, `LODO 81.9%`, noise `0/4` clear / `0/401`, seabed `+0.000 ms` vs `+6.177 ms`).
- **Pacific:** `PASS (GO)` — `43/50 = 86.0%` (`95%` wk-CI `74.6–100.0%`, `19` wks, `10` deps, `eq-wk 94.5%`, decoy `18.8%`, excess `+67.2 pp`, `LOWO 84.1%`, `LODO 84.4%`, noise `0/0` clear / `0/160`, seabed `-0.010 ms` vs `+2.840 ms`).
- **Combined summary (within-ocean decoy):** `172/204 = 84.3%` (`95%` wk-CI `76.7–89.7%`, `33` wks, `12` deps, `eq-wk 91.1%`, within-ocean decoy `15.7%`, excess `+68.7 pp`, `LOWO 82.6%`, `LODO 83.6%`, noise `0/4` clear / `0/561`, seabed `+0.000 ms` vs `+4.844 ms`).
- **`check.py --verify-full`:** `FULL 3-WAVE INDEPENDENT VERIFICATION PASS: 517 unique Stage-B manifests (0 duplicates, recorded SHA-256 consistent across primary/co-primary/subgroups/controls), 561 tracks, max_diff=0.00e+00`.

## 2. Synthetic planted-signal validation and summary figure (NumPy / SciPy / Matplotlib)

```sh
# Synthetic 200 kHz planted sperm whale + shifting 20 m seabed bounce + negative controls
python3 experiments/dual-viewpoint-ipi/planted.py

# Regenerate dual-viewpoint-ipi.png from full-tracks.tsv and full-results.json
python3 experiments/dual-viewpoint-ipi/make_figure.py
```

## 3. Full raw-audio replay from NOAA NCEI public GCS (requires `flac`, `numpy`, `scipy`, `soundfile`, network)

All schedules list exact public GCS object keys (`gs://noaa-passive-bioacoustic/...`), byte sizes, and GCS MD5 hashes (note `pipeline.py` records the downloaded file's SHA-256 in `processed.tsv` without asserting GCS MD5 equality at download time):

```sh
# Wave 1 (2,472 screened, 57 Stage-B files)
python3 experiments/dual-viewpoint-ipi/pipeline.py \
  --schedule experiments/dual-viewpoint-ipi/schedule.tsv \
  --out-dir /tmp/dvi_w1 --cap-atlantic 4 --cap-pacific 5

# Wave 2 (5,500 screened, 299 Stage-B files)
python3 experiments/dual-viewpoint-ipi/pipeline.py \
  --schedule experiments/dual-viewpoint-ipi/wave2/schedule.tsv \
  --out-dir /tmp/dvi_w2 --cap-atlantic 8 --cap-pacific 3

# Wave 3 (1,370 screened, 161 Stage-B files)
python3 experiments/dual-viewpoint-ipi/pipeline.py \
  --schedule experiments/dual-viewpoint-ipi/wave3/schedule.tsv \
  --out-dir /tmp/dvi_w3 --cap-atlantic 99 --cap-pacific 3
```

## File inventory

| Path | Description |
| --- | --- |
| `plan.md`, `wave2/plan-wave2.md`, `wave3/plan-wave3.md` | Confirmatory plans committed prior to each sequential blind wave (`1728be289`, `f098f6032`, `f0a21c072`) |
| `pipeline.py` | Stage-A click screener, XWAV `harp` block parser, arrival-time echo tracker, and disjoint cross-path cepstrum |
| `score.py` | Pure-stdlib scorer (updated post-review to enforce Rule 19 within-ocean decoy inside `Combined`) |
| `check.py` | Independent zero-shared-code pure-stdlib derived-table verifier (`--self-test`, per-wave checks, `--verify-full`) |
| `planted.py`, `power.py` | Pre-freeze synthetic `200 kHz` planted-signal suite and week-clustered Monte Carlo power script |
| `posthoc.py`, `posthoc.txt` | Post-hoc stress audit (exact seabed geometry, within-week/within-file permutations, `< 3.74 ms` untested-range & direct-only short-lag check, symmetric `< 4.3 ms`, strong `±3 dB` sign-flip, paired 4-half check, miss autopsy, track-assignment uniqueness & incompatible-arrival-track rival check) |
| `make_figure.py`, `dual-viewpoint-ipi.png` | Three-panel summary figure script and rendered PNG (all 204/204 tracks visible, zero clipping) |
| `schedule.tsv`, `screen.tsv`, `processed.tsv`, `tracks.tsv`, `results.json` | Wave 1 schedule, Stage-A screen, SHA-256 manifest, track summaries, and scores |
| `wave2/{schedule,screen,processed,tracks}.tsv`, `wave2/results.json` | Wave 2 schedule, Stage-A screen, SHA-256 manifest, track summaries, and scores |
| `combined-tracks.tsv`, `combined-results.json` | Wave 1 + Wave 2 intermediate snapshot committed prior to Wave 3 (`f0a21c072`) |
| `wave3/{schedule,screen,processed,tracks}.tsv`, `wave3/results.json` | Wave 3 schedule, Stage-A screen, SHA-256 manifest, track summaries, and scores |
| `full-tracks.tsv`, `full-results.json` | Final full 3-wave blind corpus (`561` raw tracks, `204` clear across `33` blind ISO weeks and `12` deployments) |

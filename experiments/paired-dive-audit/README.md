# T01 · Public Multi-Tag Archive Audit Replay

Run from the repository root with **Python 3.11 or newer** (pure standard library; no third-party packages required) and an external writable directory `D` outside the checkout. All downloaded source files stay outside Git and retain their original authors' terms ([SOURCES.md](../../SOURCES.md)).

## 1. Download pinned public inputs into `$D`

The `sperm-whale-foraging-tactics` archive tarball (`8ae26d84773c1748a65d23e0a3a6799161f6f79e`, ~309 MB) provides `DATA_POLICY.md`, `data/manifest.csv`, `data/dswp/buzz_events.csv`, `data/dswp/trajectory_index.csv`, `data/ceti2024/buzz_features.csv`, and all **228** reconstructed 25 Hz DSWP dive trajectories (`data/dswp/trajectories/T###.npz`).

```sh
set -eu
D=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/TiagoAMarques/SpermWhaleCueRates/f35af43d1978877a95bf832dc5c2b2725512b377/ListOfTagsUsed.txt -o "$D/ListOfTagsUsed.txt"
curl -fsSL 'https://data.mendeley.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2' -o "$D/s06_files.json"
curl -fsSL https://github.com/nplresearch/sperm-whale-foraging-tactics/archive/8ae26d84773c1748a65d23e0a3a6799161f6f79e.tar.gz -o "$D/s600z_repo.tar.gz"
tar -xzf "$D/s600z_repo.tar.gz" -C "$D"
mv "$D"/sperm-whale-foraging-tactics-8ae26d84773c1748a65d23e0a3a6799161f6f79e "$D/s600z_repo"
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01.csv"
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A.csv"
curl -fsSL https://raw.githubusercontent.com/Saana-I/MaskingIndicators/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv -o "$D/S300A_Supplement_data.csv"
curl -fsSL 'https://doi.pangaea.de/10.1594/PANGAEA.964726?format=textfile' -o "$D/S340A_p1.tab"
curl -fsSL 'https://doi.pangaea.de/10.1594/PANGAEA.968456?format=textfile' -o "$D/S340A_p2.tab"
curl -fsSL https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/S148M_Manuscript_mtab_etab.Rd"
curl -fsSL https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434259/README.txt -o "$D/S148M_README.txt"
curl -fsSL https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/S160W_Supplementary_data.Rdata"
curl -fsSL https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_code.R -o "$D/S160W_Supplementary_code.R"
curl -fsSL https://osf.io/download/956fs/ -o "$D/burslem_956fs.csv"
curl -fsSL https://osf.io/download/m2s4z/ -o "$D/burslem_m2s4z.csv"
```

## 2. Run self-tests, primary audit, official inventory checker, and zero-shared-code verifier

```sh
python3 -I tools/check_pair_inventory.py --self-test
python3 -I experiments/paired-dive-audit/audit.py --selftest
python3 -I experiments/paired-dive-audit/audit.py "$D" \
  --write-inventory "$D/inventory.csv" \
  --json-out "$D/audit_summary.json" > /dev/null
python3 -I tools/check_pair_inventory.py "$D/inventory.csv"
python3 -I experiments/paired-dive-audit/check.py "$D" "$D/audit_summary.json" "$D/inventory.csv"
```

## Expected outputs

- `tools/check_pair_inventory.py --self-test`: `Blinded inventory examples passed`
- `audit.py --selftest`: `SELFTEST OK: synthetic RDX2 parser, NPZ trajectory parser, overlap logic, and 9-gate inventory passed.`
- `tools/check_pair_inventory.py "$D/inventory.csv"`:
  ```text
  groups 19 candidates 0 overlapping reasons {'fresh': 15, 'source_verified': 19, 'clock_bounded': 18, 'both_tempos': 19, 'prior_coverage': 19, 'motion_a': 16, 'motion_b': 16, 'followup_coverage': 16, 'split_checked': 2}
  ```
- `check.py`: `INDEPENDENT CHECK PASSED: all pinned file hashes, 228 DSWP trajectories, Dominica links, Norway overlaps, S300A/S429C/S340A/Burslem recounts, and tools/check_pair_inventory.py arithmetic agree 100%.`

Note: `check.py` independently verifies all machine-derived file hashes, counts, trajectories, overlaps, and `tools/check_pair_inventory.py` tally arithmetic; the nine-gate `yes`/`no`/`unknown` flags in `inventory.csv` are analyst-coded judgments documented in [paired-dive-audit.md](../../theories/current/paired-dive-audit.md).

## Files

- [plan.md](plan.md) — frozen audit plan committed before script implementation (unchanged)
- [inputs.sha256](inputs.sha256) — pinned SHA-256 digests for all 17 downloaded files (plus canonical `S06` v2 manifest digest `769e16d8…0c6d` and all 228 DSWP trajectory SHA-256 digests verified against `data/manifest.csv`)
- [audit.py](audit.py) — pure-stdlib verifier (including 228-trajectory NPZ depth audit and deduplicated 19-group blinded inventory builder) with `--selftest`
- [check.py](check.py) — zero-shared-code verifier using a separate `array.array('d')` NPZ reader, separate recursive XDR RData decoder, `Decimal` 4-gap matching, full `S300A`/`S429C`/`S340A`/Burslem recounts, and direct invocation of `tools/check_pair_inventory.py`
- [Report](../../theories/current/paired-dive-audit.md) — full deduplicated archive-by-archive table and prioritized steward targets

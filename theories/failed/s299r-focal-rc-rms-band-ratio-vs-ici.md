# T-4721 · Pre-train tag RMS difference (rms2_25 - rms1_25) vs. ICI_med in focal pre-sonar S299R RC trains

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `7c35b11c1e` · **PR:** [#4721](https://github.com/DenisSergeevitch/whales2human/pull/4721)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains in `S299R`, does pre-train tag RMS difference (`rms2_25 - rms1_25`, noting the overlapping 1–25 kHz and 2–25 kHz bands) correlate with `ICI_med` across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 2985 | 0.1480 | [0.0825, 0.2055] | 0.0039 | 10/12 |
| `G1` | 12 | 3722 | 0.1546 | [0.0937, 0.2071] | 0.0020 | 10/12 |
| `G2` | 10 | 1375 | 0.1755 | [0.0580, 0.3031] | 0.0215 | 9/10 |
| `G3` | 12 | 1530 | 0.0820 | [0.0007, 0.1476] | 0.0625 | 10/12 |
| `G4` | 12 | 2425 | 0.1201 | [0.0584, 0.1798] | 0.0068 | 10/12 |

## Interpretation & Scope
- `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`) is deduplicated on `(ind, sfromtot)` and cut strictly before each tag's first active sonar (`CAS`/`HPS`/`MPS`), restricting `P1` and `G2`–`G4` to `Focal == 'TRUE'` (`G1` includes all `Focal` rows as a sensitivity check).
- Deployment dates (`ind[:-1]`) are the sampling units with exact two-sided sign-flip `p`.
- No discovery or translation check changed. This is a deployment-date-level measurement (noting `sw16_134a` and `sw16_134b` share a deployment date) on a reused dataset with no listener-response claim.

## Strongest Limitation & Next Decisive Test
- Reused `S299R` contains only 12 pre-sonar deployment dates and no synchronous recipient movement tracks, so deployment-date-level correlation cannot test inter-whale communication.
- Next decisive test: test whether vocal state predicts an independently tagged nearby listener's next behavioral change after controlling for the listener's own pre-call trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=2.776e-17).
```bash
D=$(mktemp -d)
python3 experiments/s299r-focal-rc-rms-band-ratio-vs-ici/score.py --self-test
python3 experiments/s299r-focal-rc-rms-band-ratio-vs-ici/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-rms-band-ratio-vs-ici.json"
python3 experiments/s299r-focal-rc-rms-band-ratio-vs-ici/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-rms-band-ratio-vs-ici.json"
```

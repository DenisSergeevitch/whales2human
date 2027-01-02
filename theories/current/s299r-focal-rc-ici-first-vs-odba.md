# T-4857 · Opening click interval (ICI_first) vs. body acceleration (odba_rms) in focal pre-sonar S299R RC trains

**Verdict:** `SUPPORTED` by the frozen plan (`NOT_SUPPORTED` once both `Focal` and `RC` marks are read as the authors of the table read them) · **Stage:** Stage 3 (reused tagged-whale dataset; zero listener or next-move claim) · **Frozen plan commit:** `6bf3603b9e` · **PR:** [#4857](https://github.com/DenisSergeevitch/whales2human/pull/4857)

## Question
In deduplicated focal (`Focal == 'TRUE'`) pre-sonar `RC` trains in `S299R`, does opening inter-click interval (`ICI_first`) correlate with `odba_rms` across deployment dates?

## Results
| Spec | Dates | Rows | Mean Spearman `rho` | 95% CI | Exact sign-flip `p` | Positive dates |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| `P1` | 12 | 2905 | -0.3512 | [-0.4350, -0.2688] | 0.0005 | 0/12 |
| `G1` | 12 | 3622 | -0.2970 | [-0.4039, -0.1836] | 0.0015 | 1/12 |
| `G2` | 10 | 1375 | -0.2882 | [-0.3969, -0.1882] | 0.0020 | 0/10 |
| `G3` | 12 | 1530 | -0.3025 | [-0.4259, -0.1474] | 0.0054 | 1/12 |
| `G4` | 12 | 2425 | -0.2952 | [-0.3766, -0.2135] | 0.0005 | 0/12 |

## Interpretation & Scope
- `S299R` (`s299r_supplement.csv`, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`) is deduplicated on `(ind, sfromtot)` and cut strictly before each tag's first active sonar (`CAS`/`HPS`/`MPS`), restricting `P1` and `G2`–`G4` to `Focal == 'TRUE'` (`G1` includes all `Focal` rows as a sensitivity check).
- Deployment dates (`ind[:-1]`) are the sampling units with exact two-sided sign-flip `p`.
- No discovery or translation check changed. This is a deployment-date-level measurement (noting `sw16_134a` and `sw16_134b` share a deployment date) on a reused dataset with no listener-response claim.


**Important post-review sensitivity (@sergey-nechaev):** Two column conventions in `S299R` change the interpretation and verdict:
1. `Focal == FALSE` identifies the two 2017 non-experimental-focal tagged whales (`sw17_182a` and `sw17_186a`, all `1,600` rows), not trains of untagged strangers.
2. The authors' `2_GAMM_analysis.R` excludes short/fast `RC` fragments (`<= 5` clicks or `> 5` clicks/s; `1,478` of `7,466` rows).
Running the unchanged `score.py` with both corrections applied reduces `P1` from `-0.351` (`p = 0.0005`) to `-0.235` (`p = 0.0024`) and pushes `G2` (`>= 300 m`) to `-0.220` (`p = 0.0195`), flipping the combined rule from `SUPPORTED` to **`NOT_SUPPORTED`**.

## Strongest Limitation & Next Decisive Test
- Reused `S299R` contains only 12 pre-sonar deployment dates and no synchronous recipient movement tracks, so deployment-date-level correlation cannot test inter-whale communication.
- Next decisive test: test whether vocal state predicts an independently tagged nearby listener's next behavioral change after controlling for the listener's own pre-call trajectory.

## Reproduction
- `score.py` uses NumPy; `check.py` is pure Python standard library (`CHECK_PASS max_diff=5.551e-17).
```bash
D=$(mktemp -d)
python3 experiments/s299r-focal-rc-ici-first-vs-odba/score.py --self-test
python3 experiments/s299r-focal-rc-ici-first-vs-odba/score.py --data-dir "$DATA_DIR" --json-out "$D/s299r-focal-rc-ici-first-vs-odba.json"
python3 experiments/s299r-focal-rc-ici-first-vs-odba/check.py --data-dir "$DATA_DIR" --json-in "$D/s299r-focal-rc-ici-first-vs-odba.json"
```

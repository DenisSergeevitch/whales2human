# Cross-Ocean Scale-Invariant Rhythm Evenness (`Delta_E`) Scaling with Click Count

- **Owner:** @lebedevilya with Antigravity · **Date:** 2026-12-26
- **Pre-registered plan:** [`experiments/gap-entropy-scaling/plan.md`](../../experiments/gap-entropy-scaling/plan.md) (frozen in commit `30153da41` before scoring).
- **Full report & data:** [`experiments/gap-entropy-scaling/report.md`](../../experiments/gap-entropy-scaling/report.md) · [`results.json`](../../experiments/gap-entropy-scaling/results.json).
- **Verdict:** **`HETEROGENEOUS_OR_NULL`** — Pre-registered reanalysis of five familiar public catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues), [S03](../../SOURCES.md#s03-galapagos-codas), [S19A](../../SOURCES.md#s19a-retagged-deployment); `32,161` unique codas across 12 non-overlapping cohorts plus `1,353` focal-tag validation codas in `S19A_FOCAL`). Primary full-coda excess evenness $\Delta E = E - E_{\text{iid}}(\text{cohort}, n)$ failed the pre-registered `>= 9/12` consistency gate (`8/12` negative, `4/12` positive; `6/12` `NEGATIVE`, `1/12` `POSITIVE`; equal-cohort mean `+0.00235`, SD `0.06145`, IVW `-0.01058`, $I^2 = 88.5\%$).

## Why It Failed & What the Pre-Registered Confound Guards Showed

1. **Finite-sample Shannon entropy bias (`raw E` vs `Delta_E`):** Uncorrected raw $E$ sloped positive in `8/12` cohorts (`4/12` `POSITIVE`, `0/12` `NEGATIVE`, equal-cohort mean `+0.02997`). Subtracting the exact cohort- and click-count-specific Monte Carlo i.i.d. null $E_{\text{iid}}$ reversed the cross-ocean majority to negative (`8/12` negative, `6/12` `NEGATIVE`).
2. **Terminal-gap dilution (`Delta_E_no_last`, `n >= 5`):** Dropping the terminal gap (`ICI_m`) converged to **`11/12` negative** non-overlapping cohorts (`7/12` `NEGATIVE`, `0/12` `POSITIVE`; equal-cohort mean `-0.01997`, SD `0.01712`, IVW `-0.01839`, $I^2 = 87.7\%$), and `12/13` (`8/13` `NEGATIVE`) including `S19A_FOCAL` (`-0.04291`, `p = 0.0005`). Notably, `S782M_HEL` — the sole `POSITIVE` outlier on full-coda `Delta_E` (`+0.18405`, `p = 0.0001`) — flipped completely to strongly `NEGATIVE` (`-0.04442`, `p = 0.0001`) once the terminal gap was dropped.
3. **Verdict discipline:** Because the frozen plan required **both** primary `Delta_E` and `Delta_E_no_last` to clear `>= 9/12` same sign and `>= 6/12` significance, primary `Delta_E`'s `8/12` negative count places the result in **`HETEROGENEOUS_OR_NULL`**.

## Compact Summary Table (12 Primary Cohorts + `S19A_FOCAL` Validation)

| Cohort | Unique codas | Primary `Delta_E` (`D`, slope [95% CI], `p_flip`, class) | Guard `Delta_E_no_last` (`D`, slope [95% CI], `p_flip`, class) |
| --- | ---: | --- | --- |
| `S02_REG` | 8,145 | `D=50`, `-0.01009` `[-0.01555, -0.00587]`, `p=0.0001` (`NEGATIVE`) | `D=50`, `-0.01273` `[-0.01909, -0.00842]`, `p=0.0001` (`NEGATIVE`) |
| `S02_SH` | 2,519 | `D=49`, `-0.01651` `[-0.03304, +0.00134]`, `p=0.0597` (`NULL`) | `D=46`, `-0.02473` `[-0.03941, -0.01100]`, `p=0.0004` (`NEGATIVE`) |
| `S02_FP` | 2,200 | `D=26`, `-0.05442` `[-0.09530, -0.01187]`, `p=0.0221` (`NEGATIVE`) | `D=26`, `-0.02232` `[-0.05918, +0.01416]`, `p=0.2610` (`NULL`) |
| `S02_PALI` | 1,985 | `D=15`, `-0.02692` `[-0.03620, -0.01691]`, `p=0.0010` (`NEGATIVE`) | `D=15`, `-0.00083` `[-0.01132, +0.01064]`, `p=0.8993` (`NULL`) |
| `S02_PO` | 2,036 | `D=15`, `+0.00593` `[-0.00153, +0.01410]`, `p=0.1922` (`NULL`) | `D=15`, `-0.02299` `[-0.02685, -0.01954]`, `p=0.0003` (`NEGATIVE`) |
| `S02_RI` | 1,501 | `D=19`, `+0.03349` `[-0.01016, +0.08225]`, `p=0.1884` (`NULL`) | `D=19`, `-0.04880` `[-0.07282, -0.02590]`, `p=0.0004` (`NEGATIVE`) |
| `S02_SI` | 757 | `D=16`, `-0.01938` `[-0.03179, -0.00429]`, `p=0.0176` (`NEGATIVE`) | `D=16`, `+0.01226` `[-0.00551, +0.02992]`, `p=0.1988` (`NULL`) |
| `S782M_BAL` | 2,256 | `D=24`, `+0.00512` `[-0.03246, +0.03588]`, `p=0.7782` (`NULL`) | `D=8`, `-0.00810` `[-0.02471, +0.01276]`, `p=0.4537` (`NULL`) |
| `S782M_HEL` | 2,195 | `D=40`, `+0.18405` `[+0.13126, +0.23943]`, `p=0.0001` (`POSITIVE`) | `D=38`, `-0.04442` `[-0.05896, -0.02871]`, `p=0.0001` (`NEGATIVE`) |
| `S01_EC1` | 7,173 | `D=74`, `-0.02284` `[-0.03486, -0.01135]`, `p=0.0005` (`NEGATIVE`) | `D=65`, `-0.03117` `[-0.03597, -0.02617]`, `p=0.0001` (`NEGATIVE`) |
| `S01_EC2` | 849 | `D=6`, `-0.01220` `[-0.01967, -0.00761]`, `p=0.0314` (`NEGATIVE`) | `D=6`, `-0.01431` `[-0.01707, -0.01241]`, `p=0.0319` (`NEGATIVE`) |
| `S03_GAL` | 545 | `D=23`, `-0.03800` `[-0.09435, +0.03618]`, `p=0.3271` (`NULL`) | `D=21`, `-0.02155` `[-0.06688, +0.02045]`, `p=0.3761` (`NULL`) |
| `S19A_FOCAL` (val.) | 1,353 | `D=13`, `-0.01977` `[-0.03593, -0.00401]`, `p=0.0328` (`NEGATIVE`) | `D=13`, `-0.04291` `[-0.06425, -0.02466]`, `p=0.0005` (`NEGATIVE`) |

## Limits & Next Step

- **Reanalysis only:** Uses five previously studied public catalogues; not an independent biological replication and not evidence of listener response, caller intent, or linguistic encoding.
- **High cross-cohort heterogeneity:** Even on interior gaps, $I^2 = 87.7\%$; raw interior $E_{\text{no\_last}}$ is split `6/12` positive vs. `6/12` negative, so declining `Delta_E_no_last` reflects excess evenness shrinking relative to the rising i.i.d. finite-sample baseline rather than raw interior codas becoming markedly less even.
- **Next step:** Pre-register interior-gap excess evenness (`Delta_E_no_last`) and coda-type-stratified evenness slopes as primary endpoints on new, unstudied multi-ocean recordings with verified caller IDs.

## Reproduce

```sh
python3 -I experiments/gap-entropy-scaling/score.py --inputs-dir "$D" --out experiments/gap-entropy-scaling/results.json
python3 -I experiments/gap-entropy-scaling/check.py --inputs-dir "$D"
```

# Sympatric vs. Allopatric Acoustic Character Displacement Across Pacific Clans (`S02`)

@lebedevilya with Antigravity · 26 December 2026 · Exploratory reanalysis of familiar public catalogue [S02](../../SOURCES.md#s02-pacific-codas) (not an independent biological replication) · [frozen plan `512fea232`](../../experiments/pacific-character-displacement/plan.md) · [full report](../../experiments/pacific-character-displacement/report.md)

**Pre-registered verdict: `NULL_OR_MIXED`.**

We tested whether Pacific sperm whale vocal clans recorded in **sympatry** (same `loc`) versus **allopatry** (different `loc`) show acoustic character displacement ($\Delta_{\text{sym}-\text{allo}} > 0$) or local convergence ($\Delta_{\text{sym}-\text{allo}} < 0$) across shared `4–8`-click coda classes in [S02](../../SOURCES.md#s02-pacific-codas) (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`; `17,453` eligible codas, `621` `(grpvar, nclicks)` cells across `185` active `grpvar`s, `7` clans, `23` locations, `95` qualifying `(clan_A, clan_B, nclicks)` strata covering all `21` clan pairs).

Neither primary metric reaches the pre-registered $p_{\text{perm}} < 0.01$ threshold under the `999`-draw within-clan `loc`-label permutation test (seed `20261226`), and all three pre-registered sensitivity controls attenuate or reverse the primary negative point estimates:

| Analysis | Strata (clan pairs) | Sym / Allo pairs | `Delta_tempo` (`p_perm`) | `Delta_rhythm` (`p_perm`) | Mean `dyear` (sym / allo) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Primary (`nclicks` 4–8)** | 95 (21) | 10,670 / 21,234 | `-0.06244` (`0.142`) | `-0.01497` (`0.108`) | 13.93 / 11.07 |
| Year-difference matched (`<= 5.0` yr) | 94 (—) | 9,155 / 10,670 matched | `-0.00503` (`0.954`) | `+0.00443` (`0.781`) | gap 0.76 yr |
| `GAL`-excluded (`loc != "GAL"`) | 51 (16) | 245 / 4,301 | `-0.19111` (`0.004`) | `-0.01886` (`0.220`) | 1.26 / 8.70 |
| Shared non-identity coda-type guard (`33` types) | 201 (21) | 1,721 / 4,533 | `-0.00910` (`0.558`) | `+0.00848` (`0.095`) | 11.86 / 10.78 |

## Key Findings & Limits

- **No Pacific-wide displacement or convergence:** Primary tempo (`-0.06244`, $p = 0.142$, `37.9%` strata positive; equal-clan-pair `-0.06045`) and rhythm shape (`-0.01497`, $p = 0.108$, `45.3%` strata positive; equal-clan-pair `-0.01412`) are consistent with random within-clan site assignment.
- **Temporal & geographic confounding:** Year-difference matching (`<= 5.0` yr) collapses tempo to `-0.00503` ($p = 0.954$) and flips rhythm to `+0.00443` ($p = 0.781$). Dropping `GAL` sharpens tempo convergence (`-0.19111`, $p = 0.004$), but outside `GAL` sympatric pairs are recorded far closer in calendar time (`1.26` vs. `8.70` yr), reflecting same-expedition sampling.
- **Repertoire composition & clan-pair heterogeneity:** Restricting to `33` shared non-identity coda types (`T-2419` guard) removes the tempo contrast (`-0.00910`, $p = 0.558$) and flips rhythm to weakly positive (`+0.00848`, $p = 0.095$, `61.2%` of strata positive). Across clan pairs, `RI` pairs drive negative primary tempo contrasts (`-0.134` to `-0.259`) while `PO-SH` (`+0.116`), `REG-SH` (`+0.161`), and `SH-SI` (`+0.169`) are positive.
- **Reanalysis caveat:** `S02` clan labels derive from repertoire-level clustering ([T-2419](clan-name-leak.md)) and lack individual caller IDs or independent photo-ID clan assignments. Next: test sympatric vs. allopatric vocal divergence on independent, photo-ID-assigned social units with matched recording eras and calibrated hydrophones.

## Reproduce

Python 3.11+, stdlib only. Place `pacific_coda_data.csv` ([S02](../../SOURCES.md#s02-pacific-codas)) outside the checkout at `$D/S02/pacific_coda_data.csv`:

```sh
python3 -I experiments/pacific-character-displacement/score.py --s02 "$D/S02/pacific_coda_data.csv" --out experiments/pacific-character-displacement/results.json
python3 -I experiments/pacific-character-displacement/check.py --s02 "$D/S02/pacific_coda_data.csv"
```

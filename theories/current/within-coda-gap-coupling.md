# Adjacent gaps within a coda co-vary more strongly than lag-2 gaps across Pacific clans and Dominica units

- **Status:** Exploratory (reused public catalogues [S02](../../SOURCES.md#s02-pacific-codas) and [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`; describes within-caller coda timing, not receiver behavior).
- **Plan:** Pre-registered and committed in [plan.md](../../experiments/within-coda-gap-coupling/plan.md) before scoring (`6438185ee`).
- **Owner:** @lebedevilya with Antigravity · 2026-12-23.

## Question

Within a sperm whale coda of a given `(clan, coda_type)` (Pacific, `S02`) or `(Unit, CodaType)` (Dominica, `S01/DominicaCodas.csv`) with at least 5 clicks ($m \ge 4$ gaps), do **adjacent** inter-click intervals (`lag-1`, $g_j$ vs $g_{j+1}$) co-vary more strongly or less strongly than **non-adjacent** intervals (`lag-2`, $g_j$ vs $g_{j+2}$)?

Comparing unnormalized within-panel log-gap correlations $r_1$ and $r_2$ ($\Delta r = r_1 - r_2$) avoids the mechanical negative correlation induced by dividing each coda by its own duration, and separates three production models:

1. **Whole-coda tempo scaling + independent per-gap noise:** $r_1 \approx r_2 > 0$ ($\Delta r \approx 0$).
2. **Smooth within-coda tempo drift / local inertia:** adjacent gaps track a slowly varying internal rate ($\Delta r > 0$).
3. **Wing–Kristofferson peripheral motor or click-picking boundary jitter** ($g_j = C_j + M_{j+1} - M_j$): shared click-boundary noise enters adjacent gaps with opposite signs ($\Delta r < 0$).

## Result (`DRIFT` in both catalogues)

Adjacent gaps co-vary substantially more strongly than lag-2 gaps in **both** the Pacific (`S02`) and Dominica (`S01/DominicaCodas.csv`), meeting the pre-registered `DRIFT` threshold on all primary and secondary checks:

| Corpus | Panels | Codas | Dates | Mean $r_1$ | Mean $r_2$ | Mean $\Delta r$ (95% date-boot CI) | $p_{\text{perm}}$ | Panels $\Delta r > 0$ | Linear $\Delta r$ | Equal-group $\Delta r$ |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| `S02` (Pacific) | 114 | 14,059 | 192 | `+0.630578` | `+0.492059` | **`+0.138519`** (`[+0.116429, +0.151621]`) | `0.0010` | `99 / 114` | `+0.134268` | `+0.129419` (7/7 clans) |
| `S01` (`DominicaCodas.csv`) | 40 | 6,274 | 91 | `+0.565437` | `+0.448111` | **`+0.117326`** (`[+0.079761, +0.139639]`) | `0.0010` | `37 / 40` | `+0.115354` | `+0.123311` (12/12 units) |

### Sensitivity checks (all pre-registered)

| Check | `S02` (Pacific) | `S01` (`DominicaCodas.csv`) |
| --- | --- | --- |
| **Even-rhythm panels** ($\max \text{med} / \min \text{med} \le 1.5$) | `35` panels (`8,428` codas): $r_1=+0.820096$, $r_2=+0.748066$, $\Delta r=+0.072030$ (`26/35` positive) | `23` panels (`2,529` codas): $r_1=+0.472385$, $r_2=+0.302154$, $\Delta r=+0.170231$ (`22/23` positive) |
| **Interior gaps only** ($n_{\text{clicks}} \ge 6$, final gap $g_m$ dropped) | `79` panels (`7,489` codas): $r_{1,\text{int}}=+0.687283$, $r_{2,\text{int}}=+0.552333$, $\Delta r_{\text{int}}=+0.134950$ (`70/79` positive) | `15` panels (`516` codas): $r_{1,\text{int}}=+0.772115$, $r_{2,\text{int}}=+0.675247$, $\Delta r_{\text{int}}=+0.096868$ (`14/15` positive) |

### By Pacific clan (`S02`) and Dominica unit (`S01`)

- **`S02` clans (7/7 positive):** `PALI` `+0.222594` (`15/15`), `SH` `+0.201481` (`24/25`), `RI` `+0.185182` (`14/14`), `FP` `+0.130611` (`13/15`), `REG` `+0.076255` (`17/26`), `PO` `+0.048862` (`11/13`), `SI` `+0.040951` (`5/6`).
- **`S01` units (12/12 positive):** `R` `+0.379769` (`1/1`), `A` `+0.192893` (`4/4`), `U` `+0.170074` (`6/6`), `F` `+0.138627` (`7/7`), `J` `+0.125086` (`2/2`), `D` `+0.124779` (`3/3`), `S` `+0.117065` (`2/2`), `N` `+0.107891` (`3/3`), `T` `+0.073796` (`2/3`), `K` `+0.029660` (`2/2`), `V` `+0.015884` (`4/5`), `P` `+0.004213` (`1/2`).

## Counterexamples & Limits

- **Negative-$\Delta r$ panels:** `15/114` Pacific panels and `3/40` Dominica panels show $\Delta r \le 0$. Most negative: `S02` `SI|511|5c` ($\Delta r = -0.4641$, $n=21$, uneven), `FP|55|5c` ($-0.0872$, $n=83$, uneven), `PO|515|5c` ($-0.0431$, $n=439$, uneven), `REG|108|10c` ($-0.0318$, $n=77$, even); `S01` `V|2+3|5c` ($-0.2919$, $n=36$, uneven), `T|1+1+3|5c` ($-0.0133$, $n=64$), `P|6R|6c` ($-0.0109$, $n=37$, even).
- **Row-hygiene exclusions:** `S02` (`24,237` total → `15,468` kept rows, `14,059` in kept panels: dropped `7,214` with `<5` clicks, `1,408` missing/unclassified labels, `88` bad/out-of-range ICIs, `36` bad dates, `23` exact duplicates). `S01` (`8,719` total → `7,221` kept rows, `6,274` in kept panels: dropped `848` `<5` clicks, `600` `*-NOISE`/missing labels, `48` bad/out-of-range ICIs, `2` exact duplicates; `0` dates dropped after parsing both `dd/mm/yyyy` and `dd-mm-yyyy`).
- **What this does *not* establish:**
  - It is a **within-caller production** property on reused public catalogues, not a receiver forecast or communicative signal.
  - Positive $\Delta r$ rules out pure whole-coda constant scaling and shows that smooth within-coda rate variation dominates over Wing–Kristofferson peripheral/click-picking boundary jitter; it does **not** separate biological intra-coda acceleration/deceleration heterogeneity from unlabelled sub-type mixtures inside a single `coda_type` label (though the effect persists in near-isochronous even panels such as Dominica `5R1`, where `A|5R1|5c = +0.430`, `F|5R1|5c = +0.424`, `R|5R1|5c = +0.380`).
  - **Next step:** Test on an unseen non-Pacific/non-Dominica catalogue (e.g., Azorean or Mediterranean codas with independent click picking) and separate linear intra-coda slope variation from local Markov drift.

## Reproduce

Python 3.11+, standard library only. Obtain `pacific_coda_data.csv` ([S02](../../SOURCES.md#s02-pacific-codas)) and `DominicaCodas.csv` ([S01](../../SOURCES.md#s01-dominica-dialogues)) separately.

```sh
python3 -I experiments/within-coda-gap-coupling/score.py \
  --s02 "$D/S02/pacific_coda_data.csv" \
  --s01 "$D/S01/DominicaCodas.csv" \
  --out experiments/within-coda-gap-coupling/results.json

python3 -I experiments/within-coda-gap-coupling/check.py \
  --s02 "$D/S02/pacific_coda_data.csv" \
  --s01 "$D/S01/DominicaCodas.csv"
```

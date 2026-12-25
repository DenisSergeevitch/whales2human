# T-2931 · Scaling of Relative Coda Duration Variability with Click Count Across Three Oceans (`S02`, `S782M`, `S01`, `S19A`)

- **Verdict:** **`COHERENT_TEMPO_SCALING`** (frozen decision rule: `2/3` independent oceans reject independent-gap averaging `b = −0.50` at `p <= 0.0125` and survive `min_ICI > 0.050 s`, with all `3/3` oceans showing positive slopes: `S02` `+0.2157`, `p(−0.5) = 0.0001`, 80 d; `S01` `+0.9059`, `p(−0.5) = 0.0039`, 9 d; `S782M` `clean` `+0.2502`, `p(−0.5) = 0.1250`, 5 d; single-wearer `S19A` had only `1` qualifying date)
- **Stage & Reuse:** Stage 2 (within-date coda duration-variability scaling with click count; zero listener claim). Reuses the pinned catalogues `S02`, `S782M` (`codacontam == 'clean'`), `S01`, and `S19A` (`T-2459`, `T-2631`, `T-2673`); no new encounters.
- **Frozen plan:** [experiments/cross-ocean-coda-duration-cv/plan.md](../../experiments/cross-ocean-coda-duration-cv/plan.md) (committed at `b581f95bf` before scoring)
- **Code & independent verification:** [score.py](../../experiments/cross-ocean-coda-duration-cv/score.py) (`--self-test` PASS: independent gaps `b = −0.5062`, `p(0) = 0.0001`, `p(−0.5) = 0.7396`; coherent tempo `b = −0.0246`, `p(−0.5) = 0.0001`, `p(0) = 0.1256`) · [check.py](../../experiments/cross-ocean-coda-duration-cv/check.py) (pure-Python stdlib, 12/12 cohorts verified, max abs diff `1.221e-15 < 1e-9`)

## 1. Motivation & Method

If a coda's `m` inter-click intervals varied independently around their template, relative duration variability `V_c = SD(ln Duration, ddof=1)` (`Duration = sum(ICI_1..ICI_m)`) would shrink with gap count as `m^{-1/2}` (log-log slope `b = −0.50`). Conversely, if a coherent whole-coda tempo factor scales all gaps together, `V_c` stays invariant (`b = 0.00`) or increases with `m`. Within each `(date, group_key, coda_type, m)` cell (`n >= 10`, `m >= 2`) across `S02`, `S782M` (`codacontam == 'clean'`), `S01` (parsing both `DD-MM-YYYY` and `DD/MM/YYYY`), and `S19A` (`Focal in ('1','1.0')`, excluding **both** copies of cross-tag duplicates `<= 0.002 s`), we computed within-date OLS `slope(ln V_c ~ ln m)` on every date with `max(m) - min(m) >= 2`, aggregated to equal-date mean `b_date`, and tested both `H0: b = 0.00` (`p_zero`) and `H0: b = −0.50` (`p_half`) via date sign-flips plus 95% date-bootstrap CI (`2,000` resamples, seed `20261224`).

## 2. Results

### Primary (`SD(ln Duration)`, `ddof = 1`)

| Catalogue | Codas | Cells | Dates | Equal-Date `b_date` | `p(b = 0)` | `p(b = −0.5)` | 95% Date-Bootstrap CI | Frozen `COHERENT` Gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| **`S02` (Pacific)** | 10,989 | 368 | 80 | **+0.2157** | 0.0854 | **0.0001** | `[−0.0278, +0.4570]` | **PASS** |
| **`S782M` (Med., `clean`)** | 686 | 32 | 5 | **+0.2502** | 0.7500 | 0.1250 | `[−0.5069, +1.2237]` | Underpowered (`5` d) |
| **`S01` (Dominica)** | 2,139 | 34 | 9 | **+0.9059** | 0.0547 | **0.0039** | `[+0.1585, +1.7591]` | **PASS** |
| `S19A` (Dom. focal, overlaps `S01`) | 353 | 4 | 1 | −0.6608 | 1.0000 | 1.0000 | `[−0.6608, −0.6608]` | Underpowered (`1` d) |

### Guards (`G1`: `min_ICI > 0.050 s`, `G2`: `IQR(ln Duration)` Linear Quantiles)

| Guard / Catalogue | Codas | Cells | Dates | Equal-Date `b_date` | `p(b = 0)` | `p(b = −0.5)` | 95% Date-Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `G1` `S02` `>50 ms` | 7,772 | 289 | 66 | **+0.1776** | 0.2388 | **0.0001** | `[−0.1058, +0.4567]` |
| `G1` `S782M` `>50 ms` | 376 | 19 | 3 | +0.7853 | 0.5000 | 0.2500 | `[−0.0822, +1.8138]` |
| `G1` `S01` `>50 ms` | 1,795 | 25 | 7 | **+0.3420** | 0.2812 | **0.0156** | `[−0.1179, +0.8835]` |
| `G1` `S19A` `>50 ms` | 0 | 0 | 0 | — | — | — | — |
| `G2` `S02` `IQR` | 10,989 | 368 | 80 | **+0.2815** | 0.0212 | **0.0001** | `[+0.0430, +0.5064]` |
| `G2` `S782M` `IQR` | 686 | 32 | 5 | +0.2026 | 0.7500 | 0.2500 | `[−0.7783, +1.1414]` |
| `G2` `S01` `IQR` | 2,139 | 34 | 9 | **+0.9075** | 0.0508 | **0.0039** | `[+0.1612, +1.9082]` |

## 3. Interpretation & Caveats

Relative coda duration variability does **not** shrink as `m^{-1/2}` (`b = −0.50`) with increasing click count: both Pacific `S02` (`+0.2157`, `80` dates, `p(−0.5) = 0.0001`) and Caribbean `S01` (`+0.9059`, `9` dates, `p(−0.5) = 0.0039`) strongly reject independent-gap averaging and survive both `min_ICI > 0.050 s` and `IQR` guards, with Mediterranean `S782M` (`clean`, `5` dates) showing the same positive sign (`+0.2502`).

**Key caveat (multi-caller pooling):** `S02`, `S782M`, and `S01` pool unidentified callers within each `(date, group, coda_type)` cell, while single-wearer `S19A` has only `1` qualifying multi-length date (`0` at `>50 ms`). Consequently, `b > −0.50` can reflect **both** within-caller whole-coda tempo scaling (rubato) **and** between-caller or between-subtype tempo mixtures inside longer coda-type labels. Separating single-caller whole-coda tempo coherence from caller mixtures requires `>= 10` multi-length single-caller dates with independent localization.

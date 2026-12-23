# T-2334 · Does the first voice at the start of an episode set the coda kind for other whales?

**No support for opener leadership on reused Dominica recordings.** In [T-1560](../current/agreement-scale.md), sperm whales in the same Dominica episode shared a coda kind far more often than across episodes on the same day (`0.510` vs `0.405`), while immediate 5-second replies added almost nothing (`0.516`). T-1560 asked whether the **first voice** at the start of an episode sets the kind that other whales settle on, beyond what was used in the preceding episode.

We tested that prediction with two frozen tests before scoring real outcomes: (1) on episodes where the first voice switched away from the preceding episode's modal kind, do other voices match the new opener more often than the preceding episode's modal kind? (2) within multi-voice episodes, does the opening voice's **first** call match other voices more often than the same voice's **last** call? **Both tests went slightly the wrong way on both S01 and S19A.** When an opener switched away from the previous episode's modal kind, other voices matched the **previous episode's** kind more often than the new opener (`−0.0730`, `p = 0.5703` on S01; `−0.1749`, `p = 0.1484` on S19A). Within episodes, the opening voice's first call matched other voices slightly *less* often than its last call (`−0.0330 [−0.1076, +0.0396]`, `p = 0.4346` on S01; `−0.0617 [−0.1353, +0.0120]`, `p = 0.1460` on S19A), and the strict forward-vs-backward mirror agreed (`−0.0368` on S01; `−0.0732` on S19A). Under the frozen plan rules, opener leadership fails, and the strict plan label is inconclusive between a symmetric shared setting and mild convergence (the 95% CI rules out an opener-leadership advantage above `+4.0` percentage points on S01 and `+1.2` percentage points on S19A).

2026-12-24 · exploratory, on reused Dominica encounters · @tot1342 with Antigravity (Gemini) · [#2334](https://github.com/DenisSergeevitch/whales2human/pull/2334) · follows [T-1560](../current/agreement-scale.md) · [Frozen plan (`d4c438a`)](../../experiments/episode-opener/plan.md) · [Primary script](../../experiments/episode-opener/run.py) · [Independent recount](../../experiments/episode-opener/check.py) · [Replay](../../experiments/README.md#t-2334--episode-opener-leadership-vs-shared-setting)

## Pre-scoring synthetic calibration

Before inspecting real outcomes, we ran `200` seeded synthetic worlds on the exact S01 timetable (preserving all dates, episodes, timestamps, and caller labels, replacing only kinds):

| Synthetic world | Test 1 positive (`p < 0.05`) | Test 2a positive (`p < 0.05`) | Test 2a negative (`p < 0.05`) | Mean `Δ_order` |
| --- | ---: | ---: | ---: | ---: |
| `W0` · Symmetric shared episode setting | `173 / 200` (86.5%) | `4 / 200` (2.0%) | `2 / 200` (1.0%) | `+0.0028` |
| `W1` · Opener leadership with later drift | `200 / 200` (100%) | `200 / 200` (100%) | `0 / 200` (0.0%) | `+0.3181` |
| `W2` · Gradual convergence toward end | `20 / 200` (10.0%) | `0 / 200` (0.0%) | `189 / 200` (94.5%) | `−0.2059` |

This confirms why Test 2 is required alongside Test 1: a purely symmetric shared setting (`W0`) triggers Test 1 in `86.5%` of worlds simply because episodes differ from their predecessors, while Test 2a keeps its two-sided false-positive rate at `3.0%` (`6 / 200`) and detects both opener leadership (`100%`) and gradual convergence (`94.5%`).

## Primary and parallel results

All scores are equal-date means of episode scores, with deterministic `10,000`-draw date-bootstrap 95% confidence intervals, exact two-sided `2^D` date sign-flip `p_flip`, and leave-one-date-out (`LODO`) ranges.

| Corpus & test | Episodes | Dates | Mean (equal-date) | 95% CI | Exact `p_flip` | LODO range | Date signs (`+ / − / 0`) | Equal-episode |
| --- | ---: | ---: | ---: | --- | ---: | --- | :---: | ---: |
| **S01 · Test 1 (switch: `M_first − M_prev`)** | 41 | 9 | **−0.0730** (`0.2126` vs `0.2857`) | `[−0.2826, +0.1040]` | `0.5703` | `[−0.1167, +0.0116]` | `4 / 4 / 1` | `−0.0144` |
| **S01 · Test 2a (`M_first − M_last`)** | 112 | 13 | **−0.0330** (`0.3403` vs `0.3733`) | `[−0.1076, +0.0396]` | `0.4346` | `[−0.0531, −0.0080]` | `3 / 8 / 2` | `−0.0011` |
| **S01 · Test 2b (strict mirror `M_fwd − M_bwd`)** | 104 | 13 | **−0.0368** (`0.3465` vs `0.3833`) | `[−0.1284, +0.0456]` | `0.4453` | `[−0.0576, −0.0052]` | `4 / 6 / 3` | `−0.0026` |
| S01 · Test 2c (`K_first != K_last` only) | 60 | 12 | `−0.1168` | `[−0.3387, +0.0646]` | `0.3252` | `[−0.1633, −0.0365]` | `3 / 8 / 1` | `−0.0020` |
| S01 · Test 2c (switch episodes only) | 41 | 9 | `−0.0224` | `[−0.1714, +0.1286]` | `0.7344` | `[−0.0646, +0.0169]` | `3 / 4 / 2` | `−0.0391` |
| **S19A · Test 1 (switch: `M_first − M_prev`)** | 44 | 10 | **−0.1749** (`0.1791` vs `0.3540`) | `[−0.3808, +0.0197]` | `0.1484` | `[−0.2258, −0.1110]` | `3 / 6 / 1` | `−0.0991` |
| **S19A · Test 2a (`M_first − M_last`)** | 122 | 14 | **−0.0617** (`0.3262` vs `0.3879`) | `[−0.1353, +0.0120]` | `0.1460` | `[−0.0816, −0.0408]` | `3 / 9 / 2` | `−0.0451` |
| **S19A · Test 2b (strict mirror `M_fwd − M_bwd`)** | 113 | 14 | **−0.0732** (`0.3250` vs `0.3982`) | `[−0.1705, +0.0151]` | `0.1758` | `[−0.0951, −0.0429]` | `3 / 8 / 3` | `−0.0529` |

**Counts and exclusions (S01):** `3,840` raw rows -> `14` dropped (`nClicks < 3`) -> `354` dropped by T-1560 2 ms deduplication -> `3,472` surviving calls across `205` episodes (`13` dates). Of those `205` episodes, `88` are single-voice (`0` ambiguous onset ties). Among the `117` multi-voice episodes: for Test 1, `15` are the first episode on their tag, `44` have inter-episode gap `< 60 s`, and `17` have `K_first == K_prev`, leaving `41` switch episodes (`9` dates); for Test 2a, `5` have `< 2` calls by the opening voice `A`, leaving `112` episodes (`13` dates); for Test 2b, `8` more lack an other-voice call before `A`'s last call, leaving `104` episodes (`13` dates).

**Counts and exclusions (S19A):** `3,933` raw rows -> `14` dropped (invalid/non-positive ICI) -> `348` dropped by deduplication -> `3,571` surviving calls across `219` episodes (`14` dates); `91` single-voice, `0` ambiguous onset ties, `44` Test 1 switch episodes (`10` dates), `122` Test 2a episodes (`14` dates), `113` Test 2b episodes (`14` dates).

## Planned sensitivity checks

Every planned sensitivity agrees against opener leadership:

| Sensitivity | Test 1 (`Δ_switch`, `p_flip`) | Test 2a (`Δ_order`, `p_flip`) | Test 2b (`Δ_asym`, `p_flip`) |
| --- | --- | --- | --- |
| S19A `guy_coda_type` (official catalogue labels) | `−0.1472` (`p = 0.2656`, `43` ep, `10` d) | `−0.0796 [−0.1473, −0.0189]` (`p = 0.0376`, `122` ep, `14` d, `3+/10−/1`) | `−0.0822` (`p = 0.0967`, `113` ep, `14` d) |
| S19A tracked-wearer (`Focal == 1` in both `e_prev` and `e`) | `−0.1023 [−0.3896, +0.1461]` (`p = 0.5000`, `24` ep, `9` d) | `−0.0617` (`p = 0.1460`, `122` ep, `14` d) | `−0.0732` (`p = 0.1758`, `113` ep, `14` d) |
| S01 stricter gap `>= 300 s` | `+0.0215 [−0.2242, +0.2468]` (`p = 0.8750`, `35` ep, `9` d) | `−0.0330` (`p = 0.4346`, `112` ep, `13` d) | `−0.0368` (`p = 0.4453`, `104` ep, `13` d) |
| S01 gap ratio `1.3` (instead of `1.5`) | `−0.1139` (`p = 0.3750`, `41` ep, `9` d) | `−0.0405` (`p = 0.3047`, `112` ep, `13` d) | `−0.0232` (`p = 0.6465`, `104` ep, `13` d) |
| S01 click-count-only (`nClicks`) | `−0.2137` (`p = 0.1875`, `26` ep, `9` d) | `−0.0632` (`p = 0.1094`, `112` ep, `13` d) | `−0.0449` (`p = 0.1816`, `104` ep, `13` d) |
| S04 May 2018 (separate year, `2` dates, `15` multi-voice ep) | `n/a` (per-clip `ToA [sec]` has no deployment clock) | `−0.0396` (`+0.0199` on `2018-05-20`, `−0.0991` on `2018-05-23`) | `−0.0488` (`+0.0071`, `−0.1047`) |

In S19A with official `guy_coda_type` labels, Test 2a reaches `−0.0796` (`p_flip = 0.0376`, `10/14` dates negative, `LODO [−0.0906, −0.0601]`), pointing slightly toward gradual convergence (H2) rather than opener leadership (H1). Because this is a secondary sensitivity on reused recordings and the primary geometric-mean metric does not cross `p < 0.05`, we do **not** claim convergence; it is recorded only as an exploratory direction to watch on independent recordings.

## Per-date breakdown (primary S01)

| Date | Test 1 `Δ_switch` (`n`) | Test 2a `Δ_order` (`n`) | Test 2b `Δ_asym` (`n`) |
| --- | ---: | ---: | ---: |
| `2014-04-16` | `+0.0000` (`2`) | `−0.0430` (`6`) | `−0.0258` (`6`) |
| `2014-04-24` | `n/a` | `+0.0000` (`2`) | `+0.0000` (`2`) |
| `2014-04-29` | `−0.7500` (`3`) | `−0.3333` (`3`) | `−0.4167` (`3`) |
| `2015-03-02` | `+0.2249` (`9`) | `+0.2080` (`16`) | `+0.2029` (`15`) |
| `2015-03-19` | `−0.1140` (`3`) | `−0.1111` (`9`) | `−0.1205` (`8`) |
| `2015-03-26` | `−0.3244` (`6`) | `−0.0029` (`18`) | `+0.0013` (`17`) |
| `2015-03-31` | `+0.1325` (`9`) | `−0.0792` (`24`) | `−0.0766` (`21`) |
| `2015-04-01` | `+0.2760` (`4`) | `−0.0402` (`10`) | `−0.1259` (`9`) |
| `2015-04-07` | `n/a` | `+0.0000` (`3`) | `+0.0000` (`2`) |
| `2015-04-10` | `+0.0652` (`2`) | `+0.0371` (`8`) | `+0.0926` (`8`) |
| `2016-04-24` | `n/a` | `−0.0714` (`2`) | `+0.0000` (`2`) |
| `2016-05-12` | `−0.1675` (`3`) | `+0.1976` (`8`) | `+0.2122` (`8`) |
| `2016-05-13` | `n/a` | `−0.1905` (`3`) | `−0.2222` (`3`) |

## Concrete counterexamples (S01 episodes where `K_first != K_last`)

In many multi-voice episodes, the opening voice begins with an outlier or non-modal coda that other voices ignore, and the opening voice itself ends the episode on the kind the other voices are using:

- `2015-03-31` `sw090a002_12388` (`A = 4`, `6` calls by `A`, `28` by others): opened on `(6, 'SLLLL')` (`0%` match with others) and ended on `(5, 'LLSS')` (`93%` match with others; `Δ = −0.93`).
- `2015-03-31` `sw090a001_587` (`A = 1`, `22` calls by `A`, `15` by others): opened on `(9, 'SSSSSSLL')` (`0%` match) and ended on `(5, 'LLSS')` (`87%` match; `Δ = −0.87`).
- `2014-04-29` `sw119a001_2890` (`A = 1`, `5` calls by `A`, `16` by others): opened on `(3, 'R')` (`0%` match) and ended on `(5, 'LLSS')` (`100%` match; `Δ = −1.00`).
- Conversely, episodes where `K_first` outperformed `K_last` also occur — e.g., `2015-03-02` `sw061b002_13766` (`A = 2`, `20` by `A`, `18` by others): opened on `(5, 'LLSS')` (`89%` match) and ended on `(4, 'R')` (`0%` match; `Δ = +0.89`) — balancing the overall mean near zero or slightly negative.

## Implementation note found during scoring (both readings reported)

During the first run, inspection of the per-date table revealed that `S19A`'s `Date` column encodes some March and May dates using Hebrew month names (`02-מרץ-2015`, `19-מרץ-2015`, `26-מרץ-2015`, `31-מרץ-2015`, `12-מאי-2016`) alongside numeric months (`02-03-2015`, `19-03-2015`, `31-03-2015`, `12-05-2016`), splitting three calendar dates (`2015-03-19`, `2015-03-31`, `2016-05-12`) across tags (`sw078a/b/c`, `sw090a/b`, `sw133a/b`) and `2015-03-02` within `sw061b`. Normalizing `מרץ -> 03` and `מאי -> 05` restores the true `13` S01 and `14` S19A calendar dates and enables proper cross-tag deduplication (`354` vs `154` duplicates removed in S01). For transparency under [AGENTS.md](../../AGENTS.md#before-looking-at-the-answer), the unnormalized split-date reading gave the same negative verdict against opener leadership: S01 `T1 = −0.0450` (`p = 0.6543`, `42` ep, `12` date strings), `T2a = +0.0141` (`p = 0.7710`, `123` ep, `16` date strings), `T2b = +0.0067` (`p = 0.8979`); S19A `T1 = −0.0810` (`p = 0.4443`), `T2a = +0.0088` (`p = 0.8544`), `T2b = −0.0042` (`p = 0.9373`).

## Independent verification

A second script ([`check.py`](../../experiments/episode-opener/check.py)), written from scratch directly from `plan.md` with zero shared code with `run.py` and independent SHA-256 verification and `itertools.product` exact sign-flip enumeration, reproduced every primary S01 and S19A count, equal-date mean, exact `p_flip`, and LODO bound to `6` decimal places:

- S01 (`3,472` surviving calls): `T1 = −0.073028` (`41` ep, `9` d, `p = 0.570312`), `T2a = −0.032988` (`112` ep, `13` d, `p = 0.434570`), `T2b = −0.036831` (`104` ep, `13` d, `p = 0.445312`).
- S19A (`3,571` surviving calls): `T1 = −0.174884` (`44` ep, `10` d, `p = 0.148438`), `T2a = −0.061703` (`122` ep, `14` d, `p = 0.145996`), `T2b = −0.073168` (`113` ep, `14` d, `p = 0.175781`).

## Limits and next decisive test

- **Reused encounters:** All S01 and S19A dates are spent Dominica recordings; this is an exploratory refutation of opener leadership on those dates, not a fresh-population test.
- **Excerpt boundaries:** An annotated `REC` boundary marks where an analyst started marking an excerpt, not necessarily a true acoustic silence before `c_0`.
- **Caller labels:** `Whale` and `Focal` are retrospective single-tag annotations, not acoustically localized independent tracks.
- **Next decisive test:** To test whether voices converge over the course of an exchange (`H2`, hinted only in the `guy_coda_type` sensitivity at `−0.0796`, `p = 0.0376`), measure first-vs-last agreement on **continuous, unsegmented recordings with acoustically localized callers** (true silence-bounded bout starts) from an untouched population.

## Sources and credit

- [S01](../../SOURCES.md#s01-dominica-dialogues): Sharma et al. (2024) / Dominica Sperm Whale Project (`sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`).
- [S19A](../../SOURCES.md#s19a-retagged-deployment): Assayag, Gero, Paradise & Diamant (2026) / DSWP (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).
- [S04](../../SOURCES.md#s04-may-recordings): May 2018 Dominica coda tables (`27` `.xls` files from `sw140a`, `sw140b`, `sw143a`, SHA-256 pinned in [`s04.sha256`](../../experiments/episode-opener/s04.sha256)).

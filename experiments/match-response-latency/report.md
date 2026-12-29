# Experiment Report: Gaps Between Annotated Roles Under Vocal Type Matching vs. Switching (`match-response-latency`)

- **Verdict:** `NULL_OR_NO_ANSWER_ARTIFACT`
- **Destination:** [`theories/failed/match-response-latency.md`](../../theories/failed/match-response-latency.md)
- **Frozen pre-registered plan:** [`plan.md`](plan.md) (commit `6d44f4b2e0`)
- **Framing:** Exploratory reanalysis of familiar Dominica DTAG exchanges ([S19A](../../SOURCES.md#s19a-retagged-deployment)); no discovery or progress-bar check changed. Pairs are **gaps between annotated roles** (`Focal` / `Non-focal` in S19A), as neither listener identity nor acoustic arrival at a receiving whale is verified.

---

## 1. Input Verification, Date Normalization, and Deduplication

- **S19A (`dswp-2014-2016-retagged-maor-2025.csv`):** SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (`3,933` rows).
- **S01 companion tables (for `tools/no_answer.py`):** `sperm-whale-dialogues.csv` (`1856c8bf915c...`), `DominicaCodas.csv` (`53dd44fbfb00...`).
- **Canonical ISO calendar-date normalization:** Raw `Date` strings in S19A mix numeric and Hebrew month labels (`18` raw strings across all `23` tags; `17` raw strings inside the `837` qualifying pairs). Normalizing to canonical ISO `YYYY-MM-DD` collapses them to **`14` calendar dates** (merging `2015-03-02` (`02-03-2015` / `02-מרץ-2015`), `2015-03-19` (`19-03-2015` / `19-מרץ-2015`), `2015-03-31` (`31-03-2015` / `31-מרץ-2015`), `2016-05-12` (`12-05-2016` / `12-מאי-2016`)), reunifies split tag `sw061b`, and passes the 1-tag-to-1-calendar-date assertion (`every_tag_single_calendar_date = True`). The original `17`-raw-string run is retained alongside the corrected run below for transparency.
- **Two-tag deduplication (`tools/coda-pairs.csv`):** `454` second-tag duplicate rows excluded as second-role codas (mapped via unique `codaNUM2018` so identical exclusions apply across real data and `tools/no_answer.py` null worlds).
- **Single-tag duplicate audit:** `78` rows flagged for consecutive within-tag onset gap `< 0.05 s` with identical click count; `62` rows flagged for `click_twice` (`ICI = 0` or `< 15 ms`). Sensitivity `no_single_tag_dup` excludes all pairs touching either flag.

---

## 2. Pre-Calibration on 20 `tools/no_answer.py` Null Worlds (Canonical Calendar Dates)

Before evaluating real-data conclusions, the exact calendar-date-normalized primary pipeline (`B_boot = 1000`, `B_perm = 2000`) was run on `20` `--world turned` and `20` `--world family` null worlds.

| Null world | Worlds | False alarms (gate `<= 2/20`) | Match-faster FA | Switch-faster FA | Mean `E3b` | SD `E3b` | Range `E3b` | Real more negative than |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| `turned` | 20 | **0/20** (PASS) | 0 | 0 | `-0.0195` | `0.0900` | `[-0.1237, +0.1356]` | `20/20` |
| `family` | 20 | **2/20** (PASS) | 1 | 1 | `-0.0032` | `0.1330` | `[-0.2823, +0.3403]` | `18/20` |

False-alarm calibration passes (`0/20` in `turned`, `2/20` in `family`). However, real-data `E3b = -0.1664` is more negative than only `18/20` `family` worlds (below the pre-registered `>= 19/20` separation requirement).

---

## 3. Primary Real-Data Results (`0 < gap <= 10 s`, offset-to-onset between annotated roles)

Qualifying deduplicated non-overlapping gaps between annotated focal and non-focal roles: **N = 837** across **14 canonical calendar dates** and **19 tags** (`435` type matches, `402` type switches, match rate `51.97%`).

| Estimand | Description | Canonical (`14` calendar dates) | Latency ratio (`exp`) | 95% Date-Cluster Bootstrap CI | Permutation `p` (2-sided) | Original raw-date run (`17` raw strings) |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| `E1` | Pooled within-`(Date, Tag)` (`17` strata) | `-0.0960` | `0.908x` | `[-0.3083, +0.0810]` | `0.3133` | `-0.0380` |
| `E2` | Equal-date within-`(Date, Tag)` (`12` dates) | `+0.0337` | `1.034x` | `[-0.2594, +0.3590]` | `0.8446` | `+0.0973` |
| `E3a` | Within-`(Date, type_B)` (`21` cells) | `+0.0101` | `1.010x` | `[-0.3354, +0.3060]` | `0.9315` | `+0.0026` |
| **`E3b` (Primary)** | **`(Date, type_A, type_B)` fixed-effects OLS** | **`-0.1664`** | **`0.847x`** | **`[-0.4023, +0.1972]`** | **`0.3013`** | `-0.1816` (CI `[-0.4161, +0.2107]`, `p = 0.2609`) |
| `E4` | `E3b` + causally prior second-role pace (`N = 690`, `beta_pace = +0.1714`) | `-0.1675` | `0.846x` | `[-0.4804, +0.2398]` | — | `-0.1850` (`beta_pace = +0.1915`) |

- **Leave-One-Date-Out (LODO) on `E3b`:** canonical `14`-date range `[-0.2339, +0.0180]` (`same_sign = False` — sign reverses when a single influential calendar date is omitted); original `17`-raw-string range `[-0.2470, +0.0053]` (`same_sign = False`).
- **Leave-One-Date-Out (LODO) on `E1`:** range `[-0.1185, -0.0496]`.
- **Primary trigger met:** `False` (unchanged across both canonical calendar-date and original raw-date runs).

---

## 4. Pre-Registered Sensitivity Analyses (Canonical Calendar Dates)

| Sensitivity | N | `E1` | `E3a` | `E3b` | `E3b` 95% CI | `E3b` perm `p` | `E4` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| `win_5s` | 785 | `-0.0410` | `+0.0062` | `-0.2331` | `[-0.4769, +0.1245]` | `0.1639` | `-0.1832` |
| `win_20s` | 845 | `-0.1144` | `+0.0048` | `-0.1837` | `[-0.4091, +0.1559]` | `0.2584` | `-0.1897` |
| `onset_lag_nonoverlap` | 831 | `-0.0356` | `-0.0209` | `-0.1119` | `[-0.2322, +0.1474]` | `0.1839` | `-0.0910` |
| `onset_lag_all` | 1463 | `+0.0958` | `+0.0749` | `+0.2150` | `[+0.0876, +0.4680]` | `0.1224` | `+0.3389` |
| `dt_type` | 837 | `-0.1110` | `-0.0607` | `-0.1918` | `[-0.5372, +0.1645]` | `0.1979` | `-0.2563` |
| `all_diff_whale` | 1213 | `-0.0518` | `+0.0211` | `-0.0147` | `[-0.2530, +0.2864]` | `0.9000` | `-0.0861` |
| `pre_dedup` | 838 | `-0.0914` | `+0.0146` | `-0.1631` | `[-0.4015, +0.1995]` | `0.3053` | `-0.1635` |
| `no_single_tag_dup` | 782 | `-0.0918` | `-0.0156` | `-0.2047` | `[-0.4772, +0.1901]` | `0.2349` | `-0.2196` |

---

## 5. Reproduction

```bash
python3 -I experiments/match-response-latency/score.py --self-test
python3 -I experiments/match-response-latency/score.py --data-dir "$D" --json-out experiments/match-response-latency/results.json
python3 -I experiments/match-response-latency/check.py --data-dir "$D" --results-json experiments/match-response-latency/results.json
```

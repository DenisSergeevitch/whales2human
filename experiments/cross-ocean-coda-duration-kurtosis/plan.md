# Plan · Tail heaviness (Moors octile excess kurtosis) of coda log-duration across three oceans

- **Stage:** Stage 2 (cross-ocean coda structure; zero listener or social-call claim; reused recordings)
- **Datasets:** Three independent ocean tables — `S02` Pacific (`pacific_coda_data.csv`), `S782M` Mediterranean (`med.csv`, `codacontam == "clean"` only), `S01` Dominica (`DominicaCodas.csv`, opened with `encoding="utf-8-sig"`) — plus overlapping single-wearer `S19A` (`S19A.csv`, `Focal in {"1", "1.0"}`, cross-tag duplicates within `(date, m)` at `<= 0.002 s` excluded on both copies, never double-counted with `S01`; credits Hersh et al., Sharma et al., Maor Assayag, Shane Gero, Orr Paradise, Roee Diamant, and the Dominica Sperm Whale Project).
- **Question:** Within `(date, group, coda_type, m)` cells (`n >= 20`, `m >= 2`) across three independent oceans (`S02`, `S782M` `clean`, `S01`, plus overlapping `S19A`), are coda log-duration (`ln(Duration)`) distributions systematically heavier-tailed or lighter-tailed than Gaussian (`Moors octile kurtosis - 1.2331`)?
- **Primary statistic (`P1`):** within-cell Moors octile excess kurtosis `((E7 - E5) + (E3 - E1)) / (E6 - E2) - 1.2331` of `ln(Duration)`, averaged equally across recording days.
- **Pre-registered guards:**
- **`P1`:** All qualifying cells (`n >= 20`, `m >= 2`)
- **`G1`:** `min(ICI) > 50 ms` echo guard
- **`G2`:** Larger cells (`n >= 30`)
- **Decision rule:** `SUPPORTED` iff all three independent oceans (`S02`, `S782M` `clean`, `S01`) have `p_day < 0.01` with the same sign across `P1`, `G1`, and `G2`; otherwise `NOT_SUPPORTED`.
- **Verification:** `score.py --self-test` must pass, and independent pure-Python stdlib `check.py` must match all 4 tables x 3 specs to `< 1e-9`.

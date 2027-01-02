# Plan · Edge concentration of the longest interval in regular (even) codas across three oceans

- **Stage:** Stage 2 (cross-ocean coda structure; zero listener or social-call claim; reused recordings)
- **Datasets:** Three independent ocean tables — `S02` Pacific (`pacific_coda_data.csv`), `S782M` Mediterranean (`med.csv`, `codacontam == "clean"` only), `S01` Dominica (`DominicaCodas.csv`, opened with `encoding="utf-8-sig"`) — plus overlapping single-wearer `S19A` (`S19A.csv`, `Focal in {"1", "1.0"}`, cross-tag duplicates within `(date, m)` at `<= 0.002 s` excluded on both copies, never double-counted with `S01`; credits Hersh et al., Sharma et al., Maor Assayag, Shane Gero, Orr Paradise, Roee Diamant, and the Dominica Sperm Whale Project).
- **Question:** Within regular (`even`) sperm whale codas (`m >= 4` intervals, `max(mean_ICI)/min(mean_ICI) <= 1.5`) across three independent oceans (`S02` Pacific, `S782M` Mediterranean `clean`, `S01` Dominica, plus overlapping `S19A`), does the longest interval (`argmax ICI_k`) occur at an edge (`first` or `last` gap) more or less often than the uniform expectation `2/m`?
- **Primary statistic (`P1`):** within-cell excess `mean(I(argmax in {0, m-1}) - 2/m)` across `(date, group, coda_type, m)` cells (`n >= 10`), averaged equally across recording days.
- **Pre-registered guards:**
- **`P1`:** `even` codas `m >= 4`, `max/min <= 1.5`
- **`G1`:** `min(ICI) > 50 ms` echo guard
- **`G2`:** Stricter `even` cutoff `max/min <= 1.3`
- **Decision rule:** `SUPPORTED` iff all three independent oceans (`S02`, `S782M` `clean`, `S01`) have `p_day < 0.01` with the same sign across `P1`, `G1`, and `G2`; otherwise `NOT_SUPPORTED`.
- **Verification:** `score.py --self-test` must pass, and independent pure-Python stdlib `check.py` must match all 4 tables x 3 specs to `< 1e-9`.

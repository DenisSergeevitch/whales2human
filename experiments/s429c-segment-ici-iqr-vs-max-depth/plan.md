# Plan · Within-segment click-pace spread IQR(ln ICI) vs. deepest listed click depth in S429C

- **Stage:** Stage 3 (individual foraging click-segment dynamics; zero listener or social-call claim; reused `S429C` recordings)
- **Dataset:** Pinned `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2` + `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project). Click timestamps alone cannot establish acoustic silence during gaps or isolate physical dives from `> 120 s` segments; rapid-click removal (`>= 5` consecutive ICIs `< 0.2 s`) and recording-day clustering are pre-registered guards.
- **Question:** Within an individual tag's deep `> 120 s`-delimited click segments (`>= 6` segments/tag) in `S429C`, does within-segment click-pace spread (`IQR(ln ICI)` over `(0.20, 2.50] s` intervals) systematically widen or narrow with deepest listed click depth (`max_seg_z`)?
- **Primary statistic (`P1`):** within-tag Spearman `rho(max_seg_z, IQR(ln ICI))` (`>= 6` segments/tag, `>= 20` intervals in `(0.20, 2.50] s` per segment), averaged across qualifying listed tags.
- **Pre-registered guards:**
- **`P1`:** All listed clicks (`max_seg_z >= 200 m`), by tag
- **`G1`:** Rapid-click runs removed (`>= 5` consecutive ICIs `< 0.2 s` stripped before segmenting)
- **`G2`:** Recording-day clustering (`tag[:-1]`)
- **`G3`:** Deeper segments (`max_seg_z >= 400 m`)
- **`G4`:** Partial OLS `IQR(ln ICI) ~ ln(max_seg_z) + ln(seg_dur)` controlling segment duration
- **Decision rule:** `SUPPORTED` iff `P1` and all pre-registered guards (`G1`–`G4`) pass `p < 0.01` with the same sign; otherwise `NOT_SUPPORTED`.
- **Verification:** `score.py --self-test` must pass, and independent pure-Python stdlib `check.py` must match all five specifications to `< 1e-9`.

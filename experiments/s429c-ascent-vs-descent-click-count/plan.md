# Plan · Post-peak vs. pre-peak listed click count per deep >120 s segment in S429C

- **Stage:** Stage 3 (individual foraging click-segment dynamics; zero listener or social-call claim; reused `S429C` recordings)
- **Dataset:** Pinned `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2` + `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project). Click timestamps alone cannot establish acoustic silence during gaps or isolate physical dives from `> 120 s` segments; rapid-click removal (`>= 5` consecutive ICIs `< 0.2 s`) and recording-day clustering are pre-registered guards.
- **Question:** Within deep `> 120 s`-delimited click segments (`max_seg_z >= 200 m`, `dur >= 300 s`, `>= 30` listed clicks, `>= 3` segments/tag) in `S429C`, is the number of listed clicks *after* the deepest listed click systematically lower or higher (`ln(n_post / n_pre)`) than *before* it — and does any asymmetry survive the pre-registered threshold-depth cut (`G1`: clicks with `z >= max(z_first, z_last)`)?
- **Primary statistic (`P1`):** within-tag mean `ln(n_post / n_pre)` (`>= 3` segments/tag), averaged across qualifying listed tags.
- **Pre-registered guards:**
- **`P1`:** All listed clicks in deep segments (`max_seg_z >= 200 m`), by tag
- **`G1`:** Threshold-depth cut (`z >= max(z_first, z_last)`, first and last marked click at or deeper than the deeper endpoint)
- **`G2`:** Rapid-click runs removed (`>= 5` consecutive ICIs `< 0.2 s` stripped before segmenting)
- **`G3`:** Recording-day clustering (`tag[:-1]`)
- **`G4`:** Drop each tag's final segment
- **Decision rule:** `SUPPORTED` iff `P1` and all pre-registered guards (`G1`–`G4`) pass `p < 0.01` with the same sign; otherwise `NOT_SUPPORTED`.
- **Verification:** `score.py --self-test` must pass, and independent pure-Python stdlib `check.py` must match all five specifications to `< 1e-9`.

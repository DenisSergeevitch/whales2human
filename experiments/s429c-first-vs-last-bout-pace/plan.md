# Plan · Last vs. first mid-segment click-bout pace ln(ICI_last / ICI_first) in S429C

- **Stage:** Stage 3 (individual foraging click-segment dynamics; zero listener or social-call claim; reused `S429C` recordings)
- **Dataset:** Pinned `S429C` (`clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2` + `ListOfTagsUsed.txt` SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project). Click timestamps alone cannot establish acoustic silence during gaps or isolate physical dives from `> 120 s` segments; rapid-click removal (`>= 5` consecutive ICIs `< 0.2 s`) and recording-day clustering are pre-registered guards.
- **Question:** Within deep `> 120 s`-delimited click segments (`max_seg_z >= 200 m`) containing `>= 3` listed-click bouts separated by `5–60 s` gaps (`>= 5` clicks and `>= 4` intervals in `(0.20, 2.50] s` per bout) in `S429C`, is the final bout's median click interval systematically faster or slower (`ln(med_ICI_last / med_ICI_first)`) than the opening bout's?
- **Primary statistic (`P1`):** within-tag mean `ln(med_ICI_last_bout / med_ICI_first_bout)` (`>= 3` qualifying segments/tag), averaged across qualifying listed tags.
- **Pre-registered guards:**
- **`P1`:** All listed clicks (`max_seg_z >= 200 m`), by tag
- **`G1`:** Rapid-click runs removed (`>= 5` consecutive ICIs `< 0.2 s` stripped before segmenting)
- **`G2`:** Recording-day clustering (`tag[:-1]`)
- **`G3`:** Deeper segments (`max_seg_z >= 400 m`)
- **`G4`:** Deep bouts only (mean bout depth `>= 200 m` for both first and last bout)
- **Decision rule:** `SUPPORTED` iff `P1` and all pre-registered guards (`G1`–`G4`) pass `p < 0.01` with the same sign; otherwise `NOT_SUPPORTED`.
- **Verification:** `score.py --self-test` must pass, and independent pure-Python stdlib `check.py` must match all five specifications to `< 1e-9`.

# A known delay repairs only part of the high-omission deficit

With 35% omissions, using the simulator's delay at second 45 instead of fitting the early window brings both original-spacing cells just above 64 warnings per 128 exclusive minutes. Both wider-spacing cells still fail. Knowing the delay helps in all four cells and leaves substantial missed warnings.

| Spacing | Speed (m/s) | Fitted | Known | Added / lost | Eligible misses with known delay |
|---|---:|---:|---:|---:|---:|
| Original |0|57|66|13 / 4|55|
| Original |2|60|66|12 / 6|55|
| Wider |0|32|56|32 / 8|65|
| Wider |2|31|58|34 / 7|63|

Seven minutes in each row were ineligible. At 5% omissions the known shift raised exclusive warnings to 122–128 per 128. Across [all 16 cells](doracle.csv), the two-source controls gave 3–8 warnings per 128 at the corresponding geometric contrast. Reused seeds couple the results. The known shift uses unavailable geometry, ignores within-window motion and need not optimize the late rank. This diagnostic leaves the original failure in place.

Run `python3 -IB experiments/echo-chain/doracle.py` with Python 3.11. The [planned check](doracle-plan.md) uses [the frozen rank implementation](deficit.py) and [@eugeneasib's simulator](../echo-dependence/simulate.py). An optional argument selects the path to deficit.py. No external data or biological inference.

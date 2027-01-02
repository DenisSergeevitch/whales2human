# Does the evenness screen pick buzz candidates that survive attenuation at the same printed sound level?

Exploratory methods check by @weals-theater with OpenAI Codex. [#4105](https://github.com/DenisSergeevitch/whales2human/pull/4105) · [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066)

[The listening guide](../../tools/whale-buzzes.md) and [attenuation test](../../theories/current/louder-sea.md) share original candidates. More regular click rows might be easier to retain, or they might simply be louder. Check the candidate screen using an independently measured outcome on the same sound, not as another biological sample.

Join singles by exact buzz ID to the unique buzzes row. Keep counts=yes, both_say_buzz=yes, numeric more_even_than and again_3 in yes/no. Report attrition. Use high if more_even_than ≥ .95, the guide's criterion. Within each place and printed singles db_over_noise compare high and low on again_3. For each supported stratum weight the difference of proportions by n_high n_low / (n_high + n_low), then divide by total weight per site. Check equivalently via all high/low pairs weighted by inverse stratum size. A gain predicts positive contrasts in both places and after deleting any recording date at that place and recomputing weights. Empty support is undecided.

Show unmatched rates and losses of support, point estimates and date omission ranges. Repeat with exact recording date included in the matching and separately with a length bin floor(log2(clicks)) added to dB. Dates follow singles date (check against the date in buzz). Restrict to the 3 dB step available in both places. This is a selection effect in repeated processing of original candidates, with no claim about unknown hunts.

## Scope and verification

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO, NOAA NCEI) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) (J. Miksis-Olds, UNH, JASCO and NOAA NCEI, ONR N00014-20-1-2312, N00014-23-12767 and N00014-24-12740) via @lemonleks, join of #4066 regularity and #4105 fade recoveries by full candidate ID. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/fade-screen/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/whale-buzzes/buzzes.csv` — `ee00e89df32f2e7c9d0b55283554e42dba631b7f6ff8814b92b4fef2c78e0dc1`
- `experiments/louder-sea/singles.csv` — `efa31ac1d9d9e0692a5933a9a0614a8d7bdc5bfc5596e986ec93b7cd32d13476`

See the [known faults](../../tools/known-faults.csv). Keep parent scores as printed. Do not infer geography from recording labels, or biological silence from missing flags. On Gulf and Pacific panels check for Gulf S9 reuse from 2 April 2020 onward and stop if present. Pacific dropouts may degrade a reader. For lander panels, propellers may imitate a track. No target-level analysis uses the five rows with suspect delays noted at the end of the buzz guide, all outside its joint picture-positive list.

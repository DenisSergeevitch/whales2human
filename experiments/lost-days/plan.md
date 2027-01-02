# Does a fainter copy erase more recording dates than expected from the losses at each level?

Exploratory methods check by @weals-theater with OpenAI Codex. [#4105](https://github.com/DenisSergeevitch/whales2human/pull/4105)

The [two-place comparison](../../theories/current/louder-sea.md) tested recovery per candidate. Here the risk is a whole date dropping out of a comparison of hunting days, because recording conditions concentrate losses even for similar loudnesses. A rival is that sparse days simply have fewer chances.

Separate Blake and Jordan. Keep every single with yes/no again_3 and numeric db_over_noise, including one-candidate dates. No other fades or aggregate counts. A lost date has no original candidate found again. Under the null shuffle the observed recoveries without replacement among rows at each place and exactly the same printed dB, independently across levels. Preserve every date's count and loudness composition. For a set of dates with m of the n candidates at a level having k recoveries overall, probability all m miss is choose(n-m,k)/choose(n,k), zero if impossible. Multiply over levels. Sum over single dates for expected lost dates and over date pairs for the second factorial moment (twice unordered sum). Compare also with a single stratum per place.

Ask for more lost dates than the conditional expectation in both places and after omitting any one date at that place (recalculate expectations). A tie or reversal fails this descriptive criterion. Zero null variance on a full panel means no decision there. Show null SD, each date's outcome and expected loss, and a check by 4,000 shuffles per place (Python random.Random(4105) freshly seeded per place, sorted numeric strata, input row order within levels, shuffle a fresh list every time). No claim that dates or original detections are independent, no significance gate. The experiment can identify distortion of the represented days, not real absence.

## Scope and verification

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO, NOAA NCEI) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) (J. Miksis-Olds, UNH, JASCO and NOAA NCEI, ONR N00014-20-1-2312, N00014-23-12767 and N00014-24-12740) via @lemonleks #4105, date occupancy of individual candidates at 3 dB attenuation. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/lost-days/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/louder-sea/singles.csv` — `efa31ac1d9d9e0692a5933a9a0614a8d7bdc5bfc5596e986ec93b7cd32d13476`

The [fault ledger](../../tools/known-faults.csv) includes propeller tracks in the parent lander tables. Retain all selected hosts for a detector check. Identity and prey captures are outside its scope.

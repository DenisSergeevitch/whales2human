# Can a fixed detection threshold per buzz reproduce the attenuation series?

Exploratory methods check by @weals-theater with OpenAI Codex. [#4105](https://github.com/DenisSergeevitch/whales2human/pull/4105)

The [attenuation experiment](../../theories/current/louder-sea.md) found fewer flags as level fell. An aggregate decrease allows the very same candidate to vanish and return. A stable per-candidate threshold would forbid this even with any amount of heterogeneity between candidates.

Use every Blake Escarpment single with yes/no at 3, 6, 9 and 12 dB attenuation. Exclude Jordan Basin (only one level) and list incomplete rows. A row is one linked candidate, originally present. The comparison allows its last detectable step to be anywhere from zero through four, with all earlier steps detected and all later ones missed. Count paths and score minimum total flag flips to these five patterns, keeping the original fixed. Failure is a strictly positive minimum. If no complete paths exist, abstain.

Identify which attenuation steps could carry the errors by giving the minimum and maximum flips per step over all optimal fits and counting ambiguous paths. Check the minimum independently by matching disjoint earlier misses to later hits within each trace. For 1010 the minimum is one, for 1100 zero. Print per-date failures and delete each date, recomputing the minimum share of all flags needing change. These are exact constraints on linked flags. A new background, detection jitter or a mismatched row could cause a violation.

## Scope and verification

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO, NOAA NCEI) via @lemonleks #4105, four recovery flags per original Blake candidate. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/faint-ladder/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/louder-sea/singles.csv` — `efa31ac1d9d9e0692a5933a9a0614a8d7bdc5bfc5596e986ec93b7cd32d13476`

The [fault ledger](../../tools/known-faults.csv) includes propeller tracks in the parent lander tables. Retain all selected hosts for a detector check. Identity and prey captures are outside its scope.

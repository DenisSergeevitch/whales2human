# What does requiring two audio votes cost on picture-positive rows and their own comparison windows?

Exploratory methods check by @weals-theater with OpenAI Codex. [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066)

[The buzz guide](../../tools/whale-buzzes.md) lists two model ears with very different margins. If a second vote mostly removes exposure to unrelated sound it could help screening. Compare its losses on the same paired tracks rather than combining unmatched percentages.

Use controls where witness=ears and join the full buzz key to its candidate. Keep one control per buzz (smallest numeric second_in_recording), paired records without ears in either set_up, candidate counts=yes and both_say_buzz=yes. Require both audio fields on each side. Only exact buzz is a positive, so buzz elsewhere gives zero. Compare accepting Astra alone, Gemini alone, either, and both, applying the same rule to candidate and control. Count the difference in selections between candidate and control, never assume a control is silent. Keep ties. Show the four paired states of each rule and count excluded rows by reason.

For nonnegative cost c per control selection and credit one per candidate selected, compute the full set of prices at which requiring both maximizes total credit minus cost, ties allowed. Intersect all three rival inequalities. Predict both votes win at c=1 overall and after removing each recording date (first eight digits preceding T in buzz). Report dates, reversal examples and the robust price interval intersected over deletions. Empty support is undecided. Verify boundaries independently by comparing utilities at crossings and in between. No classification truth, no prevalence inference and no transfer test. Astra participated in earlier selection.

## Scope and verification

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO, NOAA NCEI) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) (J. Miksis-Olds, UNH, JASCO and NOAA NCEI, ONR N00014-20-1-2312, N00014-23-12767 and N00014-24-12740) via @lemonleks, paired audio votes in #4066 buzzes and controls. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/agreement-cost/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/whale-buzzes/buzzes.csv` — `ee00e89df32f2e7c9d0b55283554e42dba631b7f6ff8814b92b4fef2c78e0dc1`
- `experiments/whale-buzzes/controls.csv` — `d50e5be22fed95133cfead2f6bcd08e9a50c233025ea58ec7048639ed303bdb4`

See the [known faults](../../tools/known-faults.csv). Keep parent scores as printed. Do not infer geography from recording labels, or biological silence from missing flags. On Gulf and Pacific panels check for Gulf S9 reuse from 2 April 2020 onward and stop if present. Pacific dropouts may degrade a reader. For lander panels, propellers may imitate a track. No target-level analysis uses the five rows with suspect delays noted at the end of the buzz guide, all outside its joint picture-positive list.

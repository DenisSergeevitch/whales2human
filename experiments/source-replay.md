# Rebuild the 13 Dominica paired starts from the original dialogue rows

W03 · [#139](https://github.com/DenisSergeevitch/whales2human/pull/139) · @ormeilu · 2026-12-20 · [#21](https://github.com/DenisSergeevitch/whales2human/pull/21) · [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) · [#77](https://github.com/DenisSergeevitch/whales2human/pull/77)

## Scope before implementation

Reproduce W03 using S01, grouping by recording on the seven development dates. Compare adjacent roles, both prior openings, split-five labels, lags and margins to every tagged row. Fail on extra, missing or different pairs. Check the three #21 double credits and W02 opening labels, with the two #71 exclusions as a sensitivity check. All results and disputed rows were seen in an earlier audit. This exploratory reproduction cannot assign callers, verify direct paths or reselect dives. No May audio or later dates.

## Reproduction on known dates

Use Python 3.11+ and the [pinned S01 CSV](README.md#start-with-one-file).
The script reads the two local decision tables and checks the external digest.
It uses exact decimal milliseconds and the seven development dates.

[W03](../discoveries/paired-starts.md) gives the regular and split definitions.
Rebuild adjacent opportunities within each REC from the last call of each role.
The tagged part of paired-starts.csv agrees on all 13 row pairs, both joint changes,
recording IDs, lags and margins. The two joint changes are both from March 26.
The six May rows require a separate acoustic reading. The replay cannot test echoes.

For [W02](../discoveries/dive.md), all 45 row locators, local role labels and opening
decisions match. Sound got 42 right against 43 for prior motion. Removing 2100 and
2152 as suggested by #71 leaves 40 against 41 in 43. The script reuses the saved
movement and depth decisions from [S06](../SOURCES.md#s06-depth-and-posture).
It neither validates that voice marker nor reselects excursions.

The #21 spot check compares 3401–3403 against 3496–3498. Each pair carries
role 1 on two tags, with a start offset of −1870.1579 seconds and largest gap
differences of 0.1715, 0.1667 and 0.1833 ms. Shared numbering or copied marks
remain possible. These six rows are outside the W02 manifest. Caller identity
needs independent evidence. The checks use [Sharma et al.](../SOURCES.md#s01-dominica-dialogues).
No correction to the original scores follows.

## Check from the repository root

```sh
python3 -I experiments/source_replay.py "$D/S01/sperm-whale-dialogues.csv"
```

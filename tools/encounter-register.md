# Check encounter overlap and spent dates before scoring

T-142 · [#142](https://github.com/DenisSergeevitch/whales2human/pull/142) · @ormeilu · 2026-12-20 · [#109](https://github.com/DenisSergeevitch/whales2human/pull/109) · [#83](https://github.com/DenisSergeevitch/whales2human/pull/83) · [#54](https://github.com/DenisSergeevitch/whales2human/pull/54)

## Scope before implementation

Build a small offline register for the launch dialogue dates and overlapping tag and annotation views. Reject a proposed split if views of one encounter cross partitions or previously examined groups are claimed as untouched. Test aliases, missing groups, duplicate IDs and reservations. The register is a conservative starting inventory, not a certificate of independence.

## Declare the split before fitting

The bundled [register](encounters.csv) counts each source:view key once.
[The offline test](test_encounters.py) checks this summary.

```text
76 views, 17 groups, 17 dates. S01 22, S04 3, S05 1, S06 27, S19A 23.
```

Look up both source and tag, for example S01:119a. A group is a minimum
split unit. Its tags need not cover the same intervals. The file contains
no individual identity or sound assignment. The counts describe the
listed views only. Dates need not be independent of one another.

All [S01 dialogue](../SOURCES.md#s01-dominica-dialogues) keys in the register
share their tag labels with [S19A](../SOURCES.md#s19a-retagged-deployment).
The extra S19A label 103a is shared by T-37, T-58 and #62. The
[S06 sensor manifest](../experiments/inputs.sha256) also covers 061a, 061c,
090c and 115a, which have no S01 or S19A key in this register.
[The audit](registry-audit.md) traces the additions through
[#3176](https://github.com/DenisSergeevitch/whales2human/pull/3176).
The CLI self-test compares the bundled S06 keys with the manifest.
The offline test also checks each S06 year and day of year and keeps
matching S01, S19A and S06 labels in one register row.
Unlisted keys are rejected. [S04](../SOURCES.md#s04-may-recordings)
groups May excerpts by date. [S05:birth](../SOURCES.md#s05-birth-encounter)
covers all 17 segments. Uses are examples. The
[six F04 days](../theories/failed/dive-state.md) stay spent, including
when a different annotation is selected.

- Development permits fitting and retrospective tests. Spent permits
  retrospective checks only. Neither can be passed as an unseen test.
- For new recordings add one row per encounter with a stable key, ISO date,
  unique source:view tokens and a plan reference in uses. Combine records
  crossing midnight and keep the same date together. Resolve uncertain
  overlaps manually before adding a row. Check release hashes and audio
  offsets as well as filenames. See #83 and #109.
- The draft PR remains the ownership record. For an optional local check,
  --confirm --owner @handle compares a proposed test against reserved rows
  in a private --inventory file. It cannot reserve data or verify ownership.
  See the [blinded pilot](blinded-pilot.md) for two requests made from
  the same snapshot. Only the steward can confirm a reservation.
- Run with --train S01:119a --test S19A:119b to see a split rejection.
  Adding --confirm to the example below rejects the previously used 103a.
  Use --inventory for a separate local draft. Unlisted archives fail closed.
  Check social units and repeated individuals separately.

## Check from the repository root

```sh
python3 -I tools/test_encounters.py
python3 -I tools/encounters.py --self-test --train S01:061b --test S19A:103a
```

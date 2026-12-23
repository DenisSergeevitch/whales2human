# A first-coda gate clears three false singleton cues but swaps one hit

[Plan 741350d4e](id-sourceunitcue-plan.md) · [Sessions](id-sourceunitcue-sessions.csv) · [Date omissions and support](id-sourceunitcue-summary.csv)

All 19 sessions supply a separate later batch, including all 12 with
128+ IPIs. No query was removed. On 128+ the nearest rhythm assigns
the deployment unit correctly 3 times, incorrectly 6 times and abstains
3 times. The most frequent historical unit scores 1, 6 and 5.
Two deployments have no history and the first 17-click query has
no same-length precedent. Four sessions have historically unseen
units, giving two wrong unit assignments and two abstentions. Among
eight seen-unit queries, three assignments are correct, four wrong.

## Name suggestions

Each cell gives correct singletons / wrong singletons / multiple / empty.
Only singletons issue a cue. All thresholds and comparisons remain fixed.

| Input | 128+ (12) | 16+ (19, includes 128+) |
|---|---|---|
| Original full |3 / 3 / 1 / 5|3 / 3 / 7 / 6|
| Later full |2 / 3 / 2 / 5|2 / 3 / 8 / 6|
| Later frequent unit |0 / 0 / 0 / 12|0 / 2 / 2 / 15|
| Later nearest rhythm |2 / 0 / 0 / 10|2 / 0 / 3 / 14|
| Supplied unit, either batch |4 / 0 / 0 / 8|5 / 1 / 1 / 12|

The full-sample criterion passes on the later batch, with limited
evidence. Changing the IPI batch alone adds 5560 to the correct
5987 on sw133a. The rhythm gate recovers that singleton but loses
5151 on sw090b, where its first coda was flagged nonfocal.
Both methods recover 5151 on sw085a. The rhythm gate drops all
three false singleton suggestions (sw090a, sw091b, sw100b). Holding
history fixed, removing May 12, 2016 leaves just one correct singleton
against two for later full, reversing the coverage comparison. Removing
March 31, 2015 instead leaves two against one.

At 128+ nearest rhythm gives two correct names and two empty lists on
four covered returns. All eight queries missing the true name from
history have empty lists. At 16+ unit prediction gives 4 correct,
12 wrong and 3 abstentions, versus 1, 11 and 7 by frequency. Five
of seven unseen units receive a wrong unit. Two of 13 absent-name
queries have multiple false suggestions and 11 are empty. Six
covered returns give two correct singletons, one mixed list and
three empty lists. Zero wrong singletons hides these ambiguous cases.

## Limits and replay

[#1047](../theories/failed/unit-order.md) classifies clans from averages.
[#1645](../theories/current/unit-drift.md) tests historical shifts in
timing. This analysis assigns a deployment's retrospective Unit from
its earliest S19A row regardless of focal status. A first coda may come
from another source. Reference library sizes vary by unit and length.
Later IPI batches still require the retrospective focal and cross-source
agreement checks of shortlist.select. The 128+ cutoff also depends on
eventual session length. The two successes cannot validate real-time
identity or distinguish timing information from uneven library support.

Use S19A, S58B and sourceledger 8bdc76125. Script checks input hashes.
CSV unit fields for full and supplied-unit modes are placeholders,
not measured classification performance.

```sh
../inputs/env/bin/python -IB experiments/id_sourceunitcue.py ../inputs ../research-id-sourceledger/experiments/id-sourceledger-sessions.csv
```

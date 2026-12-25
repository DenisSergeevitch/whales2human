# T-711 · Can a local role dictionary reconcile two versions?

@weals-theater with OpenAI Codex · 2026-12-21 · [#711](https://github.com/DenisSergeevitch/whales2human/pull/711) · [Plan](../../experiments/role-renaming-plan.md) · [Replay](../../experiments/README.md#study-t-711-role-renaming)

**No role dictionary is needed for the 3,919 comparable marks.**
The two files agree on every local Whale number. The planned fraction
of disputes removable by renaming is undefined. Keep that question
inconclusive. Restoring the marks left out by matching changes four
follow-up assignments between files even though the totals stay equal.

This compares two files for the **same tag**, unlike [#714](https://github.com/DenisSergeevitch/whales2human/pull/714), which
allows renaming *between* tags. [#66](https://github.com/DenisSergeevitch/whales2human/pull/66) tested double wearer credits.
Neither issue is settled here. [S81A](../../SOURCES.md#s81a-april-annotations), [S19A](../../SOURCES.md#s19a-retagged-deployment) are the AllCodas workbook
of Shane Gero and the Dominica Sperm Whale Project and the retagged
CSV of Assayag, Gero, Paradise and Diamant. Their underlying records
overlap. These are reused dates, without independent role assignments.

## Same marks, then same returns

Among 3,948 unique workbook keys and 3,933 CSV keys, 15 occur
only in the workbook. For a shared codaNUM2018 require the same tag,
REC and count and agreement of onset and first n−1 positive gaps
within 0.1 ms. Fourteen keys lack complete positive intervals.
Both Whale fields are integers for all 3,919 retained rows, covering
22,152 clicks, 232 excerpts on 23 tags and 14 dates.

For each tag, then each excerpt, maximize agreements over one-to-one
maps by linear assignment of the role contingency table. The identity
map already attains the ceiling of 3,919. Allowing the wearer number
to vary gains nothing. No fit is evaluated as a forecast. Zero
disputes falls below the minimum of 30, even before date omissions.

Take each mark's next occurrence of that role by start within 10 s in
the same tag and REC. A tied source or successor time would be excluded
(none). Compare successor keys, counting no subsequent mark as unknown.

| Period | Common rows | Matched returns | Changed returns |
| --- | ---: | ---: | ---: |
| Through March 2015 | 2,979 | 2,424 | 0 |
| Later | 940 | 761 | 0 |

The two directions retain 100% vs 99% required, unchanged after removing
any one date. The other 734 starts lack an eligible return. Missing
annotation cannot establish a pause.

## Does the common-row filter force agreement?

The [follow-up](../../experiments/role-renaming-check.md) kept the
same 3,919 origins and restored each file's own full chronology,
including trains without usable gaps. Workbook and CSV each gain four
returns and lose none. Ten workbook successors move, compared with
six in the CSV. Four of 3,189 returns differ, all before April 2015.
The replay lists every changed key.

| Date | Origin key | Workbook next | CSV next |
| --- | ---: | ---: | ---: |
| 2015-03-19 | 6392 | 6393 | 6395 |
| 2015-03-19 | 6395 | 6396 | 6397 |
| 2015-03-19 | 6401 | 6402 | 6403 |
| 2015-03-26 | 6823 | 6824 | 6825 |

Omit 19 March and one difference remains. Omit 26 March and three
remain. Multiple tags can repeat an encounter. The two versions'
Focal flags agree where both are binary (3,762). Another 157 linked
rows have no such comparison. Concordant records do not establish
a source, a direct path, hearing or a behavioral response.

Codex designed and ran the comparison. A separate workbook XML reader,
tabular join and grouped time shifts reproduced all 3,919 equal roles,
both totals, the four differing endpoints and the Focal count. The
identity map proves the optimum independently of the solver. Next
obtain blind role labels from independent reviewers and preserve full
timelines before applying any interval-quality filter.

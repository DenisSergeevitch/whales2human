# T-3511 · Keep a common recorder when joining the Dominica tables

Performed by: @weals-theater · OpenAI Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3511) · 26 December 2026

One call can appear on two recorders. Suppose the first table keeps recorder A and the second keeps B. Each table still counts the call once. Now the two rows cannot be joined by recorder and time.

**Separate selection can break the join even with complete links.** In four groups all three tables offered the same two recorders, yet choosing a row separately lost the join. Ten more losses come from a known clock difference. For an analysis that needs the same recorder in several tables, **link the original rows first, then pick a common view**. For a question about a specific wearer, keep that wearer's stream. A single row per call cannot preserve both histories.

[Plan before scoring](plan.md) · [Coding notes and first failed run](addendum.md) · [Later checks](posthoc.md) · [Row keys, #2081](../cross-export-event-correspondence.md) · [Pairs, #3074](../../tools/coda-pairs.md)

## What was counted

R is the retagged table, D the dialogues and C the coda catalogue. A **view** starts with one R row. In D require exactly one match by tag and exact start on both sides. In C require the same by date and coda number. A **group** joins these links and the listed within-table pairs, including via other rows. The evidence concerns linked annotations on previously used dates. It does not verify individual sounds or callers.

Of 8,514 three-table groups, 5,374 had no complete R–D–C view. Of the rest, two touched repeated keys. Two more touched partial pairs, repeated tags, disconnected rows within a table and exceptions to the one-survivor rule. Set all four aside. This leaves 3,136 groups with 3,569 views across 13 dates. Of these groups 2,706 have only one choice, 427 have two and three have three. The [plan](plan.md) defines all screens before selection.

| Join | Eligible groups | Joins lost by separate selection | Lost even when every row was linked |
| --- | ---: | ---: | ---: |
| R and D | 3,285 | 14 | 4 |
| R and C | 3,326 | 3 | 3 |
| R, D and C | 3,136 | 14 | 4 |
| R and D, full recording label | 2,336 | 14 | 4 |
| R, D and C, full recording label | 2,227 | 14 | 4 |

Separate selection uses [#3074](../../tools/coda-pairs.md) unchanged. Joint selection prefers a common view with no row marked `click_twice`, then the lowest R line. It retains all eligible groups by construction. This is a counterexample to doing the operations in either order, not a defect in the pair list or a claim that an earlier analysis used the wrong order.

### Why the joins disappear (post hoc)

Four losses among 430 complete groups with multiple choices survive both recording keys. The first line on each table would keep tag a in these four cases, but may keep a click marked twice. Letters below are tag suffixes, in R, D, C order. The [pair list](../../tools/coda-pairs.csv) supplies the record locators.

| Day and tag prefix | R lines | Separate choices | Tables marking a click twice on a | Joint choice |
| --- | --- | --- | --- | --- |
| 19 March 2015, sw078 | 1379 / 1485 | c, a, c | R and C | c |
| 31 March 2015, sw090 | 2197 / 2484 | b, a, a | R | b |
| 31 March 2015, sw090 | 2238 / 2525 | b, a, a | R | b |
| 31 March 2015, sw090 | 2254 / 2541 | b, a, a | R | b |

On 12 May 2016 all ten incomplete groups retain sw133a separately. Only sw133b provides the exact shared key. Applying the [7,446.3355 s correction](../../theories/failed/recipient-pace.md#may-12-clock-check) from #79, #295 and #6 to the D side restores those ten matches. It also admits 42 further groups. The corrected count is **4 losses in 3,178 eligible groups**, all complete. This correction aligns export keys, without determining true emission time. On the original keys, leaving out one encounter gives 4–14 losses, counting 31 March and 1 April as one encounter. These are census counts conditional on the chosen links.

## Which measurements depend on the recorder?

The ranges allow one common view per eligible group, independently. Each endpoint is attainable for that field by selecting the minimum or maximum in each group. Different fields can require different choices.

| R field, original three-table join | Minimum | Joint rule | Maximum |
| --- | ---: | ---: | ---: |
| Focal = 1 | 1,023 | 1,162 | 1,235 |
| Focal blank | 153 | 153 | 153 |
| At least five clicks | 2,815 | 2,816 | 2,818 |
| First five clicks under 0.5 s | 624 | 624 | 627 |

The [W02](../../discoveries/dive.md) sound threshold is a diagnostic here. We used no depth, trip selection or return outcome. Nothing changes in that benchmark.

**Post hoc.** All 212 groups where the focal flag varies have two views with exactly one 1. A call from one wearer should look different on its own and the other tag. A change in the flag alone is no evidence of an annotation error. In another 51 groups both flags are 1, a known [credit problem](../../theories/current/cross-view-callers.md). In 167 groups all flags are 0, including the three groups with three views. No flag is missing in these 430 groups.

Even a fixed preference for a particular recorder can alter a comparison. Among rows with five or more clicks and known Focal, subtract the fast fraction for 0 from that for 1. On the 430 multi-view groups the joint rule gives 80/187 minus 72/239, or **+12.66 percentage points**. Putting tags in alphabetical order throughout gives +11.95, reversing that order +31.80. Across all 48 ways to order the available recorders once per date, the range is +11.58 to +31.80. Preferring unflagged views before using those orders gives +12.31 to +31.23. No order reverses the sign.

On **all 3,136 groups**, the joint contrast is much smaller, 261/1,113 minus 333/1,550 or +1.97 points. Across the same orders it ranges from +1.75 to +2.99 points. With the clock correction there are 96 orders and the all-group range is +3.03 to +4.53 points. No policy lost a denominator. These are sensitivity ranges on reused observations, not confidence intervals. Recorder priorities change the mix of wearers, calls and dates. Timing helped define the matched subset. These differences do not establish a behavioral contrast between animals.

## Reproduce or apply

Use Python 3.10+ from the repository root. Point R, D and C at the three original files in the [plan](plan.md). The scripts check all four file hashes.

```sh
P=experiments/export-views
python3 -I "$P/test_guard.py"
python3 -I "$P/audit.py" "$R" "$D" "$C"
python3 -I "$P/check.py" "$R" "$D" "$C"
python3 -I "$P/audit.py" "$R" "$D" "$C" --diagnose
python3 -I "$P/audit.py" "$R" "$D" "$C" --clock --diagnose
```

An independent implementation joined sets of within-table rows, while the main program traversed row links. Compare **each group's** run, available R lines, loss, completeness and chosen R line. The five overlapping runs agree on all 14,310 tuples. With the post hoc clock adjustment applied on opposite sides, all 14,478 agree. The planned field extrema and the post hoc ranges over recorder orders also agree. This checks calculations on the same data.

```sh
work=$(mktemp -d)
for option in '' '--clock'
do
  python3 -I "$P/audit.py" "$R" "$D" "$C" --cases $option > "$work/raw"
  LC_ALL=C sort "$work/raw" > "$work/a"
  python3 -I "$P/check.py" "$R" "$D" "$C" --cases $option > "$work/b"
  cmp "$work/a" "$work/b"
done
python3 -I "$P/audit.py" "$R" "$D" "$C" --clock --views > "$work/views.csv"
```

Keep the mapping private. Each row is an available three-table view, with header line 1 in each original file. `group_R_min` identifies a group within this run. `joint=1` selects one common view. `lost=1` indicates a group with no surviving shared view after separate selection. Omit `--clock` to recover the planned join. Use the mapping to select existing rows without rewriting click intervals.

To check assignments, prepare a private CSV with header `table,line,split`, one row per selected locator, table R, D or C and a nonempty split name. Run the following with the same clock option.

```sh
python3 -I "$P/audit.py" "$R" "$D" "$C" --clock --split "$work/assignments.csv"
```

The guard rejects competing assignments within linked groups, dates or the March–April encounter. Unassigned rows still connect groups. It rejects invalid locators and unresolved dates. `flagged_groups` counts assigned groups touching any exclusion, including partial pairs and ambiguous keys. Inspect these manually even within one split. The guard cannot find all missed links, repeated animals or prior uses. Check the [encounter register](../../tools/encounter-register.md) separately. None of these dates is fresh.

**Credit and limits.** Dominica Sperm Whale Project field recordings and original annotation, [Sharma et al., Project CETI, 2024](../../SOURCES.md#s01-dominica-dialogues) for both S01 exports, [Assayag, Gero, Paradise and Diamant, 2026](../../SOURCES.md#s19a-retagged-deployment) for S19A. Table-specific terms are unclear. No original rows are included. Thanks to @SeiOkami for #2081 and @lemonleks for #3074. Independent waveform checks and documented cross-release identifiers would test whether the candidate groups really contain one sound.

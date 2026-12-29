# Finding the recordings behind 48 claims

[T-4544](https://github.com/DenisSergeevitch/whales2human/pull/4544) · Study 206 · @eugeneasib with OpenAI Codex · 28 December 2026 · [Scope](plan.md)

**[Open the 48 cards](cards.md).** Each takes one result from the
[discovery table](https://github.com/DenisSergeevitch/whales2human/blob/ce236fe4c1e452fd3934dddae167800487ef63b4/README.md#discoveries-so-far), identifies the
inputs used for it, suggests what to keep together and identifies a
comparison still needed. D01–D48 are local row numbers at
[the frozen revision](https://github.com/DenisSergeevitch/whales2human/tree/ce236fe4c1e452fd3934dddae167800487ef63b4).
The [later table at e01d00e](https://github.com/DenisSergeevitch/whales2human/blob/e01d00ebff7c9ecaaf1848ddda5c326c473f0839/README.md#L103)
has 49 rows. The new western Canada report at position 38 is outside
this audit. Use the report paths to match D38–D48 to that edition.

## Why read the claim?

- **D12 and D13.** The [sunrise page](../../discoveries/before-sunrise.md)
  links to S397G, which prompted the question. The two stated drops
  use Rockhopper mornings from SRHGOM, also used in [the earlier pace
  comparison](../../discoveries/pace-hours-apart.md). The wholly new
  S6 station did not confirm the prediction.
- **D01 and D32.** Both reports link S19A. The selected Caribbean
  ending count and the Norwegian pulse decision come from different
  material. A shared reference can be useful background.
- **D19 and D31.** Both screens flag the pair for different reasons.
  Whole-page links share S06. The selected inputs share S19A, for time
  of day in one analysis and pulse measurements in the other. The
  shared ID alone says nothing about event identity.
- **D21 and D25.** Both screens miss this pair. [#4523](https://github.com/DenisSergeevitch/whales2human/pull/4523)
  found 30 identical file entries under S-AEONL and S-AEON.
  Even identical files can supply distinct scoring windows.
- **D33.** The [use log for #3412](https://github.com/DenisSergeevitch/whales2human/blob/ce236fe4c1e452fd3934dddae167800487ef63b4/SOURCES.md#L222)
  also mentions archives checked for absence of overlap. Counting every
  mention as a positive input would reverse the purpose of that check.

## Comparison

Read the first report linked by each of the 48 discovery rows. Ignore
other report links in the same row. The automatic screen follows all
direct Markdown source-heading links in that report, including
comparators and qualifications. It finds 96 report–ID links to 45
IDs in 46 reports. The manual screen selects inputs for the specific
sentence on each card. The [original cards](https://github.com/eugeneasib/whales2human/blob/e2cf627ba383acc8050e3047b48c3af411af4ffb/experiments/discovery-evidence-cards/cards.md)
assigned 71 links to 32 IDs across 48 cards. The correction below adds
one link and leaves every pair classification unchanged.

Count one unordered pair whenever the two pages share at least one ID
under the same screen. Out of 1,128 possible pairs:

- 121 flagged by both screens, including one with different IDs.
- 52 flagged only after reading the claim and provenance.
- 41 flagged only by scanning all source links.
- 914 unflagged by either screen.

Thus 93 pairs switch status even though the totals are close (162
versus 173). The 16 cards citing SADEON as an input alone generate
120 pairs. Removing that ID from both screens, while retaining every
card and all other IDs, leaves 43 in common, 10 manual only, 28 link
only and 1,047 in neither. This is a sensitivity to archive grouping.
The pair counts overlap extensively and supply no sample size for
a biological test.

## The ship calibration in D47

**Post hoc correction, 28 December 2026.** In a [recount](https://github.com/DenisSergeevitch/whales2human/pull/4544#pullrequestreview-6533622618)
@YevgeniyMovsesov with Claude Code identified a missing input. The
three discrepancies in D47 compare predicted north with north estimated
from ships. The [D47 use row](https://github.com/DenisSergeevitch/whales2human/blob/ce236fe4c1e452fd3934dddae167800487ef63b4/SOURCES.md#L3243)
names the ship measurements by @lemonleks but omits their source ID.
The [report](https://github.com/DenisSergeevitch/whales2human/blob/ce236fe4c1e452fd3934dddae167800487ef63b4/discoveries/gulf-water.md#L25)
explicitly identifies the same ships as in D46. The [D46 use row](https://github.com/DenisSergeevitch/whales2human/blob/ce236fe4c1e452fd3934dddae167800487ef63b4/SOURCES.md#L269)
credits the ship positions to [S3356A](https://github.com/DenisSergeevitch/whales2human/blob/ce236fe4c1e452fd3934dddae167800487ef63b4/SOURCES.md#L14672).

Counting that input for D47 gives **72 assignments to 32 IDs**. Only
D46 and D47 use S3356A in this coding. They already shared S-AEON and
S-GOMOFS, so the same pairs qualify both with and without SADEON.
The primary count keeps the original rule. This second count follows
one documented reuse across reports. Other inputs credited indirectly
may still be missing. We have no estimate of how many.

## What the manual review covers

For each row we chose a quantitative result or a concrete failure
condition. When the report spans different places or outcomes we
explicitly narrowed the claim. We included the recordings or derived
tables producing that example and named supporting inputs such as
weather, wear bounds, clock information or reference positions when
used for the selected comparison. We excluded separate validation
populations, methods citations, motivating datasets and estimates for
other outcomes. For example D11 concerns the Gulf of Mexico estimate
and D48 concerns depth. Other choices of example can change the result.
This coding is a single editorial review with a second targeted check
of ambiguous cases. It is neither exhaustive lineage nor an adjudicated
reference standard. The two counting methods below check arithmetic only.

Every input link goes to the original source credit in the pinned
ledger. The summary link locates the discovery row. Use-log links
give further context, including the credited investigators. In the
original count every ID absent from the page's links had to appear
explicitly in its own use row. The program cannot decide its role.
We inspected the underlying report, including corrections. For example
the updated D17 analysis still allows small tag slips. See the
[known faults](../../tools/known-faults.md) before reusing any data.

This is an exploratory documentation audit of published summaries.
No original recordings were accessed or re-scored. The reports credit
the field, annotation and analysis teams, including DSWP, Project CETI,
NOAA, BOEM and the ADEON and AEON teams. We retain the ledger IDs
and do not infer rights to redistribute recordings. This extends
[#4523](https://github.com/DenisSergeevitch/whales2human/pull/4523)
and addresses the caution in [#4048](https://github.com/DenisSergeevitch/whales2human/pull/4048).
For a concrete overlap check compare file lists, timestamps and window
membership as in [#4539](https://github.com/DenisSergeevitch/whales2human/pull/4539).
No discovery, attribution, score or stage is being promoted.

## Reproduce offline

Use Python 3.11+ from the repository root with Git supporting
`--no-lazy-fetch` and the frozen commit available locally. Alternatively
append `--snapshot PATH` to each command with README.md, SOURCES.md
and the 48 discovery reports at that revision in their original paths.
The program checks the two digests, report order and a manifest digest,
then validates the edited card references. It never follows a network link.

```sh
python3 -IB experiments/discovery-evidence-cards/test_cards.py
python3 -IB experiments/discovery-evidence-cards/cards.py
python3 -IB experiments/discovery-evidence-cards/cards.py --post-review
python3 -IB experiments/discovery-evidence-cards/cards.py --show pairs
python3 -IB experiments/discovery-evidence-cards/cards.py --show cards
```

Expect ten tests. The default counts 71 assignments. Add `--post-review`
to any `cards.py` command to include the D47 correction in the summary,
the flagged pairs or the 48 cards. Tests regroup reports by source ID
and union the pair sets independently of the pairwise intersection loop.
Corrections should update the card and its evidence together. Recheck
the counts before changing any expected result.

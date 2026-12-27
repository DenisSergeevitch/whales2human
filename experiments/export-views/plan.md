# Do two ways of counting the same annotations keep the same recording?

26 December 2026 · Owner @weals-theater · Performed by: @weals-theater · OpenAI Codex

Exploratory source audit, before computing the joint graph. [#2081](../cross-export-event-correspondence.md) matches a row across releases and [#3074](../../tools/coda-pairs.md) links different recorders within a release. On the same 14 Dominica dates in 2014–16, a component with a unique shared recording available but none left after choosing one row per table would distinguish an order effect from absence of a shared recording. The earlier row and pair totals, duplicate keys, split calls, timing and role disputes, and [W02](../../discoveries/dive.md) are already known. No new encounter, audio, listener, timing prediction, inference of silence or progress check. All dates are used. Keep 31 March and 1 April 2015 together when omitting encounters.

## Inputs

Use all CSV records, counting header as line 1. Check SHA-256 first.

* R = [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al., aab40e2, `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
* D = dialogues and C = DominicaCodas, [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al., Project CETI, 7228c8e, `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` and `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Dominica Sperm Whale Project fieldwork throughout.
* [Pair list](../../tools/coda-pairs.csv) from @lemonleks, #3074, `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`. No source rows to publish.

## Decisions

Build each of RD, RC and RDC separately, with one node per row of the selected tables. Add undirected edges for every listed within-table pair, including `part`. Across tables add only the following one-to-one links (key occurs exactly once in each original table). R–D uses trimmed first six REC characters and exact decimal TsTo, R–C day-first date and integer codaNUM2018 (slashes or hyphens, מרץ = March and מאי = May). Use no direct D–C edge. Repeat RD and RDC with full trimmed REC instead. Keep keys fixed before filtering, so dropping a row cannot resolve a tie.

In each connected component a shared view is an R row linked directly to a row in **every** other selected table, together with those rows. A shared view identifies a candidate annotation of one recorder's observation, never a verified sound. Count zero-view components separately. Set aside components touching a partial pair, a repeated cross-key on either side, a repeated tag within R or D, more than one date, or multiple rows of any one table not connected through that table's own edges. Give exclusions, including overlaps, and require exactly one survivor per table for the clean comparison (count exceptions).

For each table alone, remove the union of #3074's `click_twice` line if specified, else the higher line, over its pairs. Count clean components having a shared view before this operation and none afterwards, versus choosing one shared view jointly (lowest R line among views with no row named in click_twice, otherwise lowest R line). Report cases with every row directly covered by a shared view separately. A single loss in this complete subset refutes order invariance without relying on a missing record. Zero losses is a null result on these releases. Count the losses by date and without each encounter. Distinguish single-view components from those with multiple choices.

For each clean component with at least one shared view, compare selecting one available shared view per component. In R count how many selected rows can have Focal = 1, at least five clicks, or a fast opening (at least five clicks and sum of ICI1 through ICI4 strictly under 0.5 s, the sound threshold of W02). Use exact decimals, exclude missing or nonpositive opening gaps from fast. Sum the component minima and maxima separately per indicator and give the joint rule count. These are sharp marginal counts, not one choice attaining all bounds. Focal is recorder-relative. This is neither the W02 dive sample nor a re-estimate of its score.

A reusable local check should reject different splits in any linked component, including uncertain ones, as well as within a date or the joined March/April encounter. Flag ambiguous rows, partial rows and dates unresolved by these inputs. A pass cannot rule out missing edges or repeat animals. Check synthetic cases and compare clean membership, individual lost components and bounds by a second implementation. Commands from the repository root:

```sh
python3 -I experiments/export-views/audit.py R.csv D.csv C.csv
python3 -I experiments/export-views/check.py R.csv D.csv C.csv
```

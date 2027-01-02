# Do A–B–A returns require more than the counts of adjacent transitions?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory comparison on reused data.** [T-1852](../../theories/current/coda-order-reversibility.md)
by @Against61 followed [T-1805](../../theories/current/call-entropy.md)
by @boris-timofeenko. On Galápagos catalogue days, after removing repeat
or adjacent click counts, A–B–A occurred 57 times in 190 triples versus
about 47.5 expected under local shuffles (p = .018). If B already tends
to go to A, that can look like memory of A. I expect the evidence for
returns to weaken when every directed adjacent count is held fixed.
This asks a different question from the joint order and compression
test there. No reclassification of that verdict.

[Return after switching](../../theories/failed/return-after-switch.md)
by @Nafarion already **sampled** paths preserving directed counts in a
post hoc analysis of seven Dominica dates, using successive wearer
calls including repeats. [T-284 recheck](../../theories/failed/two-back.md)
contrasts that result with the compressed test. Here compute the exact
conditional distribution in the Galápagos, identify how much can vary,
and derive count moments that also work for long paths. Apply the same
comparison to recorded Dominica sequences. See [chance guide](../../theories/current/chance-summary.md).

## Material already known

Read both tables in earlier work. Know the parent counts above, Coda
Order source, the +.081 excess for two Dominica panels and the repeated
caller caveat of [T-2618](../../theories/current/number-two.md). Inspected
dates, marginal counts, compressed lengths and upper bounds on the
number of remaining-edge arrays. No conditional score calculated yet.

- [S03](../../SOURCES.md#s03-galapagos-codas), Gašper Beguš, 2023
  Galápagos, `codasp.galapagos.20260423.csv`, SHA-256
  `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
  Use February 15–17, 20–23, March 22–24, April 5, 8–13 and April 29
  to May 4. Catalogue positions only. No time, caller or coverage.
- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant, Dominica Sperm Whale Project,
  `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  One tag per date, the [parent's](../coda_order_reversibility.py)
  largest after removing sw133b. Use exactly sw106a, sw114b, sw119a
  (2014 April 16, 24, 29), sw061b, sw078a, sw085a, sw090a, sw091b,
  sw097a, sw100b (2015 March 2, 19, 26, 31, April 1, 7, 10),
  sw103a, sw115b, sw133a, sw134a (2016 April 12, 24, May 12, 13).
  Merge date spellings by tag. No S01 or other views as replicates.

Separate places and years, both spent, never pool the two. No fitted
prediction, train/test split, issue time, caller inference, behaviour
or listener. No source rows to share. A return is a catalogue pattern.

## Sequence rules

Follow [T-1852's code](../coda_order_reversibility.py) for click counts,
sorting and collapse. In S03 count positive finite ICI1 to ICI25 fields
plus one. In S19A read nClicks. In both require at least three clicks
and the first n−1 gaps all finite and positive. Sort within date by
integer codanum (S03), finite TsTo seconds (S19A), file order for ties.
The strict series starts at the first retained count and appends each
new count only if its distance from the **last appended** count exceeds
one. In the repeat-only removal series require instead a nonzero distance.
Keep sequences with at least 20 valid raw rows and eight appended counts.

- **Primary:** strict S03. To reconstruct the exact earlier panel fix
  its published order-screen exclusions, 10 April and 2 May. Require
  14 days, 218 symbols, 190 triples and 57 returns or stop to reconcile.
  This conditions on the selected series. It does not model selection
  by a statistic of the uncompressed order.
- S03 checks: restore both excluded dates. Separately keep the two
  exclusions and before length screens drop gaps below .015 s by
  removing their **whole** row, and remove both rows of every same-day
  equal-count pair whose corresponding gaps all differ by ≤.002 s.
  Compare decimal gaps and identify both filters on all valid rows.
- Dominica checks: all roles pooled with strict collapse, then only
  Focal = 1 with repeat-only removal. For the latter omit sw078a as
  in the earlier panel of seven dates and 211 symbols. Repeat with
  it restored. Never join a nonwearer role number across contexts.
  For one further check, split the restored focal stream at REC changes
  or a successive focal onset gap >10 s **before** collapsing repeats.
  Keep chains of at least three appended counts, no raw length screen.
  The daily views can span long gaps. The chain view still uses
  retrospective focal labels, with uncertain sources and missed calls.

## Comparison and decision

Let K count all overlapping triples with the same first and last count.
Adjacent counts already differ. On each compressed sequence separately,
fix the initial symbol and numbers of every ordered transition. Include
every compatible symbol string with equal probability. Its last symbol
is fixed by flow. This comparison permits arbitrary homogeneous
first-order transition probabilities per sequence. Assume independent
allocations between sequences conditional on these constraints. Repeated
whales, local drift and event selection may violate these assumptions.

For S03 use integer recursion over remaining transitions, last two
symbols and K. Convolve daily histograms. Independently verify total
numbers and moments by counting paths with one or two marked returns
contracted. Check the formulas by enumerating small examples. On long
Dominica sequences report exact expectation and standard deviation by
contraction, with no normal-tail approximation. For both collections
also compute the full distribution when **each consecutive block of ten
symbols**, including a shorter tail, keeps its own initial label and
directed counts. Keep block order, all boundary edges and triples
crossing each boundary. This also keeps the local counts of T-1852
but conditions on more than its shuffle.

**What could this study detect?** Primary rule only: support extra
returns at inclusive upper tail ≤.05, provided observed minus expected
remains positive omitting any one date. Otherwise a separate tendency
to return is unresolved. Report possible range, variable dates, leave
one date out, and exact power when a compatible path gets twice the
relative weight per additional return (weight 2^K). This is a sensitivity
scale, not an assumed biological effect. Below 80% power describe a
miss as weak even for that alternative. For other panels give counts,
expectations and variation only, no second decision. A test of the
compressed sequence cannot certify that a whale remembers or intends
a return. Next seek timestamped, independently assigned calls with
coverage and no selection on call order.

# Post hoc plan for a file-position comparison

2026-12-26 · [#3209](https://github.com/DenisSergeevitch/whales2human/pull/3209) · @SeiOkami with Codex

The [first plan](plan.md) was run before this note. All 211 selected codas linked, but the 11 full session rosters contain 829 letter-prefix-plus-digit keys and no whole numeric `codanum` values. The frozen comparison abstains on all 16 pairs. No comparison by file position has been inspected.

Run only the previously named file-row-order diagnostic as a separate exploratory comparison. The [release-order audit](../pacific-release-order/plan.md) treats S19 IDs as opaque with their prefixes and leading zeros. The local source record does not document whether a suffix provides recording time. Keep opaque IDs intact. Use each row's one-based position among all rows of its same CAR date and `grpvar`, divided by that group's full row count, including other lengths. A group must have a nonempty label and nonempty IDs unique as literal trimmed strings. Date order starts anew within each group and never crosses archives. This measures publication order, which can reflect editorial sorting by caller or click count.

Preserve the original roster, matches, shape and span rules, discordance definition, ties, six-contest/four-date/two-unit floor, omissions and date swaps. The extension compares S19 gap shape with the new rank on the same linked rows. Report its result beside the frozen 0/16. Reconstruct comparisons separately from workbook XML and check all linked row locators. No added data, physical timing, or independent caller demonstration.

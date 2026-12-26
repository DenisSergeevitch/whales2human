# Do the spectral bounds survive removing the three unsupported pairs?

Exploratory T-2535 sensitivity check by @alitsvin with Codex. The
[export audit](id-bandstereo-exports.md) found three of 231 pairs
without both reciprocal links, exactly those with inconsistent
retagged counts within pair. [Original results](id-bandstereo.md)
and [extrema](id-bandstereo-bounds.md) are known. Test whether those
pairs alone drive the positive pulse versus earlier contrast. Same
sw061b recording, March 2, 2015. No new forecast or attribution.

Before rerunning, fix the exclusion to unequal S19A nClicks in the two
members of each existing pair. Use [stored membership](id-audiopauses-members.csv)
and verify the equivalent absent-link set by [the export rule](id-bandstereo-exports-plan.md)
on the entire tag, requiring equal count ≥3, every click and both
initial gaps within 2 ms inclusive in both directions with unique
matches. Apply the same exclusions to [stored scores](id-bandstereo-pairs.csv)
in matched and 3 dB panels. Never refill greedy pairs, change
memberships, recalculate scores, select new directions or change weights.

Repeat the [original](id-bandstereo-plan.md) mean across directions
within pairs, pairs within episode, episodes equally. Show both full
and existing greedy subsets, by episode and dropping each one. Report
empty groups. Repeat the [maximum-set algorithm](id-bandstereo-bounds-plan.md)
from scratch on retained edges, maximizing cardinality within each
episode. Independently verify by binary optimization at zero gap and
edge enumeration as before. Show original versus filtered exact bounds
for all seven metrics and counts, separately by panel, episode and
omission. Verify the original summaries first. The robustness test
fails if any matched maximum selection overall or under an omission
has pulse accuracy ≤50% or pulse minus earlier ≤0. Apply separately
to 3 dB. Compare pulse versus level and profile on the same selections
without tuning. Do not export new row-level exclusion tables.

# T-848 · Two recordings on one day or on different days?

@weals-theater · [#848](https://github.com/DenisSergeevitch/whales2human/pull/848) · [Plan](https://github.com/weals-theater/whales2human/blob/6d497b31d373181677b94fdce94801bac781907a/experiments/two-recordings-plan.md) · [Parent #828](https://github.com/DenisSergeevitch/whales2human/pull/828)

**The second date gained 0.39 percentage points when both samples
already used two recording names.** This fell short of two points
and changed sign on removing one unit. The data cannot tell us whether
recording diversity explains the larger effect in #828. Most of that
gain came from cases where the comparison here was impossible.

## Same first recording, two ways to choose the second

Use the Dominica Sperm Whale Project historical catalogue released by
[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues), with
recording names from [Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers).
The two tables describe the same codas. We linked all 4,930 historical
keys, checking date, Unit, IDN, click count and first gap. Use REC only
to group rows and S01 for type assignments. A recording name might be
an excerpt. Different names need not imply independent encounters.

Before each target Unit date use its two latest earlier dates with
at least ten classified calls apiece, as in #828. Never replace an
ineligible donor with a more distant day. Draw five calls from a
uniformly selected recent REC. Draw five more either from a different
recent REC or from an older REC. In each case choose uniformly among
remaining eligible names on that day. Require at least five classified
rows per source REC. No REC crosses dates within any tested triple.

For a type occurring k times among N rows in a file the probability
of missing it is C(N−k,5)/C(N,5). Multiply the two misses and subtract
from one. Average over eligible recording choices, then target codas,
then units on a date and finally dates. The target is the next observed
sample, with no fitting, caller assignment or listener forecast.

| Expected coverage by type | Two days | One day | Difference in points |
| --- | ---: | ---: | ---: |
| Original day draws, all 66 unit-days | 68.49% | 62.21% | +6.28 |
| Original day draws, matched 27 only | 70.04% | 68.13% | +1.92 |
| Two recording names, matched 27 | 66.48% | 66.08% | +0.39 |
| Names weighted by size at each draw | 67.25% | 66.72% | +0.53 |
| Uniform names, equal weight per target REC | 66.30% | 66.22% | +0.08 |

Differences use unrounded scores. The original rule draws five per
day or ten from the latest day, ignoring recording boundaries. The
last two rows change one weighting at a time. Choosing by size uses
classified counts, renormalized after excluding the first name.

## Which comparisons survive?

Dropping 340 NOISE rows leaves 4,590 codas on 92 unit-days. Of these,
26 unit-days lack sufficient history. Among the 66 remaining, 39 lack
two eligible recent names or one older name. The matched 27 contain
1,784 targets on 24 dates across nine units. The 1,318 triples of REC
choices are alternatives, not replicates. In 13 of 27 cases changing
the specific files can favor either policy at the same first-file choice
or across different first files.

Across dates, two days won ten times, tied once and lost 13 times.
Omitting units one at a time gives −1.76 to +1.77 points. Dropping
every comparison touching a given year on either side gives −3.96
to +2.84 points. Only nine dates remain when removing 2010. These
sensitivity ranges describe a reused archive. They cannot establish
equivalence or a population effect.

- **V, 26 January 2010.** One eligible older recording and three
  recent ones. Across 159 targets, spreading dates gives 76.12%
  vs 47.36% from two recent names.
- **N, 3 April 2010.** One eligible older recording and six recent
  ones. Across 19 targets the result reverses, 38.86% vs 65.37%.

**Post hoc accounting.** With the original weights the matched
27 contribute 0.68 points and the excluded 39 contribute 5.60
of the original 6.28 points. The script also reports separate means
for the excluded cases. Two dates have both matched and excluded units,
so those means need different weights. Six of the seven cases where
adding older types made half coverage possible in
[#844](https://github.com/DenisSergeevitch/whales2human/pull/844)
are outside this matched set. Conditioning on file availability alone
already reduces the original advantage below two points.

## Reproduce

With Python 3.11+ and openpyxl 3.1.5, put the two files linked above
outside the checkout. Set D to that directory and run from the root:

```sh
python3 -I experiments/two_recordings.py "$D/DominicaCodas.csv" "$D/Results.xlsx"
```

The script checks both source hashes and prints every eligible comparison
and the omission results. After the counts, the matched summary gives
the last three table rows in order, the original matched pair, and
the averages of minimum and maximum paired differences in points.
OpenAI Codex wrote and tested the replay. A second agent independently
joined both sources with pandas and computed sequential draw probabilities.
All ten fields on every matched row agreed to nine decimal places.

Retire the proposed two-point advantage under these conditions.
Neither recording duration nor the cost of finding the first five codas
is controlled. Unverified caller mix, repeated acoustic views and archive
boundaries remain plausible explanations. Test two equal-duration,
independently delimited recordings per day on new dates, keeping the
first recording fixed and checking callers separately.

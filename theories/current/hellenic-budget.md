# How far did a two-date sample travel?

T-845 · @weals-theater with OpenAI Codex · [#845](https://github.com/DenisSergeevitch/whales2human/pull/845)
· [Plan](../../experiments/hellenic-budget-plan.md)
· [Replay](../../experiments/README.md#hellenic-reference-samples)

Drawing five codas from each of two earlier dates covered **45.17%** of
later annotated codas by type. Drawing ten from the latest covered **39.71%**.
The difference depends heavily on two of eight probable social-unit labels.
Simply combining the two archives and drawing ten covered **44.24%**.

## A second collection

In [#828](https://github.com/DenisSergeevitch/whales2human/pull/828)
the Dominica archive gave a 6.28 percentage point advantage over latest.
We carried that comparison to [Hersh et al. S782M](../../SOURCES.md#s782m-mediterranean-dialects),
a separate Mediterranean survey with **different type definitions**.
The Hellenic Trench rows have probable social-unit codes. Keep those
codes exactly as recorded. They need not identify separate sets of whales.
No crosswalk between catalogues is required.

Before each target date take the same code's two most recent earlier
dates with at least ten usable codas each. Ask what fraction of the
target codas would have a published type present in a random sample
of ten earlier codas. Each target coda counts once. Compare four
draws without replacement on identical targets.

- **Split** draws five from each date.
- **Latest** draws ten from the more recent date.
- **Coin** chooses one of the two dates with equal probability and
  draws ten there. This preserves the average allocation across dates.
- **Pool** draws ten from the combined archive, so larger dates contribute more.

For k examples among N rows, the chance of missing that type in m draws
is C(N−k,m)/C(N,m). Multiply the two miss probabilities for the split.
Average coverage over codes on each date, then over dates. Only donor
selection is chronological. The catalogue labels already use hindsight.
This measures an archive property with no new label fitting.

## Counts and controls

The 5,291 distinct coda numbers included one row with a nonpositive
interval. A recording key (area, repertoire, file) never spans dates.
Among the 5,290 usable rows, the 2,752 Balearic codas have no unit labels.
The 2,538 Hellenic codas (12,675 clicks) form 44 unit-days. We abstain on
28 without two adequate donor days. The 16 remaining dates span six
target years and eight codes. They yield **855 target codas**.

| Panel | Abstained / candidate days¹ | Target codas / dates | Split | Latest | Coin | Pool |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Hellenic probable units | 28/44 | 855/16 | 45.17% | 39.71% | 40.84% | 44.24% |
| Clean flag only | 29/44 | 727/15 | 47.05% | 42.56% | 42.88% | 45.96% |
| Four compound labels excluded | 23/38 | 807/15 | 44.15% | 38.49% | 39.53% | 43.15% |
| Whole Hellenic area | 2/41 | 2,387/39 | 44.04% | 39.63% | 39.21% | 44.16% |
| Whole Balearic area | 2/73 | 2,504/71 | 59.44% | 48.82% | 49.73% | 58.75% |

¹ Unit-days in the first three rows and area-days in the last two.
Each control reselects donors. The last two rows mix groups freely and
answer a different question. The Hellenic area reuses the primary data.
Pooling slightly wins there. The compound-code check drops KeriUNK,
PylosUNK, Zakpylos and PylosVeneti as a sensitivity, without assigning
their members to other codes.

## Who supplied the gain?

| Code | Target dates | Dates helped | Target codas |
| --- | ---: | ---: | ---: |
| Bestend | 2 | 2 | 89 |
| Casper | 1 | 0 | 66 |
| Chromo | 5 | 5 | 223 |
| Keri | 3 | 2 | 223 |
| Kythira | 1 | 0 | 86 |
| Pylos | 2 | 0 | 94 |
| Zak | 1 | 0 | 26 |
| Zakpylos | 1 | 1 | 48 |

On 24 July 2006 the split covered 33.32% of 49 Bestend targets versus
12.24% for latest. On 24 July 2009 the split covered 40.53% of 66 Casper
targets versus 48.44%. The split won ten dates and lost six.

The gain of 5.46 percentage points exceeded the planned two points.
Deleting any one code leaves 2.21–6.42 points. Deleting any one target
year leaves 4.10–7.76. A descriptive bootstrap of six target-year blocks
(10,000 draws, seed 845) gives 1.61–11.25 points at the central 95%.
Shared donors, recurring groups and few blocks preclude a population
interval. Dropping a year on either side of each comparison without
replacing donors leaves 2.00–9.33 points.

After seeing the scores, we [specified a concentration check](../../experiments/hellenic-stress-plan.md).
Weighting each code equally reduces the advantage over latest to 2.51
points. Dropping Bestend and Chromo together leaves **−0.69 points**,
the only reversal in 28 two-code deletions. The split advantage over
pooling drops from 0.94 points to 0.45 with equal code weights. It
remains positive in all pair deletions but approaches zero. These are
post hoc diagnostics. The planned rule passed in the archive, with
little support for requiring equal quotas in future surveys.

## Limits and next test

[Earlier analyses](https://github.com/DenisSergeevitch/whales2human/pull/782)
used these recordings for recurrence and
[whole-file variation](https://github.com/DenisSergeevitch/whales2human/pull/805).
Codex verified all 156 comparisons separately by sequential rational
draw probabilities with a second date parser, including the 28 primary
pair deletions. That check reuses the same data.

The unit mix, recording effort, fitted labels or repeated acoustic views
could explain the advantage. We cannot check direct paths, echoes,
caller identity or listener response from these labels. An unrecorded type
may still be present. This is an exploratory transfer of a sampling rule,
with no claim about whale behavior. Test new groups prospectively using a
frozen label dictionary, known callers and equal annotation time across
days. Report per-group effects even if the overall mean improves.

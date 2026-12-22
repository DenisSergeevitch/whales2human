# T-855 · Two Hellenic recordings on one day or two?

@weals-theater with OpenAI Codex · [#855](https://github.com/DenisSergeevitch/whales2human/pull/855)
· [Plan](https://github.com/weals-theater/whales2human/blob/90096854282f9f3c1a0b200cd5a3eded1f8cffd4/experiments/hellenic-files-plan.md)

**Inconclusive.** Of the 16 Hellenic dates in [#845](https://github.com/DenisSergeevitch/whales2human/pull/845),
ten permit the two-file comparison in [#848](https://github.com/DenisSergeevitch/whales2human/pull/848).
This misses the planned twelve. The two-day policy gains 2.85 percentage
points, but removing one probable social unit reverses the comparison.
A second day has no established advantage under a fixed file budget here.

## Hold the first recording fixed

Use Hersh et al.'s [S782M](../../SOURCES.md#s782m-mediterranean-dialects)
analyzed catalogue and the probable Hellenic social-unit codes as given.
Of 5,291 rows, 2,539 have a Hellenic code. One fails the valid label and
positive-gap screen. This leaves 2,538 codas from 133 recording keys
(location, repertoire number, file) on 44 code-days. Each key occurs
on just one date and with one code. No individual or listener is identified.

Before the target date, take the two most recent earlier dates of that
code with at least ten classified codas each. Abstain on 28 code-days
without both. Do not replace those dates if a file is too small.
On six of the remaining 16 dates just one recent file has at least five
codas. The other ten have two or more such recent files and at least
one eligible older file. Seven codes contribute to those ten dates.

Draw five codas from a uniform eligible recent file. Draw five more
from either a different recent file or an older file, chosen uniformly.
Every draw within a file is without replacement. For a type occurring
k times among N rows the miss probability is C(N−k,5)/C(N,5).
Multiply misses across files, average over ordered file choices, and
subtract from one. Weight by the observed target type frequencies.
Each target date receives equal weight. No model was fitted.

| Reference policy | Dates | Target codas | Across days | Latest day | Gain in points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Whole dates as in #845 | 16 | 855 | 45.17% | 39.71% | +5.46 |
| Whole dates on excluded cases | 6 | 312 | 45.90% | 38.38% | +7.52 |
| Whole dates on matched cases | 10 | 543 | 44.74% | 40.51% | +4.23 |
| **Two files on matched cases** | **10** | **543** | **40.29%** | **37.44%** | **+2.85** |

For the whole-date comparisons draw ten from the latest day or five
per day with no file restrictions. All differences use unrounded values.
The file test also changes which rows can enter and how much they weigh,
so the 1.38-point decrease on matched cases cannot be attributed solely
to file count.

## Who drives the result?

Five dates favor each policy. Chromo on 2 August 2007 gains 20.16
points (31.93% vs 11.77%). Casper on 24 July 2009 loses 9.57 points
(35.93% vs 45.50%). Dropping Chromo alone leaves seven dates and
**−2.19 points**. Removing Bestend and Chromo leaves six and −2.66.
Omitting one code spans −2.19 to +4.26 points. Removing all comparisons
touching any one calendar year as donor or target spans −0.64 to +10.72.
The required positive sign under all omissions fails despite clearing
the planned two-point margin. These are sensitivity ranges on reused
recordings. Dates share histories.

## What if only click counts distinguished files?

Following [#805](https://github.com/DenisSergeevitch/whales2human/pull/805),
shuffle donor labels within code, date and click count while retaining
each file's exact length histogram. Include the smaller files in the
shuffle, then apply the same file eligibility rule. Keep target counts
fixed. Reuse the allocation for dates serving as donors more than once.
Each assigned type in these data belongs to one click count.

Across 4,999 allocations the mean gain was 3.92 points and the central
95% ran from 2.78 to 4.87. With a plus-one correction the lower and upper
tail fractions at the observed 2.85 were 0.0312 and 0.9690. The observed
gain lies near the low edge of this diagnostic distribution. The interval
describes random allocations under exchangeable rows, not field uncertainty.
Unknown caller composition, different recording conditions and bouts of
repeated types could all violate that assumption.

Removing the click-count constraint shuffles across an entire donor
code-day. A uniform assignment followed by drawing five rows in each
of two distinct recent files gives a uniform ten-row subset of that
day by symmetry. Thus the expected scores recover the matched whole-day
row. Simulated means were 44.74% and 40.52% (central contrast 2.81–5.58
points, lower and upper tails 0.0280 and 0.9722).

## Replay

Download [the analyzed CSV](https://osf.io/download/hvj6k/) outside the
checkout as hvj6k. Set D to its directory. From the repository root:

```sh
python3 -I experiments/hellenic_files.py "$D/hvj6k"
```

Python 3.12, standard library. The script checks the hash and lists
the donor dates, eligible file counts, matched and excluded scores,
omissions and both shuffles (seed 845848). No manual coding. Codex
also grouped the source separately, enumerated ordered file pairs and
multiplied sequential no-hit probabilities. All 20 matched scores agreed
within 1e−12. As an additional arithmetic check, summing over the
hypergeometric count of selected rows of the relevant click length
in each file gave conditional shuffle expectations of 43.09% and 39.17%.
These checks use the same recordings.

File identifiers need not denote distinct encounters. Coverage concerns
catalogued labels, with no inference of hearing, response or silence.
Next sample multiple equal-duration files on every donor day, with
independent caller identification and enough repeated groups to test
omissions without losing the comparison.

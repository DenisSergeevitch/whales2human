# T-856 · Does the older Hellenic sample have to come from the same unit?

@weals-theater · [#856](https://github.com/DenisSergeevitch/whales2human/pull/856) · [First plan](https://github.com/weals-theater/whales2human/blob/facd400d03fd7b2ad86ced6cc452a5df8c486234/experiments/hellenic-substitute-plan.md) · [Parent #845](https://github.com/DenisSergeevitch/whales2human/pull/845)

**The same probable social unit won on 12 of 15 dates but averaged
only 1.57 percentage points more coverage.** That misses the planned
three points. A different unit from the same year still covered 41.52%
of later codas, compared with 43.09% for the original and 37.43% using
the recent day alone. The small sample cannot establish equivalence.

## Change only the older five examples

Before each recorded target date take the two latest earlier dates
from the same code with at least ten classified codas each. Draw five
without replacement from each. Keep the recent sample and replace
the older five with five from another code in the older recording's
calendar year. Require at least ten codas on that alternate day, strictly
before target and different from both reference dates. Average over
eligible dates per alternate code, then equally across codes. This fixes
the survey year, leaving differences in day, effort and participant
composition. [#855](https://github.com/DenisSergeevitch/whales2human/pull/855)
asks about the number of files instead.

Count each target coda whose assigned type appears in the ten references.
For k examples among N rows the chance of missing the type in m draws
is C(N−k,m)/C(N,m). Multiply the two miss rates before subtracting from
one. Average within target date and equally across dates. No model is fit.

Of 5,291 analyzed Mediterranean codas from [Hersh et al., S782M](../../SOURCES.md#s782m-mediterranean-dialects),
2,539 are Hellenic. One nonpositive gap leaves 2,538 codas, 12,675 clicks,
133 recording keys and 44 unit-days. Each coda number is unique and no
Hellenic repertoire/file key crosses dates. The original 28 abstentions
for short histories leave 16 dates and 855 targets (45.17% vs 39.71%
in #845). Keri on 31 July 2014 lacked a substitute. The matched comparison
uses 815 targets, eight codes and 78 candidate unit-day choices across
15 dates. Choices reuse recordings and are not independent observations.

| Check | Targets | Dates | Original | Other code | Difference in points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Same calendar year | 815 | 15 | 43.09% | 41.52% | +1.57 |
| Nearest to older date within that year, ties averaged | 815 | 15 | 43.09% | 42.48% | +0.61 |
| Exclude four composite codes in all roles | 767 | 14 | 41.84% | 40.59% | +1.26 |
| Require substitute before recent day too | 738 | 13 | 45.68% | 43.91% | +1.77 |

Differences use unrounded scores. The last row follows a [post hoc
plan](../../experiments/hellenic-substitute-order.md) because a substitute
can be more recent than either donor in the original test. The exclusions
in row three are KeriUNK, PylosUNK, Zakpylos and PylosVeneti.

## Why so many wins can leave little gain

- On 2 August 2007 Chromo's own older reference gave 33.01%, below
  every alternative (38.65–57.13%, weighted average 50.16%).
- On 6 August 2008 the same code gave 56.91%, above every alternative
  (40.81–47.07%, weighted average 44.27%).

Take the two most frequent types in the earlier Hellenic sample before
each target, breaking ties lexically. Keeping the full denominator,
those common types contributed **−1.70 points** to the contrast.
Other types contributed **+3.27**. This breakdown does not imply that
any rare type identifies a unit.

Omitting one target code at a time gives +0.92 to +2.31 points and
one target year gives +0.48 to +2.80. Removing Bestend and Chromo
as targets together leaves 46.4033% vs 46.4008% on eight dates.
These deletions preserve all donor pools. They measure influence,
without giving a population interval or independent replication.

## Replay

With Python 3.11+ point CSV at the [analyzed table](https://osf.io/download/hvj6k/)
outside the checkout and run from the repository root.

```sh
python3 -I experiments/hellenic_substitute.py "$CSV"
```

Each target line gives both dates, candidate count and all percentages
including minimum and maximum alternative coverage. OpenAI Codex wrote
the replay and separately rebuilt dated lists with pandas, using successive
draw probabilities. The independent checker initially assumed all intervals
were positive, then applied the planned exclusion and skipped the metadata
line in the output. All eight fields on 42 primary and sensitivity rows
agreed to six decimal places. No forecast rule changed.

These archival groups are probable units. They do not establish which
animal called or listened, whether all marks were direct, or when other
calls were missed. Type assignments use the published catalogue and
could reflect annotation practices. Test a frozen vocabulary on new,
independently identified groups surveyed in the same narrow period.

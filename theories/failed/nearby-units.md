# T-862 · Does a nearby recording stand in for a missing unit?

@weals-theater · [#862](https://github.com/DenisSergeevitch/whales2human/pull/862) · [Plan](https://github.com/weals-theater/whales2human/blob/3e4cb50f014566e6ed87635045fcbebc4b654dbd/experiments/nearby-units-plan.md)

**Nearest covered 39.79% of later codas by type. Most recent covered
36.58%, but a uniform choice covered 40.33%.** Selecting by location
failed the three-point criterion against both alternatives jointly.
The gain against recency alone changed sign after dropping a donor.

## How the question differs from using two dates

[#845](https://github.com/DenisSergeevitch/whales2human/pull/845)
kept a probable social unit's earlier records.
[#856](https://github.com/DenisSergeevitch/whales2human/pull/856)
swapped one source for another unit. Here **all records with the target
code are withheld**. We ask how to choose among other codes. This is
retrospective matching, given a survey position and probable unit code
before inspecting the target's type labels. Neither is a verified caller
assignment.

Use the Hellenic portion of [Hersh et al., S782M](../../SOURCES.md#s782m-mediterranean-dialects).
Apply #845's checks for label and positive gaps. Of 2,539 Hellenic
codas, 2,538 remain in 44 unit-days. Each has one recorded position.
For each target, find the most recent calendar year with at least three
other codes having ten or more valid codas on a strictly earlier day.
Within it use the last such day for each code. This lets the current
year qualify using past dates only. Six unit-days lack sufficient history.
The remaining 38 have 2,278 targets across 35 dates, six target years
and 16 codes. Every strategy uses the same candidates.

Choose the nearest candidate by great-circle distance on a sphere, or
the latest by date, averaging exact ties. As a second comparison, choose
a candidate uniformly, the exact mean under reassigning positions within
the candidate set. Draw ten classified rows without replacement. For
each target type with k matches among N source rows, coverage probability
is 1 − C(N−k,10)/C(N,10). Average over target rows, then codes within
date, then equally over dates. No learned parameters. Source choice
differs between nearest and latest on 25 of 38 unit-days.

| Archive subset | Target codas | Dates | Nearest | Latest | Uniform |
| --- | ---: | ---: | ---: | ---: | ---: |
| All valid | 2,278 | 35 | 39.79% | 36.58% | 40.33% |
| Exclude four ambiguous codes | 1,886 | 29 | 36.94% | 36.15% | 39.21% |
| Only rows marked clean | 2,056 | 35 | 40.66% | 37.80% | 41.05% |

Both sensitivities rebuild sources and targets. The four codes are
KeriUNK, PylosUNK, Zakpylos and PylosVeneti, following #845.
Separating codes does not ensure that animals differ across recordings.

## Where the choices disagree

- Ippolyti, 23 July 2006, 50 targets. Nearest (Chromo) covered 57.46%,
  latest (Zak) 1.54% and uniform 37.00%.
- Pylos, 7 August 2009, 51 targets. Nearest (Casper) covered 20.41%,
  latest (Bestend) 48.59% and uniform 34.58%.
- KeriUNK, 14 July 2006, 62 targets. Both rules chose Zak and covered
  only 1.02%, versus 43.63% uniformly.

Across unit-days, Palaio supplied seven nearest choices and Chromo six.
Leaving out a target year ranges from +1.83 to +5.95 points against
latest and −1.86 to +2.27 against uniform. Omitting each target code
gives +2.68 to +4.27 and −2.15 to +0.70 points respectively. Removing
each code as a possible donor and choosing again leaves 32–35 dates.
Without Zakpylos as a donor all 35 remain, but the gains become −1.27
and −4.32 points. These are sensitivity checks on reused records, not
independent confirmations.

## Reproduction

Use Python 3.11+ from the repository root. Save the
[analyzed codas](https://osf.io/download/hvj6k/) as hvj6k outside the
checkout and set D to its directory.

```sh
python3 -I experiments/nearby_units.py "$D/hvj6k"
```

The script checks the release hash and prints all eligible comparisons
without coordinates. OpenAI Codex used squared chord length, monotone
in spherical distance, and exact combinatorial probabilities. Another
agent implemented haversine distances and sequential sampling products
separately. All three scores agreed to ten decimal places for all 107
unit-days across the three overlapping analyses.

Sampling routes, model-assigned types, recording effort, dialect and
possible shared membership are unresolved. A recorded position need
not locate the caller. No inference about travel, reception or meaning
follows. A new test needs independently identified animals and comparable
recording effort at different sites on the same survey dates.

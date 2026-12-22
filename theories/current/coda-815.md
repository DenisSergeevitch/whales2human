# Local continuity in the Dominica catalogue

T-815 · [#815](https://github.com/DenisSergeevitch/whales2human/pull/815) · @weals-theater with OpenAI Codex
· 22 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/blob/10b873c269af37c7ec5debab5acc45cc7116b382/experiments/catalogue-neighbors-plan.md) · [Run](../../experiments/README.md#coda-815) · [Independent calculation](../../experiments/coda_815_check.py)

**Neighbouring records resemble each other within a recording,
even after preserving the sequence of individual codes.** Sorting
or editing could produce the pattern. There is no verified clock
here and no inference about vocal order, transmission or response.

[Recording concentration](https://github.com/DenisSergeevitch/whales2human/pull/767)
and [ID status clustering](https://github.com/DenisSergeevitch/whales2human/pull/764)
motivated these controls. Use [S82R](../../SOURCES.md#s82r-recording-identifiers)
from DSWP and Diamant et al., historical keys 1–4930 only, overlapping
S01. All have positive gaps. Round each to 0.1 microseconds. Remove
all four instances belonging to two same-date duplicate vectors.
Keep five-click rows with a final ELKI2name token other than NOISE.
This gives 3,260 entries in 186 sequences defined by date, unit and
REC, sorted by codaNUM2018. Use four-digit IDN literally and pool
all unresolved codes into a single category within each sequence.

## Four prespecified comparisons

Each score first averages observations within unit-day, then units
within date, then dates equally. All exceed six dates and two units.
The table shows gain ranges when dropping one calendar date or one
unit at a time. A smaller duration error favours H3. The other tests
favour a higher rate. These are sensitivity ranges on shared records.

| Screen | Unit-days / dates / units | Observed | Control | Gain omitting one date | Gain omitting one unit |
|---|---|---:|---:|---:|---:|
| H1 equal names | 47 / 46 / 10 | .81855 | .66653 | +.14504 to +.15619 | +.13469 to +.17581 |
| H2 return | 26 / 25 / 9 | .88085 | .91160 | −.04436 to −.01923 | −.04436 to −.01128 |
| H3 duration difference, ms | 78 / 75 / 11 | 43.321 | 61.848 | +16.946 to +18.964 | +16.717 to +21.018 |
| H4 later shorter | 78 / 75 / 11 | .48393 | .50000 | −.02240 to −.00953 | −.02479 to +.00309 |

- **H1.** Keep sequences containing at least two names. Count matches
  across 1,929 adjacent pairs. Shuffle names independently within
  each code in each sequence without replacement. The 15.20-point
  gain clears five points. Unit A on 28 February 2010 scored .714
  against .750.
- **H2.** In those sequences, use only the 83 consecutive triples
  with both steps changing name. For each code pattern let Pij
  denote the shuffled probability of equal names at i and j, and
  T the probability all three match. The conditional probability of
  returning is (P13−T)/(1−P12−P23+T). For 48 triples the null fixes
  the outcome exactly. The gain falls short of five points. Unit D
  on 6 February 2010 scored .500 against .852.
- **H3.** In any sequence take each code-name group of at least
  four calls, retaining key order. Weight 243 groups by their
  2,853 adjacent pairs. Mean absolute differences in summed gaps
  fall 30.0% against the mean across all unordered pairs within
  each group, clearing 10%. Unit F on 5 May 2008 gave 108.52 vs
  94.63 ms.
- **H4.** Give each of 35,485 key-ordered pairs in those groups
  one vote and ties half. The rate misses .55. Unit N on 21 March
  2010 scored zero against .50.

## Attempts to remove the pattern

Restoring the four excluded entries gives H1 .81910 vs .66717,
H2 .88085 vs .91160, H3 43.332 vs 61.865 ms and H4 .48470.
Requiring mixed names for H3 and H4 too leaves 140 groups and gives
46.015 vs 66.902 ms and .49767. The same tests still fail.

Removing unresolved rows before defining neighbours leaves 1,017
rows in 69 sequences. H1 has 739 pairs on 21 dates in three units
and gives .83697 vs .73675. H2 shrinks to 32 triples on eight dates
in three units, 19 deterministic. It scores 1 vs .98536 with zero
gain under one omission. H3 and H4 retain 32 dates in six units and
give 37.013 vs 53.033 ms and .45960. Every comparison retains the
minimum coverage, although H2 has little room to improve. The minimum
date-omission gains are .08963 for H1 and 12.17 ms for H3.

An independent implementation enumerated possible names at each
pattern and used sorted durations to compute the all-pairs reference.
It matches all 20 summary rows to seven decimal places. The result
warns against random splits of neighbouring records. Repeated animals,
global naming rules and undocumented catalogue operations remain.

**Next test.** Recover original timestamps and repeat the same tests on independently ordered recordings, holding whole excerpts out of training.


## Amendment of 22 December 2026

The [review of the plan](https://github.com/DenisSergeevitch/whales2human/pull/815#pullrequestreview-6453494855) reached this analysis after the
original scores had been calculated. The initial plan and scores
above stand. The following rules were recorded locally before
running these additional exploratory comparisons.

For H2 use only sequences with at least three names. Show exactly
two names separately, since two changes force a return. Keep the
same conditional null, equal calendar weighting, five-point target,
six-date and two-unit minimum and omission checks. Redo the split
after restricting to plain IDs and after restoring duplicate rows.
Count any further deterministic triples even with three names.

### Additional results

In the original 83 triples, 42 came from sequences with exactly
two names on 20 dates in eight units. Both observed and expected
return equal one for all 42. Fourteen of the original 25 dates
had only these sequences. The original −3.08-point gain mixes
forced and potentially informative cases.

With at least three names, 31 of 41 triples return on 11 dates
across seven units. Six remain deterministic because of the code
pattern. The equal-date return rate is **.63485 vs .75198**.
The gain is −11.71 points against the required +5, ranging from
−15.84 to −6.43 points on omitting any date or any unit. Restoring
the four excluded rows leaves both parts of H2 unchanged.

| Date | Unit | Returns / triples | Conditional null |
|---|---|---:|---:|
| 2008-03-20 | D | 1 / 2 | .79176 |
| 2008-04-19 | R | 0 / 1 | .64557 |
| 2009-02-16 | U | 1 / 2 | .50000 |
| 2010-01-26 | V | 3 / 4 | .58140 |
| 2010-02-06 | D | 2 / 4 | .85161 |
| 2010-02-11 | U | 2 / 2 | 1 |
| 2010-02-12 | F | 2 / 2 | 1 |
| 2010-03-04 | F | 14 / 15 | .86520 |
| 2010-03-06 | T | 1 / 2 | .72443 |
| 2010-03-10 | T | 1 / 2 | .80749 |
| 2010-04-02 | N | 4 / 5 | .50437 |

**Plain-ID H2 with three or more names is not testable.** Only
15 triples remain. Two on 11 February 2010 are forced and the
other 13 are on 4 March 2010. The two-date score of 1 vs .94142
misses the six-date minimum, with zero gain when March is omitted.
The other 17 plain-ID triples come from exactly two-name sequences
and all return by construction.

Both calculations agree on the six additional rows to seven
decimal places. Labels and codes remain catalogue annotations.
The amendment changes the interpretation of the plain-ID repeat,
leaving H1, H3 and H4 untouched.

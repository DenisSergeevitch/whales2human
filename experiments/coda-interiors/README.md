# T-4101 · Testing the rhythm between two ends

Both forecasts failed in all three archives.
[Short account](../../theories/current/coda-interiors.md) · [plan](plan.md) ·
[follow-up](oracle.md) · [proofs](proof.md) ·
[#4101](https://github.com/DenisSergeevitch/whales2human/pull/4101)

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Repeat

Use the exact original versions in the [plan](plan.md#data-groups-and-exclusions),
with local paths P for Pacific, M for Mediterranean, D for
DominicaCodas. Run at the repository root with Python 3.12,
standard library only. Keep assertions enabled.

```sh
E=experiments/coda-interiors
B=tools/coda-pairs.csv
python -BI "$E/forecast.py" "$P" "$M" "$D" "$B"
python -BI "$E/oracle.py" "$P" "$M" "$D" "$B"
python -BI "$E/check.py" "$P" "$M" "$D" "$B"
python -BI "$E/overlap.py"
```

[forecast.py](forecast.py) verifies the four digests and computes
profiles of second differences. [check.py](check.py) reads the
original data afresh, uses nanoseconds, averages log-gap profiles,
interpolates and scores individual residuals against the archived
[forecast.txt](forecast.txt). Both programs resolve the public rules via
[screens.py](screens.py), reading the source ledger and the project
[encounter](../../tools/encounter-register.md) and [fault](../../tools/known-faults.md)
registers at replay. The check recomputes the Pacific coarse dates
using integer distances from the measurement grid. The original
local check also agreed using the published affected calendar. [Output](check.txt)
agrees on all primary losses and scored length, year, length-by-year
and sensitivity panels for the two length thresholds and the
possible-copy screen, within rounding at nine decimal places.
Codex wrote both programs. This is a separate implementation on
the same calls. The [exact examples](overlap.txt) and
[bound checks](oracle.txt) follow the [derivations](proof.md).

## Which calls count?

Use calendar years in order within an archive. Train only on earlier
years. No training or comparison crosses archives. A predicts rhythm
at a specified length while using only the two shorter lengths.
B predicts interval four after interval three, conditional on an
observed continuation, without knowing the final count. B may train
on all previous lengths. Each test has its own rivals and target.

| Archive | Original | After source screens | Complete at 3–9 gaps | A targets at 5–9 gaps | No A support | A scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pacific | 24,237 | 21,598 | 17,954 | 8,370 | 1,069 | 7,301 |
| Mediterranean | 5,291 | 4,849 | 4,439 | 620 | 44 | 576 |
| Dominica | 8,719 | 7,069 | 6,965 | 1,221 | 83 | 1,138 |

Pacific lost 37 rows with uncertain dates or year disagreements,
then 2,602 rows on the 21 dates affected by coarse timing
([#3399](../pacific-steps/README.md)). Mediterranean lost 412 records
outside the clean set, then 30 of the 33 known second copies
([#3340](../mediterranean-repeats/README.md)). Dominica lost 1,205
on the missing-mark date ([#2698](../../theories/current/ending-sound.md))
and a further 445 from [#3074](../../tools/coda-pairs.md) by
@lemonleks. The adjacent dates across the development and spent split
are grouped as one unit as a precaution ([#1744](../../theories/current/two-tags-one-lag.md)). No S19A
reannotations enter. The count of units can exceed the number of
biologically independent encounters.

## A. Can two distances predict an unseen length?

For each log gap x(j) with two neighbours, the contrast
x(j−1)−2x(j)+x(j+1) removes any affine log trend. E combines
contrasts from the two shorter lengths. Left and right keep a
single end fixed. Zero means no bend. R stretches the shorter
profile and X extrapolates the change between two stretched
profiles. Lower mean squared contrast error is better.

| Archive | Date units / years | E | Left | Right | Zero | R | X |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pacific | 182 / 18 | .17108 | .17215 | .16911 | .16617 | .16649 | .16736 |
| Mediterranean | 49 / 11 | .17610 | .10483 | .12754 | .09537 | .09621 | .10114 |
| Dominica | 67 / 9 | .18547 | .14838 | .20039 | .13984 | .14191 | .15140 |

The 1% improvement required against **every** rival failed. Equal
weights apply at successive levels, positions in a call, calls in
a date unit and length, date units in a year and length, years in
a length and the five lengths. No held-out length trained its own
forecast. E and R differ on every scored opportunity at 10⁻¹²
tolerance, with weighted RMS differences .08108, .31177 and .17073.
The exact mathematical overlap did not force the empirical comparison.

The next table shows the signed percentage reduction in error by E
against the lowest-error rival of each test. Negative values mean
E lost. Drop one target date unit from scoring or remove one year
from both fitting and scoring. Each deletion had support.

| Archive | Primary | Date deletion | Year deletion | At least 6 gaps | At least 7 | Copy screen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pacific | −2.95 | −3.56…−2.32 | −3.92…−2.17 | −2.82 | −2.24 | −3.06 |
| Mediterranean | −84.64 | −109.27…−73.33 | −120.09…−70.55 | −13.33 | −14.48 | −61.72 |
| Dominica | −32.63 | −39.05…−28.90 | −57.39…−20.25 | −27.57 | −24.29 | −31.68 |

Every potential cross-year match at equal length with all gaps
within 2 ms removes both rows in the last column. This excluded
270, 638 and 554 of the complete records, mostly at training
lengths. It removed three Pacific target scores and no scored calls
elsewhere. It can remove unrelated calls and miss real duplicates.
The original results stay primary. Length and year matter. In
the Mediterranean, E has .44083 versus zero's .08755 at five gaps,
yet at nine gaps E beats R by 4.77% on only 16 calls. The table
of all cells keeps the smaller groups visible.

## B. A fourth gap without a final count

| Archive | Prefix unusable or absent | No model | Issued | No fourth | Fourth unusable | Scored | Date units / years |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pacific | 2,985 | 1,829 | 16,784 | 2,875 | 9 | 13,900 | 188 / 18 |
| Mediterranean | 409 | 450 | 3,990 | 2,898 | 1 | 1,091 | 62 / 13 |
| Dominica | 95 | 412 | 6,562 | 548 | 5 | 6,009 | 79 / 9 |

Only the source screens are retrospective. At fixed catalogue inclusion,
truncating every eligible target after three gaps, then replacing its
continuation with 20 artificial values, left the set and values of
all 27,336 forecasts unchanged. No listed continuation supplies no
numeric target. It need not imply silence.

E predicts x₄ as 2x₃−x₂ plus an offset derived from earlier length
frequencies and contrasts. Historical uses observed contrasts for
every training example. Last repeats x₃. Prefix averages the first
three log gaps. Loss is squared error on log gap four with equal
date units in a year and equal years.

| Archive | E | Historical | Last | Prefix | E improvement over best after year deletion |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pacific | .24146 | .24218 | .17652 | .30665 | −44.49%…−26.58% |
| Mediterranean | .74884 | .74311 | .20569 | .49549 | −307.93%…−22.19% |
| Dominica | .10822 | .10861 | .02076 | .13127 | −583.92%…−351.41% |

The other offsets and every year are in [forecast.txt](forecast.txt).
The two largest Mediterranean annual sample sizes are 298 and 233.
The year 2016 has one graded call and E loss 6.60628. Equal year
weight makes such years influential. Even the most favourable year
deletion leaves E behind. These ranges describe sensitivity, with no
sampling probabilities attributed to years.

## How much could perfect information buy?

This question followed the failures above. Let b multiply the last
change x₃−x₂ before adding an offset to x₃. At b=1 choose the best
possible offset using the actual answers for each year or each
date. The annual and daily minima measure how far a method based
solely on changing a common offset could go.

| Archive | Last | Best annual offset | Best date offset | E loss above date minimum | Common b that could tie or win with date offsets |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pacific | .17652 | .22532 | .15616 | .08530 | [−1.278, 1.110] |
| Mediterranean | .20569 | .10534 | .06833 | .68051 | [−1.585, 2.033] |
| Dominica | .02076 | .07948 | .06152 | .04671 | [−.490, .346] |

The interval endpoints are rounded. At b=1 the annual optimum
still loses in the Pacific and Dominica. The daily optimum still
loses only in Dominica. All 25, 16 and 10 year exclusions preserve
these comparisons. Singletons get a perfect date fit, on 4, 10 and
0 dates respectively. These lower bounds use information from the
answers and cannot establish successful forward prediction.

Even allowing the slope to differ by date, the largest lower limit
on all slopes in Dominica compatible with a tie is about .34717832.
Requiring every slope to be at least .348 rules out a win there.
An adjustment depending on the individual prefix is outside the bound.
[proof.md](proof.md) derives the limit. The check using individual
residuals agrees with the quadratic calculation.

## Scope and credit

[Pacific S02](../../SOURCES.md#s02-pacific-codas) credits Taylor A.
Hersh and colleagues and the Pacific field and archive teams.
[Mediterranean S782M](../../SOURCES.md#s782m-mediterranean-dialects)
credits Hersh and colleagues and the Balearic and Hellenic survey
teams, CC BY-SA 4.0. [Dominica S01](../../SOURCES.md#s01-dominica-dialogues)
credits Sharma and colleagues with Project CETI and the Dominica
Sperm Whale Project. The ledger records the original terms and any
unclear dataset rights. No primary records are included.

These are reused, differently annotated catalogues. Unknown start
or end errors, omitted clicks, changes in population mix and uneven
sampling can all affect these scores. No caller assignment, playback,
recipient response or meaning is inferred.

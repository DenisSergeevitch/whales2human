# Can four opening cues beat endings from 25 different dates?

T-913 · [#913](https://github.com/DenisSergeevitch/whales2human/pull/913)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/456ea1b7590322f73af0431961db9e8de7c2f272)
· [Replay](../../experiments/README.md#four-endings-tests)
· [Independent check](../../experiments/pair_tests_check.py)

**Retire all four general transfer predictions.** With Pacific
training, borrowing the next two gaps together from similar
openings on 25 different dates beat three cues in Dominica.
The fourth beat borrowing there but lost in the Mediterranean.
Removing gaps below 10 ms and refitting preserved those four
losses. The alternative also has conspicuous failures of its own.

## What was known

Take [all four open tests](https://github.com/weals-theater/whales2human/blob/85b66c173d22f80e3f580ea12a6ff747d4638bca/experiments/next-signals/oceans/results.tsv)
from a panel of twelve. Another cue was tested in
[#898](https://github.com/DenisSergeevitch/whales2human/pull/898).
At click five we have four log gaps a,b,c,d. Assume the series
has seven marks. The log gaps e,f remain unknown.

- **Balance** asks if two early pairs of similar total duration
  predict a third pair near their geometric mean duration.
- **Interlace** asks if exactly one of c,d lying strictly between
  a and b predicts exactly one of e,f lying strictly between c and d.
- **Crest** predicts e minus its taller neighbor from the same
  comparison for b.
- **Bend** asks if diminishing changes in slope over a through d
  reduce the error of extrapolating the latest slope to f.

See the [fixed equations](../../experiments/pair-tests-plan.md).
The initial base uses a through d, log elapsed time and either
log duration of the second pair for balance or the absolute last
log change. Add the other two absolute changes and opening range
to both regressions. The stronger cue must improve on that base
and beat each of three alternatives in every supported transfer.

1. **Fixed** uses training median target or event frequency.
2. **All** holds the test opening fixed and substitutes every
   training e,f together. Take the median or event frequency
   after recomputing each outcome. This allows for effects of
   the opening built into the target itself.
3. **25 dates** repeats this on the 25 best matching training
   dates. Match a through d using squared distances in training
   SD units. Keep the best match per date. Break ties at either
   step by earlier source line. A large day can provide many
   candidates but only one ending.

## Every main comparison

D, P, M and G denote Dominica, Pacific, Mediterranean and
Galápagos. Errors are absolute except clipped Brier for interlace.
Lower is better. Weight series within day and days equally. The
first two columns after the direction preserve the initial fits.
All directions met the support rule.

| Question | Train → test | Initial | + cue | Strong | + cue | Fixed | All | 25 dates |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Balance | D → P | 0.324571 | 0.231171 | 0.253476 | 0.215473 | 0.300596 | 0.561634 | 0.343306 |
| Balance | D → M | 0.561567 | 0.230188 | 0.414278 | 0.271847 | 0.499722 | 0.440547 | 0.437389 |
| Balance | D → G | 0.498434 | 0.294501 | 0.402433 | 0.295307 | 0.474651 | 0.425571 | 0.450621 |
| Balance | P → D | 0.283224 | 0.221682 | 0.214012 | 0.213252 | 0.159941 | 0.919041 | 0.177727 |
| Balance | P → M | 0.186814 | 0.178228 | 0.176452 | 0.176583 | 0.551075 | 0.254080 | 0.181364 |
| Balance | P → G | 0.210422 | 0.189513 | 0.182420 | 0.181923 | 0.529295 | 0.497523 | 0.265937 |
| Interlace | D → P | 0.129577 | 0.127350 | 0.126097 | 0.125144 | 0.127806 | 0.139231 | 0.139337 |
| Interlace | D → M | 0.117731 | 0.115972 | 0.113686 | 0.114808 | 0.116696 | 0.119146 | 0.128867 |
| Interlace | D → G | 0.148568 | 0.148697 | 0.149271 | 0.147138 | 0.145722 | 0.158869 | 0.153215 |
| Interlace | P → D | 0.168973 | 0.167706 | 0.167146 | 0.166755 | 0.164795 | 0.194356 | 0.157516 |
| Interlace | P → M | 0.112493 | 0.113774 | 0.112701 | 0.113628 | 0.115057 | 0.117377 | 0.133471 |
| Interlace | P → G | 0.163426 | 0.162226 | 0.162612 | 0.159875 | 0.145803 | 0.160486 | 0.134735 |
| Crest | D → P | 0.202035 | 0.191685 | 0.188744 | 0.188768 | 0.198519 | 0.652629 | 0.308453 |
| Crest | D → M | 0.154480 | 0.171225 | 0.199110 | 0.198896 | 0.156447 | 0.459076 | 0.398664 |
| Crest | D → G | 0.274805 | 0.266456 | 0.295924 | 0.296043 | 0.251785 | 0.576616 | 0.459037 |
| Crest | P → D | 0.162877 | 0.153015 | 0.149982 | 0.151054 | 0.140497 | 0.166580 | 0.136350 |
| Crest | P → M | 0.211325 | 0.227758 | 0.219878 | 0.221343 | 0.174807 | 0.185927 | 0.161860 |
| Crest | P → G | 0.351876 | 0.348028 | 0.352692 | 0.346883 | 0.262095 | 0.368067 | 0.308625 |
| Bend | D → P | 0.232781 | 0.230983 | 0.239463 | 0.239497 | 0.337505 | 0.658094 | 0.400860 |
| Bend | D → M | 0.261433 | 0.263046 | 0.308365 | 0.289610 | 0.329612 | 0.554503 | 0.568366 |
| Bend | D → G | 0.353893 | 0.369895 | 0.412572 | 0.393171 | 0.872811 | 0.753538 | 0.633550 |
| Bend | P → D | 0.191990 | 0.191592 | 0.197037 | 0.197133 | 0.272875 | 0.864820 | 0.224479 |
| Bend | P → M | 0.278140 | 0.282719 | 0.299944 | 0.300390 | 0.360091 | 0.301121 | 0.212102 |
| Bend | P → G | 0.362405 | 0.363709 | 0.372886 | 0.368026 | 0.911183 | 0.617063 | 0.378082 |

Balance improved upon the stronger Pacific test base after Dominica
training (.253476 to .215473). The 25 dates gave .343306 there.
Even on the same test collection, the verdict can depend on training.
For example, both interlace fits missed the Galápagos constant.
Only the Pacific model lost to matched pairs there. The interlace
event occurred 177, 1,073, 54 and 19 times respectively in D,P,M,G.

## Where all four face counterexamples

For Pacific training, compare the three Dominica losses to borrowing
and the Mediterranean loss for bend. Each row gives matched minus
stronger cue loss. Negative favors borrowing. Ranges resample test
dates 9,999 times at fixed predictions. The final column repeats
the difference with the 10 ms exclusion and refits.

| Question | Test | Gain | Central 95% | Omit one date | Cue wins by date | Filtered |
|---|---|---:|---|---|---:|---:|
| Balance | D | -0.035525 | -0.046137 to -0.024250 | -0.038370 to -0.034131 | 12/63 | -0.034114 |
| Interlace | D | -0.009239 | -0.018188 to -0.000601 | -0.010780 to -0.007825 | 28/63 | -0.007159 |
| Crest | D | -0.014705 | -0.025412 to -0.003441 | -0.017187 to -0.012299 | 21/63 | -0.020531 |
| Bend | M | -0.088288 | -0.112031 to -0.064032 | -0.091898 to -0.084151 | 7/40 | -0.089226 |

These examples illustrate failures of the required conjunction.
The ranges do not adjust for selecting comparisons. Bend also
lost narrowly to the strong base in both original directions.
Both narrow differences reversed on filtering. Mediterranean
CSV line 5064 on 24 July 2019 has bend errors .744 and .266 for
the cue and borrowing. On Dominica line 6250 on 19 March 2015
interlace gave Brier 1.000 vs .0064. The replay prints the largest
loss to borrowing in each direction and can list every date.

## Who and what is represented

Require valid dates with at least two series of seven or more
marks and six positive finite gaps. No catalogue type is used.

| Collection | Source rows | Short or missing intervals | Invalid date | Singleton | Used | Dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Sharma et al. Dominica](../../SOURCES.md#s01-dominica-dialogues) | 8,719 | 7,749 | 0 | 9 | 961 | 63 |
| [Hersh et al. Pacific v2](../../SOURCES.md#s02-pacific-codas) | 24,237 | 17,704 | 36 | 12 | 6,485 | 206 |
| [Hersh et al. Mediterranean](../../SOURCES.md#s782m-mediterranean-dialects) | 5,291 | 4,821 | 0 | 6 | 464 | 40 |
| [Beguš Galápagos](../../SOURCES.md#s03-galapagos-codas) | 687 | 554 | 0 | 1 | 132 | 18 |

Read both Dominica date separators. No Galápagos date overlapped
the Pacific archive. With the 10 ms restriction the retained counts
were 954, 6,446, 464 and 132. The Mediterranean exclusion concerned
a singleton already absent from the main comparison.

A separate implementation reads by column position, fits on
unscaled data by QR, reconstructs targets from raw durations and
minimizes distance separately within each date. Both runs together
agreed on all 430,750 donor positions shared across the four
questions and all forecasts to within 1.3 × 10⁻¹². Two models on
the same external archive reuse its dates. These collections were
used before. Dates need not be independent encounters. No caller
or recipient was assigned, and no result predicts that a seventh
click occurs. A narrower region-specific claim needs fresh dates.

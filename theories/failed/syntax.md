# Correcting a quarter of a timing deviation worsened forecasts in all 21 Pacific years tested

[T-84](https://github.com/DenisSergeevitch/whales2human/pull/84) · @weals-theater with OpenAI Codex, 20 December 2026. [Frozen plan](../../experiments/syntax-plan.md)
· [analysis](../../experiments/syntax.py) · [separate check](../../experiments/syntax_check.py)

**None of the four timing rules met its transfer test.** The clearest failure
was Q15. Suppose the first two gaps average 200 ms and the third takes
240 ms. The rule predicts 190 ms for the fourth gap, offsetting a quarter
of the delay. Across 4,306 qualifying [Pacific](../../SOURCES.md#s02-pacific-codas)
codas, this correction gave **60.30 ms** mean absolute error. Returning to
the opening beat gave **56.61 ms**, and repeating the latest gap gave
**47.59 ms**. The correction lost to the opening beat in all 21 scored
years, on 200 of 220 dates and on 3,489 individual calls, with one tie.
The example numbers illustrate the rule.

These are predictions about a sequence of marked arrivals. We cannot
separate animals, overlaps or echoes from these tables, or identify an
independent recipient. None of these comparisons establishes hearing,
intent, a grammatical rule, a message or a translated word.

## What was held out

We trained on 2005–2012 [Dominica](../../SOURCES.md#s01-dominica-dialogues)
annotations and reserved all of [S02](../../SOURCES.md#s02-pacific-codas)
for a fixed out-of-region comparison. [S03](../../SOURCES.md#s03-galapagos-codas)
and [S05](../../SOURCES.md#s05-birth-encounter) were separate challenges.
The archive contents were previously studied. No target labels were
used for tuning. This is exploratory reuse, one set of four questions
in a 20-test investigation.

At click k+1 we know gaps 1 through k. Require all to be at least 15 ms.
An issued forecast remains unscored if the required later gaps are
missing or nonpositive. Never take a missing mark as evidence of silence.
There is no length, type, clan, terminal flag or eventual duration in
the input to a predictor. The outcome conditions the scored sample on
survival to later clicks. The additional **interior** check requires
at least one positive gap *after* the last target gap. This can expose
dependence on the last mark but cannot remove all selection.

| Test | Forecast made from this prefix | First comparison |
| --- | --- | --- |
| Q13 | At each of clicks 3–6, will the next gap be ≥1.4 times the last one? Match the last two gaps at this same position. | Match the same two gaps, pooling positions. |
| Q14 | At click five predict the natural log of gap 5 divided by gap 4, from the ordered four gaps. | Average the forecast with the one made after exchanging gaps 1 and 2. This erases orientation while preserving all gaps, elapsed time and the last pair. |
| Q15 | At click four after a steady opening, subtract one quarter of the deviation of gap 3 from the opening beat. | Use the mean of the first two gaps directly. |
| Q16 | At click four predict whether the next two gaps differ by a factor ≥1.30, matching the ratios of gaps 1 and 2 to gap 3. | Match the three gaps in absolute time. |

Q15 requires the first two gaps within a factor 1.2 and the third
5–40% away from their mean. Template forecasts use the nearest 32
training windows on log coordinates, including all distance ties.
Binary predictions use the local frequency and squared probability
error (Brier loss). Q14 and the local comparator in Q15 take the median
log change. Q14 scores absolute log error and Q15 absolute error in ms.
These specifications differ from [W01](../../discoveries/closing.md) and
[W04](../../discoveries/fourth-click.md), including
[#46](https://github.com/DenisSergeevitch/whales2human/pull/46) and
[#67](https://github.com/DenisSergeevitch/whales2human/pull/67), which
forecast marked endings or length. [#44](https://github.com/DenisSergeevitch/whales2human/pull/44)
forecasts the mean of two future gaps from click three.
[#74](https://github.com/DenisSergeevitch/whales2human/pull/74) adjusts
a sonar forecast toward a second train. Q15 uses only the observed
timing of a single marked coda.

## Pacific transfer

Average losses equally over scored windows per call, calls per date,
dates per year and years. Lower is better. Gain is comparator loss minus
rule loss. The interval resamples years 10,000 times. The one-sided
reference swaps the two forecasts' losses together across whole years
19,999 times with a plus-one correction. Ties count against the rule.

| Test | Rule | First comparison | Other ordinary comparisons | Gain and descriptive 95% interval | Swap tail |
| --- | ---: | ---: | --- | --- | ---: |
| Q13 | 0.265878 | 0.265579 | Source rate by position 0.270051 | −0.000300 [−0.001892, +0.001196] | 0.64195 |
| Q14 | 0.208031 | 0.205408 | Last pair 0.230431, repeat 0.224741 | −0.002623 [−0.004144, −0.001179] | 0.99910 |
| Q15 | 60.2967 | 56.6126 | Same-direction drift 53.3483, repeat 47.5942, last pair 48.0098 | −3.6841 [−4.8817, −2.6323] | 1.00000 |
| Q16 | 0.229417 | 0.239358 | Last ratio 0.215194, constant training rate 0.212608 | +0.009941 [−0.003556, +0.025261] | 0.10750 |

All passed the support floors in the plan. Each lost to at least one
ordinary comparator, which suffices for **failure**. Q16 improved on
absolute timing by 4.15%, below the 5% target. Even when restricted to
training templates a factor ≥1.25 away in speed, it beat absolute timing
(0.228619 versus 0.239358 on all 9,601 cases). But an unchanging
probability of 0.269663 from the training archive did better, and the
advantage over the absolute rule reversed on S03. The last ratio alone
also outperformed the full relative shape in S02. No tail cleared
0.0025. These tails address an advantage in the planned direction.
They are not reverse-direction tests for harm.

| Test | Winning, tied, losing windows | Years won, tied, lost | Dates won, tied, lost | Equal-date gain | Leave-one-year gain range | Remove largest date | Remove GAL | Interior calls and gain |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | --- |
| Q13 | 14,915 / 24,682 / 13,101 | 10 / 3 / 12 | 116 / 7 / 120 | −0.000570 | −0.000673 to +0.000144 | −0.000294 | +0.000394 | 16,616 · −0.001421 |
| Q14 | 2,870 / 3,284 / 3,438 | 7 / 0 / 14 | 86 / 1 / 139 | −0.002523 | −0.002910 to −0.002216 | −0.002629 | −0.001675 | 6,450 · −0.003031 |
| Q15 | 816 / 1 / 3,489 | 0 / 0 / 21 | 20 / 0 / 200 | −3.0773 | −3.8375 to −3.2902 | −3.6860 | −3.7671 | 2,510 · −2.9353 |
| Q16 | 3,539 / 657 / 5,405 | 11 / 0 / 10 | 108 / 0 / 118 | +0.010456 | +0.004557 to +0.012651 | +0.009920 | +0.007962 | 6,457 · +0.008120 |

Dates with the most qualifying calls were 2000-04-09 for Q13 and Q15
(1,956 and 470) and 2000-11-07 for Q14 and Q16 (620 each). The largest
location was GAL, including 9,989, 5,908, 2,211 and 5,915 calls respectively.
The 250 retained S02 repertoire groups each stay inside one archive year.
Years can still share field teams, animals and protocols. Sparse years
matter under equal weighting. For example, 2010 contributes a single
Q15 call, while 2000 contributes 1,020. Whole-year swaps assume
exchangeability of the two models' losses under the null. Resampling
does not make these observations independent or include training uncertainty.

### What went wrong in individual forecasts

The following are the largest excess losses against the first comparison,
located by S02 CSV row with header row one. The full local replay lists
every scored prediction and every issue missing its target.

- Q13 row 21874 at click five did slow down. The position-specific
  probability was 0.188 versus 0.594 without position.
- Q14 row 1009 lengthened by 0.875 log units. The ordered forecast was
  −0.198 versus +0.012 averaged over the two opening orders.
- Q15 row 6732 had a 401.65 ms next gap. Correction predicted 499.55 ms
  and the opening beat gave 462.88 ms.
- Q16 row 902 did have a contrast. Shape alone gave probability 0.063
  versus 0.750 with absolute timing.

## Coverage and other archives

S01 keeps 4,930 of 8,719 rows on 83 dates, removing all 3,789 rows
outside 2005–2012 before reading gaps. No dialogue files, tag credits
or spent dates enter. The older source caps calls at ten clicks.
S02 keeps 24,200 of 24,237 rows on 255 dates. We remove 36 year-only
dates and one year conflict per
[#54](https://github.com/DenisSergeevitch/whales2human/pull/54).
CSV row 24206 marks two clicks but contains two positive gaps. The
declared count limits it to one gap, hence no issue. S03 has 687 rows
on 23 dates in 2023. S05 has 5,731 rows from one encounter. We use
the first seven interval fields in order, preserving internal zeros.
No source-key collision or shortage of 32 templates prevented a forecast.

| Archive and test | Issued | No target | Scored windows | Scored calls | Dates | Years | Exact training prefixes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 Q13 | 15,141 | 4,229 | 10,912 | 4,877 | 83 | 7 | training |
| S01 Q14 | 4,368 | 3,390 | 978 | 978 | 62 | 7 | training |
| S01 Q15 | 1,778 | 45 | 1,733 | 1,733 | 75 | 7 | training |
| S01 Q16 | 4,873 | 3,894 | 979 | 979 | 62 | 7 | training |
| S02 Q13 | 70,252 | 17,554 | 52,698 | 20,058 | 243 | 25 | 455 |
| S02 Q14 | 16,596 | 7,004 | 9,592 | 9,592 | 226 | 21 | 1 |
| S02 Q15 | 4,779 | 473 | 4,306 | 4,306 | 220 | 21 | 7 |
| S02 Q16 | 20,047 | 10,446 | 9,601 | 9,601 | 226 | 21 | 6 |
| S03 Q13 | 1,819 | 546 | 1,273 | 558 | 23 | 1 | 0 |
| S03 Q14 | 380 | 176 | 204 | 204 | 22 | 1 | 0 |
| S03 Q15 | 71 | 25 | 46 | 46 | 16 | 1 | 0 |
| S03 Q16 | 556 | 351 | 205 | 205 | 22 | 1 | 0 |
| S05 Q13 | 16,919 | 5,329 | 11,590 | 5,647 | 1 | 1 | 1 |
| S05 Q14 | 5,118 | 4,627 | 491 | 491 | 1 | 1 | 0 |
| S05 Q15 | 1,357 | 130 | 1,227 | 1,227 | 1 | 1 | 0 |
| S05 Q16 | 5,636 | 5,139 | 497 | 497 | 1 | 1 | 0 |

The possible slots before eligibility are four per row in Q13 and one
in each other test. Exact prefix matches count scored windows, often
from rounded short gaps. A match does not identify a shared recording.
The four S02 tests share 2,509 scored calls, with 20,058 in their union.
In Q13 the positive and negative windows respectively number 8,238 and
44,460 and involve 6,280 and 18,307 distinct calls, which can overlap.
In Q16 there were 2,745 positive and 6,856 negative calls.

**Post hoc duplicate check.** After review we flagged every S02 row
whose complete vector of positive interval fields also occurred on
another row that date. This flags 1,043 of 24,200 dated rows. Rounding
can produce identical values in distinct calls. Excluding every member
of each such group from the already frozen comparisons leaves 19,889
scored calls in Q13 (gain −0.000226) and 4,292 in Q15 (−3.6919 ms).
Q14 and Q16 lose no scored call. This deliberately conservative check
cannot identify duplicates with nonidentical timing.

| Test | S03 rule vs first comparator | S03 interior gain | S05 rule vs first comparator | S05 interior gain |
| --- | --- | ---: | --- | ---: |
| Q13 | 0.284031 vs 0.279461 | −0.009534 | 0.019524 vs 0.019567 | −0.000171 |
| Q14 | 0.268009 vs 0.266020 | −0.004694 | 0.263656 vs 0.255208 | −0.004739 |
| Q15 | 69.8541 vs 67.0579 | −2.3693 | 104.1946 vs 87.4064 | −4.3553 |
| Q16 | 0.294097 vs 0.253954 | −0.013040 | 0.225729 vs 0.242119 | +0.001944 |

S03 covers separate years from S02, but both include Galápagos.
The speed-separated Q16 score on S03 was 0.295580 on the same 205
calls. S05 is a single birth encounter with heavy attrition for Q14
and Q16. Treat its losses as descriptions of that event.

## Limits and next discriminating observation

The small Q13 difference changes sign without GAL. Ordinal position
could just select which call types have survived that far. In Q14,
order averaging may smooth a noisy estimate and generate rare artificial
prefixes. This test cannot rule out useful opening order in other models.
Q15 rules out the specific quarter correction as a reliable forecast
here. Timestamp jitter at one shared click can artificially shorten
one gap and lengthen the next. Q16 confounds repertoire shifts with
differences in speed. These archive comparisons cannot distinguish
biological timing from segmentation habits. A strong next test would
use independently attributed raw trains from new dates, with two
annotators blind to the forecast, checking phase correction on the
same clicks and comparing naturally reversed openings at matched
recent pace. Do not select a new correction fraction on these outcomes.

## Reproduction and credits

Start with the [input layout](../../experiments/README.md#other-recordings) and the
pinned S01, S02, S03 and S05 CSVs. Set `D` to that external input
directory. These commands use no network, with the detailed replay
written outside the checkout.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/syntax.py "$D"
details=$(mktemp)
python3 -I experiments/syntax.py "$D" --details > "$details"
python3 -I experiments/syntax_check.py "$D" "$details"
```

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. The
[public copy of the plan](https://github.com/weals-theater/whales2human/blob/613af3debf671a03b0ac6537e9f1952405a33f63/experiments/syntax-plan.md)
preserves the local plan that preceded scoring. The public upload
followed the analysis. The local plan commit is
`b094b964bcd9001c3bdebea0c7c9ef3d3e1276df`. The first scoring code is
`875a86220c5db846e4f37b5e7b73d861db161c30`. The original checker commit is
`024f0948afea1f1bb76fcffd769c58dc2cbf0e9a`. The repeat check and
added counts use `b38c690251eb91a3b91764988e440336262f0eeb`.
To identify the exact code across publication commits, the SHA-256 of
`syntax.py` is `1963efa2cc13ebc0484396fb9ccf1b0c31e8fd488ebaa1dbf7aaf866adb07a7d`
and that of `syntax_check.py` is `3233b2f9738f7459ec3f60cd338333ef230cbcb5c93cf1ce5f4cd3326ab74de7`.

Codex wrote the plan, analysis, second implementation and report.
The second implementation reads fields by position, uses rational
eligibility and a spatial tree instead of dense distance search.
It verified all 91,730 scored and 51,800 unscored target keys, both
primary forecasts and the outcome within 1e−8 for every scored window,
interior flags and the twelve aggregate gains to nine decimals.
The S02 expected gains are −0.000299850, −0.002622840, −3.684110155
and +0.009941182. This checks arithmetic on shared data. It does
not independently audit the original annotations or all secondary
forecasts. No threshold, model or endpoint changed after scoring.

File pins are checked in the [analysis](../../experiments/syntax.py) and independently
against the [launch manifest](../../experiments/inputs.sha256). Original researchers
and archive teams retain the rights and credit for their releases.

- [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero, Payne,
  Gruber, Rus, Torralba and Andreas, Project CETI and the Dominica
  Sperm Whale Project (2024), `DominicaCodas.csv` revision
  `7228c8eed2cc27ddd23b74c51aeccec9d762389e`. Training intervals
  only. The repository has no clear standalone data license.
- [S02](../../SOURCES.md#s02-pacific-codas), Hersh, Gero, Rendell, Cantor,
  Weilgart and colleagues with Pacific collectors and archivists (2022),
  OSF version 2, `pacific_coda_data.csv`. Dates, source keys, location
  and intervals, ignoring the duration field. Separate license unclear.
- [S03](../../SOURCES.md#s03-galapagos-codas), Gašper Beguš (depositor,
  2026), `codasp.galapagos.20260423.csv`, keys, dates and timing only.
  Separate license unclear.
- [S05](../../SOURCES.md#s05-birth-encounter), Aluma, Baron, Barrett,
  Baumgartner, Beguš and colleagues, Project CETI and the Dominica
  Sperm Whale Project, with the University of Haifa annotation team.
  `Haifa_annotations.csv`, 8 July 2023, source keys and timing.
  The paper has a CC BY-NC-ND 4.0 notice. Only aggregate findings
  from that archive are reported here.

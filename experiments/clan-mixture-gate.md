# Does the T-203 misfit gate single out S03? · held-out S02 years

Owner: @aklto (agent run, recheck lane) · Branch `recheck-clan-mixture-gate` ·
Checks [T-203 / PR #203](https://github.com/DenisSergeevitch/whales2human/pull/203)
([finding](../discoveries/galapagos-clan-mixture.md)). Sources:
[S02](../SOURCES.md#s02-pacific-codas) Galápagos rows (1978–2014) and
[S03](../SOURCES.md#s03-galapagos-codas) (2023).

## Plan (committed before any held-out score was computed)

**Status: exploratory sensitivity analysis.** Every S02 Galápagos and S03 row
has already been scored by T-201, T-203, T-229 and many later studies. No new
recordings are used. This asks whether a published gate is calibrated, not
whether a new pattern holds.

**Claim under test.** T-203 fits non-negative weights over seven empirical S02
clan length distributions (coda length = clicks, bins 1..30) and calls S03
"insufficient" because the total-variation distance (TV) at the likelihood fit
is 0.141 > 0.10 (direct TV minimum 0.113). Its interval resamples only S03
dates and holds the seven clan distributions fixed.

**Strongest competing explanation.** Ordinary drift between recording years
(different groups present, field crews, annotation habits, sampling of codas)
already moves the length distribution of a Galápagos year away from a mixture
of the other years' clan distributions. If so, TV > 0.10 is what any unseen
Galápagos year gets, and the gate does not show that S03 is special.

**Test.** Treat each S02 Galápagos year as a pseudo-S03:

- Unit: recording year. Qualifying years have at least 687 Galápagos codas
  (S03's size): 1985, 1987, 1989, 1995, 1999, 2013, 2014 (counts read before
  this plan; no TV was computed). 1978, 1991 and 2000 are too small and stay
  only in the reference.
- Reference: clan length distributions rebuilt from the other S02 Galápagos
  years only (labelled rows, the seven T-203 clans). A clan with fewer than 30
  codas left is dropped from that fit and reported.
- Held-out sample: S03 holds about 30 codas per date over 23 dates. Draw 687
  codas from the held-out year, spread as evenly as possible over its dates
  (per-date cap, remainder filled at random), all rows of that year whatever
  their clan label. 200 draws per year, seed 203.
- Score: TV at the EM likelihood fit (primary) and the direct TV minimum by
  linear programming (secondary). Report the median and the fraction of draws
  above 0.10, per year.
- S03: the same code, against all S02 Galápagos years, reproduces 0.141 / 0.113
  first. If it does not reproduce within 0.002, stop and report the difference.

**Pre-declared verdict.**

- *Gate supported*: S03's TV exceeds every held-out year's median TV **and** at
  most 1 of the 7 years has median TV > 0.10.
- *Gate uncalibrated (T-203 qualified)*: at least 3 of 7 years have median
  TV > 0.10, **or** S03's TV is at or below the largest held-out median.
- Anything else: *partly calibrated*, reported as such.

The same verdict is computed for the direct TV minimum as a secondary.

**What it cannot exclude.** Era change between 2014 and 2023 and annotation
differences (S03 is automatic) remain possible causes of S03's misfit even if
the gate is uncalibrated; this check only says whether 0.10 separates S03 from
ordinary year-to-year variation. Years are not independent encounters: the
same social units recur across years. Holding out a year can remove most of a
clan's reference rows, which is harsher than S03's situation if that clan was
recorded mostly in one year; the script prints per-year clan coverage, and a
sensitivity keeps only clans with ≥30 rows in both reference and held-out year.

**Closest open PRs (searched for mixture, total variation, Galápagos, S03,
held-out year).** #201 (T-201, ready): S02 GAL 5,008/10,959 and S03 480/687
codas with ≤5 clicks; marginal summaries only, no mixture fit or gate
calibration. #1192 (T-1192): TV between short and long repertoires across 21
Pacific areas; different question (forecasting long types), no Galápagos gate.
No open PR recalibrates the T-203 gate. No merged LOG row rechecks T-203.

**Code.** Independent of the T-203 scripts (numpy/scipy, own parser, own EM and
LP). `python3 -I experiments/clan_mixture_gate.py --pacific <S02 csv>
--galapagos <S03 csv>`.

## Result

**Verdict printed by the frozen rule: gate uncalibrated, T-203 qualified.**
Do not read it at face value (post hoc, after independent review). The verdict
is decided by held-out 1999, and 865 of 1999's 879 rows are clan SI. Holding it
out leaves an SI reference of 38 rows, all from one 1987 recording date; S03
is fit against 903. A 38-row SI reference drawn from 1999 itself, with no
change between years at all, already gives a median TV of 0.126 (90.5% of
draws above 0.10). So 1999 cannot calibrate the gate. Without it, the frozen
thresholds read 1 of 6 years above 0.10 (2013, 0.107, marginal) and S03's
0.141 above every median, which the plan calls *gate supported* for the TV
arm. T-203's other arm, p < 0.01, fires in most draws of 6 of 7 held-out years
and does not separate S03; that bears on the weight of T-203's p = 0.0033, not
on its verdict, which rests on TV. S03's own TV moves with the reference
(0.110–0.144 against six of the seven reduced references) and falls to 0.085
only without 1999, when that one date's 38 codas stand for SI. See
[post hoc, after independent review](#post-hoc-after-independent-review).

*Replaced after independent review:* "One held-out S02 Galápagos year (1999)
fits the other years' clans worse than S03 does, and a second (2013) crosses
0.10 in most draws. TV > 0.10 does not by itself separate S03 from an ordinary
unseen Galápagos year. S03 is still the second-worst fit of eight samples."

*Read with the [post hoc review section](#post-hoc-after-review) below.* The
two years that cross 0.10 are the two whose held-out year holds most of one
clan's rows. S03 and 1999 cannot be told apart within S03's date uncertainty,
and in a gentler post hoc split S03 is above every S02 year. The supported
statement is narrower than the frozen verdict's wording.

Inputs: S02 SHA-256 `96bbf264…a84acf` (10,959 Galápagos rows, 10,653 in the
seven clans; 306 unlabelled rows enter held-out samples only), S03 SHA-256
`7836c5e6…c638d` (687 codas, 23 dates). Both match
[inputs.sha256](inputs.sha256).

**Reproduction.** My code gives S03 TV 0.14071 at the converged EM fit and a
direct TV minimum of 0.11334, with the same weights as T-203 (SH 0.283, PO
0.249, SI 0.212, RI 0.149, PALI 0.091, FP 0.016, REG 0). T-203's main script
prints 0.14076, probably because its EM stops at 1,000 iterations or a 1e-7
step (not verified); its own check gives 0.14071.

**Held-out years, primary (200 date-spread draws of 687 codas, seed 203).**

| Held-out year | rows | dates | median TV at EM fit | draws > 0.10 | median TV minimum | draws > 0.10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1985 | 1,871 | 22 | 0.06988 | 0.000 | 0.06794 | 0.000 |
| 1987 | 2,711 | 32 | 0.05176 | 0.000 | 0.04760 | 0.000 |
| 1989 | 1,232 | 13 | 0.09539 | 0.325 | 0.08755 | 0.130 |
| 1995 | 762 | 8 | 0.06629 | 0.000 | 0.05650 | 0.000 |
| **1999** | 879 | 11 | **0.14423** | 1.000 | **0.11805** | 1.000 |
| **2013** | 2,112 | 14 | **0.10663** | 0.715 | 0.09895 | 0.475 |
| 2014 | 928 | 17 | 0.08191 | 0.000 | 0.06483 | 0.000 |
| *S03 (2023)* | 687 | 23 | *0.14071* | | *0.11334* | |

- TV at EM fit: 2/7 years have median > 0.10; the largest median (1999, 0.14423)
  is above S03's 0.14071 → *gate uncalibrated*.
- Direct TV minimum: 1/7 years > 0.10, but 1999 (0.11805) is above S03's
  0.11334 → *gate uncalibrated*.
- No clan fell below 30 reference rows in any primary fit. (Post hoc, after
  independent review: SI kept only 38 in the 1999 fit, all from 1987, just
  above that floor; S03 is fit against 903 SI rows.)

**Separate recount** (stdlib csv parser, the merged T-203 EM and TV functions,
whole held-out years, no subsampling): 1985 0.04817, 1987 0.04518, 1989
0.07513, 1995 0.07481, **1999 0.14241**, **2013 0.13295**, 2014 0.07408; S03
0.14071. Same verdict: 2/7 above 0.10, 1999 above S03. (Post hoc, after
independent review: whole years are not the 687-coda date-spread draws, so
this recount reproduces no primary median; for 2013 it gives 0.133 against the
primary 0.107. The recount now also redraws the date-spread samples; see
below.)

**Pre-declared sensitivity (shared clans).** Keeping only clans with ≥30 rows
in both the reference and the held-out year gives 5/7 years above 0.10 (EM) and
4/7 (TV minimum); same verdict. This sensitivity turned out harsher than the
primary, not milder: it drops most clans (1999 keeps SI alone, with 38
reference rows), so it adds little.

**Post hoc check (added after the frozen verdict).** The primary split is
harsh where one year holds most of a clan: 865 of 903 SI rows are from 1999,
1,639 of 1,860 PALI rows from 2013. To see what ordinary date sampling alone
does, I held out a random half of a year's dates (200 splits), leaving the
other half of the same year in the reference, and compared S03 subsampled to
the same size against the full reference:

| Year | sample | median TV (half-year held out) | draws > 0.10 | S03 at same size, median TV |
| --- | ---: | ---: | ---: | ---: |
| 1985 | 687 | 0.07729 | 0.150 | 0.14071 |
| 1987 | 687 | 0.06046 | 0.020 | 0.14071 |
| 1989 | 562 | 0.09949 | 0.485 | 0.14285 |
| 1995 | 382 | 0.08793 | 0.375 | 0.14877 |
| 1999 | 388 | 0.11775 | 0.620 | 0.14528 |
| 2013 | 687 | 0.09889 | 0.485 | 0.14071 |
| 2014 | 430 | 0.08242 | 0.260 | 0.14830 |

Read with the frozen rule's thresholds (post hoc, after independent review),
this split gives *gate supported*: one median (1999, 0.118) is above 0.10, and
S03's TV (0.141, or 0.140–0.149 at the same sizes) is above every median. The
fractions of splits above 0.10 are not part of the frozen rule. This
comparison leaves out S03's own date uncertainty (see the S03 bootstrap below).

*Replaced after independent review:* "Even with the year's own clans in the
reference, half-years exceed 0.10 in 2–62% of splits, so 0.10 is not a safe cut
on these data." · "S03 fits the S02 clan mixture worse than a held-out half of
any S02 year does, but not worse than a whole held-out year whose clan is
rarely recorded in other years (1999)."

## Post hoc after review

A blind reviewer read the branch after the results commit. Everything in this
section was added afterwards. The output above is unchanged.

**Reference loss in the two crossing years.** The whole-year recount now prints
how many reference rows each clan keeps. In 1999, SI keeps 38 of 903 rows. In
2013, PALI keeps 221 of 1,860. S03 is fit against all 10,653 labelled rows.
Whether S03's groups belong to well-sampled clans is unknown because S03 has no
clan labels. (Corrected after independent review: 1987 and 1989 are no
counterexample. They keep 465 and 260 rows of the clan they lose, not 38, and
their primary medians are 0.052 and 0.095; 0.045 and 0.075 were whole-year
recount values.) *Replaced after independent review:* "Reference loss is not
enough by itself, though: 1987 (PO 465/1,865) and 1989 (FP 260/659) also lose
most of a clan and stay at 0.045 and 0.075."

**S03 uncertainty.** A date bootstrap of S03 (23 dates resampled with
replacement, 200 draws, seed 205) gives TV at EM fit median 0.14400, 95%
0.08059–0.21746. 50.5% of draws fall below held-out 1999's median and 17.5%
below 2013's. For the TV minimum, the median is 0.11911 (0.05964–0.18359), and
48.5% of draws fall below 1999. The frozen verdict therefore turns on a margin
(0.14423 vs 0.14071) that is a coin flip under S03's date uncertainty, in
either direction.

**Recount extended to the TV minimum.** The whole-year recount now also
computes the direct TV minimum, using T-203's own two-phase simplex instead of
the scipy solver in my scorer. Results: 1985 0.04777, 1987 0.03845, 1989 0.07171,
1995 0.06431, 1999 0.11067, **2013 0.12355**, 2014 0.05914; S03 0.11334. Same
verdict (2/7 above 0.10, and 2013 above S03). On whole years, the year above
S03 for the minimum is 2013, not 1999. The recount imports T-203's EM, TV and
simplex functions, so it is independent of my scorer but not of T-203's code.
It does not recount the date-spread draws, the shared-clan sensitivity or the
post hoc tables. (After independent review it also redraws the date-spread
samples; see below.)

**Shared-clan sensitivity is degenerate.** It leaves one to five clans per fit
(1999: SI alone, TV 0.282). Its 5/7 and 4/7 are not evidence of drift and
should not be read as support.

**The half-year split is lenient.** It keeps the other half of the same year,
often the same groups, in the reference. S03 never has that advantage. Sample
sizes also differ by year (382–687). This split bounds what pure date sampling
does, so it is not a fair stand-in for S03.

**Draws are not trials.** The 200 draws per year are overlapping subsamples of
the same rows. Their "> 0.10" fractions describe subsampling spread, not
independent outcomes. The 1/7 and 2/7 counts treat years as exchangeable,
although social units recur across years.

## Post hoc, after independent review

A second, independent reviewer read the branch before publication. Everything
in this section is post hoc, after independent review. The frozen plan, the
frozen scorer and its output above are unchanged. New checks are in
[clan_mixture_gate_posthoc.py](clan_mixture_gate_posthoc.py), with its output
saved in [clan-mixture-gate-posthoc-output.txt](clan-mixture-gate-posthoc-output.txt).
That script imports the frozen scorer, so its held-out draws are the same
draws (seed 203); it prints the same seven medians as a self-check.

**Why held-out 1999 cannot calibrate the gate.** 1999 is 98% clan SI (865 of
879 rows; the other 14 are unlabelled). Holding it out leaves 38 SI reference
rows, all from one 1987 date. The plan's 30-row floor (`MIN_CLAN = 30`) let that
distribution into the fit. A reference-size control draws the thin reference
from the held-out year itself, so nothing changes between years. The other
clans come from the other years, as in the primary fit (200 draws each):

| Control | Thin reference | Test sample | Median TV at EM fit | Draws > 0.10 |
| --- | --- | ---: | ---: | ---: |
| 1999 | SI = 38 random rows of 1999 | 687 of the other 841 | 0.12607 | 0.905 |
| 1999 | SI = 432 random rows of 1999 | 447 (the rest) | 0.07429 | 0.100 |
| 2013 | PALI = 221 random rows of 2013 | 687 | 0.05437 | 0.005 |
| 2013 | PALI = 819 random rows of 2013 | 687 | 0.04796 | 0.000 |
| S03 | SI thinned to 38 random rows | all 687 | 0.14415 | |

A 38-row SI reference alone, with no between-year change, puts a 98%-SI sample
above 0.10 in 90.5% of draws. Most of 1999's 0.144 is that, not drift. S03
barely moves when its own SI reference is thinned the same way (5–95%
0.103–0.145), because S03 puts about 0.21 of its weight on SI. 2013 is
different: its PALI reference is thinner (221 of 1,860 rows, all from 2014),
but a 221-row PALI reference from 2013 itself gives 0.054. So 2013's crossing
is not a reference-size effect; it comes from a difference between 2013's PALI
codas and 2014's. It is marginal: its median is 0.103–0.107 over five seeds (seed 203 and seeds 1–4) and 0.106 in
the recount's independent draws.

**The frozen thresholds without 1999.** With 1999 set aside as uninformative,
the frozen rule's thresholds read *gate supported*. For TV at the EM fit, 1 of
6 medians is above 0.10 (2013, 0.10663), and S03's 0.14071 is above every
median. For the TV minimum, 0 of 6 are above 0.10 (largest 2013, 0.09895),
against S03's 0.11334. 1989 sits just below the cut (0.095–0.096 over five
seeds). The margin over 2013 is small next to S03's own uncertainty: 17.5% of
S03's date-bootstrap draws fall below 2013's median (above). Dropping a year
was not in the plan.

**The half-year split under the frozen thresholds** also reads *gate
supported* (1 of 7 medians above 0.10; S03 above all). The earlier text drew
the opposite conclusion from per-split fractions that the rule does not use
(corrected above).

**T-203's second arm: p < 0.01.** T-203's frozen gate calls a sample
insufficient if TV > 0.10 **or** the parametric-bootstrap chi-square
p < 0.01. The plan here tested only the TV arm. The post hoc script computes
T-203's p on the same 200 draws per year. It uses T-203's chi-square (bins with
expected ≥ 1, the rest pooled), T-203's EM settings and 300 simulated samples
per draw, as in T-203's published run. The smallest possible p is therefore
1/301 = 0.0033.

| Held-out | median p | draws p < 0.01 | draws at 0.0033 | draws TV > 0.10 or p < 0.01 |
| --- | ---: | ---: | ---: | ---: |
| 1985 | 0.0033 | 0.820 | 0.645 | 0.820 |
| 1987 | 0.0831 | 0.100 | 0.035 | 0.100 |
| 1989 | 0.0033 | 1.000 | 0.990 | 1.000 |
| 1995 | 0.0100 | 0.615 | 0.245 | 0.615 |
| 1999 | 0.0033 | 1.000 | 1.000 | 1.000 |
| 2013 | 0.0033 | 0.925 | 0.740 | 0.925 |
| 2014 | 0.0033 | 0.970 | 0.660 | 0.970 |
| *S03* | *0.0033* (chi-square 67.73) | | | |

The third decimal of the "draws at 0.0033" column varies between runs of the
same script: a rerun gave 1985 0.640 and 2014 0.665, probably through
near-ties in the chi-square comparison. The other columns did not change, and
no claim depends on that column.

The p arm fires in most draws of 6 of 7 held-out years (5 of 6 without 1999;
1995 only just, with a median of 3/301 = 0.00997). So does T-203's whole gate.
S03's p = 0.0033 sits at the same floor as five of the seven medians, so it does not
single S03 out. The test treats codas as independent multinomial draws,
although codas within a date are correlated; that may be why it fires so often
at n = 687 (not tested here). T-203's own
[addendum](galapagos-clan-mixture-plan.md#addendum-after-scoring-no-gate-change)
says its verdict is determined by the TV gate alone. So this result lowers the
weight of T-203's reported p = 0.0033; it does not touch T-203's verdict.

**S03 against each held-out year's reduced reference.** This puts S03 in the
same position as each held-out year: same reference, same 30-row floor.

| Reference without | S03 TV at EM fit | S03 TV minimum | S03 p | Largest weights |
| --- | ---: | ---: | ---: | --- |
| 1985 | 0.11031 | 0.09941 | 0.0033 | RI 0.37, PO 0.31, SH 0.29 |
| 1987 | 0.11371 | 0.09696 | 0.0033 | PO 0.35, RI 0.33, SH 0.18 |
| 1989 | 0.12382 | 0.10590 | 0.0033 | SH 0.41, FP 0.32, RI 0.14 |
| 1995 | 0.14304 | 0.11931 | 0.0033 | SH 0.31, SI 0.30, PO 0.20 |
| **1999** | **0.08477** | **0.07131** | 0.0033 | SI 0.45, SH 0.35, PO 0.20 |
| 2013 | 0.14437 | 0.11475 | 0.0033 | SH 0.33, PO 0.29, RI 0.23 |
| 2014 | 0.12349 | 0.11149 | 0.0033 | SI 0.37, PO 0.23, PALI 0.23 |

S03's TV runs from 0.085 to 0.144 depending on which year leaves the
reference, so its fit moves with the reference in general. It drops to 0.110
without 1985, a year with no SI rows, and to 0.114 without 1987. Dropping 1999
is the only removal that takes it below 0.10. Its SI reference is then 1987's
38 rows, and all 38 come from a single recording date. S03's TV falls to
0.085 (the p arm still fires). That is not a reference-size effect: none
of 200 random 38-row SI references gets S03 to 0.085 (5–95% 0.103–0.145). S03
fits one 1987 date's SI codas much better than 1999's 865 codas from 10 dates.
Only 1987 and 1999 have SI rows, and the full reference pools both, so this
cannot tell whether that one date is unusual or SI varies between dates in
general. T-203's TV for S03 stays above 0.10 against every reduced reference
except the one where one date's 38 codas stand for clan SI.
*Replaced after independent review, second round:* "S03 fits 1987's few SI
codas much better than 1999's many. T-203's TV for S03 therefore rests on 1999
standing for clan SI."

The date count is not printed by the scripts (it was checked in the second
round of review). This stdlib line prints
`SI rows [('1987', 38), ('1999', 865)] dates [('1987', 1), ('1999', 10)]`:

```sh
python3 -I -c "import csv,sys,collections as C; r=[(x['year'],x['date']) for x in csv.DictReader(open(sys.argv[1],encoding='utf-8-sig')) if x['loc']=='GAL' and x['clan_name']=='SI']; print('SI rows', sorted(C.Counter(y for y,_ in r).items()), 'dates', sorted(C.Counter(y for y,_ in set(r)).items()))" "$D/S02/pacific_coda_data.csv"
```

**Dates are not matched.** S03 has 23 dates, about 30 codas each. The held-out
years have 8 (1995), 11 (1999), 13 (1989), 14 (2013), 17 (2014), 22 (1985) and
32 (1987) dates. In 1995 a draw takes 687 of 762 rows over 8 dates. This
check does not correct for that.

**Recount of the deciding statistic.** The separate recount
([clan_mixture_gate_check.py](clan_mixture_gate_check.py)) now also redraws
200 date-spread samples of 687 codas for every year. It uses its own stdlib
sampler and random stream (seed 1999), the merged T-203 EM and TV functions
and a stdlib csv parser, so its draws are independent of the scorer's.

- Medians: 1985 0.07096, 1987 0.05153, 1989 0.09705, 1995 0.06709,
  **1999 0.14360**, **2013 0.10584**, 2014 0.08152. The frozen rule on these
  medians gives 2/7 above 0.10 and 1999 above S03, so *gate uncalibrated*, as
  the scorer printed. Without 1999 it gives 1/6 above 0.10 and S03 above every
  median, so *gate supported*.
- Reference-size control: 1999 with 38 SI rows of 1999 gives a median of
  0.12419 (85% of draws above 0.10); 2013 with 221 PALI rows of 2013 gives
  0.05625; S03 with SI thinned to 38 rows gives 0.14403 (lowest of 200 draws
  0.09747).
- S03 against the reference without 1999: 0.08477, T-203's p 0.0033.
- T-203's p arm on the first 10 draws per year: median p < 0.01 in 6 of 7
  years (p < 0.01 in 9, 1, 10, 6, 10, 7 and 9 of 10 draws for 1985, 1987,
  1989, 1995, 1999, 2013 and 2014); S03 p 0.0033.

It recounts TV at the EM fit on the draws only. It does not recount the
TV-minimum medians on the draws (so neither the frozen secondary verdict nor
the post hoc "0/6 above 0.10 → gate supported" without 1999), the extra seeds,
the shared-clan sensitivity, the half-year split or the S03 date bootstrap.

**Related work (corrected).** [#1192](https://github.com/DenisSergeevitch/whales2human/pull/1192)
was open when the plan was written, as the plan says; it was merged
(49faa9b7b) eight minutes after the plan commit. It compares short and long
repertoires across 21 Pacific areas, a different question. *Replaced:*
"called open in the plan, was merged". Not cited before:
[#1151](https://github.com/DenisSergeevitch/whales2human/pull/1151) (merged,
726c1afb1) tests whether gap shapes recover known two-group mixtures in
Dominica S01 and Greek S782M codas. Equal shares beat the method there. It uses
no Galápagos data and no TV gate, so it does not reach this question.

## What this means (revised after independent review)

- **The frozen verdict, "gate uncalibrated", should not be read at face
  value.** It is decided by held-out 1999. A 38-row SI reference alone pushes
  a 1999-like sample above 0.10.
- **TV arm: weak support for T-203's cut.** On the six other held-out years,
  S03's 0.141 is above every median, and only 2013 (0.103–0.107) crosses 0.10.
  The frozen thresholds would read *gate supported*, and so does the post hoc
  half-year split. The margin over 2013 is small next to S03's date
  uncertainty, so S03 is not shown to be clearly worse than every held-out
  year.
- **p arm: not calibrated.** p < 0.01 in most draws of 6 of 7 held-out years.
  T-203's p = 0.0033 does not single S03 out. This lowers the weight of that
  reported p, not T-203's verdict, which its addendum bases on the TV gate
  alone.
- **T-203's S03 value depends on the reference.** Against the seven reduced
  references S03's TV runs 0.085–0.144 (0.110 without 1985, which has no SI
  rows). Only without 1999, when SI is 38 codas from a single 1987 date, does
  it fall below 0.10 so that the TV arm would not fire. T-203's verdict stays
  qualified for this reason, not because 0.10 fires on ordinary held-out years
  (apart from 1999, only 2013 crosses it, by under 0.01).
- **Rival not removed.** Year-to-year drift (which groups were recorded, and
  how), annotation method (S03 is automatic) and era change all remain
  possible. This check separates none of them.
- **Units.** Years are not independent encounters; the same social units recur
  across years, and codas within a date are correlated. Six informative
  held-out years are a small calibration set. Dates per year are not matched
  to S03's 23.
- No caller, recipient, hearing or meaning claim. No progress check changes.

*Replaced after independent review:* "Under the frozen rule, 'TV > 0.10, so
the clan mix is insufficient' also fires on two held-out S02 years from the
same population, so a fixed 0.10 cut is not calibrated." · "S03 cannot be
distinguished from held-out 1999 within its own date uncertainty. It is worse
than the other five held-out years, and worse than every half-year in the post
hoc split." · "Fair
statement: S03 fits the seven S02 clans about as badly as the worst held-out
S02 year, and worse than typical held-out years." · "the ranking of S03 (2nd of
8) is descriptive." These read 1999 at face value and ignored 2013's
uncertainty (the whole-year TV minimum puts 2013 above S03).

*Replaced after independent review, second round:* "T-203's S03 value depends
on which year stands for SI. With 1999's rows out of the reference, S03's TV
is 0.085 and the TV arm would not fire. T-203 stays qualified for this reason
and because of the p arm". It counted the p arm against the verdict, and it
left out that 1987's 38 SI codas are one date's and that S03's TV moves with
other references too.

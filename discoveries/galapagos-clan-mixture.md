# Galápagos clan-mixture test · Clan composition does not fully explain S03

**Track T-203** · owner @Serouce · [PR #203](https://github.com/DenisSergeevitch/whales2human/pull/203)
Builds on and **qualifies** [T-201 / PR #201](https://github.com/DenisSergeevitch/whales2human/pull/201)
(Galápagos cross-era envelope check). Sources: [S02](../SOURCES.md#s02-pacific-codas)
GAL clans (1978–2014) and [S03](../SOURCES.md#s03-galapagos-codas) (2023).

## One sentence

At the seven-clan likelihood fit, the total-variation distance from S03 is
**0.141**. Minimizing TV directly gives **0.113**, still above 0.10. These
numbers describe mixtures of the seven fixed empirical S02 clan distributions.
They do not cover every possible population mixture.

## Why this matters

#201 checked that S03's median length, ≥9 fraction and opening pace each fall within
the seven-clan range. That is necessary but weak — a point can lie in a range without
the whole distribution being a plausible mixture. This page fits the full
distribution and tests goodness-of-fit.

## What was done

Build empirical PMFs over nClicks bins 1..30 for each S02 clan and for S03 (length =
positive-ICI count + 1, trailing zeros stripped). Fit maximum-likelihood non-negative
clan weights via **EM** for a multinomial mixture (stdlib only). Measure total
variation TV = ½Σ\|P_mix − P_S03\| and Pearson chi-square (bins with expected ≥1, tail
pooled). Parametric bootstrap (simulate from the fitted mixture, refit) gives a
goodness-of-fit p; a date bootstrap gives TV uncertainty. A second fit
minimizes TV directly by linear programming. The committed scripts do not
print a random-restart check. Caller-association only; no
identity; **no recipient, hearing or meaning claimed**. Reanalysis, not
replication.

## Results

### Best-fit clan mixture

| Clan | Weight |
| --- | ---: |
| SH | 0.284 |
| PO | 0.249 |
| SI | 0.209 |
| RI | 0.149 |
| PALI | 0.090 |
| FP | 0.018 |
| REG | 0.000 |

**TV at the likelihood fit = 0.14076**, chi-square = 67.73 (15 bins). Best single
clan (SH) TV = 0.210; pooled S02 GAL TV = 0.246. The likelihood mixture improves
on any single clan. The independent implementation agrees to ~1e-4
(TV 0.14071, chi-square 67.68). Minimizing TV directly on the same seven
empirical distributions gives **0.11334**, still above 0.10. That second
number is a sensitivity, not the likelihood fit.

### Frozen verdict: clan mix insufficient

The frozen gate calls TV > 0.10 (or parametric p < 0.01) **insufficient**. TV at
the likelihood fit is 0.141. The parametric-bootstrap chi-square p = **0.0033**
(300 draws) treats calls as independent multinomial draws. The date-bootstrap TV
95% interval is **[0.083, 0.217]** (300 refits); that resampling keeps the S02
clan distributions fixed and resamples only S03 dates. These limits belong with
the interval and the p-value. The comparison concerns these seven fixed empirical
distributions, not every possible population mixture.

### Where the misfit lives

S03 has a flat 4–5-click peak (0.259 each) with 3 = 0.178; the S02 clans have sharper
single peaks (SH/SI at 3, PALI/RI at 4, REG/PO at 5, FP at 6). No mixture of these
reproduces S03's flat 4–5 peak and thin 3-click shoulder simultaneously.

## What this changes, and what it does not

- **Qualifies #201.** Three marginal ranges are not a full-distribution fit. At
  the likelihood fit, TV is 0.141; a direct TV minimum is 0.113. Both sit above
  0.10 for mixtures of these seven empirical distributions.
- **Does not identify the cause.** The misfit is consistent with (a) Beguš automated
  annotation splitting/merging codas differently from Hersh ([T03](../theories/current/endings.md)),
  (b) a Galápagos repertoire/clan not represented among the seven S02 clans, or
  (c) genuine era change. A descriptive mixture test cannot separate these.
- **No meaning claim.** Caller-association structure only; no recipient, word or
  translation. S03 is one collection of 687 codas.

## Gate calibration on held-out S02 years (recheck, [#1594](https://github.com/DenisSergeevitch/whales2human/pull/1594))

An [independent recheck](../experiments/clan-mixture-gate.md) by @aklto treated
each S02 Galápagos year with ≥687 codas as a pseudo-S03 and refit the clan
distributions without it. Held-out 1999 scored a median TV of 0.144 (above
S03's 0.141) and 2013 scored 0.107, so its frozen rule printed **gate
uncalibrated**. That verdict should not be read at face value (post hoc, after
independent review). 1999 is 98% clan SI, so holding it out leaves an SI
reference of 38 rows, and a 38-row SI reference drawn from 1999 itself already
gives 0.126 with no change between years. Without 1999, 1 of 6 years is above
0.10 (2013, marginal) and S03 is above every median, which the frozen
thresholds call *gate supported* for the TV arm; the margin over 2013 is small
next to S03's date uncertainty. One finding qualifies this page's verdict, and
one qualifies the weight of its p-value:

- **S03's TV depends on the reference.** Across the seven reduced references
  it runs 0.085–0.144; it is 0.110 without 1985, a year with no SI rows. Only
  the reference without 1999 takes it below 0.10 (0.085). SI is then 38 codas
  from 1987, all recorded on a single date. Random 38-row SI references keep
  S03 at 0.103–0.145 (5–95%), so the drop is specific to that date's codas,
  not to the reference size. Only 1987 and 1999 have SI rows.
- **The p < 0.01 arm does not single out S03.** It fires in most 687-coda
  draws of 6 of the 7 held-out years, and S03's p = 0.0033 is the bootstrap
  floor that five of their medians also reach. This lowers the weight of the
  reported p = 0.0033, not the verdict, which the
  [addendum](../experiments/galapagos-clan-mixture-plan.md#addendum-after-scoring-no-gate-change)
  says is determined by the TV gate alone.

Exploratory; same recordings. Years are not independent encounters, and
dates per year are not matched to S03's 23.

*Replaced after independent review, second round:* "Two findings qualify this
page more directly" (the p arm was listed as a reason the verdict is
qualified) and "S03's TV depends on which year stands for SI. … the drop is
specific to 1987's SI codas."

*Replaced after independent review:* "Under its frozen rule the 0.10 gate is
uncalibrated: it also fires on unseen Galápagos years. … Within S03's own
date-bootstrap interval (0.081–0.217), S03 cannot be told apart from held-out
1999. It is worse than the other five held-out years. A fair reading: S03 fits
about as badly as the worst held-out S02 year."

## Strongest remaining rivals

Annotation convention is the leading rival: S03 is automatically annotated and its
length distribution could reflect boundary rules rather than repertoire. Clan
labelling of S03 would resolve the clan-mix question directly. The chi-square is
sensitive to bin pooling and the large S02 sample sizes; TV is the primary, scale-free
measure.

## Reproduce

Inputs outside the checkout; standard library only; SHA-256 checked. See
[experiments/README.md](../experiments/README.md#galapagos-clan-mixture).

```sh
python3 -I experiments/galapagos_clan_mixture.py --pacific "$D/S02/pacific_coda_data.csv" \
    --galapagos "$D/S03/codasp.galapagos.20260423.csv" \
    --csv experiments/galapagos-clan-mixture.csv --pboot 300 --dboot 300 --seed 202
python3 -I experiments/galapagos_clan_mixture_check.py --pacific "$D/S02/pacific_coda_data.csv" \
    --galapagos "$D/S03/codasp.galapagos.20260423.csv"
```

The first prints the weights, `TV distance = 0.14076` at the likelihood fit,
chi-square ≈ 67.73, parametric-bootstrap p = 0.0033, date-bootstrap TV 95% CI
[0.083, 0.217] and `PRIMARY verdict: clan mix insufficient`. The p-value treats
calls as independent; the date interval keeps S02 fixed. The second (separate EM,
non-degenerate start) prints TV 0.14071 (agrees to ~1e-4) and asserts the clan
sizes. The first command also prints `Direct TV minimum = 0.11334`.

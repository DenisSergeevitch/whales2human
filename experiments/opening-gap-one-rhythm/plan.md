# Plan: does the opening gap foretell the rest of a coda inside one rhythm?

2027-01-02 · `@lebedevilya` with an AI agent · written before any score of this question was computed · this text is never edited afterwards. Rules settled while coding go below as dated notes committed before the score.

**Exploratory.** The recordings have been used many times.

## Question

[T-5076](../../theories/current/first-gap-duration-predictability.md): the first gap of a coda goes with the rest of its duration. [#5492](../watkins-opening-gap-test/README.md) found it on old Caribbean recordings of the Watkins archive. A table that mixes fast and slow rhythms would give the same, because the first gap could tell which rhythm it is. Does the relation remain inside one rhythm?

## Data

`IDcallR_SpermWhaleCodas.csv` v2 of [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) (Hersh, Gero, Rendell and Whitehead; recordings of the Watkins Marine Mammal Sound Database, Woods Hole Oceanographic Institution), SHA-256 `9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4`.

## Which codas, and their rhythm

This is the rule of [T-1762](../session-rhythm-trough/plan.md) (@SeiOkami, [#2435](https://github.com/DenisSergeevitch/whales2human/pull/2435)) for this table, written out. Read the file as UTF-8 (drop a byte-order mark), rows in file order. Gaps are exact decimals.

1. `recloc` is `CAR` after stripping spaces. `grpvar`, stripped, is all digits and not zero.
2. `date` is month/day/year. Its year is at most 1995 and equals `year`.
3. `nclicks`, stripped, is the text `5`.
4. `ICI1` to `ICI4` are finite numbers, each strictly above 0.015 s. No other column decides anything.
5. Near copies: in file order, within a date and across groups, drop a row if each of its four gaps differs by less than 0.002 s from the same gap of one earlier kept row of that date.
6. Keep (date, `grpvar`) strata with at least 20 kept codas.
7. Rhythm: z = ln((g1 + g2) / (g3 + g4)). **Left** band is −0.12 ≤ z < 0.12, **middle** 0.20 ≤ z < 0.44, **right** 0.52 ≤ z < 0.76. Anything else is **outside**.

**Intake gate.** There must be 1,269 codas in 13 strata on 13 dates, with 229 left, 26 middle, 604 right and 410 outside, as published. Otherwise stop and score nothing.

Each date holds one stratum, so the **session** and the unit of uncertainty are the recording date. Whales and encounters are not resolved.

## The band rule uses the gaps of the target

x = ln g1. y = ln(g2 + g3 + g4). The band is fixed by (g1 + g2) / (g3 + g4), so it uses **both x and y**. Inside a band, for a given g2, g3 and g4 the first gap can only lie in the interval from e^lo·(g3 + g4) − g2 to e^hi·(g3 + g4) − g2, which moves with the rest of the coda. So a band can create a relation where there was none, and it can also hide one. A bar taken from unselected codas, or a plain shuffle, would not be a fair comparison.

## Measure, as in #5492, inside each band

- **Held-date R²** against the training mean. Hold out one date. From the codas of this band on the other dates take the mean x and mean y, and one slope b = Σxy / Σx², with x and y centred within each date, over dates with at least two such codas. Forecast for a held-out coda: mean y (baseline), and mean y + b·(x − mean x). R² = 1 − (summed squared error with the slope) / (summed squared error of the mean), over all held-out codas of the band.
- **r**: x and y centred within (date, band) over cells of two or more; r = Σxy / √(Σx² · Σy²).

## Comparison that carries the same selection

The null says: within a date the first gap has no relation to the other three gaps, **except** that the coda had to fall in this band. Given the first gaps and the remaining triples (g2, g3, g4) of one (date, band) cell, every pairing of them in which all codas stay in the band is then equally likely. We draw such pairings: the other three gaps are shuffled among codas of the same date and band, the band rule is applied again, and a pairing that leaves the band is not made. Counts and both sets of values stay exactly as observed.

- One **sweep**: in every cell, pair the codas at random (one is left over in an odd cell). For each pair, with probability 1/2 offer to swap their triples. Swap only if both new codas are still in the band.
- Exact Monte Carlo test of Besag and Clifford (1989), parallel form: run 50 sweeps from the observed pairing to a state Z. From Z run N = 1,999 independent chains of 50 sweeps. p = (1 + number of chains with R² at least the observed R² − 10⁻¹²) / 2,000. This is valid even if the chains mix slowly; slow mixing only costs power.
- Generator: numpy `default_rng(20270102)` for the left band and `default_rng(20270103)` for the right.
- Reported: median and 95th percentile of R² and r in the null, observed minus median, the share of offered swaps made. The test is repeated with 200 sweeps as a sensitivity.

## Who gets a verdict

A band qualifies with at least **8 dates** holding two or more of its codas with differing first gaps, and at least **100 codas** in those cells. The 300 codas of #5492 were for a pooled sample and would drop the left band; the made-up worlds below decide whether a band can be judged. We knew the pooled band counts when choosing 100. The middle band (26 codas) cannot qualify. "Outside" is not a rhythm and gets no verdict. If no band qualifies, stop.

## Verdict, fixed now

For each qualifying band:

- **Holds inside the rhythm:** p ≤ 0.05 and R² ≥ 0.0493. 0.0493 is the lowest held-date R² of the 12 published T-5076 cohorts, the bar of #5492.
- **Only tells the rhythm:** p > 0.05, and in the made-up worlds of this band the "holds" rule fired in at least 80% of worlds with a planted relation of the smaller size (r ≈ 0.33).
- **Cannot tell:** anything else, including p ≤ 0.05 with R² below 0.0493. Also if the "holds" rule fires in more than 10% of made-up worlds with no relation.

The answer is "holds inside a rhythm" or "only tells the rhythm" when **all** qualifying bands say so. Otherwise it is given band by band. Two bands are tested at 0.05 each without correction.

The claim would fail here if inside the bands the first gap did no better than the selection alone, on a test that could have seen it.

## Made-up worlds

Read only the number of codas per (date, band), no gaps. Gap k of a made-up coda is μk · exp(D + T + ek): D is a date tempo, normal with SD 0.10, drawn per date; T is a coda tempo with SD s; ek are independent with SD 0.10. μ = (0.2, 0.2, 0.2, 0.2) for the left band and (0.2, 0.2, 0.1055, 0.1055) for the right. Draw codas until each lands in the band, until every cell is full. s = 0, 0.055 and 0.11 give a correlation before selection of about 0, 0.33 (the bar of #5492) and 0.65 (T-5076 as published). 100 worlds per band and s, 50 sweeps, N = 199, seed 5076. Reported: share of worlds that "hold", median observed R² and median null R².

## Beside the verdicts, deciding nothing

- Per date: codas, r (three codas or more), median r of the null, held-date R².
- 95% intervals from 2,000 resamples of dates (`random.Random(20270104)`, restarted per band; linear percentiles): for R², from the held-out error sums of each date; for R² minus the null, with the null errors of each date averaged over the chains; for r, from the sums of each date.
- The whole test again without the date with most codas of the band (earliest on a tie). If a verdict changes, the result page says so in its first paragraph.
- **Band alone.** On all 1,269 codas, held-date R² against one training mean for: the band mean (outside is a fourth group); the mean plus first gap (slope centred within dates); the band mean plus first gap (one slope, centred within (date, band)). And the gain of the first gap over the band mean. The band uses all four gaps, so this describes where the pooled gain sits. It is not a forecast.

## What was seen before

- [#5492](../watkins-opening-gap-test/README.md): on 1,542 codas of 4 to 10 clicks, r = +0.808 and held-date R² = 0.633. Five-click codas are most of them.
- [T-1762](../session-rhythm-trough/README.md): the band counts above, and that 11 of 13 dates have fewer codas in the middle than in either side.
- T-5076 itself: centred within (date, coda type) on 11 typed cohorts of other catalogues, pooled r = +0.59. No comparison there carried the selection of a type.
- No first-gap statistic had been computed inside a band, or on the five-click Watkins codas alone, when this was written.

## Strongest rival explanations

- **One speed per coda.** It raises the first gap and the rest together, inside a rhythm too. "Holds" would not exclude it; it is what T-5076 describes.
- **A band is not one rhythm.** It fixes one ratio. How g1 and g2 share the first half is free, and several coda types may sit in one band.
- **Marking.** A misplaced second click moves the first gap and the rest in opposite directions.
- Nothing here concerns listeners, meaning or cause.

## Run

`score.py` (numpy) scores, `worlds` mode runs the made-up worlds. `check.py` (standard library) is written from this text, imports nothing from the scorer and compares the main numbers.

## Dated notes, before any score on real codas

**2027-01-02, after the made-up worlds, before scoring.** [worlds.json](worlds.json) holds them. Both bands that can qualify by the published counts see a planted relation of the smaller size in at least 98% of worlds, and "hold" with none in at most 3%. With no relation the band rule alone made a median r of 0.10 in the left band. Two details the text left open, copied from #5492: a held-out date is skipped if the other dates have fewer than two codas of the band or no date with differing first gaps; a singleton cell counts for the training means and for the held-out error, not for the slope or r.

**2027-01-02, post hoc: written after the score and after a review.** The floor of R² ≥ 0.0493 did no work. Selection alone already gave a median R² of 0.158 (left) and 0.462 (right), so each verdict rested on p ≤ 0.05 alone, with no minimum excess over selection. The verdicts are left as the plan gives them. The split by duration in [post_hoc.py](post_hoc.py) was also added afterwards.

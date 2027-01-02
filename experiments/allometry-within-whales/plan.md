# Plan: does the T-5002 compression hold inside single whales and inside rhythm groups?

2027-01-02 · `@lebedevilya` with an AI agent · exploratory · written before any duration-against-click-count slope was computed for a single whale or for a rhythm group. Never edited afterwards. Rules settled later go in dated notes below, before the score. Anything added after the score is called post hoc.

## Question

[T-5002](../../theories/current/coda-duration-allometry.md) ([plan](../coda-duration-allometry/plan.md), [#5002](https://github.com/DenisSergeevitch/whales2human/pull/5002)) found that within one date the duration of a coda grows less than in proportion to its number of gaps: slope α of ln(duration) on ln(clicks − 1) about 0.506 over 12 clan groups. Its page says a mix of call types or of whales may cause this. We ask:

- **A.** Does α stay below 1 inside single named whales?
- **B.** Does α stay below 1 inside regular codas, a rhythm family that spans 4 to 10 clicks?

## What is already known, and what is new

- [T-1298](../../theories/current/longer-faster.md) fitted ln(mean gap) on ln(clicks − 1) within dates in ten clan groups. Its slope is α − 1. It says callers are unknown and that length and tempo vary between coda forms. It did not look inside whales or rhythm families. It found the Pacific Regular clan flat (α about 1.05).
- [T-1489](../../theories/current/longer-faster-caribbean.md) did the same on three Caribbean islands, without callers.
- [T-5492](../watkins-opening-gap-test/README.md) found α 0.357 on Watkins rows of 1981 to 1995, with p 0.226 against 1.
- A search of this repository and of open pull request titles found no slope inside one whale or inside a rhythm family.

## What was seen before this plan

The recordings and the cohort slopes of T-5002 and T-1298 were seen. So every reading here is **exploratory**. The flat Regular clan is a strong hint for question B. While writing this plan we counted codas per named whale, date and click count. No duration, gap mean or slope of a whale or a rhythm family was computed.

## Inputs

| Source | File | SHA-256 |
| --- | --- | --- |
| [S01](../../SOURCES.md#s01-dominica-dialogues) | `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| [S02](../../SOURCES.md#s02-pacific-codas) | `pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` |
| [pair list](../../tools/coda-pairs.md) | `tools/coda-pairs.csv` | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |

A different checksum stops the run. Question A uses S01 only, the one file with named whales. The named Mediterranean, Galapagos and focal-tag sources are not used.

## Which codas count (the T-5002 rules, copied)

Read as UTF-8 with an optional byte-order mark. The header is line 1. Take rows in file order.

- **Both sources:** click count `n` a whole number from 4 to 10. `ICI1` to `ICI(n−1)` each a finite number of at least 0.015 s. Any later ICI column empty or zero. Duration = sum of those n−1 gaps. The file's duration column (`Duration` or `duration`) must be a positive number within 0.005 s of that sum.
- **S01:** leave out the lines that `coda_pairs.second("DominicaCodas")` names (second views of one coda). Keep `Clan` EC1 or EC2. Leave out `CodaType` that is empty, `na`, `#n/a`, `noise` or ends in `-noise` (any case). `Date` is day, month, year with `/` or `-`; turn it into one ISO form. Of rows with the same date, clan, n and gaps rounded to 6 decimals, keep the first.
- **S02:** keep `clan_name` in FP, PALI, PO, REG, RI, SH, SI. `date` must be a full ISO date. `grpvar` and `coda_type` whole numbers, `coda_number` non-empty. Of rows with the same date, clan, n and gaps rounded to 6 decimals, keep the first.

**Gate:** these rules must give T-5002's cohorts before anything else is scored: S01 EC1 6,749 and EC2 849 codas, and in S02 FP 2,182, PALI 1,946, PO 1,973, REG 8,037, RI 1,484, SH 2,449, SI 735. Their within-date slopes must match T-5002's page to 4 decimals. Otherwise stop.

## Who is a named whale (S01)

- `IDN` is unknown when it is `0`, `9999`, empty, or not all digits (so `6070/6068`, `5981/5978` and `59871?` are unknown).
- One coda can stand in several rows. Join the kept row with every line that `coda_pairs.other("DominicaCodas")` links to it, directly or through another line. If those rows hold exactly one distinct known `IDN`, the coda is that whale's. If they hold two or more, or none, it is nobody's.
- The same `IDN` on several dates is one whale.
- [Known fault](../tag-off/late-codas.md): 24 codas of 16 April 2014 carry IDN 5720 from after its tag came off. That whale has one usable date and cannot enter the combined number. Its row is marked.

## Rhythm families

**Regular:** max gap / min gap of the coda at most 1.5 (tolerance 1e-9). The cutoff is the one of [T-3513](../../theories/failed/cross-ocean-coda-final-lengthening.md), which used it on the mean gaps of a date and click-count cell; here it is applied to each coda. It does not look at the unit of time, so it cannot by itself prefer fast or slow codas. **Other:** all remaining codas, still a mix, no verdict.

Secondary, S01 only, by the annotators' labels: family **R** is `CodaType` matching digits, `R`, optional digits; family **i** is digits then `i`; family **D** is digits, `D`, optional digits. S02's type codes are numbers with no documented rhythm, so they are not used.

## The slope and its variance

Each coda has x = ln(n − 1) and y = ln(duration). A **cell** is one group and date: (whale, date) for A, (clan, date) for B. Subtract cell means. Per cell w = Σx̃², s = Σx̃ỹ. Cells with w > 0 are **effective**. Group slope α = Σs / Σw over effective cells. With u = s − αw and G effective dates, variance v = G/(G−1) · Σu² / (Σw)².

## Who enters the combined number

A group (a whale for A, a clan within the Regular family for B) enters if, over its effective cells, it has at least **3 dates**, at least **30 codas**, and at least **10 codas off the commonest click count** (per cell: codas minus the count of its most frequent n, summed). All other groups are shown with their counts and, where w > 0, their slope. The counting above says seven whales qualify for A: 5151, 5560, 5722, 5727, 5979, 6035, 6058.

## Combining and uncertainty

- **Primary:** random-effects mean of the group slopes. τ² by DerSimonian and Laird from the weights 1/v. Then weights 1/(v + τ²), mean θ. Hartung-Knapp: q = Σw*(α − θ)²/(K−1), standard error √(max(1, q)/Σw*), interval θ ± t(0.975, K−1) · se. The floor of 1 keeps the interval from being narrower than the plain one.
- **Second:** one slope Σs/Σw over all effective cells of the entering groups, with a bootstrap of calendar dates (cells of one date stay together, whatever their group). Dates sorted ascending, G of them; `numpy.random.default_rng(20270102).integers(0, G, size=(10000, G))`; percentiles 2.5 and 97.5, linear. A fresh generator for each interval.
- Also reported: leave-one-group-out of the primary, and the plain mean of the group slopes with a t interval (K−1).

## Verdict rule, for A and for B separately

1. **Holds:** both the primary and the second interval end below 1, and every leave-one-group-out mean is below 1.
2. **Explained by the mix:** both intervals start above 0.8, and rule 1 is not met. (Less than 0.2 below proportional, against 0.49 below in T-5002.)
3. **Cannot tell:** anything else.

If it holds and both intervals start above 0.8, the page says it is small. Fewer than 3 entering groups gives cannot tell.

## Comparisons, descriptive, no verdict

- For A: the slope of the same codas with cells by (date, clan) and the whale ignored. It shows what fixing the caller changes.
- The T-5002 cohort slopes of the clans.
- The Other family, the R, i and D families, and regular codas inside the qualifying whales, each as a pooled slope with the date bootstrap.

## What can this detect? (run before the score)

Made-up durations on the real table of group, date and click count of the entering groups: ln(duration) = (α + a + b) · ln(n − 1) + e. a ~ N(0, τg²) per group, b ~ N(0, τd²) per cell, e ~ N(0, σ²) per coda. σ is the standard deviation of ln(duration) inside cells of one group, date and click count, pooled (degrees of freedom: codas minus cells). It is the only number taken from the real durations and it says nothing about the slope. α in {1, 0.9, 0.8, 0.5, 0}, τg in {0, 0.2}, τd in {0, 0.3}, 1,000 worlds each, the full verdict rule in each. Saved as `power.csv`.

## Strongest rival explanation, and what would fail

A whale also makes several coda types. Inside one whale a slow 5-click `1+1+3` beside quick long codas gives α below 1 with no rule that long codas are squeezed. So **A can only rule out a mix between whales**. B is the test against a mix of types. Regular is itself a wide family. Missed clicks push α down ([T-1554](../../theories/current/missed-click-slope.md)). The claim "compression holds inside whales" fails if A is not **Holds**; "it is not only a mix of rhythm families" fails if B is not **Holds**. Nothing here concerns meaning or listeners. Dates of one unit are not independent, and the whales of one date may share its mix.

## Run

Python 3.11 or later with numpy. `score.py` writes `results.json` and `power.csv`. `check.py` is written from this text, does not import it, and compares the counts, slopes, intervals and verdicts.

## Dated notes

- **2027-01-02, before the score.** Settled while coding, without any slope. (1) A later ICI cell or duration that is not a number leaves the row out. (2) In the made-up worlds every scenario restarts the generator with seed 20270102, and the noise of a cell is drawn as its sum, Σx̃e ~ N(0, σ²w), which is the same distribution. σ counts all cells of the entering groups, also those with one click count. (3) The Other, R, i and D comparisons use cells by (clan, date); regular codas inside whales use (whale, date). A comparison with fewer than 3 effective dates is left out. (4) [power.csv](power.csv) was made before the score: with the real counts, a true α of 0.5 gives **Holds** in 88 to 100% of worlds for A and over 99% for B. A true α of 1 gives a false **Holds** in at most 2.5%.
- **2027-01-02, post hoc, after the score.** Added after review, no verdict: (1) the seven whales without the `1+1+3` type, and median durations by kind of coda ([post_hoc.py](post_hoc.py), [post_hoc.json](post_hoc.json)). (2) The planned simulation gave the groups a spread (SD) of at most 0.2. The observed one is about 1.06 for whales and 0.41 for clans. [power_post_hoc.csv](power_post_hoc.csv) repeats it with those values. With 1.06, a true α of 0.5 gives **Holds** in only 15 to 17% of worlds, so the 88 to 100% of the note above does not apply to these whales.

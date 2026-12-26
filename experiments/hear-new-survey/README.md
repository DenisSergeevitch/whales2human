# The 2005–2012 Dominica coda types cover three quarters of a 2019–2020 survey by another team (re-check of Hear · held: broken on this collection)

Owner @aklto, with Claude Code (Opus 5.5) · 26 December 2026 · [Plan](plan.md),
committed before any template was applied to a test coda · scorer
[hear_new_survey.py](../hear_new_survey.py) ([output](result.txt)) ·
separately written recount [hear_new_survey_check.py](../hear_new_survey_check.py)
([output](check.txt)) · post hoc diagnostics
[hear_new_survey_posthoc.py](../hear_new_survey_posthoc.py) ([output](posthoc.txt))

**Result: broken on this collection, by the planned rule.** Rhythm-and-tempo
templates for 22 coda types were frozen on 4,590 Dominica catalogue codas of
2005–2012 ([S01](../../SOURCES.md#s01-dominica-dialogues)). Each type accepts a
coda inside the distance that holds 95% of its own training codas. Of the
6,181 codas that Vachon et al. logged on their 2019–2020 Eastern Caribbean
sailing surveys ([S28V](../../SOURCES.md#s28v-caribbean-repertoires)), the
authors' own surveys rather than the Dominica Sperm Whale Project, 7–15 years
later, **0.7588** fall inside a
template (date bootstrap 0.6998–0.8131, 57 dates). The plan needed 0.80 with a
lower bound of 0.75 (P1): **P1 fails**. Random rhythms of the same length and
duration fall inside only 0.0218, so the covered codas are clearly typed (P2,
difference 0.7370, lower bound 0.6760, passes). Each year reaches 0.70 (2019
0.7710, 2020 0.7484; P3 passes). The planned verdict is **BROKEN**. The
recount, written by the same agent from the plan with its own code and random
stream, prints the same coverage, years, P1–P3 and verdict; its surrogate share
(0.0221) and bounds (0.6996, difference 0.6751) differ slightly because of its
own random draws. It recomputes only the primary row, the years and unit 12,
not the sensitivities or the post hoc numbers.

**Same table, older years (post hoc after review).** The DSWP codas of
2005–2012 as listed in the same S28V table (3–10 clicks) are covered at
0.8947 (0.8630–0.9220); the same codas in S01, NOISE rows included, at 0.9028.
So the S28V table itself costs about one point. Its 2019–2020 rows of 3–10
clicks reach 0.7702, **0.1244 lower within one table**.

What this affects: the **HEAR · held** row of the progress table. The merged
re-check [hear-catalogue](../hear-catalogue/README.md) (#1948) found the
catalogue held on the same programme's later tags (2014–2016). On an
independent survey of the same population it describes three codas in four.
That is a limit on "held" (it held within one recording programme; on another
survey it fell short of the planned bar); it does not withdraw the pass from
#1948. The progress bar is not
changed here; the maintainer decides whether the HEAR note needs this limit.

## Numbers

| Rows | Codas | Dates | Covered | 95% date interval | Random rhythm |
| --- | ---: | ---: | ---: | --- | ---: |
| S28V 2019–2020, all (primary) | 6,181 | 57 | **0.7588** | 0.6998–0.8131 | 0.0218 |
| 2019 | 2,830 | 28 | 0.7710 | 0.7026–0.8374 | 0.0276 |
| 2020 | 3,351 | 29 | 0.7484 | 0.6565–0.8246 | 0.0170 |
| Encounter bootstrap (same unit, dates ≤ 3 days chained) | 6,181 | 52 groups | 0.7588 | 0.7005–0.8110 | 0.0218 |
| Two exact later copies dropped | 6,179 | 57 | 0.7590 | 0.7001–0.8131 | 0.0217 |
| 3–10 clicks only (counts with a template) | 6,089 | 57 | 0.7702 | 0.7084–0.8278 | 0.0221 |
| Unit 12 (EC3 days) | 598 | 6 | 0.8629 | 0.8313–0.9229 | 0.0014 |
| All other units | 5,583 | 51 | 0.7476 | 0.6835–0.8053 | 0.0240 |

Near-regular random gaps (Dirichlet α = 5, secondary, not scored) fall inside
0.1006. Of the 6,181 codas, 92 have 11 or 12 clicks and no template (counted as
not covered, as planned) and 3 have a missing or non-positive gap. 21 of 57
dates are below 0.80; the lowest are three dates of unit 16 (0.0909, 0.3478,
0.3837) and one of unit 5 (0.4382). The full per-date table is in
[result.txt](result.txt).

## Checks made before reading the score

- **Units of the two tables.** In S01 the `Duration` column equals the sum of
  the gaps on every training row. In S28V 2019–2020 `TotalDur` differs from the
  sum by more than 1 ms on 6 rows (largest 286 s, an entry error); the program
  uses the sum of the gaps, as the plan says.
- **Rows listed twice.** Two exact later copies (same date, click count, every
  gap within 0.1 ms). Dropping them changes nothing (table).
- **Joins.** No clock join. The only join is the unit label to the clan read
  from Figure S3 (secondary S2).
- **Independence from earlier data.** No 2019–2020 row is in S01, S19A, S04 or
  S05 (all end by 2018). These rows were used before by T-329, T-28, T-358,
  T-1026, T-2603 and T-2657 for other outcomes; none applied a type template.

## Secondary readouts (planned, no verdict rests on them)

- **S1 New clan.** Predicted: lower coverage on the unit-12 (EC3) days.
  **Wrong:** 0.8629 there against 0.7476 elsewhere (unit 12 has only 6
  dates). On these days the shortfall is not explained by the clan that the
  older catalogue never recorded.
- **S2 Clan identity coda.** On all 34 date × unit groups with at least ten
  codas assigned to 1+1+3 or 5R3, the majority of the two matches the clan of
  Figure S3 (34 of 34). Vachon et al. clustered these same codas into clans,
  so this is consistency, not an independent test.
- **S3 Sanity.** Training rows: 0.9510 (≈ 0.95 by construction). S28V rows of
  2005–2012 with ≤ 10 clicks (the same DSWP codas as S01, but without the
  NOISE rows removed): 0.8947.

## Why the codas fall outside (post hoc, written after the verdict)

These diagnostics were written after the primary verdict and do not change it.

- **Reference level for an unlabelled table.** The 0.80 bar was set for a
  table with no labels, so it also scores codas the catalogue calls noise. The
  same frozen library covers 0.9028 of all S01 rows of 2005–2012 including the
  340 NOISE rows (those alone 0.2529), and **0.8799** of all S01 rows of
  2014–2016 (interval 0.8432–0.9252). The 2019–2020 survey (0.7588, interval
  0.6998–0.8131) lies below that later-DSWP reference, and the intervals do not
  overlap. The same-table control above (0.8947 for 2005–2012 rows in S28V)
  says the same: under this rule DSWP codas clear the bar, the 2019–2020 codas
  do not.
- **About half the misses are duration only.** With rhythm alone (gaps over
  duration) the same radius rule covers 0.8732 of the 2019–2020 codas; with
  tempo alone (log duration) 0.8515; with both 0.7588. Of the 1,396 uncovered
  codas that have a template click count, 721 sit inside a rhythm-only region,
  so their rhythm is catalogued and their duration is not. Nearest types of the
  uncovered codas: 2+3 (340 codas, median 1.22 times the template duration),
  5R3 (244, 0.84 times), 1+1+3 (151, 0.78 times), and much slower versions of
  4R1 (131, 2.89 times), 5R1 (111, 1.98 times) and 6i (104, 2.43 times).
- **By unit.** Coverage is lowest for units 16 (0.3561), 21 (0.4848),
  5 (0.5465), 22 (0.5595), 1 (0.5610), J (0.5909) and A (0.6024), and above
  0.90 for X, N, 10-11, 18, L, 12-Y and A-J-N-Z. Post hoc after review:
  without unit 16 coverage is 0.7874 (0.7431–0.8281, 54 dates), still below
  0.80; leaving out one unit at a time gives 0.7476 to 0.7874 (34 units).
  ([posthoc2.txt](posthoc2.txt))

## Strongest rival and what this cannot separate

- **Wide radii** (any coda of the right length fits): ruled out by P2, random
  rhythms fit 2.2%.
- **Annotation convention, not whales.** The 2019–2020 recordings come from
  the authors' own surveys; the table does not say who marked the clicks or
  with what equipment, so a change of convention is possible but not shown.
  The same-table control rules out the table's processing (one point), not
  the marking. A systematic difference in which click is
  marked first or last, or in merging slow codas, would shift duration and
  leave rhythm, which is what D2 shows. Whale tempo drift over 7–15 years
  (proposed in [T-1421](../../theories/current/tempo-decades.md)) does the same.
  This table cannot separate them; audio of the 2019–2020 surveys could.
- **Unit composition.** Units recorded only in 2019–2020 may use types the
  2005–2012 catalogue did not sample. S1 argues against a whole new clan being
  the cause, but not against unit-specific variants.

## Limits

- **Timeline.** The plan was committed (`dcc2f5a78`) before the scorer was
  written or run. The scorer was committed together with its results, so the
  history shows only that the plan came first. The plan's "4,590 rows" and
  "22 types" were taken from #1948, which uses the same training rows; the
  test click counts (including 21 twelve-click rows) were printed while
  choosing the question. No template had been applied to a test coda.
- **P2 is a weak null.** Dirichlet(1) gaps are far from real rhythms (0.0218);
  near-regular gaps (α = 5) reach 0.1006. P2 only rules out radii so wide that
  any coda fits; it does not test rhythm against tempo. That reading rests on
  the post hoc libraries D2 and D3.
- **11 and 12 clicks and bad rows.** 92 codas with no template length and 3
  with a non-positive gap count as not covered (1.5%); the 3–10 click row
  (0.7702) shows their effect.
- Same population (Eastern Caribbean), different team and years: this is a
  held check on new recordings, not a transfer.
- Units of the bootstrap are dates (57) or chained unit encounters (52); codas
  within a day are not independent and are not treated as such.
- The plan says the survey was "13–15 years later"; from the last training
  year (2012) to 2019 is 7 years, so 7–15 is correct. No rule depends on it.
- The 0.80 threshold and the 95% radius are choices of this plan; the post hoc
  reference shows where DSWP data of other years fall under the same choices.

## Related work

- Merged #1948 [hear-catalogue](../hear-catalogue/README.md): same training
  rows (4,590 codas, 22 types), test on S19A 2014–2016 labels; held, qualified.
- Open #3286 (@aklto): Hear · transferred on later Mediterranean codas with
  Hersh et al. labels. Different population, label-based accuracy.
- Open #3262 (@aklto): Hear · transferred on held-out Pacific encounters,
  uninformative. Different population, label-based.
- Open #99 (@AlexVolkov31), #1944 and #1932 (@SeiOkami): forecasts or label
  audits inside S01; no new collection.
- Earlier uses of the S28V 2019–2020 rows: T-329, T-28, T-358, T-1026, T-2603,
  T-2657 (other outcomes). Found after review, also merged and using S28V:
  [T-3049](../../theories/current/dive-call-islands.md) (#3049, a 1+1+3 form
  searched across S28V tables), [T-2733](../../theories/current/quick-slow-recordings.md)
  (#2733, S01 types joined call by call to S28V recordings, so only rows
  shared with S01) and [T-2617](../../theories/failed/day-style.md) (#2617,
  day styles of call endings). None measures how much of the 2019–2020 table
  the catalogue covers.

## Commands

Set `D` to the data folder.

```sh
python3 -I experiments/hear_new_survey.py --dominica $D/S01/DominicaCodas.csv --s28v $D/S28V/rsos211737_si_002.xlsx --out experiments/hear-new-survey/result.txt
python3 -I experiments/hear_new_survey_check.py --dominica $D/S01/DominicaCodas.csv --s28v $D/S28V/rsos211737_si_002.xlsx --out experiments/hear-new-survey/check.txt
python3 -I experiments/hear_new_survey_posthoc.py --dominica $D/S01/DominicaCodas.csv --s28v $D/S28V/rsos211737_si_002.xlsx --out experiments/hear-new-survey/posthoc.txt
```

Post hoc after review:

```sh
python3 -I experiments/hear_new_survey_posthoc2.py --dominica $D/S01/DominicaCodas.csv --s28v $D/S28V/rsos211737_si_002.xlsx --out experiments/hear-new-survey/posthoc2.txt
```

Expect `VERDICT BROKEN` with coverage 0.7588, the recount line
`P1 False P2 True P3 True -> BROKEN` and the post hoc reference 0.8799.

Credit: Vachon, Hersh, Rendell, Gero and Whitehead (2022) and the 2019–2020
Eastern Caribbean survey teams for S28V; the Dominica Sperm Whale Project,
Gero and colleagues for the S01 catalogue (via Sharma et al. / Project CETI).

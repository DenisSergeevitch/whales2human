# Dominica coda types of 2005–2012 cover 76% of 6,181 Caribbean codas of 2019–2020, short of a planned 80% (re-check of Hear · held; on the 5,485 rows of #1386, 80% against its 81%)

Owner @aklto, with Claude Code (Opus 5.5) · 26 December 2026, revised the same
day after three reviews by separate agents (the last two revisions with
Opus 5.6) · [Plan](plan.md) · scorer
[hear_new_survey.py](../hear_new_survey.py) ([output](result.txt)) · separately
written recount [hear_new_survey_check.py](../hear_new_survey_check.py)
([output](check.txt)) · post hoc
[1](../hear_new_survey_posthoc.py) ([output](posthoc.txt)),
[2](../hear_new_survey_posthoc2.py) ([output](posthoc2.txt)),
[3](../hear_new_survey_posthoc3.py) ([output](posthoc3.txt))

**This was asked before.** Merged [T-1386](../../theories/failed/coda-1386.md)
([#1386](https://github.com/DenisSergeevitch/whales2human/pull/1386),
@weals-theater, 22 December) froze coda shapes on the same 2005–2012 Dominica
catalogue and put the 2019–2020 codas of 5 to 10 clicks, on the same 57 dates,
through a 95th-percentile gate. It kept 4,441 of 5,485, **81%**. On those same
rows the gate of this page keeps 4,372, **80%**. The plan of this page missed
that study. This page is a re-check of used rows with a different gate and more
rows.

**Result: BROKEN by the planned rule. Gate and rows both matter.** Templates for
22 coda types were frozen on 4,590 codas of 2005–2012
([S01](../../SOURCES.md#s01-dominica-dialogues)). Each accepts a coda inside
the distance that holds 95% of its own training codas, in rhythm and in tempo.
Of the 6,181 codas dated 2019–2020 in
[S28V](../../SOURCES.md#s28v-caribbean-repertoires), **0.7588** fall inside a
template (date bootstrap 0.6998–0.8131, 57 dates). The plan needed 0.80 with a
lower bound of 0.75 (P1), so **P1 fails**. P2 passes (random rhythms 0.0218,
difference 0.7370, lower bound 0.6760), and so does P3 (2019 0.7710, 2020
0.7484).

**What this means for HEAR · held.** The [plan](plan.md) said that a break would
call for a qualification of that row: types held on the same programme's later
tags, not on an independent survey. I dropped that step after the result, for
two reasons. 12% of the codas are in
[files named after the Dominica project](#whose-recordings-are-these), so the
survey is not shown to be independent. And the project's own rows of 2018 miss
the lower bound too. The break itself stands. I propose no change to the
progress table. Whether the row needs a differently worded qualification is for
the maintainers. [hear-catalogue](../hear-catalogue/README.md) (#1948: held,
qualified; 0.9128 on codas with a library label, 0.8991 on all) is not
withdrawn, and nothing here shows that another team's recordings caused the
shortfall. Its cause is open.

## Two gates on the same rows

| | T-1386 (#1386) | This study |
| --- | --- | --- |
| Main question | Do frozen directions of variation beat one gap? The gate was a side check | Do at least 80% of codas fall inside the gate? |
| Frozen on S01 2005–2012 | 16 shapes with ≥ 10 codas on ≥ 2 dates, 5–10 clicks | 22 types with ≥ 20 codas, 3–10 clicks |
| Compared on | Gaps over duration | Gaps over duration, and log duration, scaled by the spread within types |
| Accepted if | Within the 95th percentile of its *nearest* shape | Within the 95th percentile of *any* type of its click count |
| Rows of 2019–2020 | 5,485: only 5–10 clicks, 3 bad rows and 13 near copies removed | All 6,181. No template or a bad gap counts as not covered |
| Inside, on its own rows | 4,441 (0.8097, 0.7547–0.8605) | 4,690 (**0.7588**, 0.6998–0.8131) |
| Inside, on the 5,485 rows of T-1386 | 4,441 (**0.8097**) | 4,372 (**0.7971**, 0.7330–0.8515) |
| Inside, on all 6,181 rows of this plan | 4,441 (0.7185) | 4,690 (0.7588) |

T-1386 prints the counts. The shares and intervals are ours
([posthoc3.txt](posthoc3.txt), part A). On the shared rows the two gates agree
on 4,790 codas (87%).

**Held against P1 of this plan (0.80, lower bound 0.75), post hoc:**

- On its own 5,485 rows the T-1386 gate passes, 0.8097 with a lower bound of
  0.7547.
- On all 6,181 rows, with codas it has no shape for as not covered, **it fails
  too**: 0.7185. With the 13 near copies it drops scored as well, 0.7206
  (0.6606–0.7774).
- The same rule extended to 3 and 4 clicks (23 shapes) passes on all 6,181 rows:
  0.8088 (0.7606–0.8530).
- This study's gate on rhythm alone covers 0.8862 of the 5,485 and 0.8732 of the
  6,181.

**The radius decides too (post hoc).** The plan fixed the 95th percentile. With
the same rule on all 6,181 codas:

| Radius | Covered | Lower bound | P1 |
| --- | ---: | ---: | --- |
| 90th | 0.6861 | 0.6270 | fails |
| **95th (planned)** | **0.7588** | **0.6998** | **fails** |
| 96th | 0.7780 | 0.7185 | fails |
| 97th | 0.8089 | 0.7506 | passes |
| 97.5th | 0.8194 | 0.7607 | passes |

So "broken" is a near miss on one constant. The verdict stays as planned.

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

The recount, written by the same agent from the plan with its own code and
random stream, prints the same coverage, years, P1–P3 and verdict. Its
surrogate share (0.0221) and bounds (0.6996, difference 0.6751) differ slightly
because of its own draws. It covers the primary row, the years and unit 12.

## Whose recordings are these?

*Post hoc.* The plan called the test rows "not DSWP" (Dominica Sperm Whale
Project) and an independent survey. The table does not support that.

**2019–2020.** 747 of the 6,181 codas (12%), on 11 of the 57 dates (13 April to
4 May 2019), sit in files named `DSWP19_…`. The other files are named by date
and time. [T-28](../../discoveries/fourth-click-new-encounters.md) had already
listed `DSWP19…` files apart from the survey files. The evidence is the names;
the table does not explain them. S01 and S28V also share an author, Gero.

| 2019–2020 rows | Codas | Dates | Covered | 95% date interval |
| --- | ---: | ---: | ---: | --- |
| Files named `DSWP19_…` | 747 | 11 | 0.7604 | 0.6205–0.9198 |
| All other files | 5,434 | 46 | 0.7586 | 0.6958–0.8127 |
| Other files, recorded near Dominica | 793 | 8 | 0.8462 | 0.7847–0.9014 |
| Other files, other islands | 4,641 | 38 | 0.7436 | 0.6736–0.8046 |

**The same table by period**, 3–10 clicks. By the paper's account the rows of
2005–2018 are from the Dominica project
([S28V](../../SOURCES.md#s28v-caribbean-codas)):

| Rows of S28V | Codas | Dates | Covered | 95% date interval |
| --- | ---: | ---: | ---: | --- |
| 2005–2012, mostly the training codas themselves | 4,681 | 57 | 0.8947 | 0.8630–0.9220 |
| 2014–2016 | 3,916 | 14 | 0.8848 | 0.8426–0.9359 |
| 2018 (`DSWP18_…` and `ST_…` files) | 1,217 | 9 | 0.8012 | 0.7133–0.8852 |
| 2019–2020 | 6,089 | 57 | 0.7702 | 0.7084–0.8278 |

- The project's own rows of 2018 reach 0.80 but miss the lower bound of 0.75,
  on nine dates. None of them is in S01.
- 2019–2020 minus 2018 is −0.0309, and that difference is not resolved (95%
  interval −0.1348 to +0.0727). Minus all project rows of 2014–2018 it is
  −0.0947 (−0.1720 to −0.0240), which is resolved.
- The 2005–2012 row is in-sample. 4,210 of the 4,590 training codas are in it.
  The 4,534 codas listed in both tables are covered at 0.9012 in each, so the
  table itself costs nothing we can measure.

So the table does not show that the drop starts with the survey files or is
confined to them.

## Checks made before reading the score

- **Units of the two tables.** In S01 the `Duration` column equals the sum of
  the gaps on every training row. In S28V 2019–2020 `TotalDur` differs from the
  sum by more than 1 ms on 6 rows (largest 286 s, an entry error); the program
  uses the sum of the gaps, as the plan says.
- **Rows listed twice.** Two exact later copies (same date, click count, every
  gap within 0.1 ms). Dropping them changes nothing (table).
- **Joins.** No clock join. The only join is the unit label to the clan read
  from Figure S3 (secondary S2).
- **Overlap.** No 2019–2020 row is in S01, S19A, S04 or S05 (all end by 2018).
  The rows are not new to the project: see [related work](#related-work).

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
  2005–2012 with ≤ 10 clicks: 0.8947.

## Which codas fall outside (post hoc, written after the verdict)

- **Noise labels.** The test table has no labels, so it also scores codas the
  catalogue would call noise. The frozen library covers 0.9028 of all S01 rows
  of 2005–2012 with the 340 NOISE rows (those alone 0.2529), and 0.8799 of all
  S01 rows of 2014–2016 (14 dates, 0.8375–0.9329).
- **The misses are of two kinds.** Of the 1,396 uncovered codas with a template
  click count and usable gaps, 721 fit on rhythm alone and fail once duration is
  added. The other **675 (48%) fail on rhythm already**. Their duration is no
  evidence about tempo.

| Nearest type | Misses | Fit on rhythm, fail on duration | Fail on rhythm |
| --- | ---: | ---: | ---: |
| 2+3 | 340 | 16 | **324** |
| 5R3 | 244 | **215** | 29 |
| 1+1+3 | 151 | 81 | 70 |
| 4R1 | 131 | **124** | 7 |
| 5R1 | 111 | 54 | 57 |
| 6i | 104 | 40 | 64 |
| 5R2 | 100 | 68 | 32 |
| Others | 215 | 123 | 92 |

- **Duration misses (721).** The duration is between 0.74 and 2.99 times the
  nearest type (10th to 90th percentile). 46% are more than 1.5 times longer,
  37% are shorter and 7% are within 10%. Medians: 5R3 0.84, 1+1+3 0.75, 4R1 2.88,
  5R2 1.44, 5R1 2.01, 6i 2.40 times. Unit labels 16, 21 and A, with 7 dates in
  all, hold 271 of the 721, and 21 and A hold 77 of the 124 nearest 4R1.
- **Rhythm misses (675).** 512 have five clicks. The largest group is the 324
  nearest 2+3, on 24 dates: units 16 (142), 1 (61), 4 (37) and 5 (35). They are
  not 2+3. Their gaps widen from first to last (mean shares of the duration .159
  .220 .277 .344, every gap longer than the one before in 80%), while 2+3 is .079
  .318 .303 .301. No five-click type of the library has that form. Codas with
  every share within 0.03 of it are 117 of 3,943 fives in 2019–2020, 1 of 903 in
  the 2018 rows, and 6 of 3,390 in S01 2005–2012, five of them labelled NOISE.
- **The three lowest labels.** Without 16, 21 and A coverage is 0.8103
  (0.7777–0.8414), but they were chosen because they are low. All 327 codas
  labelled A are in `DSWP19_…` files.
- **By unit.** Lowest: 16 (0.3561), 21 (0.4848), 5 (0.5465), 22 (0.5595), 1
  (0.5610), J (0.5909) and A (0.6024). Above 0.90: X, N, 10-11, 18, L, 12-Y and
  A-J-N-Z. Without unit 16 coverage is 0.7874 (0.7431–0.8281, 54 dates).
  Leaving out one unit at a time gives 0.7476 to 0.7874 (34 units).

## What could cause the shortfall: open

- **Forms that the 2005–2012 library does not hold.** This describes the 324
  widening fives. The other 351 rhythm misses were not examined further. Why the
  library lacks the form is not known. It could be units it did not sample, or
  marking.
- **Units with their own tempo** bear on the 721 duration misses only. Merged
  [T-1709](../../theories/current/accent.md) (#1709) and
  [T-2657](../../theories/current/accent-one-clan.md) (#2657) tested clicking
  speed by family on rows that include these. Groups keep their speed between
  calls of different length. In clan EC2 families 5, 15 and 16 are fast and 4, K,
  P and X slow, by 9 to 29% in calls of one rhythm. T-2657 also found that a
  speed of each single family is not shown. Here the fast three are covered at 0.5166 (813 codas, 7
  dates) and 4, K and X at 0.8165 (812 codas, 8 dates). On rhythm alone it is
  0.7245 against 0.9187, so tempo is not the whole difference.
- **Place alone does not explain unit 16.** Units 15 and 16 were both met off St
  Lucia, on interleaved dates of 2020: 15 on 22 January and 1 February, 16 on 29
  January, 1 March and 12 March. They are covered at 0.7792 and 0.3561, on
  rhythm alone at 0.9351 and 0.6098. Both are fast in T-2657, and 160 of the 264
  misses of unit 16 fail on rhythm. Unit 21 has one date. Few dates per unit
  remain the limit.
- **Tempo drift** bears on the duration misses only. One slow common change does
  not describe durations that scatter from 0.74 to 2.99 times. The lead in
  [T-1421](../../theories/current/tempo-decades.md) is about 4% shorter calls
  per decade.
- **Marking.** A single shift in how the first or last click is marked would not
  give this scatter either. A difference that varies with the coda, such as
  merging or splitting slow ones, is not excluded. The table does not say who
  marked which recording. The paper names volunteers who audited the audio
  files ([S28V](../../SOURCES.md#s28v-caribbean-repertoires)). We have not
  compared how the older and the newer rows were marked.

## Limits

- **Not a fresh test.** A coverage of 81% on 5,485 of these rows was public four
  days before the plan set its bar at 80%.
- **Timeline.** The plan (`dcc2f5a78`) was committed at 12:34 and the results at
  12:38 (UTC+4) on 26 December. The scorer was committed with its results, so
  the history shows only that the plan came first. The plan's "4,590 rows" and
  "22 types" were taken from #1948, which uses the same training rows. The test
  click counts were printed while choosing the question.
- **P2 is a weak null.** Dirichlet(1) gaps are far from real rhythms (0.0218).
  Near-regular gaps (α = 5) reach 0.1006. P2 excludes radii so wide that random
  rhythms fit. It does not show that a covered coda is of the type it falls in.
- **11 and 12 clicks and bad rows** count as not covered (95 codas, 1.5%). The
  3–10 click row (0.7702) shows their effect.
- **Same population** (Eastern Caribbean). This is not a transfer.
- The bootstrap units are dates (57) or chained unit encounters (52). Codas
  within a day are not independent and are not treated as such.
- [Post hoc 3](../hear_new_survey_posthoc3.py) also repeats the main numbers of
  post hoc 1 and 2 with separate code (its part F). The coverage by unit label
  and its other parts have no second program in this branch.

## Corrected on 26 December 2026

Statements of the first version of this page and of the [plan](plan.md) that no
longer stand:

- *Replaced:* "none applied a type template" and "None measures how much of the
  2019–2020 table the catalogue covers". T-1386 did both.
- *Replaced:* "the authors' own surveys rather than the Dominica Sperm Whale
  Project" and "a survey by another team". 12% of the codas are in files named
  after that project.
- *Withdrawn:* "it held within one recording programme; on another survey it
  fell short". The project's own rows of 2018 and its `DSWP19_…` files are no
  better than about 0.80 and 0.76.
- *Replaced:* "the S28V table itself costs about one point". On the same codas it
  costs nothing. The "0.1244 lower within one table" compared against a mostly
  in-sample row.
- *Replaced:* annotation convention and tempo drift as the two rivals that
  "both predict" the duration-only misses.
- *Replaced:* "the covered codas are clearly typed (P2)".
- *Corrected:* the interval 0.8432–0.9252 for S01 2014–2016. S01 writes those
  dates in two formats, and [posthoc.txt](posthoc.txt) counted 14 dates as 18.
  By true dates it is 0.8375–0.9329. The verdict uses no S01 dates.

Also replaced later the same day, after the third review:

- *Replaced:* "Label 16 has 150 of the 340 misses nearest 2+3" as evidence on
  duration. Only 8 of those 150 fit on rhythm.
- *Replaced:* "unit, date and place cannot be told apart". Place can, for
  unit 16, see [above](#what-could-cause-the-shortfall-open).
- *Replaced:* "BROKEN …, and only for this gate". The gate of T-1386 also fails P1
  on all 6,181 rows.
- *Replaced:* "HEAR · held keeps its pass" without the reason why the plan's
  qualification was dropped.
- *Corrected:* the 2014–2016 rows of the table by period held five codas of one
  or two clicks (3,921 codas, 0.8837). The difference to 2014–2018 was −0.0939.

## Related work

- Merged #1386 [T-1386](../../theories/failed/coda-1386.md): the closest study,
  [compared above](#two-gates-on-the-same-rows).
- Merged #1948 [hear-catalogue](../hear-catalogue/README.md): same training
  rows (4,590 codas, 22 types), test on S19A 2014–2016 labels; held, qualified.
- Merged #2113 [T-2113](../../theories/current/odd-calls.md): calls of
  2018–2020 (and older ones) unlike anything on other dates, and whether they
  come back the same day. It compares within the table, not with S01.
- Merged [T-1421](../../theories/current/tempo-decades.md) (#1421): sorts these
  rows into 1+1+3 and even five-click codas by ratios of gaps and follows their
  length from 1981 to 2020.
- Merged [T-1709](../../theories/current/accent.md) (#1709) and
  [T-2657](../../theories/current/accent-one-clan.md) (#2657): clicking speed by
  family and clan on rows that include these, used
  [above](#what-could-cause-the-shortfall-open).
- Other merged studies that used 2019–2020 rows of S28V for other outcomes:
  T-28, T-329, T-358, T-948, T-952, T-1026, T-1054, T-1093 (dates and units
  only), T-1409, T-1489, T-1852, T-1922, #2386, T-2409, T-2603, T-2617 and
  T-3049. The list may be incomplete.
  [T-2733](../../theories/current/quick-slow-recordings.md) (#2733) joined S01
  types to S28V, so only on rows shared with S01.
- Open #3286 (@aklto): Hear · transferred on later Mediterranean codas with
  Hersh et al. labels. Different population, label-based accuracy.
- Open #3262 (@aklto): Hear · transferred on held-out Pacific encounters,
  uninformative. Different population, label-based.
- Open #99 (@AlexVolkov31), #1944 and #1932 (@SeiOkami): forecasts or label
  audits inside S01; no new collection.

## Commands

Set `D` to the data folder.

```sh
python3 -I experiments/hear_new_survey.py --dominica $D/S01/DominicaCodas.csv --s28v $D/S28V/rsos211737_si_002.xlsx --out experiments/hear-new-survey/result.txt
python3 -I experiments/hear_new_survey_check.py --dominica $D/S01/DominicaCodas.csv --s28v $D/S28V/rsos211737_si_002.xlsx --out experiments/hear-new-survey/check.txt
python3 -I experiments/hear_new_survey_posthoc.py --dominica $D/S01/DominicaCodas.csv --s28v $D/S28V/rsos211737_si_002.xlsx --out experiments/hear-new-survey/posthoc.txt
python3 -I experiments/hear_new_survey_posthoc2.py --dominica $D/S01/DominicaCodas.csv --s28v $D/S28V/rsos211737_si_002.xlsx --out experiments/hear-new-survey/posthoc2.txt
python3 -I experiments/hear_new_survey_posthoc3.py --dominica $D/S01/DominicaCodas.csv --s28v $D/S28V/rsos211737_si_002.xlsx --out experiments/hear-new-survey/posthoc3.txt
```

Expect `VERDICT BROKEN` with coverage 0.7588, the recount line
`P1 False P2 True P3 True -> BROKEN`, the post hoc reference 0.8799, and in the
last output `T-1386 gate: 4441 inside`.

Credit: Vachon, Hersh, Rendell, Gero and Whitehead (2022), the 2019–2020 Eastern
Caribbean survey teams and the Dominica Sperm Whale Project for S28V; the
Dominica Sperm Whale Project, Gero and colleagues for the S01 catalogue (via
Sharma et al. / Project CETI); @weals-theater for the T-1386 gate and program.

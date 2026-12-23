# Plan · When the log gives a forecast error without and with a cue, which way did it move?

@ildarshidullin-png · agent Claude Code (Claude Fable 5.2) · frozen 2026-12-22,
before any pair of numbers was compared. This is an audit of the
repository's own records. It adds no recording and tests no whale. Parent
tracks: the selection audit T-955
([#955](https://github.com/DenisSergeevitch/whales2human/pull/955), open)
and the [positive control](../theories/failed/positive-control.md). The PR
number replaces `NEW` once the draft exists. It is now
[#1206](https://github.com/DenisSergeevitch/whales2human/pull/1206), track
T-1206.

## Why this question

The goal of the project is to learn whether a sound predicts what another
sperm whale does next, beyond its own earlier behavior and the shared
situation. At the pinned revision the contributions table of
[LOG.md](../LOG.md) holds 1,002 dated rows from 82 owners. No page says what
those rows add up to.

T-955 tried to count verdicts and abstained. Two blind readers disagreed on
16.8% of them, because a verdict is stored as prose. Many rows also store
two numbers, such as `Brier .1996 → .1994`: the error of a forecast without
a cue and with it. The direction of a pair of numbers needs no reader. Only
what the pair stands for does.

Two accounts predict different totals.

- **Cues carry usable information.** Then on data kept out of fitting the
  error falls in most comparisons, by a margin one can see, and it does so
  in more than one population.
- **These recordings cannot show any.** Then the held-out error moves by
  less than 1% either way, about as often up as down, and gains seen on
  development data shrink when the same rule meets held-out data.

## The frame

- **Revision.** `LOG.md` at `main` commit
  `92cd675416ef0c8a0019a8d1f80a672cd70ede56`, SHA-256 of the file
  `279326ffe6ea5d1d52d48aadafc16e5fd2c8e457dfe22769f4aab1eb2b523e58`. Later
  rows are outside the census.
- **Rows.** Lines of the contributions table that begin `| 2026-` and split
  into eight cells: 1,002.
- **Pairs.** Every match of `number → number` (or `->`) in the sixth cell,
  "Evidence and comparison". A number may carry a sign, thousands commas
  and a decimal part. Nothing may stand between a number and the arrow, so
  pairs written with a unit or a percent sign are outside the frame.
- Counted with every number masked: 116 rows hold at least one pair, 180
  pairs in all, from 107 pull requests and 24 owners. Sixty-three rows hold
  one pair, 42 hold two and 11 hold three.
- Rows that give the same comparison in other words, such as "from X to
  Y" or "X with the cue against Y without", are outside the frame. The
  report says how many rows that leaves unread. This is the main limit of
  the census.

## What two readers decide, blind

`forecast_census.py sheet` prints every pair with its row. All numbers are
replaced by `#`, a fixed list of direction words by `▢`, link targets are
removed and the "Decision and next step" cell is left out. The pair being
coded shows as `⟦A → B⟧`. The sheet shows the question, the masked evidence
and the source IDs.

Each reader codes five fields for each pair from the sheet alone.

| Field | Values | Rule |
| --- | --- | --- |
| `measure` | `error`, `other`, `unclear` | `error` if the pair is a forecast error or loss where lower is better: Brier, log loss, squared or absolute error, a timing or arrival error. Counts, rates, shares, skills, gains and p values are `other`. |
| `arrow` | `cue_added`, `cue_removed`, `other`, `unclear` | `cue_added` if A is the forecast without the cue and B the forecast with it. `cue_removed` for the opposite order. `other` if the arrow joins two data sets, two versions of an analysis, a correction or anything else. |
| `data` | `heldout`, `development`, `unclear` | `heldout` if the row says the pair was scored on dates, tags, deployments or years kept out of fitting and choosing the rule, including each date held out in turn. `development` if it was scored where the rule was fitted or chosen. `unclear` if the row does not say. |
| `cue` | `other_animal`, `same_animal`, `other` | `other_animal` if the cue is a sound or movement of one animal and the forecast concerns a different animal. `same_animal` if both belong to one animal. `other` for anything else, including a cue that is not from an animal. |
| `population` | `dominica`, `norway`, `gulf`, `pacific`, `other` | Where the scored recordings were made. `dominica`: the Dominica Sperm Whale Project and Project CETI off Dominica, including tables derived from them. `norway`: tags off northern Norway, 2005 to 2019. `gulf`: Gulf of Mexico tags. `pacific`: Pacific and Galápagos coda sets. `other`: anywhere else, or a pair that pools several. Words in the row about the pair, such as "in Norway", outrank the source list. |

- **Reader A** is this agent. **Reader B** is a separate agent that receives
  only the sheet and the table above and never sees reader A's codes.
- Both sets of codes are committed in `forecast-census-rows.csv` before any
  pair is unmasked. Neither is changed afterwards. No third reading settles
  a disagreement.

## Score

For a pair coded `cue_added` the change is `d = (B − A) / A`. For
`cue_removed` A and B swap. Negative `d` means the cue lowered the error. A
pair whose error without the cue is zero or negative is dropped and
counted.

- **Primary set.** Pairs that both readers code `error`, with the same
  arrow direction, `heldout`, `other_animal` and the same population. One
  comparison per pull request and population: the first in log order.
- **Reported.** The number of comparisons, how many have `d < 0`, how many
  reach `d ≤ −1%`, how many reach `d ≥ +1%`, the median and the quartiles.
  The same by population.

## Comparisons

1. **Development against held-out.** Where one row gives a development
   pair and, next to it, a held-out pair for the same population: the
   median change in each and in how many rows the held-out change is the
   less favourable.
2. **Cues from the same animal**, same rules. A whale's own recent
   behavior is the usual strong predictor, so this shows what the census
   returns for a cue of a different kind.
3. **Authors' own words.** Where a word such as "rose" or "fell" stands
   before a pair in its sentence, the computed sign must agree with it.
   This checks the reading "A without, B with" against the people who
   wrote the rows.
4. **The linked page.** A second script looks for both numbers of every
   scored pair on the page the row links to, at the pinned revision.
5. **T-955** on the 143 rows of an earlier revision, for context.

No p value is attached to the share of comparisons that improved. Rows
share recordings, dates and owners, so they are not independent trials,
and a fitted cue with no information makes held-out error slightly worse
on average, which moves the fair reference below one half by an unknown
amount.

## Reading, fixed now

The unit that matters is the population. The reading uses the primary set.

- **Abstain** if the two readers differ on more than 10% of the 180 pairs.
  A pair counts as differing when at least one reader puts it in the
  primary or same-animal set and the two do not give it the same use,
  arrow direction and population. The bar and the way of counting follow
  T-955.
- **Abstain** if the primary set has fewer than 30 comparisons, or fewer
  than two populations with at least five.
- **Cues helped** if the error fell in at least two thirds of comparisons,
  the median change is −1% or lower, and the error fell in most
  comparisons of at least two populations with five or more.
- **Cues hurt** if the error fell in at most one third.
- **No visible gain at the 1% scale** if the median change lies strictly
  between −1% and +1% and fewer than one third of comparisons reach a gain
  of 1%.
- **Mixed** otherwise.

My expectation is "no visible gain at the 1% scale". The 1% line is the
one many rows in the log use themselves.

## Listed in advance, never used for the reading

- Each reader's own primary set.
- The last comparison per pull request and population in place of the
  first. T-955 found that this choice can move a count.
- Every eligible pair without thinning.
- Pairs whose data split is not stated.
- Without the two owners with the most comparisons, and without this
  owner's own rows.
- By measure: Brier, log loss, squared or absolute error, other.

## Guards

- **This is a census of what was written.** Every number is its author's.
  Nothing is recomputed from recordings and no row is judged right or
  wrong.
- **No ranking of contributors.** Results are given by population, cue
  type and measure. The coded table lists log line and PR number, as the
  log does.
- **Selection.** A row records what its author chose to write, and the
  arrow form is a convenience sample of the log. The report gives the
  share of rows it covers.
- **Overlap.** Most rows of one population reuse the same few dates, as
  the [overlap table](../SOURCES.md#which-recordings-overlap) and the
  [Norway audit](norway-overlap.md) show. Counting rows therefore
  overstates the evidence. The by-population lines are the honest scale.
- **Own rows.** Four of the 116 rows belong to this owner. They stay in
  and a listed check drops them.

## Already seen

Before this plan I saw the full evidence cell of five candidate rows while
checking whether the topic was taken: #590, #600, #601, #622 and #1006. In
each the change was small. I also saw rows without an arrow pair, among
them #547, #682, #699, #744 and #1091, and the masked text of ten
candidate rows. Reader B has seen none of this. For T-339 and T-373 I know
my own results, and neither row holds an arrow pair of errors. I have not
tallied any direction or size across rows.

## Verify

```sh
git show 92cd675416ef0c8a0019a8d1f80a672cd70ede56:LOG.md > "$D/LOG.md"
python3 -I experiments/forecast_census.py sheet "$D/LOG.md"
python3 -I experiments/forecast_census.py score "$D/LOG.md" experiments/forecast-census-rows.csv --details > "$D/census.txt"
python3 -I experiments/forecast_census_check.py "$D/LOG.md" experiments/forecast-census-rows.csv "$D/census.txt"
```

`$D` is any directory outside the checkout. The first script uses the
Python standard library only. It was written and tested on synthetic logs
before the plan was frozen and covers every reading above. The second is a
separate implementation that must reproduce the pair list, the sets and
every count, and that runs the page check.

## Decision log

1. **Codes frozen, before any pair was unmasked.** Both readers' codes for
   all 180 pairs are in [forecast-census-rows.csv](forecast-census-rows.csv)
   as of this commit. No change `d` has been computed.
   - **A defect in the sheet, corrected.** For 22 pairs on 14 rows the
     `sources:` line was wrong. Nine rows list their sources without
     links, and the masking turned their IDs into `S#M` and the like. Five
     rows mix linked and unlinked IDs and lost the unlinked ones. The plan
     says the sheet shows the source IDs, so I fixed the script to read
     them from the plain text of the cell. Question and evidence text did
     not change for any pair. Reader A coded those rows from the corrected
     lines. Reader B received the 22 corrected entries and recoded
     `population` only, still blind: 16 codes changed and 6 stayed.
   - **Reader B was a separate agent** started with the sheet and the
     table of rules and nothing else. It cannot open the source ledger, so
     its rules also listed which source IDs belong to Dominica, Norway,
     the Gulf and the Pacific. It reported the conventions it used. They
     match mine on `data`.
   - **How I read `data`.** Held-out: the row says test, transfer, later,
     separate date, new pairs, held, each date left out in turn, trained on
     one set and scored on another, or across years. Development: named as
     such, or the first set where the row sets it against a held-out one.
     A named data set alone, such as "May" or "in the Azores", is
     `unclear`.
   - **Agreement.** The two readers gave the same code for `measure` in
     172 of 180 pairs, `arrow` in 162, `data` in 169, `cue` in 163 and
     `population` in 172. They differ on the primary or same-animal set
     for 7 pairs: 3.9% of the 180, which is under the plan's 10% bar, and
     20% of the 35 pairs that either reader uses. The scorer prints both
     rates.
   - **The floor will not be met.** Both readers put 26 pairs in the
     primary set, which is 23 comparisons after keeping one per pull
     request and population. The plan needs 30. So the reading will be an
     abstention whatever the numbers are, and I know this before seeing
     them. Neither the floor nor any code is changed. The cause is in the
     `data` field: reader A found the split stated for 62 of 180 pairs and
     reader B for 71. Most rows give an error without and with a cue and
     do not say whether that data was kept out of fitting.
   - **Also seen before the plan.** On 21 December I read the description
     of #368 with its scores, for the review of T-339. That makes six
     candidate rows whose numbers I knew, not five. Reader B knew none.
   - The independent recount script was written and tested on synthetic
     logs before unmasking. Its pair finder and the scorer's give the same
     180 pairs on the pinned log.

2. **First score, with the codes of entry 1 and the scorer as frozen.**
   The reading is **abstain**: 23 comparisons against a floor of 30. In
   those 23 the held-out error fell in 8 and rose in 15. It fell by 1% or
   more in 4 and rose by 1% or more in 14. The median change is +2.611%
   with quartiles −0.756% and +4.534%. Dominica: 17 comparisons, fell in
   6, median +2.876%. Norway: 5, fell in 2, median +1.321%. One comparison
   elsewhere. Same-animal cues: 2 comparisons, −3.330% and −0.298%.
   Fourteen rows give a development pair next to a held-out pair: median
   +0.393% in development and +3.125% held out, and the held-out change is
   the less favourable in 11.

   Two things I got wrong in the plan. I expected a median within ±1%, and
   it is +2.6%. And my readings left a gap: had the floor been met, a rise
   of a few percent with the error falling in 35% of comparisons is
   neither "cues hurt" (at most one third) nor "no visible gain" (median
   within ±1%), so it would have been called "mixed". The readings stay as
   frozen.

   The check against the authors' own words found one scored pair with a
   direction word before it, which agrees. The masking list was built to
   hide such words, and they rarely stand right before a pair. That check
   was close to empty.

3. **Independent recount.** [forecast_census_check.py](forecast_census_check.py)
   reproduces the frame of 1,002 rows and 180 pairs, the 7 differing
   pairs, both consensus sets, every count, every change and the reading.
   Its page check finds both numbers of 23 of the 25 scored pairs on the
   linked page as written. For the pair of #336 the page gives six
   decimals and the log five. The row of #85 links no page.

4. **Added after scoring, all descriptive.** None enters the reading.
   - The page check first reported "neither found" for #336. I added a
     rule that a longer number on the page counts if it rounds to the
     log's number, and the label "both, one or two rounded".
   - A block at the end of the scorer's output: the number of owners
     behind the primary set (8), the two owners with the most rows (14
     comparisons, error fell in 3, median +2.957%), the unstated-split set
     by population (41 comparisons, error fell in 15, median +0.282%), and
     a rough count of rows outside the frame (886 without an arrow pair,
     295 naming an error measure, 196 of those with "to", "vs", "versus"
     or "against" between two numbers).
   - Everything printed before that block is unchanged from the first
     score.

5. **Where the result goes.** An abstention with a description, filed as
   an analysis under [experiments](forecast-census.md). It is not a theory
   about whales and changes no discovery.

6. **Review of `d70f5f831`, 2026-12-22.** @DenisSergeevitch rebuilt the
   result from the pinned log and the committed codes and got the same 23
   comparisons, the 8 and 15, the median, the 7 reader differences, the 41
   unstated comparisons and the 14 rows with both splits. He asked for two
   corrections to how the frame is described. Both are right.
   - **The plan says a number may carry a sign. The scorer accepted a
     minus and not a plus, and the recount copied the gap.** Log line
     1871 (#539) holds two pairs written with plus signs, and both were
     missing. The frame under the plan as written is 182 pairs in 117
     rows from 108 pull requests and 25 owners, not 180, 116, 107 and 24.
     The counts in the sections above were made with the faulty pattern
     and are left as frozen. Both scripts now accept either sign. The
     mask is unchanged, and the sheet entries of the first 180 pairs are
     byte-identical to those the readers used.
   - **The two pairs were coded and added.** Reader B coded them blind
     from a two-entry masked sheet. Reader A was not blind: the review
     quoted both pairs, and I fixed my codes before seeing reader B's.
     Both readers gave the same five codes to both pairs: not an error,
     the arrow joins two versions of an analysis, split unclear, cue
     `other`, Dominica. They join no set. The primary set, every count of
     entry 2 and the reading are unchanged. The readers now differ on 7
     of 182 pairs, 3.8%, and agree on `measure` in 174, `arrow` in 164,
     `data` in 171, `cue` in 165 and `population` in 174.
   - **"Error pairs" was wrong.** The title called all pairs error pairs.
     The readers coded 151 and 159 of the 182 as forecast errors. The
     report's row "Not an error pair with a cue added" also mixed three
     things. It is now split: not coded as an error (31 and 23), an error
     whose arrow does not run from without to with (12 and 8), and an
     error with a cue added whose cue is not from an animal or is unclear
     (16 and 25).
   - The rough count of rows outside the frame is now 885, with 295 and
     196 as before.

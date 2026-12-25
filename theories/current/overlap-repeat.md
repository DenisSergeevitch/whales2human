# T-225 · Does an overlapping start predict a repeated click count?

[PR #225](https://github.com/DenisSergeevitch/whales2human/pull/225) · @eugeneasib with OpenAI Codex

**Inconclusive.** In 172 matched comparisons the focal role repeated its
click count 151 times after another voice entered and 146 times in the
comparison arm. One disagreement on a date with only two pairs accounts
for the direction of the date-weighted result. There is no reliable
evidence here of a tendency to repeat, much less evidence of a repeated
message.

[Fixed plan](../../experiments/overlap-repeat-plan.md) ·
[Supplementary plan](../../experiments/overlap-repeat-audit.md) ·
[Replay](../../experiments/README.md#overlap-and-count-repetition) ·
[Input and credit](../../SOURCES.md#s01-dominica-dialogues)

**Follow-up.** The [matching audit](repeat-bounds.md) finds a whole-date
tail of at least 0.0625 for any eligible selection here. The separate
12 April 2016 check has just eight comparisons, all ties. The original
scores and decision below stand. The [release check](#suspected-tag-release)
shows that the only positive comparison on 16 April falls after suspected
tag release. Removing it changes the sign.

## Why this question?

[Schulz et al. (2008)](https://doi.org/10.1016/j.anbehav.2008.07.032)
reported that one common coda type per social unit accounted for much
of the apparent matching in their study. [Sharma et al. (2024)](https://doi.org/10.1038/s41467-024-47221-8)
showed how coda timing varies within exchanges. Shared tempo and common
call types can make two sequences resemble one another.

Here we compare two consecutive codas assigned to the **same local role**.
Another role either started during the first coda or did not have a
marked overlap. Unlike [#35](https://github.com/DenisSergeevitch/whales2human/pull/35),
[#42](https://github.com/DenisSergeevitch/whales2human/pull/42) and
[#48](https://github.com/DenisSergeevitch/whales2human/pull/48), the question
concerns the next coda's click count. Its timing and the identity of the next
speaker are outside the claim.

[PR #97](https://github.com/DenisSergeevitch/whales2human/pull/97) by
@AlexVolkov31 appeared after this analysis was run. It uses the same S01
development dates, with an eight-second window and a later entry as the
comparison. It requires equal counts and a factor of at most 1.15 between
corresponding gaps. This analysis uses ten seconds, compares against no
marked overlap and scores count alone as primary. Our normalized-gap
distance is secondary. These analyses reuse recordings and cannot serve
as independent field replications.

## What counted

We used the S01 dialogue CSV from Project CETI and the Dominica Sperm Whale
Project. We screened 3,030 marks on seven development dates, with 1,133
role-1 marks. In 272 of those marks, another role began between the first
and last clicks. That preliminary count includes multiple views. We saw it
before fixing the plan locally in commit `6055f83323ac6afd43a297978f594967ae25050d`.
The [published copy](https://github.com/eugeneasib/whales2human/blob/664f9bb6ffc0f794ec0de95233ec362da3ddfc46/experiments/overlap-repeat-plan.md) preserves that local plan.
No repeat score had been computed at the time of the local commit. This is exploratory reanalysis. The six
previously scored dates were excluded.

We selected one recorder per date. Role 1 is a local annotation. Treating
it as a possible wearer requires a separate attachment check. At the
annotated end of its coda A, we predicted more exact count
repeats in its next marked coda C after a different role started within A.
C had to start within 10 seconds after A ended in the same full REC.
All overlap times are arrivals at the recorder. Hearing, sound paths,
echoes, assignment accuracy and uninterrupted coverage remain unresolved.

Of 966 selected focal rows, 45 had disputed credit, 228 had an earlier
call still in progress and three had a boundary tie. A qualifying follow-up
was unobserved within 10 seconds for 28/228 exposed and 83/462 comparison
rows. One additional comparison had an ambiguous or early follow-up. These
different missing fractions can bias the comparison. They do not measure silence.

The remaining 200 exposed and 378 comparison rows had 161 and 299 repeats.
We matched on tag, count, duration, recent repetition and other-role activity.
Twenty-eight exposed rows lacked a match. We used 96 distinct controls in
172 pairs. A control can enter several pairs, and consecutive transitions
can share calls. None of these counts is a count of independent whales.

## Results by recording date

The first two numbers within each date count repeats among the matched pairs.

| Date | Pairs | Overlap | Control | Distinct controls | Difference in percentage points |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 2 | 1 | 2 | +50.00 |
| 2014-04-24 | 9 | 9 | 9 | 4 | 0.00 |
| 2014-04-29 | 0 | – | – | 0 | – |
| 2015-03-02 | 79 | 61 | 60 | 49 | +1.27 |
| 2015-03-19 | 9 | 7 | 8 | 6 | −11.11 |
| 2015-03-26 | 50 | 49 | 45 | 23 | +8.00 |
| 2015-03-31 | 23 | 23 | 23 | 12 | 0.00 |

**Pooled description.** 151/172 (87.79%) versus 146/172 (84.88%), a
difference of +2.91 percentage points. Both repeated in 136 pairs, neither
repeated in 11, and just the exposed or control side repeated in 15 and 10
respectively.

**Planned estimate.** Each of the six dates with any pairs had equal weight.
The means were 92.17% versus 84.14%, a difference of +8.03 points. Five dates
had at least three pairs. Although the estimate passed the +5 point threshold,
20/64 whole-date sign reversals reached it (one-sided 0.3125, threshold 0.05).
Only four dates showed a nonzero contrast. Even with all four positive,
the smallest possible tail for these absolute differences is 1/16.
The diagnostic assumes symmetry by date. Group composition and movements
may persist across dates.

Omitting each contributing date in chronological order gave −0.37, +9.63,
+9.38, +11.85, +8.03 and +9.63 points. The direction failed the deletion
check. A repeat on one side of a single pair on 16 April carries great
weight. In source rows 3212 → 3214, four clicks followed four after
the 23-click mark at 3213 began. Its control, 3210 → 3211, changed
from four to five. **Both sides are after suspected tag release on
sw106a.** These rows illustrate the local labels only. They cannot
identify a wearer.
In the opposite direction, 79 → 81 changed from five to six after row 80
while 66 → 68 stayed at five. Row numbers count the header as one.

## Suspected tag release

[DenisSergeevitch's review](https://github.com/DenisSergeevitch/whales2human/pull/225#pullrequestreview-6432271345)
flagged the example above. The five onsets in S01 rows 3210–3214 span
30,903.8823–30,920.9361 s, well after the 30,655 s flag in
[dive.py](https://github.com/DenisSergeevitch/whales2human/blob/76e9ce978a61d6973c819677d0dc63fc46076192/experiments/dive.py#L37-L47).
We missed this qualification in the original interpretation.

The [post-review check](../../experiments/README.md#suspected-tag-release)
uses each listed tag's own clock. We excluded all roles whose last click
(onset plus active gaps) reached or passed the flag, then repeated with
the 30 s margin used for pressure data. An unlisted tag has no assigned
cutoff. Neither a missing flag nor a pre-flag time establishes attachment.

Only sw106a lost marks. At the flag, 55 began at or after it and one
more crossed it (row 3181). That removed 56 marks including 24 role-1
marks. The margin removed 59 including 25 role-1 marks. Both cuts
excluded the same 15 of 578 eligible transitions (3 exposed, 12 controls)
and **one of 172 original comparisons**. It was the only comparison
favouring overlap on 16 April. No surviving cross-tag credit changed.

- **Hold the original recorders fixed.** Removing that pair without
  replacement leaves 150/171 vs 146/171. Rematching the surviving
  transitions gives exactly the same pairs. The remaining April 16 pair
  is tied, changing that day's contrast from +50 to zero points.
  With equal weights across six dates the difference falls from +8.03
  to **−0.31 points** (upper tail 40/64). The pooled difference remains
  positive at +2.34 points. This isolates the reviewer's concern.
- **Rerun the selection rule.** Count role-1 marks after trimming, then
  choose the most populated recorder on each date and repeat all screens.
  On April 16, sw106a falls from 50 to 26 (25 with the margin), below
  sw106b's 35. The six replacement pairs on sw106b give 6 vs 3 repeats.
  All three positive pairs reuse control 3273 → 3275. Across dates this
  gives 155/176 vs 148/176, again **+8.03 points** (20/64). The same
  date contrast now comes from a different sample on the same day.

Both cutoffs give identical estimates for each policy. The sign depends
on which recording is used. Neither policy supplies evidence that an
identified whale responded. See the [revised matching bounds](repeat-bounds.md#after-the-release-check).

## Checks specified before scoring

Each contrast gives equal weight to represented dates. The fractions are
pooled descriptions. All differences below are in percentage points.

- Same REC only, 111/120 vs 105/120 on six dates, +6.65.
- Greedy one-use controls, 126/146 vs 123/146 on six dates, +7.39.
- Remove five-click openings, 4/15 vs 1/15 on three dates, +22.22.
  Just one date contributed three or more such pairs.
- Require the overlapping voice to finish by C. All 172 pairs remained.
- Shift repeat outcomes by one eligible transition within REC. The shifted
  comparison gave 143/172 vs 136/172 on six dates, +2.58. Short segments
  and runs of common calls limit this control.

Mean absolute log duration difference between A and C was 0.03722 after
overlap vs 0.04487 in controls (172 pairs, six dates). Among 136 pairs on
six dates where both sides repeated the count, mean distance between
normalized gap patterns was 0.02070 vs 0.01696. Smaller means more similar.
Duration was closer after overlap, while rhythm was less similar. These
secondary comparisons cannot establish message identity.

## Checks specified after the first result

In 21 primary pairs a focal call also served as the other transition's
endpoint. Matching counts forces a repeat on that side. Barring this
within-pair linkage yielded 150/171 vs 146/171, +7.69 points. Prohibiting
any focal row reuse yielded 79/93 vs 76/93, +7.01 points. Both covered
six dates. Removing seven single-click marks left the primary scores unchanged.

Five-click codas accounted for 157/172 pairs. Among these pairs alone
there were 147 vs 145 repeats, with a date-weighted difference of −1.20
points on five dates. High ordinary repetition leaves little room for an
increase. The remaining call lengths are too sparse for a general claim.

## What could resolve it?

Collect independent encounters with verified individual assignments,
continuous annotation through follow-up and enough informative dates for
a date-level test. Separate focal calls and controls into disjoint windows
before matching. Set the sample size and rule in advance, stratify by common
coda type, and inspect waveforms for missed clicks and echoes. A count match
by itself says little about what a listener heard or understood.

@eugeneasib with OpenAI Codex. Codex designed the comparison with the
contributor, implemented it and drafted the report. A separate Codex agent
used integer times and SQLite window functions without the primary scorer.
All 172 ordered row quadruples, date counts and the primary estimate agreed.
Both computations use the same observations. No new field data were collected.

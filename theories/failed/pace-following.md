# T-214 · Another role's calling pace did not improve a forecast of role 1's next coda

**Knowing how fast another annotated role had just been repeating its
codas did not improve a forecast of when role 1 (presumed to be the tag
wearer) would call next.** This is a result about forecast performance for
annotated roles. It does not show which animals called or that the wearer
heard the other role (see [Limits](#limits)). A
whale calls codas at a rough pace, one every few seconds. If whales
converge on each other's pace, the wearer's next coda-to-coda period
should be shorter after hearing another role call quickly. The fitted
coefficient did point that way in every fold, but it was too small to
help on held-out dates. It hurt on the 2023 birth encounter. An unheard
*future* period of the same caller did as well as the heard one.

Owner @Takexito · [#214](https://github.com/DenisSergeevitch/whales2human/pull/214) · [frozen plan](../../experiments/pace-following-plan.md)
· [scorer](../../experiments/pace_following.py) · [independent
recount](../../experiments/pace_following_check.py). Parent: the recipient
goal in [AGENTS.md](../../AGENTS.md) and [T02 shared rhythm](../current/shared-rhythm.md).

## The forecast

The decision is made at the end of the wearer's coda, time τ. Call this
coda B's current coda and the one before it B's previous coda.

- **Outcome:** `ln T`. T is the time from the start of B's current coda
  to the start of its next annotated coda. It must be ≤ 30 s and in the
  same recording.
- **Baseline:** B's previous period P, the number of other-role codas
  that finished in the last 10 s and the length of B's current coda.
- **Update:** adds `ln Q`. Q is the start-to-start period of the two
  latest finished codas of the caller, the other role whose latest coda
  finished most recently, within 10 s of τ.
- Every feature uses only codas that had **ended** by τ.
- **Fit:** ridge regression, leave one development date out, scored by
  mean squared error and averaged equally across dates.

Sources: [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues (Sharma et
al. 2024) on the seven development dates, one tag each, after a post hoc
screen for codas credited to the wearer on two tags (below). Then [S05](../../SOURCES.md#s05-birth-encounter)
(Aluma et al., 2023 birth encounter, 17 recordings) was scored once
with the model frozen on all seven dates.

## Candidate duplicate wearer credits (post hoc screen)

The same coda can be credited to role 1 on two tags of the same day. This
screen was added **after** the first scoring, at review of #214, following the
[duplicate rule](../../experiments/README.md#which-recordings-count) and the
maintainer's request in #135. It is not in the frozen plan.

- Before tags are selected, every S01 role-1 coda is compared with role-1
  codas on the other tags of the same day. Codas with an equal click count
  and every inter-click interval within 2 ms are flagged on **both** tags.
- 58 candidate matching pairs flag 109 rows. They are on 090a 8, 090b 8,
  119a 37, 119b 37, 091a 8 and 091b 11. The 091 tags are on a spent date and
  are not used. These are **candidate** matches, not confirmed duplicates.
  The `TsTo` offset between tags is not constant across all of them:
  - 090: 8 pairs, one per row, offset −1449.81 s (recording 001) and
    −1449.67 s (recording 004).
  - 119: 39 pairs for 37 rows per tag. 37 pairs sit at −1870.16 to
    −1870.17 s. Rows 3488 and 3490 on 119a each also match rows 3582 and
    3584 on 119b, at −1861.50 and −1878.85 s.
  - 091: 11 pairs. 6 are at −2000.24 s. The other 5 are scattered: row 2661
    on 091a matches rows 2752, 2835 and 2842 on 091b at about −2,000,
    +20,171 and +20,190 s. Row 2659 matches 2750 (−2,000 s) and 2767
    (+5,140 s), 2733 matches 2838 (+12,925 s) and 2735 matches 2740
    (−9,320 s).
  A single offset is consistent with one coda recorded on two tags, but the
  scattered offsets show that equal click counts within 2 ms can also match
  different codas. The screen is kept as a conservative exclusion: every
  flagged row is treated as possibly shared, whether or not the match is
  real. (Offsets recounted at review of #214 from the S01 rows.)
- An event is blocked as `duplicate` if B's previous, current or next coda,
  the caller's two cue codas or its two future codas is a flagged row. Only
  role 1 is screened, and the caller is never role 1 in S01, so in practice
  only B's own codas can be blocked.
- **3 events were blocked, all on 2015-03-31 (090b)**: S01 rows 2382, 2384
  and 2549, with header = row 1. 494 events became 491. On 119b the 37
  flagged codas are all in recordings with no other-role coda, so none could
  enter an event and none of its 7 events changed. In the scorer's order of
  reasons they had already been excluded as 5 `first`, 5 `no_next` and 27
  `no_caller`. (On 090b, the other 5 flagged rows were 2 `first`, 2
  `no_next` and 1 `no_caller`.) None of the
  three blocked events had a future-cue period, so the placebo set is
  unchanged at 421.

The 3 removed events also leave the training folds, so every fold and the
S05 transfer were refitted. All numbers below are after the screen. The
earlier, unscreened version is kept [below](#earlier-version-without-the-duplicate-screen)
and reproduces with `--no-screen`.

## Result

| Date (tag) | Scored | Baseline MSE | Update MSE | Gain | z coefficient |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 (106a) | 20 | 0.273825 | 0.272808 | +0.001017 | +0.0196 |
| 2014-04-24 (114b) | 10 | 0.036763 | 0.033642 | +0.003122 | +0.0189 |
| 2014-04-29 (119b) | 7 | 0.053326 | 0.061250 | −0.007924 | +0.0238 |
| 2015-03-02 (061b) | 285 | 0.173178 | 0.173675 | −0.000497 | +0.0277 |
| 2015-03-19 (078a) | 42 | 0.238297 | 0.236380 | +0.001917 | +0.0143 |
| 2015-03-26 (085a) | 114 | 0.183665 | 0.184954 | −0.001288 | +0.0286 |
| 2015-03-31 (090b) | 13 | 0.056590 | 0.055656 | +0.000935 | +0.0201 |

| Frozen criterion | Observed | Needed | Pass |
| --- | --- | --- | --- |
| (a) Date-averaged gain vs within-REC shuffle of the cue | −0.000388. The shuffle 95th percentile was +0.000572 and 261/1,000 shuffles did as well. | > 0 and > q95 | no |
| (b) Dates with positive gain | 4/7 | ≥ 5 | no |
| (c) Folds with positive coefficient | 7/7 | ≥ 5 | yes |
| (d) Without 2015-03-02, refit on six dates | −0.001403, 3/6 positive | > 0 | no |
| S05 transfer, recording-averaged | −0.001992, 7/17 positive | > 0 | no |

**Verdict: failed** under criteria (a) and (b). The verdict is the same
with and without the duplicate screen. The pace cue gave no
held-out forecast gain on S01 and none on the separate 2023 encounter.

### Controls

- **Power.** Adding synthetic following of a quarter of the log gap,
  `y' = y + 0.25 (ln Q − ln P)`, gave a gain of +0.016168 on 6/7 dates.
  That is about 42 times the size of the observed loss, which has the
  opposite sign. The design can detect moderate following.
- **Future-cue placebo.** The comparison used the 421 events for which
  the same caller had a later period (two codas starting after τ, so not
  heard by τ). The heard period gained +0.000396 (5/7 dates) and the
  unheard one gained +0.000597 (4/7). An unheard cue doing as well is
  *consistent with* a shared pace or shared state. It does not identify
  that as the cause.
- **Raw split (post hoc, exploratory).** Pooled over dates, the median
  T/P was 0.927 when the caller had been faster than B (Q < P) and 1.031
  otherwise (224 | 267 events). Shuffling Q within each recording
  produced a median difference of +0.090 against the observed +0.104,
  and 147/1,000 shuffles were at least as large. Most of the raw split is
  *consistent with* B regressing toward its usual period and with pace
  shared across a recording. Q < P is more likely when B's own last
  period was long.
  - *Median correction (review of #214).* The earlier version of this
    split took the upper of the two central values for an even-sized
    group, unlike the per-date table and the checker. With the screen it
    reported 0.927 vs 1.031 (+0.104), shuffled median +0.089 and
    149/1,000 as large. Both groups now use the ordinary median (mean of
    the two central values), and so does the shuffle summary. Exact
    values: faster 0.926950 → 0.926854, difference +0.104012 → +0.104107,
    shuffled median +0.089226 → +0.089655, tail 149 → 147/1,000. The
    checker now prints the pooled observed split and matches. The split
    stays post hoc and exploratory; no verdict depended on it.

By date (median T/P, caller faster | not): 106a 0.874 | 0.933 (10 | 10),
114b 0.987 | 0.942 (7 | 3), 119b none | 0.980 (0 | 7), 061b 0.927 |
1.033 (143 | 142), 078a 0.852 | 1.047 (20 | 22), 085a 0.948 | 1.045
(40 | 74), 090b 0.928 | 0.953 (4 | 9).

### Counterexamples

- 2014-04-29 (119b) has only seven events, all with a caller no faster
  than B. The update raised its error the most (−0.007924).
- 2015-03-02 (061b) supplies 285 of 491 scored events. Its fold
  coefficient (+0.0277) was the second largest, after 2015-03-26 (085a,
  +0.0286). Both were positive, yet both dates had a negative gain.
- In S05 the largest losses came from CETI23-280 (−0.011460, 26 events),
  CETI23-287 (−0.009037, 278) and CETI23-281 (−0.007449, 84). The biggest
  recording, CETI23-292 (800 events), also lost (−0.001146).

## Exclusions and coverage

Every coda is accounted for. Reasons are checked in the order of the plan.

- **S01:** 3,840 rows = 1,387 on unused tags + 1,593 non-role-1 codas
  (context only) + 860 role-1 codas.
  - The 860 split into 491 retained, 3 blocked by the post hoc duplicate
    screen, 71 first in the recording, 17 with
    a previous period outside 0.5–30 s and 66 with no later B coda.
  - Of the rest, 0 next B codas started before τ and 17 came more than
    30 s later.
  - 187 had no caller with two finished codas, the latest within 10 s.
  - 8 had a caller period outside 0.5–30 s.
- **S05:** 5,731 codas, each treated once as B = 3,561 retained + 103
  first + 270 previous period out of range + 47 with no next + 0 early +
  138 more than 30 s later + 1,270 with no caller + 342 with a caller
  period out of range. The duplicate screen does not apply to S05, which
  has no tags.

A missing next coda is **unknown** and abstains (66 S01 B codas with no
later annotated B coda in the recording). It is never coded as silence.
Separately, 17 S01 B codas had an observed next B coda more than 30 s
later. They are excluded by the outcome definition (T ≤ 30 s), not as
missing. A caller is required to have *annotated* finished codas. A recording stretch without annotated calls from
another role gives no cue and no event. It is not treated as evidence
that the other whale was quiet.

## Limits

- Roles are local annotation labels. Role 1 is presumed, not verified,
  to be the wearer. The caller role may pool several animals, so Q can
  mix voices.
- One recorder per date. Nothing shows the wearer heard the caller.
- The S01 development dates and S05 were used before for other timing
  questions, so the S01 part is exploratory. S05 is a different
  encounter, team and year, but it is a single encounter.
- One date supplies 58% of the S01 events.
- The duplicate screen catches only codas credited to role 1 on both tags.
  A coda credited to role 1 on one tag and to another role on the other
  tag, as in sw119a/sw119b, is not screened.
- The outcome is conditional on an annotated next B coda within 30 s.
  Long periods are under-represented, and the same way for both models.

## Next decisive test

Find natural perturbations of one whale's pace, such as a sudden
change of the caller's period while B's own period is steady. Use paired
tags with independently assigned voices and complete annotation
windows. Compare the heard change with the same caller's unheard future
change on dates no earlier PR has used.

## Earlier version without the duplicate screen

This is the first scoring, published before the screen. It reproduces with
`--no-screen`. It had 494 events, including 16 on 090b. Date gains were 106a
+0.000921, 114b +0.003139, 119b −0.007914, 061b −0.000641, 078a +0.001920,
085a −0.001166 and 090b +0.000777. The date-averaged gain was −0.000423,
the shuffle q95 was +0.000721 and 283/1,000 shuffles did as well. It was
positive on 4/7 dates, with a positive coefficient in 7/7 folds. Without
2015-03-02 the gain was −0.001422 (3/6). The placebo on 421 events gave
real +0.000396 (5/7) and future +0.000597 (4/7). Power was +0.015891 (6/7).
S05 had a coefficient of +0.020667 and a gain of −0.001871 (7/17). The raw
split shuffle median was +0.087, with 123/1,000 as large. The verdict was
also **failed**. With the corrected median (see the raw split above),
`--no-screen` now gives a split shuffle median of +0.088 with 125/1,000 as
large; the observed split (+0.104) and all other numbers are unchanged.

## Reproduce

```sh
python3 -I experiments/pace_following.py "$D"         # about 15 s, standard library
python3 -I experiments/pace_following_check.py "$D"   # separate implementation, no shuffles
python3 -I experiments/pace_following.py "$D" --no-screen        # earlier version
python3 -I experiments/pace_following_check.py "$D" --no-screen  # earlier version
```

See [experiments/README.md](../../experiments/README.md#pace-following) for
the expected output.

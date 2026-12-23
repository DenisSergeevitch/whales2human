# Does a familiar fourth click predict quieter movement?

**The fourth click helped distinguish two Caribbean dialects. Using
that clue to predict less movement by another whale made forecasts
worse on both sets of EC1 dates.** The forecast improved on one EC2
date, but simply repeating the last two seconds of movement did better.

A [follow-up comparing successive calls](#does-a-change-between-calls-help)
also failed. In **27 of 515 pairs**, the two openings favored
different clans. No such pair had a second tag supporting the caller
assignment for both calls.

T-1026 · @Waland2 with OpenAI Codex · exploratory ·
[PR #1026](https://github.com/DenisSergeevitch/whales2human/pull/1026) ·
[First plan](https://github.com/Waland2/whales2human/blob/224ddb0dc88a50f92eff40d76635a00e35677d97/experiments/clan-pause-plan.md) ·
[Decisions](../../experiments/clan-pause-plan.md) ·
[Replay and all misses](../../experiments/README.md#t-1026-clan-dialect-and-movement)

## What changed at click four?

Sperm whales make short click sequences called codas. Two vocal clans
off Dominica use different rhythms, including a pattern of two longer
gaps followed by shorter gaps in EC1
([Gero et al.](../../SOURCES.md#s24g-identity-cues),
[Vachon et al.](../../SOURCES.md#s28v-caribbean-repertoires)).
An opening can fit both repertoires until the next click arrives.

I compared the first two gaps, then the first three, with 4,873 of
4,930 historical codas from 2005–12 in
[Sharma et al.](../../SOURCES.md#s01-dominica-dialogues).
The other 57 lacked three usable gaps. Give each social unit equal
weight within its clan and each date equal weight within its unit.
The local score is the share of similarity going to that clan.
Call the change in score **x**.

Holding out each unit and all its dates, the fourth click reduced
mean squared distance from a local score of one for **all 11 units**.
The average fell from .22571 to .09282 in EC1 (nine units, 78 dates)
and .08593 to .04286 in EC2 (two units, five dates). Clan labels
themselves reflect repertoires. This checks the cue against the
catalogue. It cannot show how a whale recognizes a caller.

## What happened to the tag wearer?

At the fourth click attributed to a nonwearer A on B's tag, predict
how much B's acceleration vector will change **two to four seconds
later**. Measure the root mean square of successive changes per
sample, multiply by sample rate and take the natural log, adapting
[T-37](../current/entry-motion.md) with the
[three tag axes](../../SOURCES.md#s18-tag-fields). Rotation, vibration and tag
movement can all contribute. This does not measure attention.

Shared activity could explain both whales' behavior. The history
forecast H uses B's earlier movement, depth and pitch, both roles'
recent calling, all three gap lengths, total span and the local
score at click three. Subtract `ln(1.25) × x` from H. For example,
a score rising from .3 to .8 predicts about 11% less movement.
Repeat uses B's last two seconds unchanged.

| Reused dates | Windows better / scored | Dates better / scored | Repeat | H | H with cue | Change in error vs H |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| EC1 development | 327/664 | 2/7 | .41194 | .43009 | .44201 | +2.77% |
| EC1 later | 87/162 | 3/5 | .43662 | .34574 | .35633 | +3.06% |
| EC2 | 27/43 | 1/1 | .50104 | .54113 | .51607 | −4.63% |

Lower mean squared log error is better. Average within date, then
give dates equal weight. Leave out each development date for fitting
and scaling. Fit on all seven for the other two sets after the
[freeze](https://github.com/Waland2/whales2human/commit/92d216ddf58e5a4a654520b8dd0e08016528903c).
The six [spent dates](../../experiments/README.md#which-recordings-count)
were a fixed replay. One lacked usable roles. Neither replay informed
the rule. A nonpositive saving in either EC1 set with ≥40 windows
on ≥4 dates retires it. Both failed, even though most later windows
improved. Some misses were much larger than the gains.

| Date · tag | Windows | Lowered forecast | Improved | H | With cue |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 · 106a | 10 | 8 | 4 | .35663 | .37615 |
| 2014-04-24 · 114b | 14 | 14 | 6 | .60604 | .62844 |
| 2014-04-29 · 119b | 27 | 19 | 10 | .38276 | .37441 |
| 2015-03-02 · 061b | 328 | 242 | 181 | .43896 | .43152 |
| 2015-03-19 · 078a | 52 | 46 | 24 | .31726 | .33075 |
| 2015-03-26 · 085a | 87 | 73 | 53 | .32943 | .32958 |
| 2015-03-31 · 090b | 146 | 135 | 49 | .57952 | .62320 |
| 2015-04-01 · 091b | 48 | 47 | 27 | .38770 | .38127 |
| 2015-04-07 · 097a | 15 | 15 | 9 | .18321 | .18287 |
| 2015-04-10 · 100b | 60 | 59 | 26 | .34370 | .36964 |
| 2016-04-24 · 115b | 23 | 22 | 19 | .28114 | .28076 |
| 2016-05-12 · 133b | 0 | — | — | — | — |
| 2016-05-13 · 134a | 16 | 15 | 6 | .53296 | .56713 |
| 2016-04-12 · 103a, EC2 | 43 | 42 | 27 | .54113 | .51607 |

Two calls in the same section on 10 April illustrate the problem.
At [S19A](../../SOURCES.md#s19a-retagged-deployment) row 3048,
the local score rose .521 → .990. The update predicted .90 times
the history estimate, but the measured activity was **3.33 times**
that estimate. At row 3072 the score rose .446 → .898. A similar
adjustment helped because activity was only .45 times the estimate.
Row numbers count the header as one.

## Did the particular call matter?

On the EC2 day, **42/43 updates lowered the forecast**. The first
one (row 3094) lowered it by 15%. Keeping just that adjustment all
day, with a fresh H each time, gave .49952 versus .51607 using each
call's own adjustment. The current cue won on 19 of 42 subsequent
windows. On row 3119 it moved the forecast down 4% when measured
activity was over four times the history estimate.

This first-call check was added after seeing EC2. It also beat the
current adjustment on both EC1 sets (.43442 and .34908), though H
alone beat both. Applying the same cue directly to Repeat instead
gave .40289, .44188 and .49202. That helped early and on EC2 but
hurt on the later EC1 dates.

The failure on EC1 cannot be fixed by just shrinking the adjustment.
For any strength k ≥ 0, the saving from H − kx is
`2k mean[x(H − observed)] − k² mean[x²]` using the same date
weights. The first mean was **−.01105 and −.01898**. Every positive
k raises error for these fixed H forecasts. On EC2 even choosing k
in hindsight gave .50017 at best, barely below Repeat.

| Check · positive savings favor the cue | Early EC1 | Later EC1 | EC2 |
| --- | ---: | ---: | ---: |
| H error minus updated error | −.01192 | −.01059 | +.02506 |
| Drop one date, fixed predictions | −.01530 to −.00662 | −.01485 to −.00469 | — |
| Omit largest training day, 061b, and refit | −.01238 | −.01079 | +.02544 |
| Hold out wearer names together | −.01938 | −.01063 | +.02506 |
| Activity in last 2 s ≥ previous 2 s (396, 99, 19) | −.02099 | −.01223 | +.03799 |
| Actual saving minus exact mean over section shifts | −.00088 | −.00079 | +.00600 |
| Random shifts matching or beating actual, of 999 | 650 | 688 | 160 |
| Replace K and P with another pair, as good or better out of 54 | 54 | 54 | 2 |
| Same comparison matching RMS adjustment size | 50 | 48 | 8 |

Cyclic shifts move x within recording section while keeping history
and outcomes fixed. They preserve the sequence around the cycle but
can break relationships with H. Removing each section on 103a left
+.01216 to +.03153. Eight sections cannot give uncertainty between
EC2 dates. Resampling whole date scores 10,000 times gave central
95% ranges of −.02516 to +.00051 and −.02561 to +.00280 on EC1.
Both include zero. Wearers repeat and fits share training dates. This
rejects the forecast under its rule, without establishing a general
harmful effect.

## Who was recorded?

Use [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
local roles and starts, one tag per date. B is the wearer. A pools
other roles. These labels are independent of our movement score but
remain retrospective. We assume the same file origin for
[Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) tag
measurements and marked arrivals. Use 10 Hz except 12.5 Hz on 134a.
Omitting it still gave −.00469 later. End 30 seconds before known
release flags. Other dates lack that protection. The sampling grid,
processing and travel time limit timing precision.

Following [T-366](local-turn.md), treat the clan as known recording
context. The catalogue links 2,311/2,423 and 580/589 rows to EC1,
and 134/134 on 103a to EC2. Among linked rows no other clan appears.
The remaining rows inherit the day's context. This cannot assign an
individual's clan. The EC2 day and its recording conditions are
inseparable.

| In order | Early EC1 | Later EC1 | EC2 |
| --- | ---: | ---: | ---: |
| Sections / rows / reconstructed clicks | 101 / 2,423 / 13,854 | 42 / 589 / 3,292 | 14 / 134 / 659 |
| Invalid fields or disputed credit | 57 | 169 | 0 |
| Wearer anchors | 801 | 137 | 47 |
| Short opening or gap under 15 ms | 53 | 2 | 8 |
| Competing start / blocked history | 354 / 20 | 50 / 8 | 11 / 0 |
| Competing click / possible earlier copy | 61 / 2 | 14 / 0 | 2 / 0 |
| B mark in last half second | 160 | 22 | 12 |
| Within four seconds of a kept cue / sensor coverage | 231 / 20 | 25 / 0 | 11 / 0 |
| Scored sections / windows | 70 / 664 | 25 / 162 | 8 / 43 |

All 157 rows on 133b lack focal flags. No substitute tag. Require
complete positive intervals, agreement of role and focal flag, and
block conflicting wearer credits on simultaneous tags in either
table, including in histories. Check equal counts ≥4 with all gaps
within 2 ms. Screen for competing clicks within 2 ms by click four
and earlier matching openings within a second. Missing marks do not
establish silence. A return call is never required.

All 826 EC1 cues matched a nonwearer opening in S01. The
[T-297](../current/pair-range.md) two-tag check found a complementary
wearer label for 46 early cues. The update lost on each date (5 on
119b, 2 on 078a, 39 on 090b), saving −.02962 on average. On 14 later
links, all on 091b, it saved .00089. EC2 had no second view. Matching
two annotations of one call cannot verify the caller or the direct
path. We cannot infer that B heard A.

Codex chose the question and wrote both calculations. A separate
[reconstruction](../../experiments/clan_pause_check.py) using decimal
timestamps, scalar vector distances and augmented least squares
recovered all 869 windows, local scores and forecasts within 10⁻¹².
This checks the arithmetic on reused observations. A decisive new
test needs multiple dates per clan, prior group assignments,
independently localized callers and both directions of change within
a bout at comparable movement. Compare each call with the first
adjustment of the bout and with simply repeating movement.

## Does a change between calls help?

**A shift away from the local rhythm failed to predict more movement.**
This [follow-up](https://github.com/Waland2/whales2human/commit/c8bc0bdbea395b5f9d21d3be3f00e0f88a380099)
uses the same outcomes, all already seen. The earlier question concerned
a change *within* one call. Here both calls have reached click four.

For each of the original windows, look back at most 12 seconds from
A4 for the latest start before A from the same
[S19A](../../SOURCES.md#s19a-retagged-deployment) role in that section.
Apply the same opening checks, without the spacing and sensor tests
for the earlier call. Require its fourth click before A and no
overlapping marks from it through A4. Never skip an unsuitable
predecessor. The role may pool several animals.

Subtract the current local score from the previous one to get **d**.
A drop from .9 to .1 predicts about 20% more movement than history, since
we add `ln(1.25) × d` to H. Refit H on these pairs, including the
previous three log gaps, previous score, time since the previous start
and distance between the two log-gap vectors. This lets recent motion,
the earlier call and the size of a rhythm change compete with its
direction relative to the clan.

| Same split and error measure | Improved pairs | Improved dates | Repeat | H | With change | Reverse | Prior score fixed at .5 in update |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Early EC1 | 190/385 | 3/7 | .384245 | .473307 | .477610 | .470432 | .491493 |
| Later EC1 | 55/106 | 1/5 | .494616 | .363305 | .363351 | .363364 | .341956 |
| EC2 | 13/24 | 0/1 | .505094 | .465152 | .466232 | .464892 | .458663 |

Both EC1 samples met the original support rule. The later loss is
effectively a tie. The [frozen replay](https://github.com/Waland2/whales2human/commit/a2d092aeb976348350abb93c194dde234e2a53f0)
also lost on the single EC2 day. Using the change to adjust Repeat
instead gave .388503, .494094 and .505687. Only later EC1 improved.

| From the 869 windows | Early EC1 | Later EC1 | EC2 |
| --- | ---: | ---: | ---: |
| No previous start of that role | 140 | 29 | 16 |
| Prior opening short / competing start / collision | 10 / 77 / 20 | 0 / 16 / 4 | 1 / 1 / 0 |
| Prior recent B mark / disputed history | 31 / 1 | 6 / 1 | 1 / 0 |
| Retained sections / distinct calls / pairs | 57 / 620 / 385 | 23 / 147 / 106 | 5 / 38 / 24 |
| Less / more like local clan | 197 / 188 | 58 / 48 | 12 / 12 |
| Median absolute change | .0255 | .0027 | .0076 |

A call can be part of two pairs. The [replay](../../experiments/README.md#t-1026-clan-dialect-and-movement)
prints all dates, misses and exclusions. A second implementation
recovered every pair, score and forecast within 10⁻¹².

### How often did the closer clan actually change?

Just **14** scores fell from ≥.5 to <.5. Only six of these updates
helped. Thirteen went the other way and five helped. All 27 occurred
on three dates (114b, 2 pairs · 061b, 22 · 090b, 3). On 2 March 2015,
rows 670 → 672 fell from .901 to .040. The update predicted 1.21 times
H's activity estimate and B showed **0.42 times** that estimate.
Rows 1145 → 1146 fell from .978 to .059 and movement reached 1.73
times the estimate. The same direction gave opposite outcomes on one
day. These crossings describe the score. They cannot demonstrate
deliberate dialect switching or familiarity to the wearer.

On EC2 all openings stayed above .5. One pair (3116 → 3118) accounts
for 98.4% of the sum of squared changes. The first opening barely
matched either repertoire. Both similarities were below .000002,
so adding .0001 to each pulled its score toward a tie (.504).
The next opening scored .945. Dropping just this pair turns the EC2
loss into a small gain. There is no reliable test of a response to
crossing the boundary on that day.

### Could shuffled calls do as well?

Rotate d across the eligible pairs for the same role within a section.
This preserves its order around a cycle and keeps the wearer's history
and movement fixed. It can change how the cue relates to that history.
Positive savings favor the update.

| Check | Early EC1 | Later EC1 | EC2 |
| --- | ---: | ---: | ---: |
| H error minus updated error | −.004303 | −.000047 | −.001080 |
| Changes movable by rotation | 361 | 96 | 22 |
| Rotations at least as good / 999 | 837 | 209 | 365 |
| Drop one date (one section in EC2) | −.00551 to −.00291 | −.00050 to +.00018 | −.00272 to +.00119 |
| 95% bootstrap of date means | −.00893 to +.00009 | −.00068 to +.00087 | — |
| Refit without 061b | −.003665 | +.000008 | −.003324 |
| No prior trend in predicted direction (196, 53, 13 pairs) | −.005400 | +.000995 | −.003314 |
| Omit largest change after inspection | −.003811 | +.000147 | +.001616 |

Two checks gave mixed results. First, 23 early pairs had
[T-297](../current/pair-range.md) links for both openings. They saved
+.000371 with equal date weights. Two dates supplied one pair each.
The other 21 pairs on 090b lost .001803 on average. Six later pairs on
one date saved .000054. **None of these 29 pairs crossed .5.**

Second, we allowed each gap to vary by 2 ms in either direction,
bounding both local scores separately. This sensitivity check was
added after the early result. The direction was secure under those
bounds for 199 early pairs (−.008760), 26 later pairs (+.010822) and
eight EC2 pairs (−.004342). The later gain depended on one pair on
115b (+.034692). The other dates averaged +.000395 on eight pairs
and −.002622 on 17. Three dates fall below the support rule.

### What do the additional EC2 dates establish?

[Diamant et al.](../../SOURCES.md#s82r-recording-identifiers) link
814 historical EC2 entries to 40 recordings on five dates. All lack
a start time, tag, role and nonzero individual ID. On 103a their
workbook agrees with all 134 S19A roles and matches each start
within 0.1 ms.
The extra entry (key 8045) is a single click outside the relevant
histories. Key 8101 has three clicks in S01 and four in the workbook
and S19A, with a final gap of 0.5 μs. Neither qualifies.

The [Vachon et al. catalogue](../../SOURCES.md#s28v-caribbean-repertoires)
adds recordings with unit labels. It has no per-call start times or
speaker identities. We used the same acoustic score and the
[historical clan assignments](../../SOURCES.md#s358g-unit-labels)
for exact single-unit labels A, J, N and K in 2019–20, withholding
each target unit and its dates from the reference. A separate
[check](https://github.com/Waland2/whales2human/commit/29d9a7248b78e95094db252320bca1b1bebe2ae9)
used two units missing entirely from the reference. Supplementary
Table S3 puts H and X in EC2. We used all H and X rows from 2018–19.

| Clan and units | Qualifying / rows | Dates improved | Error at click 3 | Error at click 4 |
| --- | ---: | ---: | ---: | ---: |
| EC1 · A, J, N | 484/519 | 6/7 | .24645 | .09435 |
| EC2 · K | 231/231 | 4/4 | .08533 | .01837 |
| EC2 · H | 328/329 | 1/1 | .08802 | .03986 |
| EC2 · X | 373/373 | 2/2 | .05805 | .00928 |

The only reversal was unit A on 30 April 2019 (.41090 → .41930).
On **all seven additional EC2 dates**, the fourth click improved
the fit to the catalogue clan. These data test resemblance, with
group labels partly based on acoustic evidence. We cannot reconstruct
turns from row order or tell which individual heard a call. The
missing test is a set of independently located caller–wearer pairs
in both clans where well-matched openings favor opposite repertoires
on successive calls. Count those opportunities before scoring movement.

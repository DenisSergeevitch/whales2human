# T-971 · Timing given the previous noise class

[PR #971](https://github.com/DenisSergeevitch/whales2human/pull/971)
by @weals-theater with OpenAI Codex · [exploratory sequence](../../experiments/noise-carry-plan.md)
· [reproduce](../../experiments/README.md#timing-given-the-previous-noise-class)

**Ten of eleven changes are the first change within the available
sequence.** Requiring both classes to have been seen before predicting
almost entirely removes the outcome of interest. Including first changes,
the interior positions still fail to improve on duration and activity
when the model knows the preceding noise label.

## Corrected comparison after review

The original #591 screen compared the first four gaps after rounding
to 0.1 ms. The maintainer found repeated cross-tag credits that passed
that screen. Among the 1,198 otherwise eligible openings, flag **both**
wearer credits when tags differ on the same date, counts match and
every corresponding gap differs by less than 2 ms. Compare unrounded
workbook intervals, including those after click five. This retrospective
check concerns the retained openings. It cannot certify the 53 shorter
history rows or establish who called.

For example, on 29 April 2014 rows 8439/8534 in `allcodas` differ by
1,870.1579 s in onset (119a minus 119b). All four gap differences
are below 0.18 ms. Rows 8440/8535 and 8441/8536 have the same lag
to four decimals. Both tags credit their wearer.

To reproduce the reviewer's 68 exclusions, additionally require
the onset lag to be within 1.5 s of the [T-244](vowel-move.md)
alignment. Use A minus B values of 1,870.161, 1,449.715 and
2,000.202 s for 119, 090 and 091. This removes 48, 12 and 8
openings on 29 April 2014, 31 March and 1 April 2015 respectively.
Our full screen makes no clock exception. It finds 37 matching
pairs involving **71** distinct openings. Three additional 091b
rows match rhythms on 091a despite missing that alignment by more
than 7,000 s. This illustrates the cost of screening on rhythm alone.

Delete flagged starts from activity history too, rebuild predecessors,
rotations and weights, then refit all folds. All rows below use 11
test dates and 13 names. Losses are bits with the prior-class log odds
fixed. The added slopes use the same penalty as before.

| Screen | Openings | Pairs / bouts | 00 / 01 / 10 / 11 | Base | Full | Shift |
|---|---:|---:|---|---:|---:|---:|
| Original | 1,198 | 1,049 / 143 | 723 / 6 / 5 / 315 | .043038 | .043161 | .043189 |
| Review replay, aligned | 1,130 | 997 / 129 | 698 / 6 / 5 / 288 | .044214 | .044322 | .044393 |
| Full 2 ms screen | 1,127 | 994 / 129 | 696 / 6 / 5 / 287 | .044278 | .044388 | .044458 |

Both screens preserve the 196 mixed-bout targets, the 103 with both
classes already observed, and all 11 changes. On the full screen,
the table scores .044551. With a penalized prior class the ridge
loss rises from .285888 to .287178. With fixed odds, added timing
costs .000049 to .000203 bits across the 11 date-deletion refits.
Holding out all dates of each name raises loss from .044374 to
.044496. The 0.01 bit improvement still fails.

## Original reconstruction before the 2 ms correction

The remaining numbers preserve the original replay for comparison.
Use the full screen above for the revised predecessor result.

### What was available before the opening?

[@kolascoco's #591](https://github.com/DenisSergeevitch/whales2human/pull/591)
uses mixed bouts retrospectively. We reran the [original](https://github.com/kolascoco/whales2human/blob/524bc6cd392f87dcae3707251426fcf1d7db5a8d/experiments/noise_gaps.py)
and independently read the [S82R workbook](../../SOURCES.md#s82r-recording-identifiers)
(Diamant et al., 2026). As in #591, match sw061b00 recording identifiers
to [S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al., 2024)
by onset, checking the first gaps. Credit the Dominica Sperm Whale Project
for field collection. These are the same recordings. [#930](https://github.com/DenisSergeevitch/whales2human/pull/930)
compares two past label histories after at least three previous marks.
Here a single predecessor suffices and we test current acoustic timing.

Start from 1,430 role-one marks. Exclude one missing focal flag, 31
missing labels, 47 uncertain identities or keys, five ambiguous starts,
79 cross-tag gap matches and 16 clock or tag failures. Retain 1,251 for
activity history, then remove 53 short openings. The 1,198 remaining
have four positive intervals. Ten mixed bouts contributed 196 of these
with 82 marked positive. At click five, the model in #591 predicting
the current URN entry scored 1.221454 bits per opening against 1.194581
without interior timing. A fixed half scores 1. Equal weight goes to
dates, names within date, bouts within name, then starts within bout.

Keep those predictions and original weights. Assume earlier URN classes
are available once their fifth click precedes the current start. There
were no unfinished predecessors. Requiring one recording identifier in
addition to date, name, tag and bout leaves the same 103 past cases.

| When are both classes known? | Targets | Original weight | Contribution to excess loss in bits |
|---|---:|---:|---:|
| Before start | 103 | 35.91% | 0.006410 |
| Only with current answer | 10 | 6.97% | 0.001096 |
| Needs later answers | 83 | 57.12% | 0.019368 |

The 93 cases needing current or later answers account for 76.15% of the
excess loss. This decomposition retains the retrospective estimand.
Reweighting only the 103 past cases gives 1.18146 vs 1.20003.
Training instead on all eligible starts outside the test date gives
1.34915 vs 1.34297. The sign flips, but only three dates and two names
remain. All 21 targets on 31 March 2015 disappear. Repeating the last
eligible class is correct 102 times out of 103.

### Include the first change

Of 1,198 openings, 149 lack a previous eligible opening within the same
recording, date, name, tag and bout. The remaining 1,049 have 321 ones,
143 bouts, 13 names and 11 dates. Counts for 00, 01, 10 and 11 are
723, 6, 5 and 315. The 11 changes occur in ten bouts, three names and
four dates. Only 26 March 2015 contributes a second change.

Fit on other dates only. A table estimates the current class given
the previous class by adding one count to each cell. For ridge logistic
regression add the previous class to log opening span, log one plus
prior minute count, and log one plus seconds since the most recent
start in that minute (60 if absent). The full model adds three internal
click positions divided by span. Shift just those three positions one
opening forward around each original bout as a negative control.
The wrap uses future information. Standardize from training rows,
penalize squared slopes by 0.05 as in #591 and weight rows equally
during fitting. Use hierarchical weights for scoring.

| Held out | Table | Ridge base | Ridge full | Shift | Fixed odds base | Fixed odds full | Shift with fixed odds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Date | .043312 | .284967 | .286209 | .286727 | .043038 | .043161 | .043189 |
| All dates of each name | .043794 | .289270 | .290593 | .291033 | .043463 | .043619 | .043605 |

Penalizing the previous class slope makes the table look exceptionally
strong. After this comparison we fixed the training table log odds
as an offset and fitted only standardized predictor slopes, with the
same penalty and no intercept. Most of the difference vanished. Timing
still costs 0.000122 bits against the offset baseline. Removing each
date and refitting all folds gives costs from 0.000076 to 0.000193.
Even the small gain over the table reverses without 26 March 2015.
The planned gain of 0.01 bits failed.

The table alone does badly on the 11 changes, scoring 6.403 bits vs
0.02087 on continuations. With fixed odds, the full model scores 6.368
on changes and 0.02100 on continuations. These are separate diagnostic
averages conditional on the answer. They cannot be used as selection
rules. There are too few changes to conclude that no information exists.

The fifth-click availability assumption cannot be verified. Whole-day
matching screens and known annotations still condition eligibility.
Workbook identity and label persistence can reflect recording or
annotation practice. This does not establish hearing, exposure,
behavioral response or a live forecast. New timed exposure transitions
with independently known label availability would test that question.

Codex checked the original XML extraction and Newton fits against a
separate workbook reader and score-equation solver. The independent
transition calculation and the fixed-odds check agreed within 0.000001
bit. No source rows or models are included.

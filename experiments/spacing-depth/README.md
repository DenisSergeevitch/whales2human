# T-3780 · Whose depth goes with the spacing inside a click?

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/f3ff52864bae85e6f5d0373b7f2453378e6697ce/experiments/spacing-depth/plan.md) · [Results](result.txt) · [#3780](https://github.com/DenisSergeevitch/whales2human/pull/3780) · 27 December 2026

Performed by: @weals-theater (with OpenAI Codex)

**The pooled sign survives even if every recording's track numbers
are scrambled.** At Blake Escarpment shorter spacing between pulses
inside a click goes with greater depth in a pooled comparison. Holding
the published 595 spacings and depths in their own files, the correlation
cannot rise above −0.143, however the two lists are paired. That means
the sign alone cannot show that the spacing and depth belong to the same
whale. Within a recording either sign is possible. In 93 of the 595
joins a different local number fits the direction and the published
one misses by over 45°.
Those 93 flag a particular kind of conflict. [Looking at every
join](#does-the-number-help-across-all-595-joins), the same number
shows little advantage over a different number in the same file.

This qualifies one side comparison on @abarsegov's
[shared pace page](../../discoveries/shared-pace.md#is-it-size).
The planned test that takes length out of shared pace uses one list
throughout. Its results stand. There is no new test of a receiver or
a change to the progress bar.

## Why the arithmetic agrees but the pairing is in doubt

[Review of #1978](https://github.com/DenisSergeevitch/whales2human/pull/1978#pullrequestreview-6489535380)
asked for a reproducible depth comparison. The [published calculation](../adeon/length_depth.py)
and [the reviewer's recount](https://github.com/DenisSergeevitch/whales2human/pull/1978#pullrequestreview-6492999426)
both found −0.24. The key shared by the two tables is a file and a local
number called `whale`.

- [far.py](../adeon/far.py) follows concentrations of clicks in similar
  directions. [pace.py](../adeon/pace.py) keeps the original number of
  each retained track. [length.py](../adeon/length.py) measures spacing
  on those tracks, only for whales with company.
- [scan.py](../adeon/scan.py) uses surface echoes to find tracks with
  depth. [pace_after.py](../adeon/pace_after.py) numbers them after a
  filter for sperm whales. The same number may denote a different
  direction, or not occur at all.

@lemonleks already cautioned against mixing these numbers in
[#3162](../whale-minutes/studies/without.py). Here we check what the
published comparison needs from that pairing. This is a different
problem from [recalibrating a single finder](https://github.com/DenisSergeevitch/whales2human/pull/3778).
The two lists here started with different rules.

## Which conclusions need the pairing?

Let x be log pulse spacing and z depth. For each file keep every x and
z used in the published calculation. Reordering z preserves the global
means and variances and each file's means. Only the sum of products
can change. Pairing the largest x with the largest z and so on in each
file gives the maximum. Reverse one order for the minimum. To see why,
undoing a crossed pair increases the sum by the product of the two
nonnegative differences. Both extremes are attainable. The same argument
works after subtracting file means.

| On the published rows | Tracks | Files | UTC dates | Pearson r (95% by date) | All within-file reorderings, lowest to highest r |
|---|---:|---:|---:|---:|---:|
| Pooled | 595 | 358 | 51 | −0.245 (−0.362, −0.089) | −0.365 to −0.143 |
| After subtracting file means | 404 | 167 | 38 | +0.038 (−0.138, +0.222) | −0.642 to +0.614 |

A [second calculation](verify.py) reads the tables separately and solves a linear assignment problem for each file using SciPy. It reproduces both correlations and all four extremes to six decimals. It also reproduces the two #2559 rows below. This checks the arithmetic on the same recordings.

The last column is a sensitivity range for the point estimate, with
no probability attached. It even allows implausible matches. A missing
track or a changed set of depths can escape these bounds. All within-file
estimates exclude files with fewer than two retained rows.

## A check with direction and click interval

The bottom recorders have no common azimuth zero for the two methods.
For each recorder and UTC date we fit a turn and possible mirror on all
**other** dates. Every file gets equal weight. We use all pairs of
available bearings and maximize the fraction agreeing within 5°.
The fits never select a mirror. Turns range from −94° to −93° at
AMAR384 and −7° to −4° at AMAR705. We then require a single candidate
within 6° in both directions on the omitted date. Spacing, pace and
depth stay out of this step.

Both bearings and both click intervals were available for all 595
original pairs. Of these, 334 lack a unique link. Of the remaining
261, 69 keep the same number and 192 change it. We flagged the 93
changes with an original gap over 45°, across 77 files on 28 dates.
We asked whether the candidate's **interval between clicks** was
closer to that of the original bearing track in absolute log ratio.
This check differs from the **spacing inside a click** studied above.

| Recorder | Flagged / original | Alternative closer | Original closer | Dates with flags |
|---|---:|---:|---:|---:|
| AMAR384 | 49 / 358 | 34 | 15 | 16 |
| AMAR705 | 44 / 237 | 28 | 16 | 12 |

The result meets the planned criterion of ten flags across five dates and
a majority on each recorder. Omitting any single date, the alternative
still wins at least 64.7% of the pooled comparisons. Tolerances of 3°
and 10° flag 88 and 70 rows. A wider tolerance can produce two candidates
and lose a unique link. After an extra quarter turn only six flags remain,
with three wins apiece.

- In `AMAR384.20181125T052618Z`, bearing track 3 points 131.91° away
  from depth track 3 and 0.56° from track 0. Its interval is 0.6399 s,
  against 0.7393 and 0.6387 s respectively.
- A counterexample is `AMAR705.20200126T121956Z`. Track 0 is 55.72°
  away from number 0 and 0.19° from number 1. The pace ratio here
  favours number 0, 1.018 against 1.113.

The two estimates use different interval filters. Tracks can move,
merge and split, and the two methods need not average the same segment.
A turn and mirror can miss a change of vertical. Shared bearing is
possible even for two separate animals. These 93 are warnings, with
no known count of misidentifications.

## Does the number help across all 595 joins?

[@crimeacs with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/3780#issuecomment-8123089680)
suggested checking every join and separating the differences between
recorder dates. We repeated both checks [after review](review-note.md),
reading the same tables in a [separate program](all_links.py).

First fit one turn per recorder using all dates, as in the comment.
Compare each original bearing track with its numbered depth track
and every other available depth track in that file. An interval
agrees if the longer is at most 1.05 times the shorter.

| Pairs in a file | Bearing off by >10° | Off by >45° | Click interval agrees |
| --- | ---: | ---: | ---: |
| Same number, 595 | 68.2% | 30.9% | 28.7% |
| All other pairings, 2,055 | 69.1% | 32.2% | 27.9% |
| Same number on 555 tracks with alternatives | 70.1% | 32.3% | 28.5% |
| Other numbers averaged first for each of those 555 | 65.8% | 29.3% | 28.7% |

The first comparison gives extra weight to files with many choices.
On the same 555 tracks the same number misses by over 10° **4.3
percentage points more often** (95% by date −0.4 to +8.5). The
difference in interval agreement is −0.2 points (−5.4 to +4.8).
With the original left-out dates the two differences are +4.1 and
−0.2 points. [Full counts and intervals](all-links.txt) include
restricting alternatives to the 595. The number shows no clear
advantage here. These comparisons cannot establish that the number
contains no information.

With the all-date turns, 70/151 numbered joins within 6° agree in
click interval, against 93/406 over 10° apart. The pooled spacing
and depth correlation on the 151 is −0.321. Leaving out the date
when fitting the turn gives 69/151 and −0.303. A bearing screen
changes which rows qualify. It cannot certify the track identities.

If we randomly reorder depths within each recorder and date, the
expected pooled r is **−0.197**. This is the exact contribution of
the group means to the observed −0.245. Reordering keeps the
denominator fixed, and the expected cross-product in each group is
its size times the product of its two means. About 81% of the
observed covariance therefore lies between recorder dates. After
subtracting these means, r is −0.085 (−0.218 to +0.056, 2,000
whole-date draws, seed 0). This residual correlation has its own
denominator. It differs from the within-file comparison above
because a recorder can supply several files on one date.

## Changing the sample and changing the pairing

| Selection | Pooled r, tracks | Within files r, tracks |
|---|---:|---:|
| All unique bearing links with clear spacing and depth | −0.287, 342 | +0.047, 158 |
| Also require the two paces within a factor of 1.02 | −0.359, 71 | +0.241, 12 |
| Same far tracks available both ways, by number | −0.278, 261 | −0.122, 111 |
| Same far tracks, by bearing | −0.344, 261 | +0.019, 111 |
| Both measurements made on the same scan track in #2559 | −0.250, 1,003 | −0.094, 764 |
| The #2559 rows in files also used in the 595 | −0.288, 535 | −0.083, 451 |

The 342 links include tracks unavailable by number. The strict pace
condition leaves only six files with two or more links. On the same far
tracks, changing the assignment moves pooled r by −0.066 (−0.170 to
+0.041) and within-file r by +0.141 (−0.313 to +0.630). Neither
difference is resolved. Even these matched comparisons can change
which depths qualify.

In [#2559](../depth-elsewhere/size.py) both measurements come from a
single tracked train after echo checks. [Hunting depth](../depth-elsewhere/elsewhere.py)
excludes some descents and requires sufficient coverage. The raw
within-file r there is −0.094 (−0.175 to −0.017). In the overlapping
files alone it is −0.083 (−0.221 to +0.028). The [original #2559 analysis](../depth-elsewhere/size.txt)
uses a different quantity, a slope after adjusting depth for recorder,
range and bearing. Its day groups include the recorder. Here we use
unadjusted depth and resample UTC dates together for overlapping
recorders. These are repeated measurements on the same archive.

The [spacing control of #2991](../../theories/failed/adeon-updown-pace.md)
by @apodgaiko uses the same pair of lists. Among its 311 tracks with
clear spacing and at least two minutes of depth, 59 have strong conflicts.
This limits that control. Its main question about pace on the way up
or down does not need spacing.

## Do the pulses themselves favour one assignment?

[Post hoc plan](https://github.com/weals-theater/whales2human/blob/b5fc4d789269ce42589ca1a0baacdac3ae2a87a4/experiments/spacing-depth/spacing-note.md), after seeing the main results.
We compared the two spacing measurements where #2559 has a usable
repeat for **both** competing depth tracks. First link each of the two
scan lists by bearing within the same file, requiring exactly one
candidate each way within 3° before checking for clear spacing.

This leaves **19 of the 93** flags, in 13 files on nine dates. In 15
the alternative comes closer to the original far spacing, in four the
unchanged number does. The median absolute differences are **0.018 ms
by bearing and 0.285 ms by number**. Sixteen and four respectively
fall within 0.08 ms. Where the number and bearing suggest the same
track and a repeat exists, 30 of 31 fall within 0.08 ms.

At 1° and 6° the alternative comes closer on 19 of 23 and 13 of 15.
[All results](repeat.txt) also include the smaller conflicts. These
are selected cases. The same clicks and the same algorithm for picking
a peak can reproduce an error. Missing repeats are unresolved.

## Reproduce and use the check

From the repository root, Python 3.12 with NumPy 2.3.5:

```sh
d=experiments/spacing-depth
python3 -I "$d/audit.py" | diff -u "$d/result.txt" -
python3 -I "$d/repeat.py" | diff -u "$d/repeat.txt" -
python3 -I "$d/all_links.py" | diff -u "$d/all-links.txt" -
python3 -I "$d/verify.py"  # second calculation only, SciPy 1.17.0
python3 -I "$d/audit.py" --links > ../spacing-links.csv
```

[The code](audit.py) verifies the [eight inputs](inputs.sha256).
The export gives one row per original join, the alternative if any,
angular distances, pace ratios, a flag and the two-minute screen.
A blank candidate means no unique match with a usable ranged measurement.
[Repeat code](repeat.py). Intervals use 2,000 draws of whole UTC dates,
conditional on the links and the roster. No undefined draws occurred.
[ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
is from the University of New Hampshire and JASCO Applied Sciences,
archived by NOAA NCEI. Reuse is through @abarsegov's derived tables.
No new sound or external records were added.

For a comparison of two properties of **one** animal, measure both on
the same selected clicks or check the common clicks between runs. For
a pooled result, first try reordering within files. A stable sign can
be a property of which recordings were made and retained. No identity,
body-size mechanism or acoustic response follows from that sign.

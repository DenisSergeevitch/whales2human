# These seven encounters of Norwegian tags sit nearer the clock world on shared hunting time

@lari4 · [#5677](https://github.com/DenisSergeevitch/whales2human/pull/5677) · T-5677 · 2 January 2027 · Exploratory · [plan](plan.md) · [program](pairs.py) · [tests](test_pairs.py) · [table tests](test_table.py) · [output](pairs.txt) · [tables](tables.md) · [recount](recount.txt) · [first output](pairs.first.txt) · [one clock error per pair](clock.txt)

*Grok (grok-4.7-build) wrote the plan with its predictions, the program, the tests, the tables and this page, in two sessions from two briefs. Claude Code (Fable 5.2) wrote the briefs, which fixed the figure, the unit, the comparison, the reading rule and what is not computed; ran the measure between the two sessions and again after a correction, each time twice with the same bytes; read the logs of both sessions (in the first, only the tests and the census were run before the plan and the program were committed; no push, no network); and wrote [the recount](#counted-once-more) and, after a review, the correction of the shift set, `clock.py` and the section [Corrected after a review](#corrected-after-a-review). No person recounted anything.*

The question, from the plan, is where these encounters sit between the clock world and hunts locked by number. The figure is shared timing of hunting: of a caller's kept buzz starts, the share that fall inside a hunt of the listener. Position 0 is that listener's mean share when a stranger's buzzes keep their time of day. Position 1 is hunts locked by number. An encounter's value is the unweighted mean of the defined positions of its kept ordered pairs. The summary is the median of those values. The plan reads "Nearer the clock world" when that median is under 0.5 and every leave-one-out median is under 0.5.

On the main reading the median of the seven encounters is -0.007150. Five of the seven are under 0.5: `sw19_254a` -0.347530, `sw17_186b` -0.075767, `sw17_182a` -0.042372, `sw05_199c` -0.007150, `sw19_244a` 0.272544. Two of the seven are over 0.5: `sw19_241a` 0.567601 and `sw19_259b` 0.839818. None of the seven equals 0.5. All seven leave-one-out medians of this reading are under 0.5. The highest is 0.132697, from leaving out `sw17_182a`, `sw17_186b` or `sw19_254a`. The rule reads "Nearer the clock world". `sw19_253c` abstains. Its only overlapping pair is one whale tagged twice, and the shared time is 2274.320 s. The same reading is printed for a clock moved -300 s (median 0.102401), a clock moved +300 s (median -0.034987), and the shared time before the first exposure (median -0.007150). Each of those three readings has all seven of its leave-one-out medians under 0.5. The highest of those medians is 0.249932, on the clock moved -300 s.

Two calls in the plan are wrong. The plan's table calls `sw19_259b` "under 0.5". The printed mean is 0.839818, over 0.5. The plan says "Above the whole W0 range: the two ordered pairs `sw19_241a -> sw19_241b` and `sw19_241b -> sw19_241a` only." Those two shares are 0.837093 and 0.826873, under the listeners' maxima 0.966102 and 0.982456. The shares that sit above a listener's maximum are `sw19_245a -> sw19_244a` (0.812500 against 0.752101) and `sw19_259a -> sw19_259b` (0.945946 against 0.870000). The other eight calls match the printed file, including the summary call "nearer the clock world".

The figure is shared timing of hunting. It is not a response. The page claims nothing about a whale answering another, and nothing about distance causing the figure. A high share is what two whales on the same prey patch at the same hour would give, and what one whale tagged twice gives: the abstaining pair prints 35 of 35 in both directions. A low share is what tags kilometres apart give. The plan lists earlier pages on these encounters. This is a description on used dates. It cannot move the progress bar. "Above the whole W0 range" is a weak check on this file, because several listeners have a W0 maximum of 1 and a share of kept buzzes cannot exceed 1. On `sw19_259a` / `sw19_259b` the shift comparison has 34 shifts and 0 of them at or above, which as a rank is 1 of 35. All 34 shifts lie inside one record of 13393.150 s of shared time with 4 hunts of each tag, so they are not 34 separate trials. The first run of the program made half of the plan's shifts, and one clock error inside a pair puts a third encounter, `sw19_244a`, over 0.5 (0.577006) without changing the reading: see [Corrected after a review](#corrected-after-a-review).

## What was measured and on what

The plan states the figure, the reading rule and the predictions. It is frozen above its notes. This page reads the file the measure wrote. It does not compute the pairs again.

The extract is the one T-5605 fixes, source S2648R. The census line of `pairs.txt` is the bench's census. The unit of the summary is the encounter, named by its listener. A caller is the tag whose buzz starts supply the times. A listener is the tag whose hunts are asked about. The window of 120 s is a coverage rule. There is no buzz score, no onset test, and no before-and-after difference.

`position(A -> B)` is the caller's share inside the listener's hunts, minus the listener's W0 mean, divided by the listener's W1 minus that W0 mean. The plan says 0 is the clock world and 1 is hunts locked by number, and that the position is undefined when the denominator is under 0.05. Under is strict. The encounter value is the unweighted mean of the defined positions of the ordered pairs that are kept. A pair is kept when it is not one whale tagged twice, the shared time is at least 3600 s (on the sonar reading, the pair is not named no-such-part), the caller keeps at least 20 buzzes, and the position is defined. The summary is the median of the encounter values. An odd count takes the middle value. An even count takes the mean of the two middle values. Leave-one-out uses the same rule. The plan's reading, in its words:

- "Nearer the clock world" if the median is under 0.5 and every leave-one-out median is under 0.5.
- "Nearer hunts locked by number" if the median is over 0.5 and every leave-one-out median is over 0.5.
- "Between, not settled by these encounters" otherwise. This includes a median of exactly 0.5, a leave-one-out that crosses 0.5, and fewer than two encounters kept.

`table.py` prints the legend below, then the tables. The tables on this page are that print.

Printed by `table.py` from `pairs.txt`. The program reads no other file. A second run writes the same bytes.

Inside is the nearest integer to the printed share times the kept count. Rank is the number of shifts at or above the real share, plus one, over the number of shifts plus one. Plan under 5% is the plan's count, shifts at or above divided by the number of shifts, strictly under 0.05. Rank under 5% applies that cut to the rank instead. A pair with no shift is in neither count.

A pair is in the mean when it is not marked one-whale, it is not too-short (on the sonar reading, not named no-such-part), the reading keeps at least 20 of the caller's buzzes, and the position is defined.

## Census

| rows | rc | buzz | tags | ge50 | dates | years | hours | hmin | hmax | pairs | components | qualifying | hunts | buzz_in | buzz_out |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 37663 | 27606 | 10057 | 44 | 41 | 33 | 7 | 701.53 | 4.12 | 31.84 | 15 | 31 | 29 | 686 | 10038 | 19 |


The overlapping-pair table has one row for each of the 15 pairs. The encounters named in it are `sw05_199c`, `sw17_182a`, `sw17_186b`, `sw19_241a`, `sw19_244a`, `sw19_253c`, `sw19_254a` and `sw19_259b`.

## Overlapping pairs

| Pair | Encounter | Shared s | Hunts | Kept buzzes | Marks |
| --- | --- | --- | --- | --- | --- |
| sw05_199a sw05_199b | sw05_199c | 49442.600 | 11, 12 | 93, 201 | clock-fault:norway-attachment,clock-fault:norway-minutes-apart,exposure-before-cut |
| sw05_199a sw05_199c | sw05_199c | 47828.200 | 12, 11 | 87, 243 | clock-fault:norway-attachment,clock-fault:norway-minutes-apart,exposure-before-cut |
| sw05_199b sw05_199c | sw05_199c | 41381.800 | 10, 9 | 173, 240 | clock-fault:norway-attachment,clock-fault:norway-minutes-apart,exposure-before-cut |
| sw17_182a sw17_182b | sw17_182a | 46334.400 | 12, 3 | 79, 88 | clock-fault:norway-attachment,clock-fault:norway-minutes-apart,exposure-before-cut |
| sw17_186a sw17_186b | sw17_186b | 43409.000 | 13, 13 | 150, 250 | clock-fault:norway-attachment,clock-fault:norway-minutes-apart |
| sw19_241a sw19_241b | sw19_241a | 75298.680 | 23, 20 | 399, 387 | clock-fault:norway-minutes-apart |
| sw19_244a sw19_245a | sw19_244a | 28004.200 | 8, 6 | 208, 80 | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_253a sw19_253b | sw19_253c | 2274.320 | 1, 1 | 35, 35 | one-whale:theories/failed/buzz-cap.md:106-108,too-short |
| sw19_254a sw19_255b | sw19_254a | 24190.080 | 8, 7 | 182, 219 | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_254a sw19_255c | sw19_254a | 21130.000 | 7, 7 | 159, 207 | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_254a sw19_255d | sw19_254a | 19374.570 | 6, 5 | 146, 190 | clock-fault:norway-minutes-apart |
| sw19_255b sw19_255c | sw19_254a | 29554.660 | 9, 9 | 246, 296 | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_255b sw19_255d | sw19_254a | 58830.300 | 14, 11 | 308, 404 | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_255c sw19_255d | sw19_254a | 27799.230 | 9, 7 | 275, 261 | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_259a sw19_259b | sw19_259b | 13393.150 | 4, 4 | 111, 117 | clock-fault:norway-minutes-apart |


## The seven encounters

Seven encounters keep a pair. `sw19_253c` abstains, so it has no mean and it is not in the median. The means below are the values `pairs.txt` prints. They are not recomputed from the pair positions.

Two of the seven means are over 0.5: `sw19_241a` 0.567601 and `sw19_259b` 0.839818. They are over 0.5 on the main reading and on each of the three side readings. The other five means are under 0.5 on the main reading and on each of the three side readings.

Ordered pairs in the main reading with a position over 0.5 that enter an encounter mean are `sw19_241a -> sw19_241b` 0.584451, `sw19_241b -> sw19_241a` 0.550752, `sw19_245a -> sw19_244a` 0.625296, `sw19_259a -> sw19_259b` 0.830100 and `sw19_259b -> sw19_259a` 0.849537. The third of these sits in `sw19_244a`, whose mean is under 0.5 because the other direction is -0.080208. The abstaining pair prints position 1.000000 in both directions. Those two directions are not in a mean.

One direction has no position. `sw17_182a -> sw17_182b` is undefined, denominator 0.022235, on the main reading and on both clock readings. On the reading before the first exposure the denominator is 0.000000. The encounter mean of `sw17_182a` uses only `sw17_182b -> sw17_182a`.

Sixteen ordered pairs in the main reading have a negative position. The table of those pairs is in the next section. Each of them is in an encounter mean. A negative position sits below the clock world, on the side away from hunts locked by number.

## Encounter means

| Encounter | Main | Clock −300 s | Clock +300 s | Before the first exposure |
| --- | --- | --- | --- | --- |
| sw05_199c | -0.007150 (under) | 0.064729 (under) | -0.108253 (under) | -0.007150 (under) |
| sw17_182a | -0.042372 (under) | 0.102401 (under) | -0.129237 (under) | 0.136300 (under) |
| sw17_186b | -0.075767 (under) | -0.124099 (under) | -0.034987 (under) | -0.398046 (under) |
| sw19_241a | 0.567601 (over) | 0.538631 (over) | 0.559265 (over) | 0.754143 (over) |
| sw19_244a | 0.272544 (under) | 0.397463 (under) | 0.232807 (under) | -0.026508 (under) |
| sw19_253c | abstain | not in this summary | not in this summary | not in this summary |
| sw19_254a | -0.347530 (under) | -0.310574 (under) | -0.280889 (under) | -0.182383 (under) |
| sw19_259b | 0.839818 (over) | 0.857156 (over) | 0.669006 (over) | 0.839818 (over) |

Main. Of the 7 encounters with a mean in this reading, 5 are under 0.5, 2 are over 0.5, and 0 are equal to 0.5. Over 0.5: `sw19_241a`, `sw19_259b`.

Clock −300 s. Of the 7 encounters with a mean in this reading, 5 are under 0.5, 2 are over 0.5, and 0 are equal to 0.5. Over 0.5: `sw19_241a`, `sw19_259b`.

Clock +300 s. Of the 7 encounters with a mean in this reading, 5 are under 0.5, 2 are over 0.5, and 0 are equal to 0.5. Over 0.5: `sw19_241a`, `sw19_259b`.

Before the first exposure. Of the 7 encounters with a mean in this reading, 5 are under 0.5, 2 are over 0.5, and 0 are equal to 0.5. Over 0.5: `sw19_241a`, `sw19_259b`.


## Summaries

| Reading | Encounters kept | Median | Reading the rule gives |
| --- | --- | --- | --- |
| Main | 7 | -0.007150 | Nearer the clock world |
| Clock −300 s | 7 | 0.102401 | Nearer the clock world |
| Clock +300 s | 7 | -0.034987 | Nearer the clock world |
| Before the first exposure | 7 | -0.007150 | Nearer the clock world |


## Leave-one-out medians

| Reading | Encounter left out | Median of the rest |
| --- | --- | --- |
| Main | sw05_199c | 0.115086 |
| Main | sw17_182a | 0.132697 |
| Main | sw17_186b | 0.132697 |
| Main | sw19_241a | -0.024761 |
| Main | sw19_244a | -0.024761 |
| Main | sw19_254a | 0.132697 |
| Main | sw19_259b | -0.024761 |
| Clock −300 s | sw05_199c | 0.249932 |
| Clock −300 s | sw17_182a | 0.231096 |
| Clock −300 s | sw17_186b | 0.249932 |
| Clock −300 s | sw19_241a | 0.083565 |
| Clock −300 s | sw19_244a | 0.083565 |
| Clock −300 s | sw19_254a | 0.249932 |
| Clock −300 s | sw19_259b | 0.083565 |
| Clock +300 s | sw05_199c | 0.098910 |
| Clock +300 s | sw17_182a | 0.098910 |
| Clock +300 s | sw17_186b | 0.062277 |
| Clock +300 s | sw19_241a | -0.071620 |
| Clock +300 s | sw19_244a | -0.071620 |
| Clock +300 s | sw19_254a | 0.098910 |
| Clock +300 s | sw19_259b | -0.071620 |
| Before the first exposure | sw05_199c | 0.054896 |
| Before the first exposure | sw17_182a | -0.016829 |
| Before the first exposure | sw17_186b | 0.064575 |
| Before the first exposure | sw19_241a | -0.016829 |
| Before the first exposure | sw19_244a | 0.064575 |
| Before the first exposure | sw19_254a | 0.064575 |
| Before the first exposure | sw19_259b | -0.016829 |


## Pair by pair

Under each encounter is the mean, or the abstention, and then each ordered pair. The columns are the main reading: kept buzzes, the inside count recovered from the printed share, the share, the listener's W0 mean and its minimum and maximum, W1, the shift comparison, the rank `(count at or above + 1) / (shifts + 1)`, the position, whether the pair enters the mean, and the marks. The shift count beside each pair is this main reading. Side-reading shift lists are in the checks section.

`sw19_253c` is the abstaining encounter. Both directions are marked `one-whale:theories/failed/buzz-cap.md:106-108` and `too-short`. The share is 1.000000, 35 of 35 kept buzzes, in both directions, and each direction has 0 shifts. The shared time is 2274.320 s.

For the two encounters whose means are over 0.5, distances below are quoted from [T-401](../../theories/failed/norway-pair-separation.md), with that page's own caveats. They are not a claim that distance caused the figure.

`sw19_241a` / `sw19_241b`. T-401 line 32: 3.34 km at tag-on, logged "Diving synchronously", direct `SL_hrange_min` exposure lower-bound peaks 0.52 / 1.12 / 2.04 km, and the parenthetical "small LB compatible with, not proof of, proximity". The status cell is "Positive proximity evidence". Line 82 repeats 3.34 km, the same log line, parallel tracks for 21 h, and says the exposure bounds are compatible with proximity without proving an upper bound.

`sw19_259a` / `sw19_259b`. T-401 line 35: 4.79 km at tag-on, baseline-only overlap, `n_SL = 0`, tracks in Fig 3.14 without simultaneous timestamps, status "Uncertain". Line 82: started 4.79 km apart, overlapped 300 min during Baseline only, and the tracks cannot establish a constant distance. The status remains Uncertain. Line 114: this pair lacks a verified range during the overlap.

## Ordered pairs, main reading

### sw05_199c

mean -0.007150

| Caller | Listener | Kept | Inside | Share | W0 mean | W0 minimum | W0 maximum | W1 | Shifts | Shift mean | Shift minimum | Shift maximum | At or above | Rank | Plan under 5% | Rank under 5% | Position | In the mean | Marks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sw05_199a | sw05_199b | 93 | 63 | 0.677419 | 0.667463 | 0.400000 | 0.956522 | 1.000000 | 154 | 0.661360 | 0.451613 | 0.827957 | 73 | 74/155 = 0.477419 | no | no | 0.029940 | yes | clock-fault:norway-attachment,clock-fault:norway-minutes-apart,exposure-before-cut |
| sw05_199b | sw05_199a | 201 | 167 | 0.830846 | 0.881632 | 0.631579 | 1.000000 | 1.000000 | 154 | 0.880597 | 0.731343 | 0.975124 | 128 | 129/155 = 0.832258 | no | no | -0.429051 | yes | clock-fault:norway-attachment,clock-fault:norway-minutes-apart,exposure-before-cut |
| sw05_199a | sw05_199c | 87 | 47 | 0.540230 | 0.442133 | 0.089431 | 1.000000 | 1.000000 | 148 | 0.407735 | 0.195402 | 0.689655 | 22 | 23/149 = 0.154362 | no | no | 0.175842 | yes | clock-fault:norway-attachment,clock-fault:norway-minutes-apart,exposure-before-cut |
| sw05_199c | sw05_199a | 243 | 227 | 0.934156 | 0.881632 | 0.631579 | 1.000000 | 1.000000 | 148 | 0.865143 | 0.720165 | 1.000000 | 22 | 23/149 = 0.154362 | no | no | 0.443739 | yes | clock-fault:norway-attachment,clock-fault:norway-minutes-apart,exposure-before-cut |
| sw05_199b | sw05_199c | 173 | 38 | 0.219653 | 0.442133 | 0.089431 | 1.000000 | 1.000000 | 126 | 0.448390 | 0.161850 | 0.722543 | 122 | 123/127 = 0.968504 | no | no | -0.398805 | yes | clock-fault:norway-attachment,clock-fault:norway-minutes-apart,exposure-before-cut |
| sw05_199c | sw05_199b | 240 | 171 | 0.712500 | 0.667463 | 0.400000 | 0.956522 | 1.000000 | 126 | 0.617097 | 0.395833 | 0.837500 | 25 | 26/127 = 0.204724 | no | no | 0.135434 | yes | clock-fault:norway-attachment,clock-fault:norway-minutes-apart,exposure-before-cut |

### sw17_182a

mean -0.042372

| Caller | Listener | Kept | Inside | Share | W0 mean | W0 minimum | W0 maximum | W1 | Shifts | Shift mean | Shift minimum | Shift maximum | At or above | Rank | Plan under 5% | Rank under 5% | Position | In the mean | Marks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sw17_182a | sw17_182b | 79 | 78 | 0.987342 | 0.977765 | 0.652174 | 1.000000 | 1.000000 | 144 | 0.972310 | 0.848101 | 1.000000 | 80 | 81/145 = 0.558621 | no | no | undefined, denominator 0.022235 | no | clock-fault:norway-attachment,clock-fault:norway-minutes-apart,exposure-before-cut |
| sw17_182b | sw17_182a | 88 | 52 | 0.590909 | 0.607539 | 0.187135 | 0.836066 | 1.000000 | 144 | 0.498895 | 0.329545 | 0.681818 | 14 | 15/145 = 0.103448 | no | no | -0.042372 | yes | clock-fault:norway-attachment,clock-fault:norway-minutes-apart,exposure-before-cut |

### sw17_186b

mean -0.075767

| Caller | Listener | Kept | Inside | Share | W0 mean | W0 minimum | W0 maximum | W1 | Shifts | Shift mean | Shift minimum | Shift maximum | At or above | Rank | Plan under 5% | Rank under 5% | Position | In the mean | Marks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sw17_186a | sw17_186b | 150 | 82 | 0.546667 | 0.581787 | 0.315789 | 0.810526 | 1.000000 | 134 | 0.575970 | 0.393333 | 0.733333 | 91 | 92/135 = 0.681481 | no | no | -0.083978 | yes | clock-fault:norway-attachment,clock-fault:norway-minutes-apart |
| sw17_186b | sw17_186a | 250 | 185 | 0.740000 | 0.756453 | 0.418750 | 0.961538 | 1.000000 | 134 | 0.715075 | 0.540000 | 0.864000 | 51 | 52/135 = 0.385185 | no | no | -0.067556 | yes | clock-fault:norway-attachment,clock-fault:norway-minutes-apart |

### sw19_241a

mean 0.567601

| Caller | Listener | Kept | Inside | Share | W0 mean | W0 minimum | W0 maximum | W1 | Shifts | Shift mean | Shift minimum | Shift maximum | At or above | Rank | Plan under 5% | Rank under 5% | Position | In the mean | Marks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sw19_241a | sw19_241b | 399 | 334 | 0.837093 | 0.607971 | 0.304511 | 0.966102 | 1.000000 | 240 | 0.627987 | 0.436090 | 0.867168 | 2 | 3/241 = 0.012448 | yes | yes | 0.584451 | yes | clock-fault:norway-minutes-apart |
| sw19_241b | sw19_241a | 387 | 320 | 0.826873 | 0.614631 | 0.361290 | 0.982456 | 1.000000 | 240 | 0.603122 | 0.459948 | 0.852713 | 1 | 2/241 = 0.008299 | yes | yes | 0.550752 | yes | clock-fault:norway-minutes-apart |

### sw19_244a

mean 0.272544

| Caller | Listener | Kept | Inside | Share | W0 mean | W0 minimum | W0 maximum | W1 | Shifts | Shift mean | Shift minimum | Shift maximum | At or above | Rank | Plan under 5% | Rank under 5% | Position | In the mean | Marks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sw19_244a | sw19_245a | 208 | 163 | 0.783654 | 0.799718 | 0.478261 | 1.000000 | 1.000000 | 82 | 0.822995 | 0.625000 | 0.971154 | 55 | 56/83 = 0.674699 | no | no | -0.080208 | yes | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_245a | sw19_244a | 80 | 65 | 0.812500 | 0.499605 | 0.236686 | 0.752101 | 1.000000 | 82 | 0.685976 | 0.462500 | 0.912500 | 10 | 11/83 = 0.132530 | no | no | 0.625296 | yes | clock-fault:norway-minutes-apart,exposure-before-cut |

### sw19_253c

abstain

| Caller | Listener | Kept | Inside | Share | W0 mean | W0 minimum | W0 maximum | W1 | Shifts | Shift mean | Shift minimum | Shift maximum | At or above | Rank | Plan under 5% | Rank under 5% | Position | In the mean | Marks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sw19_253a | sw19_253b | 35 | 35 | 1.000000 | 0.655944 | 0.325000 | 1.000000 | 1.000000 | 0 | none | none | none | none | none | no shift | no shift | 1.000000 | no | one-whale:theories/failed/buzz-cap.md:106-108,too-short |
| sw19_253b | sw19_253a | 35 | 35 | 1.000000 | 0.833088 | 0.200000 | 1.000000 | 1.000000 | 0 | none | none | none | none | none | no shift | no shift | 1.000000 | no | one-whale:theories/failed/buzz-cap.md:106-108,too-short |

### sw19_254a

mean -0.347530

| Caller | Listener | Kept | Inside | Share | W0 mean | W0 minimum | W0 maximum | W1 | Shifts | Shift mean | Shift minimum | Shift maximum | At or above | Rank | Plan under 5% | Rank under 5% | Position | In the mean | Marks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sw19_254a | sw19_255b | 182 | 58 | 0.318681 | 0.564398 | 0.295858 | 0.984127 | 1.000000 | 70 | 0.624254 | 0.252747 | 0.994505 | 61 | 62/71 = 0.873239 | no | no | -0.564086 | yes | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_255b | sw19_254a | 219 | 52 | 0.237443 | 0.651832 | 0.178571 | 0.875969 | 1.000000 | 70 | 0.568232 | 0.105023 | 0.954338 | 57 | 58/71 = 0.816901 | no | no | -1.190198 | yes | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_254a | sw19_255c | 159 | 87 | 0.547170 | 0.619573 | 0.263158 | 1.000000 | 1.000000 | 60 | 0.577254 | 0.232704 | 0.918239 | 30 | 31/61 = 0.508197 | no | no | -0.190319 | yes | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_255c | sw19_254a | 207 | 83 | 0.400966 | 0.651832 | 0.178571 | 0.875969 | 1.000000 | 60 | 0.574960 | 0.144928 | 0.971014 | 40 | 41/61 = 0.672131 | no | no | -0.720531 | yes | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_254a | sw19_255d | 146 | 84 | 0.575342 | 0.601387 | 0.283333 | 1.000000 | 1.000000 | 54 | 0.728945 | 0.568493 | 0.876712 | 53 | 54/55 = 0.981818 | no | no | -0.065339 | yes | clock-fault:norway-minutes-apart |
| sw19_255d | sw19_254a | 190 | 86 | 0.452632 | 0.651832 | 0.178571 | 0.875969 | 1.000000 | 54 | 0.585088 | 0.389474 | 0.768421 | 49 | 50/55 = 0.909091 | no | no | -0.572139 | yes | clock-fault:norway-minutes-apart |
| sw19_255b | sw19_255c | 246 | 91 | 0.369919 | 0.619573 | 0.263158 | 1.000000 | 1.000000 | 88 | 0.601210 | 0.174797 | 0.971545 | 74 | 75/89 = 0.842697 | no | no | -0.656246 | yes | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_255c | sw19_255b | 296 | 165 | 0.557432 | 0.564398 | 0.295858 | 0.984127 | 1.000000 | 88 | 0.614327 | 0.260135 | 0.949324 | 53 | 54/89 = 0.606742 | no | no | -0.015991 | yes | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_255b | sw19_255d | 308 | 214 | 0.694805 | 0.601387 | 0.283333 | 1.000000 | 1.000000 | 186 | 0.593632 | 0.386364 | 0.922078 | 42 | 43/187 = 0.229947 | no | no | 0.234357 | yes | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_255d | sw19_255b | 404 | 216 | 0.534653 | 0.564398 | 0.295858 | 0.984127 | 1.000000 | 186 | 0.562746 | 0.423267 | 0.794554 | 107 | 108/187 = 0.577540 | no | no | -0.068284 | yes | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_255c | sw19_255d | 275 | 174 | 0.632727 | 0.601387 | 0.283333 | 1.000000 | 1.000000 | 82 | 0.690732 | 0.538182 | 0.847273 | 60 | 61/83 = 0.734940 | no | no | 0.078623 | yes | clock-fault:norway-minutes-apart,exposure-before-cut |
| sw19_255d | sw19_255c | 261 | 118 | 0.452107 | 0.619573 | 0.263158 | 1.000000 | 1.000000 | 82 | 0.573124 | 0.436782 | 0.701149 | 79 | 80/83 = 0.963855 | no | no | -0.440203 | yes | clock-fault:norway-minutes-apart,exposure-before-cut |

### sw19_259b

mean 0.839818

| Caller | Listener | Kept | Inside | Share | W0 mean | W0 minimum | W0 maximum | W1 | Shifts | Shift mean | Shift minimum | Shift maximum | At or above | Rank | Plan under 5% | Rank under 5% | Position | In the mean | Marks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sw19_259a | sw19_259b | 111 | 105 | 0.945946 | 0.681848 | 0.536364 | 0.870000 | 1.000000 | 34 | 0.702438 | 0.522523 | 0.882883 | 0 | 1/35 = 0.028571 | yes | yes | 0.830100 | yes | clock-fault:norway-minutes-apart |
| sw19_259b | sw19_259a | 117 | 111 | 0.948718 | 0.659172 | 0.300000 | 1.000000 | 1.000000 | 34 | 0.674208 | 0.435897 | 0.863248 | 0 | 1/35 = 0.028571 | yes | yes | 0.849537 | yes | clock-fault:norway-minutes-apart |


## Positions below 0, main reading

16 ordered pairs have a negative position.

| Ordered pair | Position | In the mean |
| --- | --- | --- |
| sw05_199b -> sw05_199a | -0.429051 | yes |
| sw05_199b -> sw05_199c | -0.398805 | yes |
| sw17_182b -> sw17_182a | -0.042372 | yes |
| sw17_186a -> sw17_186b | -0.083978 | yes |
| sw17_186b -> sw17_186a | -0.067556 | yes |
| sw19_244a -> sw19_245a | -0.080208 | yes |
| sw19_254a -> sw19_255b | -0.564086 | yes |
| sw19_255b -> sw19_254a | -1.190198 | yes |
| sw19_254a -> sw19_255c | -0.190319 | yes |
| sw19_255c -> sw19_254a | -0.720531 | yes |
| sw19_254a -> sw19_255d | -0.065339 | yes |
| sw19_255d -> sw19_254a | -0.572139 | yes |
| sw19_255b -> sw19_255c | -0.656246 | yes |
| sw19_255c -> sw19_255b | -0.015991 | yes |
| sw19_255d -> sw19_255b | -0.068284 | yes |
| sw19_255d -> sw19_255c | -0.440203 | yes |


## The three side readings

The clock readings move the caller's buzz starts by -300 s and by +300 s, then apply the window again. They use the main reading's worlds. The third reading keeps the part of the shared time before the first exposure of either tag. Hunts stay the hunts of the whole record. On that reading the worlds are printed again, on the shorter interval, and they can differ for the same listener. A pair with no such part is named. `sw19_253c` is not in the three side summaries.

The plan states the clock faults and the sonar fault as follows. `norway-attachment`: the recording starts 7,200 s earlier on `sw05_199a`, `sw05_199b` and `sw05_199c`, 282 s earlier on `sw17_182a`, and 5 s later on `sw17_186b`. The ±300 s move covers the 282 s. The 7,200 s is common to all three tags of 2005, so it is not applied as a further shift of one tag against another. `norway-minutes-apart`: in the pairs that row names, the minutes begin 3 to 43 s apart. That gap sits inside the ±300 s reading and does not get a shift of its own. `norway-baseline-sonar`: Baseline can still hold sonar. The row counts 715 of the 18,951 minutes with that name, 697 of them on the three whales of 18 July 2005. The mark `exposure-before-cut` names that row. The cut does not remove those minutes.

None of these seven encounter means crosses 0.5 between the main reading and one of the plan's three side readings. Read with one clock error inside each pair, `sw19_244a` does: see [Corrected after a review](#corrected-after-a-review). The pair table below is the position of each ordered pair in the four readings. A change of side is counted only when both readings give a defined position.

- `sw05_199c`. Means -0.007150, 0.064729, -0.108253, -0.007150. The sonar mean equals the main mean. The three 2005 prefixes print `cut=False`, and the shared seconds equal the full overlap, so this reading is the whole shared time. It does not clear sonar out of Baseline.
- `sw17_182a`. Means -0.042372, 0.102401, -0.129237, 0.136300. The undefined direction stays undefined. The mean is the other direction. The prefix is 27363.800 s and the cut binds.
- `sw17_186b`. Means -0.075767, -0.124099, -0.034987, -0.398046. The sonar mean is the furthest of the four below 0.5. The prefix is 16134.600 s and the cut binds.
- `sw19_241a`. Means 0.567601, 0.538631, 0.559265, 0.754143. It stays over 0.5. The prefix is 25127.260 s and the cut binds.
- `sw19_244a`. Means 0.272544, 0.397463, 0.232807, -0.026508. It stays under 0.5 in these four readings. With `sw19_244a` early by 300 s against `sw19_245a` it is 0.577006. The clock -300 s mean, 0.397463, is the closest of its four means to 0.5. The prefix is 12762.500 s and the cut binds.
- `sw19_254a`. Means -0.347530, -0.310574, -0.280889, -0.182383. It stays under 0.5. The sonar reading names no-such-part for `sw19_254a` with `sw19_255b`, with `sw19_255c`, and with `sw19_255d`. The sonar mean uses the pairs among `sw19_255b`, `sw19_255c` and `sw19_255d`.
- `sw19_259b`. Means 0.839818, 0.857156, 0.669006, 0.839818. It stays over 0.5. The clock +300 s mean is lower, 0.669006, and still over 0.5. The sonar mean equals the main mean. The prefix prints `cut=False` and the shared seconds are 13393.150, the full overlap.

On the clock -300 s reading, three ordered pairs change side of 0.5 from the main reading. `sw05_199c -> sw05_199a` goes from 0.443739 to 0.549890. `sw19_241b -> sw19_241a` goes from 0.550752 to 0.471654. `sw19_245a -> sw19_244a` goes from 0.625296 to 0.463839. The encounter means of `sw05_199c`, `sw19_241a` and `sw19_244a` stay on the same side of 0.5. The clock +300 s reading and the reading before the first exposure each show 0 ordered pairs changing side.

## Position in the four readings

| Encounter | Ordered pair | Main | Clock −300 s | Clock +300 s | Before the first exposure |
| --- | --- | --- | --- | --- | --- |
| sw05_199c | sw05_199a -> sw05_199b | 0.029940 | -0.024426 | 0.216878 | 0.029940 |
| sw05_199c | sw05_199b -> sw05_199a | -0.429051 | 0.075320 | -0.858607 | -0.429051 |
| sw05_199c | sw05_199a -> sw05_199c | 0.175842 | 0.155238 | 0.164838 | 0.175842 |
| sw05_199c | sw05_199c -> sw05_199a | 0.443739 | 0.549890 | 0.088574 | 0.443739 |
| sw05_199c | sw05_199b -> sw05_199c | -0.398805 | -0.398805 | -0.333986 | -0.398805 |
| sw05_199c | sw05_199c -> sw05_199b | 0.135434 | 0.031157 | 0.072784 | 0.135434 |
| sw17_182a | sw17_182a -> sw17_182b | undefined, denominator 0.022235 | undefined, denominator 0.022235 | undefined, denominator 0.022235 | undefined, denominator 0.000000 |
| sw17_182a | sw17_182b -> sw17_182a | -0.042372 | 0.102401 | -0.129237 | 0.136300 |
| sw17_186b | sw17_186a -> sw17_186b | -0.083978 | 0.065718 | -0.275268 | -0.512290 |
| sw17_186b | sw17_186b -> sw17_186a | -0.067556 | -0.313916 | 0.205293 | -0.283802 |
| sw19_241a | sw19_241a -> sw19_241b | 0.584451 | 0.605607 | 0.553280 | 0.676231 |
| sw19_241a | sw19_241b -> sw19_241a | 0.550752 | 0.471654 | 0.565250 | 0.832056 |
| sw19_244a | sw19_244a -> sw19_245a | -0.080208 | 0.331086 | -0.357310 | -0.568283 |
| sw19_244a | sw19_245a -> sw19_244a | 0.625296 | 0.463839 | 0.822925 | 0.515267 |
| sw19_253c | sw19_253a -> sw19_253b | 1.000000 | 1.000000 | 1.000000 | no such part |
| sw19_253c | sw19_253b -> sw19_253a | 1.000000 | 1.000000 | 1.000000 | no such part |
| sw19_254a | sw19_254a -> sw19_255b | -0.564086 | -0.315499 | -0.568084 | no such part |
| sw19_254a | sw19_255b -> sw19_254a | -1.190198 | -1.439383 | -0.613140 | no such part |
| sw19_254a | sw19_254a -> sw19_255c | -0.190319 | -0.583913 | 0.363773 | no such part |
| sw19_254a | sw19_255c -> sw19_254a | -0.720531 | -0.096145 | -1.220040 | no such part |
| sw19_254a | sw19_254a -> sw19_255d | -0.065339 | 0.057133 | -0.031948 | no such part |
| sw19_254a | sw19_255d -> sw19_254a | -0.572139 | -0.587255 | -0.412800 | no such part |
| sw19_254a | sw19_255b -> sw19_255c | -0.656246 | -0.076785 | -1.113627 | -0.658908 |
| sw19_254a | sw19_255c -> sw19_255b | -0.015991 | -0.504333 | 0.475050 | -0.138204 |
| sw19_254a | sw19_255b -> sw19_255d | 0.234357 | 0.241556 | 0.155802 | 0.234357 |
| sw19_254a | sw19_255d -> sw19_255b | -0.068284 | -0.073967 | -0.173472 | -0.068284 |
| sw19_254a | sw19_255c -> sw19_255d | 0.078623 | -0.049093 | 0.258377 | -0.024825 |
| sw19_254a | sw19_255d -> sw19_255c | -0.440203 | -0.299204 | -0.490560 | -0.438432 |
| sw19_259b | sw19_259a -> sw19_259b | 0.830100 | 0.971683 | 0.644171 | 0.830100 |
| sw19_259b | sw19_259b -> sw19_259a | 0.849537 | 0.742629 | 0.693840 | 0.849537 |


## Ordered pairs that change side of 0.5

A change is counted only when both readings give a defined position and the two positions sit on different sides of 0.5. No such part, and an undefined position, are not a change.

Clock −300 s: 3 ordered pairs change side of 0.5 from the main reading.

| Ordered pair | Main | Clock −300 s |
| --- | --- | --- |
| sw05_199c -> sw05_199a | under 0.443739 | over 0.549890 |
| sw19_241b -> sw19_241a | over 0.550752 | under 0.471654 |
| sw19_245a -> sw19_244a | over 0.625296 | under 0.463839 |

Clock +300 s: 0 ordered pairs change side of 0.5 from the main reading.

Before the first exposure: 0 ordered pairs change side of 0.5 from the main reading.


## Sonar prefix

| Pair | Shared s before the cut | Cut binds | What was printed |
| --- | --- | --- | --- |
| sw05_199a sw05_199b | 49442.600 | False | prefix |
| sw05_199a sw05_199c | 47828.200 | False | prefix |
| sw05_199b sw05_199c | 41381.800 | False | prefix |
| sw17_182a sw17_182b | 27363.800 | True | prefix |
| sw17_186a sw17_186b | 16134.600 | True | prefix |
| sw19_241a sw19_241b | 25127.260 | True | prefix |
| sw19_244a sw19_245a | 12762.500 | True | prefix |
| sw19_253a sw19_253b | no such part |  |  |
| sw19_254a sw19_255b | no such part |  |  |
| sw19_254a sw19_255c | no such part |  |  |
| sw19_254a sw19_255d | no such part |  |  |
| sw19_255b sw19_255c | 26473.190 | True | prefix |
| sw19_255b sw19_255d | 58830.300 | False | prefix |
| sw19_255c sw19_255d | 24717.760 | True | prefix |
| sw19_259a sw19_259b | 13393.150 | False | prefix |


## The two checks beside the summary, and how far they can be trusted

The plan prints two counts beside the reading, over kept ordered pairs only. One is a share strictly above the listener's W0 maximum. The other is a shift count under 5% of the shifts (`count / n_shifts < 0.05`). A pair with no shift is not in the second count. `table.py` also prints the rank, `(count at or above + 1) / (shifts + 1)`, and whether that rank is under 5%. The rank is not the plan's count.

## Counts beside the summary

| Reading | Above the W0 maximum | Pairs | Shifts under 5% by the plan | Pairs |
| --- | --- | --- | --- | --- |
| Main | 2 | sw19_245a->sw19_244a, sw19_259a->sw19_259b | 4 | sw19_241a->sw19_241b, sw19_241b->sw19_241a, sw19_259a->sw19_259b, sw19_259b->sw19_259a |
| Clock −300 s | 1 | sw19_259a->sw19_259b | 5 | sw17_182b->sw17_182a, sw19_241a->sw19_241b, sw19_241b->sw19_241a, sw19_259a->sw19_259b, sw19_259b->sw19_259a |
| Clock +300 s | 2 | sw19_245a->sw19_244a, sw19_259a->sw19_259b | 4 | sw19_241a->sw19_241b, sw19_241b->sw19_241a, sw19_245a->sw19_244a, sw19_259b->sw19_259a |
| Before the first exposure | 2 | sw19_241a->sw19_241b, sw19_259a->sw19_259b | 3 | sw19_241b->sw19_241a, sw19_259a->sw19_259b, sw19_259b->sw19_259a |


## Listener worlds, main reading

One row per listener. The clock readings use these same worlds. The sonar reading prints its own, on the shorter interval.

| Listener | Strangers | Skip W0 | Skip W1 | W0 mean | W0 minimum | W0 maximum | W1 | W1 not 1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sw05_199b | 38 | 1 | 0 | 0.667463 | 0.400000 | 0.956522 | 1.000000 | 0 |
| sw05_199a | 38 | 0 | 0 | 0.881632 | 0.631579 | 1.000000 | 1.000000 | 0 |
| sw05_199c | 38 | 1 | 0 | 0.442133 | 0.089431 | 1.000000 | 1.000000 | 0 |
| sw17_182b | 39 | 2 | 0 | 0.977765 | 0.652174 | 1.000000 | 1.000000 | 0 |
| sw17_182a | 39 | 0 | 0 | 0.607539 | 0.187135 | 0.836066 | 1.000000 | 0 |
| sw17_186b | 39 | 0 | 0 | 0.581787 | 0.315789 | 0.810526 | 1.000000 | 0 |
| sw17_186a | 39 | 0 | 0 | 0.756453 | 0.418750 | 0.961538 | 1.000000 | 0 |
| sw19_241b | 39 | 0 | 0 | 0.607971 | 0.304511 | 0.966102 | 1.000000 | 0 |
| sw19_241a | 39 | 0 | 0 | 0.614631 | 0.361290 | 0.982456 | 1.000000 | 0 |
| sw19_245a | 39 | 3 | 0 | 0.799718 | 0.478261 | 1.000000 | 1.000000 | 0 |
| sw19_244a | 39 | 0 | 0 | 0.499605 | 0.236686 | 0.752101 | 1.000000 | 0 |
| sw19_253b | 38 | 3 | 0 | 0.655944 | 0.325000 | 1.000000 | 1.000000 | 0 |
| sw19_253a | 38 | 9 | 0 | 0.833088 | 0.200000 | 1.000000 | 1.000000 | 0 |
| sw19_255b | 37 | 0 | 0 | 0.564398 | 0.295858 | 0.984127 | 1.000000 | 0 |
| sw19_254a | 37 | 0 | 0 | 0.651832 | 0.178571 | 0.875969 | 1.000000 | 0 |
| sw19_255c | 37 | 3 | 0 | 0.619573 | 0.263158 | 1.000000 | 1.000000 | 0 |
| sw19_255d | 37 | 0 | 0 | 0.601387 | 0.283333 | 1.000000 | 1.000000 | 0 |
| sw19_259b | 39 | 0 | 0 | 0.681848 | 0.536364 | 0.870000 | 1.000000 | 0 |
| sw19_259a | 39 | 5 | 0 | 0.659172 | 0.300000 | 1.000000 | 1.000000 | 0 |


"Above the whole W0 range" is a weak check on this file. The listener table has 19 rows. These listeners print a W0 maximum of 1.000000: `sw05_199a`, `sw05_199c`, `sw17_182b`, `sw19_245a`, `sw19_253a`, `sw19_253b`, `sw19_255c`, `sw19_255d`, `sw19_259a`. A share of kept buzzes cannot exceed 1, so a maximum of 1 leaves nothing strictly above it. These print a maximum close to 1: `sw05_199b` 0.956522, `sw17_186a` 0.961538, `sw19_241b` 0.966102, `sw19_241a` 0.982456, `sw19_255b` 0.984127. The lower maxima in that table are `sw17_182a` 0.836066, `sw17_186b` 0.810526, `sw19_244a` 0.752101, `sw19_254a` 0.875969 and `sw19_259b` 0.870000.

On the main reading the two shares above the maximum are `sw19_245a -> sw19_244a` (0.812500 against 0.752101) and `sw19_259a -> sw19_259b` (0.945946 against 0.870000). The other direction of that second pair, `sw19_259b -> sw19_259a`, has share 0.948718 against a maximum of 1.000000, so it is not above the range. The two directions the plan named, `sw19_241a -> sw19_241b` and `sw19_241b -> sw19_241a`, are under their maxima, as the lead says. The clock readings use these same maxima. The reading before the first exposure uses the worlds printed for that shorter interval. Its above-maximum list is `sw19_241a -> sw19_241b` and `sw19_259a -> sw19_259b`. For the first of those, `pairs.txt` prints share 0.781818 and a prefix W0 maximum of 0.729167. That is a different maximum from the main-reading 0.966102.

The shift count of every ordered pair in the main reading is the Shifts column and the At or above column of its table above. `sw19_253a -> sw19_253b` and `sw19_253b -> sw19_253a` have 0 shifts, so they are not in the under-5% count.

`sw19_259a -> sw19_259b` and `sw19_259b -> sw19_259a` each have 34 shifts and 0 at or above. The plan's cut, 0/34 < 0.05, counts both directions. The rank is 1/35 = 0.028571, under 5%. The shared time is 13393.150 s, and the census row prints 4 hunts of each tag; shifts inside one such record are not separate trials, so neither figure is a p-value of anything. On `sw19_241a -> sw19_241b` the count is 2 of 240, rank 3/241 = 0.012448. On `sw19_241b -> sw19_241a` the count is 1 of 240, rank 2/241 = 0.008299. Both the plan's cut and the rank are under 5% for those four directions.

The main-reading list of pairs under the plan's 5% cut is those four directions. The clock -300 s list adds `sw17_182b -> sw17_182a`. The clock +300 s list has the two directions of `sw19_241`, `sw19_245a -> sw19_244a`, and `sw19_259b -> sw19_259a`. It does not include `sw19_259a -> sw19_259b`. The list before the first exposure has `sw19_241b -> sw19_241a` and both directions of `sw19_259`.

## Predictions one by one

The table is the print. None of its ten rows is "cannot be told": no mean is 0.5, and each called side has a mean or the called abstention.

## Predictions

The first column names the encounter and gives the plan's call for it from the plan's table; the last row is the plan's sentence. Right means the printed file matches that call. Wrong means it falls on the other side, a called abstention has a kept pair, the printed reading is not the one named, or the pairs above the W0 maximum are not the two named pairs. Cannot be told means the mean is 0.5, or a called side has no mean.

| Plan's call | Verdict | Numbers |
| --- | --- | --- |
| `sw05_199c`: under 0.5 | right | mean -0.007150 is under 0.5 |
| `sw17_182a`: under 0.5 | right | mean -0.042372 is under 0.5 |
| `sw17_186b`: under 0.5 | right | mean -0.075767 is under 0.5 |
| `sw19_241a`: over 0.5 | right | mean 0.567601 is over 0.5 |
| `sw19_244a`: under 0.5 | right | mean 0.272544 is under 0.5 |
| `sw19_253c`: abstain | right | abstain |
| `sw19_254a`: under 0.5 | right | mean -0.347530 is under 0.5 |
| `sw19_259b`: under 0.5 | wrong | mean 0.839818 is over 0.5 |
| nearer the clock world | right | printed reading "Nearer the clock world" |
| Above the whole W0 range: the two ordered pairs `sw19_241a -> sw19_241b` and `sw19_241b -> sw19_241a` only. | wrong | printed above the maximum: sw19_245a->sw19_244a, sw19_259a->sw19_259b; sw19_241a -> sw19_241b share 0.837093, W0 maximum 0.966102, not above; sw19_241b -> sw19_241a share 0.826873, W0 maximum 0.982456, not above; not named, and above: sw19_245a->sw19_244a, sw19_259a->sw19_259b |


"`sw05_199c`: under 0.5". Right. The mean is -0.007150.

"`sw17_182a`: under 0.5". Right. The mean is -0.042372. One direction is undefined and is not in the mean.

"`sw17_186b`: under 0.5". Right. The mean is -0.075767.

"`sw19_241a`: over 0.5". Right. The mean is 0.567601.

"`sw19_244a`: under 0.5". Right. The mean is 0.272544. `sw19_245a -> sw19_244a` is 0.625296, over 0.5. The encounter mean stays under because `sw19_244a -> sw19_245a` is -0.080208.

"`sw19_253c`: abstain". Right. The overlapping pair is one whale tagged twice and the shared time is under 3600 s. Neither direction enters the mean.

"`sw19_254a`: under 0.5". Right. The mean is -0.347530.

"`sw19_259b`: under 0.5". Wrong. The mean is 0.839818, over 0.5. The plan names the rival in the same row: "The rival call is over 0.5, because the same page gives lag-0 depth correlation +0.51, close to 241's +0.53. The onset count and the missing range are why the call stays under." The mean is on that rival side. The rival sentence is the plan's. It is not a new finding of this page.

The summary call is "nearer the clock world". Right. The printed reading is "Nearer the clock world". The plan says how that call would fail: "The call fails if 259 and at least two of the unders come out over, or if 241 is so high and the unders are so close to 0.5 that a leave-one-out crosses." `sw19_259b` came out over. The five encounters called under stayed under: `sw05_199c`, `sw17_182a`, `sw17_186b`, `sw19_244a` and `sw19_254a`. Every leave-one-out median of the main reading is under 0.5. The highest is 0.132697.

The above-range call, in the plan's words: "Above the whole W0 range: the two ordered pairs `sw19_241a -> sw19_241b` and `sw19_241b -> sw19_241a` only." Wrong. Those two are not above their maxima. `sw19_245a -> sw19_244a` and `sw19_259a -> sw19_259b` are above, and the sentence does not name them.

## Beside T-5655

Seven encounters keep a pair, and 7 is a size that page ran. The cells below are printed as in `pairs.txt`. They count made-up studies. [T-5605](../../tools/tag-onset-bench.md) says size 7 draws 7 encounters with replacement, the size of the seven dates in T-2061, and size 29 uses each qualifying encounter once. The census here prints qualifying=29. The plan of this figure says each qualifying encounter has one listener. Those studies are not these seven encounters. The bar was chosen on that page: 800 of 1000. This page does not call any of these cells the size a field study needs.

## T-5655

Printed as in `pairs.txt`.

```
T-5655 Rf, nominal p <= .05, a planted silence, of 1000 made-up studies
one cue in ten, 7 encounters: W0 141, W1 291
one cue in five, 7 encounters: W0 384, W1 683
one cue in five, 10 encounters: W0 479, W1 830
one cue in two, 7 encounters: W0 839, W1 994
the bar on that page was 800 of 1000
encounters_with_a_kept_pair=7
this count is a size T-5655 ran: 7
```

## What this shows and does not show

On this figure the seven encounters as a set read "Nearer the clock world", on the main reading and on each of the three side readings. Two of the seven sit over 0.5: `sw19_241a` and `sw19_259b`. The other five sit under 0.5. So neither made-up world describes all of them. A clock-world reading of all seven would miss those two. A reading of hunts locked by number for all seven would miss the five that sit under 0.5.

The figure is shared timing of hunting. It is not a response. A high share is what two whales on the same prey patch at the same hour would give, and what one whale tagged twice gives. A low share is what tags kilometres apart give. The page claims nothing about a whale answering another. The distances quoted above are T-401's, for `sw19_241a` / `sw19_241b` and `sw19_259a` / `sw19_259b` only, with that page's caveats. This page does not claim that distance caused the figure.

The plan lists earlier pages that examined these encounters. This is a description on used dates. It cannot move the progress bar.

A world between the clock and hunts locked by number can be named as a next step. This page does not give a number for that world.

## What was seen before

The plan's "Already examined" section lists the pages. The numbers those pages printed stay there. This page does not rescore them.

- [T-1351](../../theories/current/hunt-together.md). Hunting minutes from other click lists, including three Norwegian pairs.
- [T-1981](../../theories/failed/norway-bout-sync.md). Dive-onset overlap against a rotation, on seven deployment dates.
- [T-401](../../theories/failed/norway-pair-separation.md). Separation of the Norwegian paired tags. The distances quoted above are from this page.
- [T-3596](../../theories/current/norway-overlap.md). Simultaneous minutes and separation of at least 4 km.
- [T-3818](../../theories/failed/paired-foraging-four.md). Four partner-cue forecasts on the two 2017 dates.
- [T-1931](../../theories/failed/two-minutes.md). Departures of `sw19_241a` / `sw19_241b` within two minutes.
- [T-95](../../theories/failed/two-tags.md). One whale tagged twice, and four distinct pairs used as a comparison.
- [T-buzz-cap](../../theories/failed/buzz-cap.md), lines 106–108. Further double deployments, including `sw19_253a` / `sw19_253b`.
- [The no-catch amendment](../no-catch-no-stay/amendment.md), line 37. `sw19_253b` and `sw19_253c` are one animal.
- `tools/known-faults.csv`, rows `norway-attachment`, `norway-baseline-sonar` and `norway-minutes-apart`. The side-readings section states what this figure does with them.
- [T-5655](https://github.com/DenisSergeevitch/whales2human/pull/5655), pull request #5655, not on `main`. The cells are in the section above.

## Corrected after a review

Two things on this page changed after a review of the pull request. Neither changes a mean, the median or the reading of the rule.

**The shifts.** The plan says a shift is every multiple of 600 s, forward and backward, at least 1,800 s from zero. The first program walked forward only. When the shared time is not a multiple of 600 s, a step backward lands between the steps forward, so the first run made about half of the plan's shifts. The program was corrected, a test on a circle of 7,000 s was added, and the measure was run again. The first output is kept as [`pairs.first.txt`](pairs.first.txt). The two files differ in 106 lines, and in those lines only in the shift fields. The lists of directions with fewer than 5% of shifts at or above the real share are the same in all four readings. On the main reading `sw19_259a -> sw19_259b` and `sw19_259b -> sw19_259a` went from 0 of 17 to 0 of 34, `sw19_241a -> sw19_241b` from 1 of 120 to 2 of 240, and `sw19_241b -> sw19_241a` from 0 of 120 to 1 of 240. The first version of this page said of `sw19_259a` / `sw19_259b` that 0 of 17 is 1 of 18 as a rank and not under 5%. That sentence came from the first output and is withdrawn: under the plan's rule the rank is 1 of 35.

**One turn.** The plan's sentence does not say how far the multiples of 600 s go. The program, the tables and the counts above stop before one turn of the circle each way, so every shift is a multiple of 600 s from zero one way or the other. Read without that limit, with every turn, the set is every multiple of the greatest common divisor of 600 and the length of the circle, which on most of these pairs is a step of a few seconds. The choice of one turn was written down after the results were seen, so [`recount.txt`](recount.txt) prints the count under the other reading beside it, for the main reading. With every turn `sw19_259a -> sw19_259b` and `sw19_259b -> sw19_259a` are 0 of 654. `sw19_241a -> sw19_241b` and `sw19_241b -> sw19_241a` are 2 of 240 and 1 of 240 again. `sw17_182b -> sw17_182a` is 478 of 5343 against 14 of 144, and `sw05_199b -> sw05_199c` is 35860 of 37784 against 122 of 126. The same four directions are under 5% of the shifts under either reading. The three side readings were not counted with every turn.

**The clock.** The plan's clock readings move the caller's buzzes by -300 s, or by +300 s, in both directions of a pair. For `a -> b` that makes tag `a` early against `b`, and for `b -> a` it makes `b` early against `a`. Where both directions of a pair enter the mean, the encounter mean of such a reading therefore mixes two opposite errors, and no single error of one clock against the other gives it. `sw17_182a` is the exception: only `sw17_182b -> sw17_182a` enters its mean, so its planned means, 0.102401 and -0.129237, are already the two single-error values. The rule was the supervisor's brief, the program follows it, and the two readings stay on this page as planned. [`clock.py`](clock.py) adds the reading the plan should have asked for, from the positions already printed: the tag the census names first is early by 300 s against the other (`a -> b` at -300 s with `b -> a` at +300 s), or late by 300 s. It was found after the results were seen. [Output](clock.txt).

With the first tag early, three of the seven encounters are over 0.5: `sw19_241a` 0.585429, `sw19_244a` 0.577006 and `sw19_259b` 0.832761. The median is 0.135506, and the leave-one-out medians run from 0.003134 to 0.356256. With the first tag late, two of the seven are over 0.5, `sw19_241a` 0.512467 and `sw19_259b` 0.693400, and `sw19_244a` is 0.053264. The median is 0.102401, and the leave-one-out medians run from 0.077833 to 0.109875. The rule reads "Nearer the clock world" both ways. So the statement that `sw19_244a` stays under 0.5 holds for the four readings of the plan and not for one of these two. Each pair is read alone here. In an encounter of three or four tags the pairwise errors are not one set of clocks.

## Counted once more

`recount.py` was written by the supervisor of the measure. It imports neither `pairs.py` nor the bench. It reads the audit table and counts, for each ordered pair of overlapping tags, the kept buzz starts and how many fall inside a hunt of the other tag. It then reads `pairs.txt` and says whether the program printed the same two counts. It does not place strangers, so the two made-up worlds and the positions are not recounted: the W0 and W1 shares rest on the bench's own placement, called by one program.

After the review the recount also makes the plan's shift comparison on whole seconds, with its own set of shifts, and prints beside it the count with every turn of the circle. `recount.txt` ends with `ordered pairs 30: same 29, near 1, differs 0` and `shift comparison: same 30, differs 0`. The near line is `sw19_244a -> sw19_245a`, shared 28004 s, kept 208, raw inside 162, program 163 of 208. The pair table on this page prints 163, the program's count. The recount's own note says the program tests a buzz on a grid of whole seconds and the recount tests the raw time against the raw ends of a hunt, so a buzz within a second of an edge can fall on different sides.

## How to repeat it

From the repository root. No manual step. The five commands do not run the measure. `table.py` reads `pairs.txt` and writes `tables.md`. A second run writes the same bytes. The tests use made-up lines. They do not read the extract.

```sh
python3 -I experiments/tag-pair-worlds/test_pairs.py
python3 -I experiments/tag-pair-worlds/test_table.py
python3 -I experiments/tag-pair-worlds/table.py
python3 -I -B experiments/tag-pair-worlds/recount.py | diff experiments/tag-pair-worlds/recount.txt -
python3 -I -B experiments/tag-pair-worlds/clock.py | diff experiments/tag-pair-worlds/clock.txt -
```

`test_pairs.py` reports 19 tests and `test_table.py` 22. The two diffs print nothing. Each command takes a few seconds at most.

The file `pairs.txt` was first written by the supervisor at commit `a0cb98e54f`; that output is `pairs.first.txt`. After the shift set was corrected it was written again, with:

```sh
python3 -I experiments/tag-pair-worlds/pairs.py measure
```

It was run twice at `a0cb98e54f` and twice again after the shift set was corrected. Each time both runs exited 0 and wrote the same bytes.

## Credits

Sound: Alec Burslem, Patrick Miller and Saana Isojunno, and the Norwegian field and acoustic teams, [S2648R](../../SOURCES.md), CC BY 4.0, as [T-5605](../../tools/tag-onset-bench.md) credits them. The parent of the figure is T-5605. The earlier pages are the list above.

The supervisor ran `pairs.py measure` and wrote `recount.py` and `recount.txt`. `table.py`, `test_table.py`, `tables.md` and this page were written afterwards from `pairs.txt`. After a review the supervisor corrected `shift_offsets`, ran the measure again, printed `tables.md` again with the unchanged `table.py`, put the new prints into this page, and wrote `clock.py`, `clock.txt` and the section "Corrected after a review".

## Next steps

T-5605 left open a world between the clock and hunts locked by number. This page does not choose a number for that world. A later page can.

A later use of these encounters on this figure has to keep the printed means. `sw19_241a` is over 0.5 in all four readings. `sw19_259b` is over 0.5 in all four readings. With one clock error of 300 s inside each pair, `sw19_244a` is over 0.5 one way (0.577006) and under the other (0.053264). On `sw19_259a` / `sw19_259b` the shared time is 13393.150 s with 4 hunts of each tag; its 0 of 34 shifts is 1 of 35 as a rank, on shifts that are not separate trials.

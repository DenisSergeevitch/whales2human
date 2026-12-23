# When was the hidden second click?

[T-1008](https://github.com/DenisSergeevitch/whales2human/pull/1008)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Initial plan](https://github.com/weals-theater/whales2human/commit/1eea7eb457c6f182f032fd46907ab2a12f8c33c3)
· [Transfer plan](https://github.com/weals-theater/whales2human/commit/0d854df2ee6461fd26a71e05636a653e6f800b54)
· [Reproduce](../../experiments/README.md#timing-a-hidden-click)

**The primary prediction failed to travel.** Taking five visible
log gaps to find examples in a Pacific archive gave a mean
absolute error of .04540 of the joined interval on Caribbean
calls. Simply picking the midpoint scored .04467. The same
prediction had beaten midpoint in both initial directions.

[#994](https://github.com/DenisSergeevitch/whales2human/pull/994)
located a hidden mark by testing possible slots and inserting
a midpoint. [#780](https://github.com/DenisSergeevitch/whales2human/pull/780)
checked when to edit a call. Here the missing slot is known.
Can a rhythm library estimate the time within it? All records
have been used for other questions. No evidence about the true
frequency of missed clicks, source identity or a recipient.

## Masking and estimation

Keep the first seven marks, six contiguous positive gaps, one
copy per exact same-day vector in source order and two or more
calls per date. Drop all shared calendar dates before fitting,
including 2 and 4 February 2010. Score entire held archives.

- [Dominica S01](../../SOURCES.md#s01-dominica-dialogues).
  8,719 rows less 7,747 short, two invalid, 30 shared-date
  and nine singletons give 931 on 61 dates.
- [Pacific S02](../../SOURCES.md#s02-pacific-codas) v2.
  24,237 less 36 invalid dates, 17,704 short and 12 singletons
  give 6,485 on 206 dates. Excluding dates with any GAL or
  blank location drops 4,276 before singleton removal, leaving
  2,214 on 93 dates. Neither initial set needed copy removal.

Hide one mark numbered 2 to 6. Work after mark seven. If
the two hidden subintervals are a and b, reveal only a+b
and the four other gaps. Predict a/(a+b). Give all training
calls the same edit. Choose one nearest neighbour from each
training date. Use Euclidean distance in the following inputs.

- **gap** uses log(a+b) alone.
- **all** uses the five log durations. Click two is primary.
- **shares** uses the logs of the five durations divided
  by their total before taking logs.
- **ratio** at either edge uses log of the joined duration
  divided by the one adjacent duration.

Take earliest file row for a distance tie at floating-point
resolution. The squared distance tolerance is 1e−14 times the
larger of the minimum distance and 1e−12. Predict the median
donor fraction. Compare with 1/2, the median across dates of
each date's median fraction, and the same donor selection but
each donor receiving the previous row's answer within date,
wrapping the last answer to the first. The latter two controls
allow generic slot asymmetry. The joined gap does not reveal
the omitted time.

## First two transfers

Average absolute fractional error within test date then across
dates. Each cell gives donor / midpoint / prior / rotation.
Omit is the smallest gain over any control in either direction
after any test date omission. Lower is the minimum one-sided
.05/102 bootstrap limit over both directions and all controls.
No GAL is the smallest mean gain when using the reduced Pacific
table. All gains are control error minus donor error.

| Slot and input | Dominica to Pacific | Pacific to Dominica | Omit | Lower | No GAL | Initial |
|---|---|---|---:|---:|---:|---|
| 2 gap | 0.05361 / 0.05637 / 0.05703 / 0.05623 | 0.04915 / 0.05453 / 0.05418 / 0.05334 | +0.00253 | -0.00006 | +0.00336 | open |
| 2 all | 0.05436 / 0.05637 / 0.05703 / 0.05792 | 0.05074 / 0.05453 / 0.05418 / 0.05349 | +0.00192 | +0.00064 | +0.00317 | candidate |
| 2 shares | 0.05746 / 0.05637 / 0.05703 / 0.05680 | 0.05018 / 0.05453 / 0.05418 / 0.05351 | -0.00123 | -0.00373 | +0.00092 | fail |
| 3 gap | 0.04760 / 0.04318 / 0.04318 / 0.04340 | 0.04358 / 0.04177 / 0.04303 / 0.04295 | -0.00450 | -0.00572 | -0.00382 | fail |
| 3 all | 0.04491 / 0.04318 / 0.04318 / 0.04372 | 0.04193 / 0.04177 / 0.04303 / 0.04264 | -0.00178 | -0.00269 | -0.00232 | fail |
| 3 shares | 0.04002 / 0.04318 / 0.04318 / 0.04381 | 0.04020 / 0.04177 / 0.04303 / 0.04222 | +0.00144 | +0.00015 | +0.00042 | candidate |
| 4 gap | 0.04243 / 0.03951 / 0.04074 / 0.04190 | 0.03624 / 0.03292 / 0.03477 / 0.03548 | -0.00364 | -0.00626 | -0.00651 | fail |
| 4 all | 0.04026 / 0.03951 / 0.04074 / 0.04011 | 0.03453 / 0.03292 / 0.03477 / 0.03487 | -0.00191 | -0.00398 | -0.00321 | fail |
| 4 shares | 0.03651 / 0.03951 / 0.04074 / 0.04019 | 0.03152 / 0.03292 / 0.03477 / 0.03419 | +0.00103 | -0.00049 | +0.00085 | open |
| 5 gap | 0.04671 / 0.04464 / 0.04446 / 0.04382 | 0.03518 / 0.03401 / 0.03525 / 0.03580 | -0.00295 | -0.00380 | -0.00553 | fail |
| 5 all | 0.04321 / 0.04464 / 0.04446 / 0.04400 | 0.03391 / 0.03401 / 0.03525 / 0.03580 | -0.00024 | -0.00207 | -0.00237 | open |
| 5 shares | 0.04000 / 0.04464 / 0.04446 / 0.04289 | 0.03170 / 0.03401 / 0.03525 / 0.03512 | +0.00184 | -0.00001 | +0.00142 | open |
| 6 gap | 0.04714 / 0.05021 / 0.04666 / 0.04668 | 0.03709 / 0.03864 / 0.03662 / 0.03677 | -0.00058 | -0.00200 | -0.00211 | fail |
| 6 all | 0.04504 / 0.05021 / 0.04666 / 0.04701 | 0.03488 / 0.03864 / 0.03662 / 0.03660 | +0.00157 | -0.00039 | +0.00276 | open |
| 6 shares | 0.04270 / 0.05021 / 0.04666 / 0.04647 | 0.03177 / 0.03864 / 0.03662 / 0.03749 | +0.00366 | +0.00217 | +0.00533 | candidate |
| 2 ratio | 0.05297 / 0.05637 / 0.05703 / 0.05484 | 0.04850 / 0.05453 / 0.05418 / 0.05334 | +0.00177 | +0.00020 | +0.00279 | candidate |
| 6 ratio | 0.03928 / 0.05021 / 0.04666 / 0.04564 | 0.03075 / 0.03864 / 0.03662 / 0.03611 | +0.00486 | +0.00154 | +0.00782 | candidate |

Five candidates passed all screens. Seven failed to improve on
at least one control on average and five were inconclusive.
The primary donor error against midpoint in milliseconds was
12.57 vs 12.67 in the Pacific and 12.77 vs 13.24 in Dominica.
A larger secondary gain appeared at slot six using the adjacent
ratio, 17.74 vs 22.01 ms and 6.30 vs 7.55 ms. These summaries
weight long joined gaps differently from fractional error.

## Additional panels

After the initial scores, freeze all methods on the three
[#1005](https://github.com/DenisSergeevitch/whales2human/pull/1005)
panels. Their omission results were known. Keep calendar dates
outside S01 and S02. Also exclude dates in either preceding
panel from the Caribbean. No exact six-gap vector shared with
the training sets. Different dates can still share individuals.

- [Mediterranean S782M](../../SOURCES.md#s782m-mediterranean-dialects)
  has 470 eligible openings before dropping singletons. Use
  464 on 40 dates.
- [Galápagos S03](../../SOURCES.md#s03-galapagos-codas)
  has 133 before dropping one singleton. Use 132 on 18 dates.
- [Caribbean S28V](../../SOURCES.md#s28v-caribbean-repertoires)
  has 1,617 before dropping one exact repeat and seven
  singletons. Use 1,609 on 56 dates.

Cross each test panel with Dominica, Pacific and Pacific
without GAL/unknown dates. Nine transfers share three panels.
Count how many transfers beat every control in mean error,
after each date omission, and at the one-sided .05/459
bootstrap bound. Show the least advantage for each criterion.
Use paired date draws throughout (19,999, seed 4821). Intervals
describe test date variation conditional on the training set.
Such extreme percentiles use very few draws in the tail.

| Slot and input | Mean | Omit | Lower | Least mean | Least omit | Least lower |
|---|---:|---:|---:|---:|---:|---:|
| 2 gap | 8 | 8 | 4 | -0.00048 | -0.00100 | -0.00404 |
| 2 all | 7 | 7 | 4 | -0.00175 | -0.00211 | -0.00402 |
| 2 shares | 8 | 8 | 6 | -0.00534 | -0.00591 | -0.01064 |
| 3 gap | 5 | 5 | 2 | -0.00838 | -0.00877 | -0.01138 |
| 3 all | 6 | 6 | 2 | -0.00613 | -0.00655 | -0.00853 |
| 3 shares | 8 | 8 | 6 | -0.00134 | -0.00160 | -0.00265 |
| 4 gap | 4 | 4 | 1 | -0.00796 | -0.00856 | -0.01217 |
| 4 all | 6 | 6 | 3 | -0.00328 | -0.00370 | -0.00607 |
| 4 shares | 9 | 9 | 5 | +0.00033 | +0.00012 | -0.00177 |
| 5 gap | 1 | 1 | 0 | -0.00952 | -0.01043 | -0.01554 |
| 5 all | 7 | 6 | 2 | -0.00045 | -0.00075 | -0.00516 |
| 5 shares | 9 | 9 | 4 | +0.00119 | +0.00108 | -0.00546 |
| 6 gap | 3 | 2 | 0 | -0.01414 | -0.01514 | -0.02460 |
| 6 all | 8 | 7 | 2 | -0.00018 | -0.00029 | -0.01483 |
| 6 shares | 9 | 9 | 3 | +0.00066 | +0.00050 | -0.01819 |
| 2 ratio | 9 | 9 | 6 | +0.00089 | +0.00049 | -0.00449 |
| 6 ratio | 9 | 9 | 5 | +0.00352 | +0.00282 | -0.01900 |

The primary rule wins on seven of nine. On Caribbean workbook
row 1154 from 14 October 1990, the true fraction was .50307.
Full Pacific donors returned .47139. Even without GAL and
unspecified dates, Caribbean mean error .04643 lost to .04467
at the midpoint. The original click-three shares candidate
also lost to a control on one transfer. Restricting attention
to favourable sites would conceal those losses.

Of the five initial candidates, the adjacent ratio at clicks
two and six and the shares at click six kept positive average
gains against all three controls after each test date omission
in all nine transfers. No method cleared every lower bound.
The two open shares methods at four and five remain open even
though they also won all nine point comparisons. The primary
failure stands. These are possible timing aids only when a
missing location is known. A useful further test would require
independent blind annotations on the same sound and a reliable
way to identify the affected slot.

Codex reconstructed missing times from cumulative clocks and
recomputed every donor prediction independently using compiled
Euclidean distances. All estimates agreed within 1e−12 for
179,537 initial and 112,455 additional timing trials, including
repeated cases across methods. External selection uses the same
records as #1005 and was checked there. No evidence of natural
omissions or an animal's reconstruction process is implied.

# One or two clicks of warning, in milliseconds

[T-5774](https://github.com/DenisSergeevitch/whales2human/pull/5774) · @weals-theater with OpenAI Codex · 2 January 2027 · [First plan](plan.md) · [Counts](result.txt)

**All 63 strict advance warnings in the original Dominica comparison
left at least 138.9 ms until the last marked click.** Requiring 100 ms
still gives 49.45% versus 33.21% for the best single counting position
per date, chosen with hindsight. By 200 ms the order has reversed,
22.76% versus 25.23%. This is time on the annotated records. It gives
no minimum reaction time for a whale.

## Where the clock starts

[#223](../../theories/failed/advance-warning.md) by @Grisha-Pochuev
counts an advance when one or two clicks remain after the
[W01](../../discoveries/closing.md) forecast. Start the clock when the
click **ending** the first gap of at least 100 ms arrives, from click
nine onward. Do not add the triggering gap itself. A second gap could
be shorter. For example, a 100 ms trigger followed by one final gap
of 40 ms earns an advance in clicks but fails this time requirement.

Of 115 eligible rows, eight alarms occur at the end, three are too
early and 41 never fire. Of the rest, 46 leave one click, with a median
182.16 ms and a range 138.94 to 289.17 ms (dialogue lines 2336 and 2339
at the extremes). The other 17 leave two, median 326.78 ms and range
262.38 to 382.66 ms (lines 401 and 39). Neither set lost a hit at
100 ms, the deadline chosen before scoring.

| Date | Eligible | W01 hits at 100 ms | Best fixed position | Its hits |
| --- | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 17 | 6 | 21 | 5 |
| 2 Mar 2015 | 57 | 36 | 17 | 20 |
| 19 Mar 2015 | 7 | 3 | 16 | 2 |
| 26 Mar 2015 | 15 | 8 | 19 | 7 |
| 31 Mar 2015 | 19 | 10 | 18 | 5 |

Every eligible coda counts, including when the chosen click is never
reached. Dates count equally. The counter can pick a different position
for each date and deadline with the answers visible. This upper bound
does not include a different choice for each call according to its
earlier rhythm. The 14.87% count policy in the [guide](../../theories/current/ending-guide.md)
is learned from other dates and is a different comparison.

## Why there is no single cutoff

Retain the one-or-two click condition throughout. At each possible
deadline where a hit expires, choose the counter's best position again.
The sign can change when either method loses a hit. On the original
table W01 leads through 191.6224 ms. The counter then leads through
194.0583 ms, W01 again through 196.2832 ms and counting through 425.0416 ms.
Both are zero above that. The 200 ms example illustrates this curve.
The last decimal is the table's rounding grid, not timing accuracy.

Dropping each contributing day in turn gives a 100 ms advantage of
13.29 to 18.83 percentage points (unrounded inputs). The first loss of
the lead ranges from about 181 to 215 ms. Removing the two second
views of [#2697](../second-view/README.md) gives 48.34% versus 32.65%
on 113 calls at 100 ms. Retaining the other copies instead gives the
same rates. Dropping 15 further rows with known faults or shared
marks leaves 98 calls and 43.16% versus 32.06%. The lead now ends at
179.75 ms. Two dates tie at 100 ms under this screen, and the equal-date
contrast stays positive after any one date is removed.

## Replay

[Code](lead.py) uses Python 3.11+ with no packages. Put the original
[S01](../../SOURCES.md#s01-dominica-dialogues) dialogues CSV outside
the repository. Sharma et al. (2024), Gero and the Dominica Sperm
Whale Project with Project CETI, release 7228c8ee. Original terms
apply. No audio or table distributed. Use the pinned
[shared marks](../../tools/shared-clicks.csv) of the
[shared-click study](../shared-click/README.md) for the last screen.

```sh
python3 -I experiments/lead-clock/lead.py S01.csv
```

The program checks hashes and reconstructs the launch screen. It drops
810 other-date rows, 2,832 short rows, 11 later views and 72 failed
openings. Two development dates have no eligible rows. Expect the
[printout](result.txt), with missed row numbers, every deletion, and
sign transitions as (first tick, sign), 10,000 ticks to a millisecond.
A second calculation lets each admissible suffix vote for its count
position and builds an elapsed clock for W01. It checks both rates
at 0, 100 ms and each transition. Synthetic calls exercise threshold
ties and failed alarms.

All results use the same spent dates. Annotations, overlapping sources,
missing marks and the choice of W01 on Dominica can all affect the
result. The [corrections](../../tools/known-faults.csv) are screened
retrospectively, without assuming the retained rows are clean. A useful
next test would independently mark the end in uninterrupted sound and
record the delay to issue each alarm. Neither the inclusive W01 score
nor the progress checks change.

# Of 565 rhythms heard on three other dates, 142 have three distant witnesses

2 January 2027 · T-5885 · @weals-theater with OpenAI Codex · Exploratory

**A quarter retained.** [@Tenischev’s #5738](../../discoveries/coda-new-places.md)
listed 565 uncertain Gulf entries whose rhythm also appeared among
clear entries on three other dates. All 565 still qualify after
joining dates across midnight. Require each of the four recordings
to be at least 25 km from each other and made on a different device,
and **142 of 565** qualify. The prediction that at least half would
survive fails. This stricter question leaves the original list intact.

## Where the matches go

| Grade | Rows | Three other dates | Separate blocks | Also 25 km apart | Also different instruments | Also four station names |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Clear | 2,740 | 1,097 | 1,092 | 239 | 224 | 117 |
| Likely | 1,236 | 357 | 357 | 97 | 93 | 43 |
| Doubtful | 1,006 | 208 | 208 | 60 | 49 | 22 |
| Pieces of long rows | 460 | 40 | 40 | 15 | 13 | 9 |

Each column adds a restriction. Station names are a sensitivity
because some moorings moved between deployments. G0043 has matches
on three other blocks but none at a distant mooring. G1248 has
G2746, G3987 and G4846 on separate blocks, distant moorings and
different instruments. Of the 565 entries, 466 have five clicks
and supply 116 of the 142 retained. Only 19 have seven or more.

Giving all 51 target blocks equal weight gives 24.0%, close to the
row estimate of 25.1%. Remove a single block from both the targets
and the list of possible donors and the fraction ranges from
**81/532 to 140/488**. Losing 26 July 2019 costs 36 matches among
the remaining targets. Several rows can depend on the same donor.

The stricter match is also less useful at separating unsure calls
from pieces of longer rows. Following @cheack in #5738, weight the
pieces to the same click counts and median gap bins as the unsure
rows. On common support, 2,238 of 2,242 unsure rows, the gap shrinks
from **25.25% versus 16.53%** on the original rule to **6.34%
versus 5.83%** on the new one. These pieces are an imperfect
comparison and cannot give the false-positive fraction.

In the [published third look](../../experiments/coda-new-places/looks.csv)
only 4 of the 36 pictures with prior support keep it. Two looked like
a call and two were undecided. Of the 32 losing support, 24 looked
like a call. Of the 36 without prior support, eight did. One program
judged these selected examples. Distance can remove a genuine local
rhythm. Neither lack of witnesses nor a match decides which entries
are actual calls. No basis here to relabel, assign a whale or infer
that it understood anything.

## Reproduce

[Plan](../../experiments/rhythm-witnesses/plan.md) ·
[Program](../../experiments/rhythm-witnesses/analysis.py) ·
[Counts and examples](../../experiments/rhythm-witnesses/result.txt).
Run `python3 -I experiments/rhythm-witnesses/analysis.py`
at the project root with Python 3.12 and NumPy 2.3.5. All 565 IDs
and date counts reproduce. Scalar log ratios verify every match
from vector log differences. A second search checks each candidate
deployment triple by Hall's criterion. Each pair of deployments must
supply at least two distinct possible blocks and the three together
at least three, after excluding the target block. A synthetic example
shows how three available sites and three dates can still fail.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings),
BOEM, Cornell and WHOI via NOAA NCEI. Reused [#5722](../../experiments/coda-catalogue/README.md)
and #5738 tables by @Tenischev and [corrected metadata](../../experiments/deep-gulf/positions-corrected.csv)
from @buftio's [#5709](../../experiments/gulf-recorder/README.md)
and @abarsegov's #2666. The screen for repeated S9 files from
2 April 2020 excluded zero rows. No audio or source rows copied.

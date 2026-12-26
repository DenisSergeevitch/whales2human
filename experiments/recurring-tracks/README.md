# The 448 listening opportunities came from 274 tracks

**Most opportunities reuse a track.** Of 448 pairs in the
[corrected Hawaiian pause count](../../theories/failed/coda-hush.md#after-review),
267 involve tracks with two to seven calls each. This matters for the
claim about noticing a reaction “in one listener in five.” The
[simulation](../coda-hush/after.py) decides anew at each combination
of track and coda. A persistent reaction on one track is a different
assumption.

The same track can yield several observations. A whale can also
produce several tracks, or two whales can exchange places in one.
The counts cannot give a number of whales.

## Count tracks before simulating responses

We rebuilt the tracker from [the published tables](plan.md#source-and-scope)
for all 46 recordings, checking every decoded hash and all 844 coda
rows. A coda and a steady track at least 1 ms from its direction form
a case. A gap of at least 4 seconds and three median intervals can
count as a pause only if the track continues afterwards. Ending the
track first means loss. Full [selection and scoring rules](plan.md).

| Hawaiian group in 2017 | Cases | Distinct tracks | Most cases on one track | Pauses |
| --- | ---: | ---: | ---: | ---: |
| 1705-196 | 2 | 2 | 1 | 0 |
| 1705-264 | 163 | 111 | 6 | 35 |
| 1705-97 | 25 | 16 | 3 | 3 |
| 1706-121 | 21 | 19 | 4 | 4 |
| 1706-285 | 89 | 53 | 7 | 13 |
| 1706-41 | 148 | 73 | 7 | 15 |
| Total | 448 | 274 | 7 | 70 |

The earlier rule with some later clicks entering the history gives
71 pauses and 61 losses in 451 cases on 275 tracks. The corrected rule
cuts off that history at the first click of the coda. It gives 70
pauses and 60 losses, as reported. Reducing the minimum track length
from 18 to nine raw clicks gives 72 pauses in 455 cases on 281 tracks.
That minimum matters because later clicks can keep a track in the sample.

## How many opportunities would an experiment select?

Assign a 20% chance per case or the same 20% once per track. If a track
appears four times, the latter selects all four or none. The expected
count is 89.6 in both. We can compute the entire count distribution
exactly, before altering a single click.

| Independent draw for each | Standard deviation | Middle 95% of assigned counts | Chance of 44 or fewer |
| --- | ---: | ---: | ---: |
| Case | 8.47 | 73–106 | 0.0000000042 |
| Track | 13.21 | 65–116 | 0.000060 |

So redrawing the same listener **does** narrow the range. Even with
track persistence, selecting as few as one in ten is very unlikely.
The effective number of equally weighted tracks for this particular
calculation is 184.1. It ranges from 109.3 to 182.8 leaving out one
encounter. This calculation assumes independence across tracks. It
does not establish that tracks are independent experimental units.

The corrected count averages 1.64 cases per track (1.49–1.75 on
deletion), just over the 1.5 threshold set for investigating a
persistent response. Nothing here measures whether a simulated cut
would still be eligible, whether it would register as a pause, or
how often the full decision would pass. Those require a further check.
No change to the measured pause count.

## Reproduce

Use a little-endian host with GCC 13, Python 3.12 and NumPy 1.26.4.
From the repository root use a new writable directory WORK outside
the repository. No audio, R object or notebook is needed.

```sh
P=experiments/recurring-tracks
g++ -std=c++17 -O2 -ffp-contract=off "$P/census.cpp" -o WORK/census
python3 -IB "$P/census.py" . WORK/census WORK/output
```

The [reader](records.py) verifies the [input digests](pins.tsv).
The [tracker](tracks.hpp) and [counter](census.cpp) write the case
membership through [the driver](census.py). Expect the three total
counts above, plus the exact distributions and group deletions in
counts.json. Keep members.tsv outside the repository. Coda row
numbers are one-based. Track indices start at zero before filtering.

**Independent check.** Claude Code used a separate scalar implementation
without the lead program or the new counts. The published totals were
visible, as were some old row counts. All 1,354 memberships across the
three versions matched by coda, original track, first raw click and
outcome. Histograms and group omissions also matched. In the nine-click
version alone, taking the square root before or after scaling the
variance changed the track standard deviation by one last binary step.
Both follow from the same integer sum of squares. Two incorrect expected
values in the reader's small tests were corrected before its full run.
This checks reconstruction only. The counts come from one archive.

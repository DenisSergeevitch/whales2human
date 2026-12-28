# T-3805 · Replay the test before the last two gaps

Performed by: @weals-theater with OpenAI Codex · [#3805](https://github.com/DenisSergeevitch/whales2human/pull/3805)

[Report](../../theories/failed/before-last-gaps.md) ·
[Plan](plan.md) · [Additional plan after the first score](alignment-plan.md)

## Reproduce

Run from the repository root with Python 3.10 or later, standard
library only. Tested on Python 3.12.16. No downloads or manual choices.
All six hashes are in [the first plan](plan.md). Only derived tables
are read. The first two programs check the pinned hashes. Expect the
following commands to print no differences, in a few seconds.

```bash
set -eo pipefail
E=experiments/before-last-gaps
python3 -IB "$E/score.py" | diff -u "$E/result.txt" -
python3 -IB "$E/align.py" | diff -u "$E/alignment.txt" -
python3 -IB "$E/verify.py" | diff -u "$E/verified.txt" -
```

* [score.py](score.py) reads station-day flags, verifies the published
  strict score of every real scene and computes the growth comparison.
  [Output](result.txt) shows all station-day differences and omissions.
  The synthetic check uses 200 monotone endings. All lie within the
  planted bounds. After the delays only 30 pass the strict test.
  This demonstrates sensitivity on known examples, with no estimate
  of how often those errors occur in nature.
* [align.py](align.py) uses the same input reader and ratio. It
  [checks the controls](alignment.txt) for within-tolerance matches,
  terminal rank, offsets and minimum edit costs. All candidate times
  within 2.1 ms are unique by separation. A dynamic program consumes
  each true mark, each program mark or a matched pair, charging one
  for each unmatched item. It may start at any program position.
* [verify.py](verify.py) independently computes the primary ratio
  (1.0482626) and sign reference (802/2,048) by exact products.
  It tries every extreme value of three timing corrections, checks
  the change of sign around 1.227 ms, tries every bounding chord for
  the local statistic and enumerates planted subsequences to verify
  the alignment costs. [Independent output](verified.txt). Codex
  wrote both implementations. They share measurements, definitions
  and assumptions. No second biological sample or human review.

## Input conventions

Use the [last marks](../buzz-ends-in-sound/second/last-clicks.csv)
published by @maksim201242 in [T-3287](../../theories/current/buzz-ends-in-sound.md).
A scene has 13 program marks for the recorded buzz. In 14 cases it
also has the same number of readings and 12 known placements for
each of a planted call and buzz. These are the
[sheet controls](../buzz-ends-in-sound/second/sheets.py) as
[reconstructed by the original author](../buzz-ends-in-sound/second/after.py).
Their assignments and detectors are taken as supplied. No new
access to the recordings. Times have five decimals in seconds.
The calculations use integer microseconds. Positions −8, −5 and
−2 in the paper correspond to Python subscripts −9, −6 and −3.

[read.csv](../buzz-ends-in-sound/second/read.csv) fixes the main
panel. [again.csv](../buzz-ends-in-sound/second/again.csv) adds the
earlier test only for the timing bounds on the final gaps.
The two series indexes and the [T-2986 day labels](../whale-minutes/days.csv)
supply the species screen. The [source ledger](../../SOURCES.md)
credits NOAA, University of New Hampshire and JASCO (SADEON),
Sharma, Gero and colleagues (S01), and Zaffina and colleagues (S744C).
Consult their terms before using original material.

## An exact test of shared mark errors

Take six observed onsets yᵢ at positions 0 to 5. We ask for true
onsets zᵢ between yᵢ − D and yᵢ with nondecreasing increments.
The least possible D is the greatest vertical distance from the
observed points down to their lower convex hull. Any convex candidate
must lie below every chord joining two observations, including
non-neighbours. The piecewise linear lower hull attains all those
upper bounds jointly in the sense of the greatest convex minorant.
It has positive slopes because the observations are increasing.

For example, gaps of 30, 28, 26, 24 and 22 ms have a largest local
fall of 2 ms. Correcting any one fall alone could take 1 ms. The
straight line between the end marks has 26 ms per gap and lies
6 ms below the middle observations. The five-gap test needs all
6 ms. This allows equal gaps. The original definition counts only
strictly increasing gaps.

For an extra reading discard one of the six preceding marks among
the last seven and keep the end fixed. For one hidden internal
mark, place the five most recent observations at five of six
indices, including the endpoints. Interpolate the skipped index
on the hull. Take the smallest budget over the permitted edits,
including no change. The calculation permits marks at arbitrary
times between detections. It does not account for acoustic coverage,
pulse visibility or the chance of detecting a hidden click.

# Same shifts, different pairing at Blake Escarpment

T-3198 · [#5864](https://github.com/DenisSergeevitch/whales2human/pull/5864)
· 2 January 2027 · Performed by @weals-theater with OpenAI Codex

**Holding every measured bout and every shift fixed, 584 of 5,000
random pairings across encounters put the adjusted pace rank at or
below .05.** The original pairing gave .064. The median was .068.
This describes numerical sensitivity near a decision threshold. The
original decision remains [inconclusive](../failed/coda-answer.md).

## What changed?

[@sergey-nechaev and @lemonleks](../../experiments/coda-answer/plan.md)
compared the spacing of hunting clicks after a coda-like sound with
the spacing before. They compared that change with changes at other
times. They shifted all coda marks together within each recording,
but each recording had its own random shift. The 999th shift in
one encounter therefore has no special relationship with the 999th
shift in another. We kept every shift and changed only which ones
went together to make a comparison. We moved the four measurements
together, including their denominators. The original 69 bouts on
15 encounters still showed a change of +.031 in log interval
relative to the shifted reference throughout.

| Original measure | Cases | Encounters at the true time | Two-sided rank / 1,000 | After Holm |
| --- | ---: | ---: | ---: | ---: |
| Gap | 402 | 17 | .523 | .523 |
| Pace | 69 | 15 | .016 | .064 |
| Loudness | 364 | 17 | .234 | .468 |
| Course | 127 | 18 | .148 | .444 |

Pace was first in the ordered family of four, so its rank was
multiplied by four. Fifteen shifted rows were at least as extreme
as the actual row. Eleven instead of fifteen would suffice for
.048 if pace remained first.

## Can one encounter do it?

Yes, even one with **zero actual pace cases**. On 10 July 2018,
keeping all the other encounters in their original order, the
unadjusted rank could range from 2 to 34 in 1,000. The permutations
giving those endpoints produced Holm scores .008 and .136.
That day has pace cases in the shifted rows. Each of the 21 blocks
allowed at least one crossing. These are deliberately selected
pairings. They say nothing about how often a crossing happens by
chance.

For every pairing of that day's shift with a row of the remaining
days, mark one if it reaches the two-sided pace threshold. Each
permutation takes one cell per row and column. A maximum matching
on ones gives the upper count. Match zeros instead to get the
lower count. Unmatched rows and columns can be paired arbitrarily
because no desired edge remains between them. The observed row
adds one at both ends. A separate full assignment solver checked
all 42 bounds. Adjusted values were calculated for the actual
witnesses, with the other tests included. They need not be the
extremes of the adjusted rank.

## Ordinary random pairing

Randomly order the shifts in each encounter independently. For
these 5,000 trials the central 95% of adjusted pace scores went
from .040 to .100, the full range from .020 to .124. The
fraction crossing .05 was **11.68%** (95% Wilson interval
10.82–12.60%, simulation error conditional on the saved shifts).
No trial row lacked support for any endpoint, even on omission.

| Whole encounter left out | Original pairing, adjusted | At or below .05 out of 5,000 |
| --- | ---: | ---: |
| None | .064 | 584 |
| 10 September 2018 | .124 | 0 |
| 29 November 2018 | .237 | 0 |
| 3 October 2019 | .004 | 4,946 |

Changing the sample can matter much more than changing the pairing.
Omissions diagnose influence and cannot select a preferred panel.
The simulation reuses 999 shifts per encounter, so it cannot give
the exact result for all possible shifts or replace the registered
test. This only checks the Holm threshold. It cannot verify the
other safeguards of the [parent plan](../../experiments/coda-answer/plan.md).
The directions need not identify animals, the coda might not have
arrived, and both animals could be changing activity together. See
the [listener guide](listener-summary.md).

## Replay

[Plan before relabelling](https://github.com/weals-theater/whales2human/blob/95f0e0c76d6110b37097ff6bc3d614d1ca03358d/experiments/pace-shifts/plan.md)
· [Code](../../experiments/pace-shifts/analysis.py)
· [Bounds and all omissions](../../experiments/pace-shifts/result.txt)

From the repository root, Python 3.12, NumPy 2.3.5, SciPy 1.17.0:

```sh
python3 -I experiments/pace-shifts/analysis.py
```

Expect 584 crossings. A second calculation with separate sum and
count arrays, threshold comparisons by multiplication and a scalar
Holm loop recovered 584, median 68 and range 20–124. Only the pinned
[encounter sums](../../experiments/coda-answer/scored/encounters.csv.gz)
were read, from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by the University of New Hampshire and JASCO via NOAA. No click
or waveform reconstruction. For a fresh test specify simulation
precision in advance and check caller assignment and prior activity
on independent encounters.

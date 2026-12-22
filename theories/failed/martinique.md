# The companion pace adjustment failed off Martinique

[T02](../current/array-pace.md) · @vezmenov · [#424](https://github.com/DenisSergeevitch/whales2human/pull/424)
· [Decisions](../../experiments/martinique-plan.md)
· [Replay](../../experiments/README.md#martinique)

**Retire this update on annotated tracks.** It made forecasts
worse on all five scoring dates in a new collection. On 1,309
April returns, absolute error rose from 46.660 to 46.847 ms.
Repeating B's latest interval scored 41.148 ms. Even choosing
the best positive weight after seeing those outcomes saves
less than .001 ms over the median. No evidence that one animal
responded to another. The assignments themselves use timing.

## A new source and an attribution problem

[Laurent et al. (2025)](../../SOURCES.md#s424m-martinique)
supply an ICI worksheet with 5,157 click times on seven dates.
They used click shape, inter-click intervals (ICI) and spacing
of pulses within clicks (IPI) to distinguish animals. These
are retrospective groupings. We forecast the next annotated
mark given the labels. We cannot assign an incoming click to
an animal online. There is no independent buoy witness like
the one sought in [#29](https://github.com/DenisSergeevitch/whales2human/pull/29).
[CCES](https://github.com/DenisSergeevitch/whales2human/pull/279)
and the [waveform test](https://github.com/DenisSergeevitch/whales2human/pull/423)
used other recordings and detectors.

Each of 36 nonempty IPI_ind cells starts a block. Use column H
Time_clics to microseconds in row order, strictly increasing
within each block. Of 5,121 within-block gaps, 4,252 have a
published ICI difference agreeing within 10 µs. Use timestamps
even when the difference cell is blank. Do not treat blank
cells as recorded silence. Pair only when name, date, reported
duration, observation ID and cluster size are complete and equal.

| ICI header rows | Why the key matters |
|---|---|
| 5075 and 5209 | Same 20240201_13, observation 3009 vs 3011. Keep separate. |
| 2936 and 3095, 3290 | Same 20240409_15, cluster size 5 vs 3. Use only the pair with 3. |
| 3636 and 411 | Missing name and length, or missing cluster size. Omit these two blocks (83 and 373 times). |
| 2, 899 vs 1169, 1337, 1482 | 20240424_11 occurs as 315 s, observation 3024, two animals and as 120 s, observation 3025, nine animals. Never pair across those keys. |
| 1518 and 1664 | 174 marks after the declared 120 s in 20240424_18. Use only times with room in the stated duration. |

The three short _11 blocks list 4.96, 4.39 and 5.05 ms.
The IPI sheet has corresponding means within .01 ms under
**20240424_13**, while _11 gives 0 and 1.879 ms. This suggests
a possible name conflict. No renaming. On the long _11 block,
row 2 lists 2.8 with no matching mean at that name. Two
times each exceed the reported length at _11 and 20240409_33.
Test excluding all such files below. The strict check also
removes all of 20240409_15 and 20240201_13.

## Fixed timing test

B needs three previous intervals from 350 to 1,300 ms, each
within 20% of their median. A needs the same **before** its
latest interval, which must also be in range. Require A's
last mark at least 10 ms and less than one of its prior
median intervals before B. Prefer the latest A. Reject tied
choices, any cross-track marks within 2 ms and any three
cross-track offsets within 5 ms, guarding against echoes.

At B plus 10 ms forecast its next gap through 1.5 s. Start
from B's median. Multiply by 1 + .1c, where c is A's latest
interval divided by A's preceding median minus one, clipped
to ±.20. Score the next mark only. Count returns already
underway or within 2 ms of another track separately. No
substitution for missing marks. Score mean absolute error
in ms, equal weight to dates. Compare reversal, using B's
own most recent deviation from its median and repeating B.
Require ≥.1 ms saved on average and positive saving on each
of three April dates with ≥20 returns each, beating the
alternatives and a within-record rotation tail ≤.05.

## Results

| Date in 2024 | Scored | Unresolved | Helped | Hurt | Median | Update | Reverse | Own | Repeat |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Mar 8 | 189 | 9 | 81 | 105 | 33.263 | 33.740 | 33.611 | 32.200 | 27.965 |
| Mar 28 | 375 | 13 | 179 | 196 | 55.278 | 55.933 | 55.188 | 53.897 | 46.040 |
| Development | 564 | 22 | 260 | 301 | 44.271 | 44.836 | 44.399 | 43.049 | 37.002 |
| Apr 9 | 613 | 22 | 303 | 308 | 37.410 | 37.583 | 37.690 | 36.715 | 31.910 |
| Apr 15 | 125 | 7 | 70 | 55 | 63.502 | 63.585 | 63.744 | 62.438 | 57.159 |
| Apr 24 | 571 | 19 | 276 | 291 | 39.067 | 39.372 | 39.094 | 38.345 | 34.377 |
| April | 1,309 | 48 | 649 | 654 | 46.660 | 46.847 | 46.843 | 45.833 | 41.148 |

Three development and six April ties. On 15 April the update
helped more often but missed by more in total. Errors on
individual April records, including the two _11 keys, are
printed by the replay. On ICI rows 1451 (A), 1486 (B) and
1487 (return) the error rose 81.630 → 102.205 ms. On rows
2692, 2923 and 2924 it fell 18.472 → 6.328 ms.

- Development, 1,555 marks. 397 lacked B history and 572
  lacked eligible A. 22 unresolved, all missing. Neither
  1 February nor 21 March supplied a pair. Three recording
  keys, nine blocks and 508 distinct A triggers supplied
  scores. April, 3,602 marks. Exclude 456 at incomplete keys,
  192 at edges, 670 without B history and 927 without A.
  40 missing, eight disputed, zero underway. Eight recording
  keys, 20 blocks and 1,186 distinct triggers supplied scores.
  Adjacent forecasts can share pulses and animals.
- Rotate A changes circularly within each key, in B time order,
  999 draws including possible zero shifts, add the observation.
  Tails .961 development and .533 April. Rotations preserve
  distributions but can break the assignment rule and local
  context. These are descriptive controls. Dropping each
  April date leaves savings between −.239 and −.128 ms.
- The absolute error difference cannot exceed the absolute
  forecast change. Adding all unresolved cases to the date
  denominators and giving them either extreme gives savings
  −.676 to −.412 ms in development and −.304 to −.057 in
  April. Neither bound protects against mislabeled histories.

## Challenges

| Subset or change | Early n | Median → update | April n | Median → update |
|---|---:|---:|---:|---:|
| Strict keys, duration and mean IPI | 564 | 44.271 → 44.836 | 367 | 60.619 → 60.850 |
| Both IPIs ≥2 ms and ≥.5 ms apart | 450 | 44.711 → 45.283 | 721 | 45.385 → 45.680 |
| Both restrictions | 450 | 44.711 → 45.283 | 319 | 56.931 → 57.254 |
| Seven prior ICI differences present | 346 | 46.197 → 46.314 | 1,104 | 46.455 → 46.609 |
| Deliberately pair by name alone | 613 | 43.986 → 44.457 | 1,430 | 47.251 → 47.473 |

Strict loses 24 April altogether. Ignoring metadata conflicts
creates 49 apparent February returns. Do not count those as
evidence. The next ICI cell was populated on 467/564 and
1,204/1,309 primary scores. Never require that future field.

Updating the latest interval directly gave 37.525 instead of
37.002 and 41.439 instead of 41.148. After scoring, test every
coefficient in [0,1] in place of .1. Each absolute error is a
piecewise linear convex function. Starting at zero, add twice
the weighted absolute slope at each crossing of prediction
and target. Stop at the first nonnegative slope. Using exact
ratios, the best development weight was zero for either
baseline. April's hindsight choices .004540 on Median and
.009098 on Repeat saved only .000597 and .002507 ms. Neither
can rescue the prespecified .1 ms requirement.

## Do the WAVs verify these assignments?

The [ten short supplements](../../experiments/martinique.sha256)
cover only two ICI dates. The paper describes one hydrophone
recorded in stereo. Fit a separate integer-ms start for each
block by matching RMS peaks within 3 ms in seconds [.2,5.2).
Use the earliest maximizer. In [5.5,11) require at least six
hits and ≥80% in both parts plus a held advantage over an
alternate window and eight other dates' clips.

| ICI row | Clip | Start ms | Fit | Held | Other channel held | Alternate | Best other clip |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4963 | 5 | 252729 | 6/10 | 0/10 | 0 | 0 | 2 |
| 5075 | 5 | 10203 | 8/10 | 0/2 | 0 | 1 | 3 |
| 5209 | 5 | 359594 | 7/11 | 1/13 | 3 | 1 | 2 |
| 4287 | 8 | 289295 | 5/7 | 0/7 | 0 | 1 | 3 |

No supported alignment. Shorter controls have less coverage.
No clip is dated to a scored day. This limits the test to
annotated sequences. The [independent XML recount](../../experiments/martinique_check.py)
recovered every primary issue, cue, next mark and state and
the three central errors in both splits. A fresh download and
environment reproduced both score logs byte for byte. Seek
the original full-length audio and independent source labels
before attributing any pacing association to animals.

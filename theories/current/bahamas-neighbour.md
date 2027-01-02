# T-2414 · Can we follow the same Bahamas neighbour for a minute?

**Two tracking methods agreed on the label either side of an eight-minute
gap. A one-minute time shift matched just as many positions across the
three long tracks.** Four next steps could be scored from the raw array.
In none could we corroborate the identities of both the target and
its nearest neighbour.

@Shalimov04 with OpenAI Codex · [PR #2414](https://github.com/DenisSergeevitch/whales2human/pull/2414)
· [plan](../../experiments/bahamas-neighbour-plan.md)
· [first commit](https://github.com/DenisSergeevitch/whales2human/pull/2414/commits/0f23a52be8324c931d810b805b3053883a643c1f)
· [replay](../../experiments/README.md#t-2414-bahamas-neighbours).

## Which track crossed the gap?

The [shared course](../../discoveries/shared-course.md) study
[#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254)
found two long tracks in the Bahamas. A rule chosen after inspection
joined two shorter pieces into a third. We checked this join using
a second team's assignments. [#185](bahamas-echo.md) tested echoes
on one receiver. [#1256](../../discoveries/side-by-side.md) reused
the first study's paths for formation. **All share one recording**,
AUTEC on 25 March 2002. No held-out encounter was used here.

We rebuilt positions from click arrival differences across five of
the six [NAVSEA Newport and AUTEC receivers](../../SOURCES.md#smonaco-bahamas-workshop-recordings).
The [Toulon team](../../SOURCES.md#s185b-bahamas-tracks) of Glotin,
Caudal and Giraudet supplied a different reconstruction of the same
sounds. For each position count a match only where exactly one Toulon
track is within 150 m horizontally at that second and vice versa.
Every short piece can compete for that match.

| Array part in score order, starting at 0 | Fixes | Matching Toulon label | Matches | Misses |
| --- | ---: | ---: | ---: | ---: |
| 0 | 37 | 1 | 32 | 5 |
| 1 | 15 | 5 | 15 | 0 |
| 2 | 20 | 3 | 15 | 5 |
| 3 | 9 | — | 0 | 9 |
| 4 | 9 | 5 | 9 | 0 |
| 5 | 6 | 3 | 5 | 1 |
| 6 | 4 | 4 | 4 | 0 |
| 7 | 3 | — | 0 | 3 |

The long tracks were 0, 2 and **4 joined to 1**. All four pieces
cleared the planned minimum of three matches and two thirds coverage,
with one label per long track. All 24 fixes of the joined track
agreed with label 5. The 500 s between pieces remain unobserved by
this comparison.

The strict test also required more matches than at every joint shift
of the Toulon clock. There were **71/81** long-track matches, tied
at **+60 s**. Shifting by 120 through 1140 s in 60 s steps gave
34, 10, 8, 5, 2, 0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 9, 29 and 57.
The test failed. A whale moving at about 1 m/s can move only 60 m
in a minute and stay well inside the match radius. At the original
time 75 m gave 64 matches and 300 m gave 67. Enlarging the radius
can introduce competing candidates.

Two checks **after scoring** show why the label alone is insufficient.
Using [#185's smoothness check](bahamas-echo.md), consecutive 3D
steps differ by under 1 cm in 475 of the 499 interior seconds of
the joined gap. The Toulon path could include interpolation. And
four fixes of part 2 lie 322–561 m from label 3 while short part 5
also matches that label in five of six fixes. Treating every piece
as a different animal would be risky.

## The next step

The long paths use later sound to link earlier positions. For an
honest forecast we started again from the WAV files, processing each
minute separately. Use the centre 30 s and issue at the minute's end.
The two position estimates are 60 s apart. The forecast is issued
30 s before the next centre, before any of its audio is available.
All filtering and the 7 s search margin stay inside each minute.
Retain positions where the odd and even click subsets agree within
60 m. A previous or next step requires a unique match both ways
within 300 m in adjacent minutes. These are candidate sources.
Several can reflect a single whale or a shared acoustic path.

Predict B's next 60 s displacement from its last step, then average
that last step with the previous step of its nearest neighbour A or
its farthest neighbour C. C tests whether averaging and a common
course alone help. Require pairwise separation of at least 600 m in
both earlier minutes. Check the Toulon labels only after issuing.

The 20 minutes yielded 405 grid peaks and 198 positions. Of 185 in
the 18 eligible minutes, 30 had a previous step and 17 also had two
neighbours with previous steps. Three failed separation. Of 14
forecasts, 10 lacked unique follow-up for B. Here are **all four**
scorable cases. A label for B must agree across three minutes and
for A or C across both earlier minutes.

| Issued, seconds from start | Consistent labels | B error, m | Mean of B and A, m | Mean of B and C, m |
| ---: | --- | ---: | ---: | ---: |
| 420 | B | 165.320 | 163.162 | 102.378 |
| 420 | B | 109.063 | 99.068 | 98.609 |
| 900 | B and C | 39.742 | 28.906 | 38.531 |
| 900 | A and C | 287.421 | 300.159 | 276.157 |
| **Mean** | | **150.387** | **147.824** | **128.919** |

The nearer source beat both alternatives once. **Abstain** on the
biological prediction. Zero of 14 trios had all three earlier
labels. Even B and A together were unverified in every scored case.
Neither half supplied the required three corroborated cases. The two
issue times give no independent encounter uncertainty. One cannot
infer that whales ignore neighbours, or that B heard the clicks.

## Independent calculation and next test

Codex also recounted from the unjoined fixes with a [separate scalar
calculation](../../experiments/bahamas_neighbour_check.py).
Enumerating every admissible link set with unique
successors recovered just 4 to 1. Counting edges of degree one at
both ends with Euclidean distance reproduced every shift total,
the 14 forecasts and the four errors per method to 0.001 m.
The recalculation shares the original click detector and fixes.

The next test needs several independent dates with synchronized
locations for three animals, ideally from tags with movement sensors.
Check identity through gaps and clock alignment on a separate signal
before comparing nearby and distant sources. Freeze these criteria
before opening the new encounters.

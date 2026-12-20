# Can we diagnose a late cue without knowing what happened next?

[Result](../../theories/failed/sonar-midpoint.md) · [Original four examples](angular-limit.md#which-half-of-the-beat) · [Audit plan](../sonar-midpoint-plan.md#audit-the-outcome-conditioning-of-the-four-examples)

The first phase check recovered 73 histories from truncated signals.
We started with 424 **scored** returns. Choosing those 424 already
used a future observation. In addition, the practical travel gate in
the earlier route search need not capture all paths allowed 50 m of
excess length. Both issues matter even if every calculation inside
the selected sample is correct.

This further check on the same [S09](../../SOURCES.md#s09-whalesonic)
recordings starts from the original single-cue detector. It does not
read the outcome tables. It makes no change to a forecast. The
measurements remain exploratory under the
[failed calibration](audits.md#calibration). This audit was designed
after seeing the first four examples.

## What is available

Keep a cue when the primary record reaches issue time and no
compatible B pulse has appeared by the preceding cutoff. This includes
a return in the last 50 ms, since the method does not yet know about
it. Reread the primary pressure through issue, strip the buffered
marks and verify the two histories and features. Never ask for B5.
Use only completed half-second blocks through **cutoff** in both
waveform windows for the matching step. The final 50 ms of the
primary waveform can inform the original detector before cutoff.
The independent waveform comparison does not get this segment.

B and C reverse primary and companion roles, except for missing
Rec-B Top on December 3. C means Rec-C except Rec-A on December 1.
There is no independent-encounter comparison between these views.
Each candidate uses two histories, each with four clicks. Even when
checking three earlier B marks at the companion, B4 is needed on the
primary to issue a prediction and measure the angle.

## Travel and coverage

Use the [same physical model](angular-limit.md#model). For a primary
B mark use the most recent nominal whole-second separation of the two
stations in three dimensions. [The band file](prior-spacing.txt)
stores changes as second = floor(metres/10) within each slice. The
code uses only the most recent band, never its duration. If the
lower bin edge is d metres and the observation is r seconds into
that second, set

    D_min = d − 2ur,    D_max = d + 10 + 2ur.

Position and pick errors are added separately. At the two physical
arrival times the separation is at most
D_max + 2ρ + 2uε + u|h₀|, with h₀ the actual arrival difference.
The difference in direct ranges is bounded by that separation. The
two nonnegative path excesses can differ by at most H. So the
absolute **measured** delay must be at most

    (D_max + 2ρ + 2uε + H)/(c₀ − u) + 2ε.

Take the largest bound over the marks being sought at H = 50 m,
round up to milliseconds and use that band for both tests. Keep
28 extra samples for peak alignment and 400 for waveform extraction.
Abstain on incomplete coverage or a missing primary waveform window.
The very same cutoffs apply to the three time-displaced comparisons.
A shift moves only the center of the companion search. The band width
stays the same. Some displaced comparisons fit when the actual one
would run off an edge. Report common support separately.

This use of the latest past track point removes a dependence on
the future *minimum* or *maximum* separation over a slice. The
[conversion code](../../SOURCES.md#s09p-whalesonic-processing)
specifies a nominal instrument depth and includes smoothing of GPS
positions. Only prefix availability in the released products has
been checked. Motion error bars are assumed, not calibrated here.

## Measuring distance before the fourth pulse arrives

**Four-mark search.** Apply the [independent matching rules](blind-plan.md)
to B1–B4 alone. Require a strong route. Include all broad endpoints
and any additional four-mark endpoints from [the original detector](paired.py)
on the same companion prefix. No match to A on the companion is
needed. Use the largest delay, with the raw primary locator as origin,
in the [range inequality](angular-limit.md#range-from-one-extra-timestamp).
That gives a lower bound L₄ on the primary range plus half the excess
of the B4 path.

**Three-mark search.** Separately use the same waveform, drift,
correlation, direction and strength rules only on B1–B3. This can work
before the fourth pulse could have crossed the baseline. For each
candidate path, from each matched pulse i get Lᵢ by the same inequality
with D_min at that pulse. Let Δ equal the measured primary gap i to 4
plus 2ε, and sᵢ the direct range at i. Then

    sᵢ ≥ Lᵢ − H/2
    G ≤ ((c₀ + u) Δ + H)/(c₀ − v)
    s₄ ≥ Lᵢ − H/2 − uΔ − vG_max.

Here G is the elapsed time between emissions. Arrival order implies
emission order in this calculation. The smallest allowed true arrival
gap is 0.35 × 0.88 − 0.006 = 0.302 s, longer than H/(c₀ − u).
If emission order were reversed the measured separation before pick
error could be at most H/(c₀ − u). For positive G, the primary's
advance and source movement can shrink the distance by at most
uΔ + vG, and the extra path can shrink by H. Hence cΔ ≥
(c−v)G − uΔ − H. Taking the lowest c gives the stated upper bound.
The derived lower bound on s₄ also bounds s₄ plus half its excess.

Take the greatest of the three bounds for each route, then the least
of those results over **all** broad routes. This requires one route
with three correct secondary matches. As two challenges, take the
second largest per route (two correct on some route suffice) or the
minimum over every single candidate at every mark, including candidates
that failed to form a route (only one correct match anywhere needed).
The last calculation still requires strong-route support to enter the
comparison. It relaxes the assignment assumption on that fixed sample.

**Phase.** Keep the smaller primary angle estimate and reduce it by
30°, down to zero. Use H = 50 m. As a sensitivity take H = 0 and
no angle reduction with the same searches. In each case the
[phase lower bound](angular-limit.md#which-half-of-the-beat)
uses the resulting nonnegative lower range at B4. Compare strictly
with ½ among cues earlier than ½ at the primary, and with ¾ among
all cues. None of these bounds requires B to respond. They require
a true geometric angle at least as large as assumed, a correctly
identified primary train, and the specified companion support.

## Direct checks of the limits

[An independent simulation](motion.py) follows the station and
source positions to the actual moving points of reception. The
same 100,000 random motion scenarios run at H = 0 and H = 50 m,
with velocities at the limits, extra paths at the endpoints of
the interval, pick and position errors, and angles overestimated by
up to 30°. The calculated phase floors stayed below the actual
phases in both runs. Every hundredth case also checks the scalar
implementation against the independent one. A collinear construction
leaves just 0.030 m slack in the B4 range bound. Ignoring the time
allowed by H in G_max would overstate the range by 0.496 m. Omitting H
from the two-sided gate can miss by 34.965 ms on either side. These
examples check mathematics and code. None verifies field assignments.

### Packet 78 at two deadlines

In the [selected example](angular-limit.md#a-test-on-the-selected-example),
the other station is **Rec-A**, unlike the scheduled companion Rec-C.
Using [band.py](band.py) with the wider gate gives the following
counts. The B4 search used a waveform prefix. The remaining searches
are alignment checks on the complete clips.

| Station | History | Original → widened radius, ms | Broad before → after | Strong after |
| --- | --- | ---: | ---: | ---: |
| Rec-A | B1–B4 | 412 → 453 | 25 → 25 | 2 |
| Rec-A | A1–A4 | 412 → 454 | 13 → 13 | 2 |
| Rec-A | B1–B5 | 412 → 453 | 40 → 40 | 2 |
| Rec-C | A1–A4 | 494 → 531 | 21 → 21 | 4 |
| Rec-C | B1–B5 | 494 → 530 | 129 → 129 | 2 |
| Rec-D | A1–A4 | 395 → 433 | 20 → 20 | 5 |
| Rec-D | B1–B5 | 395 → 432 | 0 → 0 | 0 |

No new broad route. The span still includes both signs at Rec-A
and runs from −603.02 to −564.90 ms at Rec-C. No B5 route
emerged at Rec-D. These are all the paths under the **specified
screen**. Widening a travel band does not remove the other filters
or resolve the two-omission [counterexample](opposite-order.md).

- By issue at 81.0460725 s the block ending at 81 s is complete.
  The latest B4 delay remains +43.17 ms, including the original
  detector's one alternative. Use the lower spacing 539.397 m
  from the preceding whole second and the smaller 110.71065°
  estimate, in place of 550.9165 m and 110.7173°. The earliest
  measured gap bound decreases from 182.655 to 177.615 ms at H = 0,
  and from 127.953 to **122.915 ms** at H = 50. Values rounded
  to nearest. Both still exceed 105.43 ms conditional on that angle.
- The stricter cutoff was 80.9960725 s. The last block above is
  **3.9275 ms too late**. At the last usable block ending at 80.5 s
  the full B4 band is unavailable. Searching only B1–B3 at Rec-A
  gives 14 broad routes and **zero strong**. Abstain. This specific
  argument cannot be made under that earlier deadline with these
  detectors.

## Results without requiring a return

Both masked runs finished before the old outcome labels were joined.
All 527 and 693 histories matched the eligible keys exactly. B has
544 single cues less 16 with an earlier return and one without full
issue coverage. C has 721 less 26 and two. These groups include four
and six calls that had actually returned during the processing buffer.
Only 424 and 563 eventually scored. The exact commands and the earlier
[forecast denominators](README.md#from-peaks-to-forecasts) distinguish
these populations.

Read the half column as a count **among early cues with a test**.
The last column uses all tested cues. A test needs a strong match
and both primary direction estimates. The estimates use common
channels. At least one true path still has to be in the broad set.
All rows below allow H = 50 m and reduce the angle by 30° unless
specified. The earlier and later searches are alternatives on the
same histories. Do not add across rows.

| View and companion history | Active (early) | Full band | Strong | Tested (early) | Past half | Past ¾ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B, four | 527 (259) | 74 | 62 | 61 (30) | 3 | 5 |
| C, four | 693 (330) | 91 | 72 | 72 (31) | 3 | 1 |
| B, first three | 527 (259) | 469 | 388 | 385 (183) | 23 | 29 |
| C, first three | 693 (330) | 618 | 510 | 507 (247) | 24 | 29 |

The four-mark search lost 452 B and 595 C cases at cutoff. The
three-mark search lost 57 and 68 there. Both lost one B and five C
at the start. C had two with no companion. The four-mark tests span
six B and five C day groups and 12 and 11 slices. Three marks cover
six groups in each view and 15 slices each. The auxiliary detector
contributed extra endpoints on 15 of 61 and 17 of 72 four-mark tests.

### Four marks and assignment sensitivity

All six half-crossings below use disjoint primary ticks **within
view**. Each row gives the file start in UTC, the slice offset and
the zero-based primary B4 sample at 100 kHz. Fractions are rounded
down at four decimals. These labels refer to putative sources.
A missing target can reflect an omission or changed direction.
It never establishes a pause.

| View | File start | Offset, s | B4 sample | Status later | Broad / strong | At recorder | Lower bound with four | With three |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| B | Dec 15 21:24:43 | 120 | 9654674 | Scored, 211 | 35 / 12 | .3734 | .5609 | .5197 |
| B | Jan 1 19:25:53 | 120 | 4980194 | Scored, 241 | 8 / 5 | .4354 | .5754 | .4560 |
| B | Jan 11 08:00:48 | 13500 | 5845759 | Missing | 71 / 15 | .4671 | 1.0107 | .6863 |
| C | Jan 1 19:25:53 | 900 | 3056021 | Scored | 235 / 89 | .3381 | .6559 | .6152 |
| C | Jan 1 19:25:53 | 900 | 4102297 | Scored | 137 / 10 | .4170 | .7276 | .6851 |
| C | Jan 11 08:00:48 | 120 | 12480933 | Missing | 427 / 8 | .4830 | .5665 | .5444 |

Of the [four original examples](angular-limit.md#which-half-of-the-beat),
211 and 241 survive the new four-mark search. Cases 55 and 354 lost
coverage at cutoff. Their three-mark floors are .4734 and .6514.
Only **211** crosses under both versions of the stricter search and
also survives dropping the best of three earlier matches (.5090).
Even in the January 11 B example, exceeding one **prior median**
does not show that the next pulse occurred or preceded cue reception.

Demanding the full four-mark noise and filter margins of **both**
detectors leaves 58 and 78 covered, 49 and 61 tested. Results are
3/26 and 2/29 past half, 5/49 and 0/61 past three quarters. This
loses the first C example. The band endpoints in the auxiliary
detector merit special care. With history ticks 3330000, 3390000,
3450000 and 3510000, an exact +39000 sample delay can fall just
outside a 390 ms floating-point comparison. [band.py](band.py)
repeats the delay, regression and residual gates in integer ticks.
It changed **zero** endpoint sets on the 61 and 72 real tests,
60 and 76 displaced tests and both histories in the original 424
scored cases. No exact midpoint tie occurred in the 1,894 pressure
test opportunities before exclusions.

### What happens if part of a route is wrong?

| Companion support | B half / ¾ at H = 50 | C half / ¾ at H = 50 | B direct, original angle | C direct, original angle |
| --- | ---: | ---: | ---: | ---: |
| Four marks | 3 / 5 | 3 / 1 | 9 / 12 | 8 / 11 |
| Three marks | 23 / 29 | 24 / 29 | 50 / 73 | 59 / 88 |
| Two correct in three | 22 / 27 | 23 / 28 | 47 / 70 | 56 / 80 |
| One individual correct | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

The first two columns use the reduced angle. Use the denominators
above, with the three-mark sample unchanged in the last three rows.
The final row is an important failure. Once all isolated candidates
enter, neither threshold is forced anywhere.

Of 23 and 24 three-mark half-crossings, 19 and 17 eventually scored.
Three B and six C targets were missing, one B was in the buffer and
one C lacked corroboration. The greedy disjoint counts are 22 and
21, sorting by file and primary B4 and skipping any shared primary
mark. Removing January 11 leaves **1/48** and **4/60** early cases
over half, **5/111** and **3/117** of all over three quarters.
Removing it from the four-mark search leaves **2/22** and **2/25**
over half and **4/44** and **1/53** over three quarters. These are
highly selected, repeated views of a small number of recordings.

### Can displaced signals produce the same warning?

Use a separate row for each cue and backward shift that fits both
the actual and shifted search. One opportunity may appear three
times. Each cell below gives actual / displaced counts on the same
pairs. The half and ¾ columns use all pairs as their common base,
so a failure to match cannot create a warning.

| View, history | Covered pairs | Strong | Tested | Early tested | Past half | Past ¾ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B, four | 205 | 175 / 12 | 172 / 12 | 85 / 6 | 9 / 1 | 15 / 1 |
| C, four | 202 | 158 / 7 | 158 / 7 | 67 / 1 | 8 / 0 | 3 / 1 |
| B, three | 1282 | 1087 / 291 | 1078 / 289 | 508 / 145 | 65 / 25 | 83 / 34 |
| C, three | 1640 | 1353 / 331 | 1347 / 329 | 651 / 156 | 66 / 28 | 82 / 27 |

The controls give many fewer matches, especially with four pulses.
Conditional on finding a match the displaced records still often
produce a crossing, for example 25/145 against 65/508 for early
three-mark B tests. The primary timing and angles are unchanged
when shifting, so these fractions cannot estimate a false-positive
rate or the likelihood of a real response. They show directly that
a late-cue warning alone is insufficient evidence of correct identity.
See the [check using no angle](localpair.md).

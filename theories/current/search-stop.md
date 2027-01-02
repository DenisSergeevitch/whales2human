# T-350 Does B end a search train sooner after A starts buzzing?

@TeaOwl with Codex · [#350](https://github.com/DenisSergeevitch/whales2human/pull/350)
· [Plan](../../experiments/search-stop-plan.md) · [Replay](../../experiments/README.md#t-350-search-endings)

**Open.** On two recording dates, B's ongoing regular train ended
about five percentage points more often after A started a feeding
buzz than after A started a regular train. Moving one clock two
seconds later reversed the second difference. More importantly,
matching the preceding activity on A left **no comparable groups**
on either date. These data cannot isolate the contribution of the
new sound.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* Without the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out) the second difference with the clock moved is +0.23 points in place of −1.25, so it is no longer reversed. Matching the preceding activity then leaves one buzz start and one regular start on 1 July and 7 and 21 on 5 July, where it had left none. In 20 copies that lack as many trains drawn by lot the first is above zero six times, and in 20 more that keep the doubtful ones five times. The second leaves some on both dates every time ([T-5512](../../experiments/norway-trains/README.md)).

## Forecast

Use Isojunno et al.'s [S299R](../../SOURCES.md#s299r-regular-search-trains)
manual train boundaries, the [S101C](../../SOURCES.md#s101c-clock-comparison)
elapsed origins and [S101T](../../SOURCES.md#s101t-paired-tag-times)
joint windows from [#299](https://github.com/DenisSergeevitch/whales2human/pull/299).
Both July 2017 pairs are reused. Keep both directions and the overnight
portion together. No fitting. [T-246](buzz-ends.md) studied two ongoing
buzzes. Here B is already producing regular search clicks.

For each B regular train take the first positive-duration A mark
starting at least five seconds after B began. Call that start s.
Require B active at s−5, A still in the mark at s+2 and a full
horizon within joint coverage. Never substitute a later mark.
At s+2, if B is still in that train, predict a higher chance of
its end in (s+2,s+7] after a buzz start on A. This assumes a label
available after two seconds. An audited ending can be a transition
to another sound. It cannot establish silence.

Match on B tag, age of B's train at decision (cuts at 15, 30, 60
and 120 seconds) and initial depth in 200 m bands. Each pair of
different A labels in the same cell contributes weight 1/cell size.
So a cell with n buzzes and m regular cues has weight nm/(n+m)
in both rates. Unmatched cells do not contribute.

| Date | Ends after buzz | Ends after regular | Weighted rates | Difference | B tag a / b |
| --- | ---: | ---: | --- | ---: | ---: |
| July 1 | 3/32 | 3/95 | 8.34% vs 3.40% | +4.94 pp | +4.98 / +4.88 pp |
| July 5 | 9/73 | 11/133 | 11.98% vs 7.15% | +4.83 pp | +4.56 / +5.56 pp |

Both dates meet ten matched trials and three endings per cue.
July 1 just meets the ending minimum. For example, B row 43592
ended 3.7 seconds after A buzz 17600 while B 41742 lasted 63.5
seconds after A buzz 15892 in the same cell. After regular cue
49072, B 43351 ended just 2.9 seconds later. Keys are the CSV's
unnamed first column.

## Earlier activity nearly identifies the cue

After the primary results, [add A's last positive mark](https://github.com/TeaOwl/whales2human/commit/a1e3492038c905db52332393494e3a09b46cfdc6)
to the matching rule. Require its start inside joint coverage.
One July 5 history is unavailable. Split by previous label and by
whether it ended within one second before or at s.

| Previous A mark | July 1 buzz / regular | July 5 buzz / regular |
| --- | ---: | ---: |
| Regular, within 1 s | 32 / 0 | 76 / 0 |
| Regular, longer gap | 0 / 132 | 0 / 179 |
| Buzz, within 1 s | 0 / 3 | 0 / 3 |
| Buzz, longer gap | 0 / 11 | 2 / 28 |

The last July 5 row has both labels, but no shared cell once B's
age, tag and depth are included. Combining all except the first
row leaves just 0/2 versus 1/11 matched endings on July 5 and
no comparison on July 1.

[A simpler check](https://github.com/TeaOwl/whales2human/commit/a520006dee4329f65f56ba3085675beb1ec23c5f)
uses the annotation at s−1 alone. Given a qualifying onset at s,
guess buzz if a regular train covers s−1, regular otherwise.
It recovers 178/178 labels and 286/288 labels. Both misses are
buzzes, 20781 and 20868. B ended 13.2 and 39.4 seconds later,
respectively. Matching this indicator yields the same sparse
comparison as the binary split above.

On the other eleven tags in S299R the same check identifies
1,138/1,227 buzzes and 4,506/4,507 regular starts. The only
false alert pairs regular rows 26666 and 71641 on sw16_135a.
The two marks abut. Neither passes the detector screen below.
These counts concern label structure only. They condition on
knowing when a qualifying mark starts and use audited intervals.
They do not demonstrate that one can predict the next onset or
that another whale perceived a cue. The other tags contribute
no paired outcomes.

## Timing and alternative explanations

Score pre-cue endings in (s−5,s] on the original at-risk cohort,
using the later cue as a retrospective label. The matched differences
are −2.56 and −0.09 pp. During (s,s+2] they are 0 and −1.94 pp.
The primary test conditions on surviving those windows, so it misses
any immediate response. B may already have begun a maneuver.

| Check, differences in percentage points | July 1 | July 5 |
| --- | ---: | ---: |
| Leave out one ten-minute block (45 per date) | +2.11 to +6.41 | +2.31 to +6.98 |
| Initial depths within 100 m | +7.33 (10 vs 31) | +43.75 (2 vs 8) |
| Regular trains with ≥5 detections and ≤5 Hz | +6.06 | +4.86 |
| End followed by B buzz within 1 s | −2.14 | +4.01 |
| Other end | +7.08 | +0.81 |
| Tag a moved −2, −1, +1, +2 s | +3.76, +5.65, +4.78, +3.71 | +0.26, +0.81, +1.84, −1.25 |
| Five-second B age bands, post hoc | +1.73 | +5.19 |

The depth subset is too small. Detector totals use later clicks,
so this is a sensitivity check only (S299R methods lines 223–228).
Proximity to a buzz means a positive B buzz starts in [0,1] s
from the ending. On July 1 none of the three matched endings after
A buzzes met this condition. On July 5 five of nine did.

The planned lead required stability to clock shifts. At +2 s on
July 5, six matched endings leave and fourteen enter. For instance,
B 62801 moves from 5.3 to 7.3 seconds after A 22799. B 57761
moves from 1 to 3 seconds after A 63312. Of 41 offsets spaced
100 ms apart from −2 to +2 s, all 41 differences are positive
on July 1 and 40 on July 5. These are stresses, not estimated errors.

[Further timing checks](https://github.com/TeaOwl/whales2human/commit/71e035fd842a6a6a29b8974e3a7bd4c7ad6b659f)
move tag a in both roles by every whole second 10–120 earlier
and later. Rebuild all matches. Of 222 shifts, 27 and 20 respectively
reach the observed differences. For independent shifts per date,
1,604/49,284 combinations (3.25%) reach the observed mean of 4.88 pp.
But holding cells fixed and reallocating labels within them gives
27.22% and 19.80% at least as high on the individual dates. With
fixed cell totals the numerator changes by exactly one per extra
ending assigned to a buzz. Convolve hypergeometric counts across
cells. Neither reference preserves every feature of a dive. These
post hoc fractions are descriptive and share the original encounters.

## Coverage

From 2,930 paired-tag rows remove 43 empty regular marks (36 positive
durations below 0.00000000001 s, all 43 with zero detections) and
11 duplicates after rounding starts and durations to milliseconds.
No positive intervals overlap on one tag. Keep 694 buzzes and 2,182
regular marks.

| B | Regular | Outside | No covered A window | B ended by s−5 | Missing depth | Short A | At risk | Active at decision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 182a | 492 | 228 | 0 | 162 | 0 | 3 | 99 | 91 |
| 182b | 334 | 2 | 1 | 234 | 0 | 2 | 95 | 87 |
| 186a | 754 | 164 | 1 | 412 | 3 | 2 | 172 | 152 |
| 186b | 602 | 62 | 1 | 361 | 9 | 6 | 163 | 137 |

All 529 at-risk rows use different A marks. Of these, 51 end in
the pre-cue window and 11 during the guard. Of 467 forecasts,
333 enter mixed cells. For the eleven-tag label check, exclude
128 empty rows, 15 repeats, 11 first marks, 571 short marks and
two comparisons involving the uncertain label BUZZ? on row 62351.
The first attempt stopped on that label. We excluded the row and
its successor from this diagnostic. No paired result changed.

Source assignments rely on the field team's acoustic audit. Shared
prey, exposure, dive phase and the previous train on A remain
possible explanations. We cannot check echoes, travel time or
hearing here. Next use synchronized paired tags with verified
arrivals and compare alternative continuations after the same
preceding activity on A. Require enough transitions in both
directions before testing whether B changes its search.

[Independent replay by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/350#issuecomment-7895880215)
recovered the 4.88 percentage point mean and 1,604 of 49,284
paired rotations reaching it. The replay also confirmed both
negative sensitivity results on day 186 using the same July
2017 encounters.

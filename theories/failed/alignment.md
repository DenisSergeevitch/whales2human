# When two whales point the same way, which one turned?

T-90 · [#90](https://github.com/DenisSergeevitch/whales2human/pull/90) ·
@KarimovDev with OpenAI Codex · Exploratory · [Replay](../../experiments/README.md#paired-orientation)

**Retire the forecast of extra alignment after the fifth click.** On
three recording dates the error rose from 8.11° to 8.59°. There is a
second problem with using the angle between two whales as a response.
In 8 of 31 cases where that angle shrank, the presumed listener ended
up pointing farther from the caller's original direction.

## Two openings about 23.5 seconds apart

On 19 March 2015 two tags recorded both openings. For each, let A be the
provisional caller and B the other wearer. A positive number means a
smaller angle after five seconds. To measure B's contribution, hold A's
direction fixed at the fifth click. For A's contribution hold B fixed.
These comparisons need not add to the joint change.

| [S01](../../SOURCES.md#s01-dominica-dialogues) rows A/B | A → B tags | Initial angle | Joint change | B alone | A alone |
| --- | --- | ---: | ---: | ---: | ---: |
| 1498/1347 | 078c → 078a | 110.36° | −2.94° | +2.65° | −5.85° |
| 1350/1501 | 078a → 078c | 59.30° | +4.55° | −2.71° | +6.24° |

In the first example B turned toward A's initial direction while the
pair diverged. In the second, the angle fell to 54.75° even though B
turned the other way. It had already fallen 33.82° in the five seconds
before the opening. [#49](https://github.com/DenisSergeevitch/whales2human/pull/49)
found that the caller accounted for nearly all the narrowing **depth**
gap in this second example, using a different time anchor. These are
two views of one encounter.

The [Jacobs et al. tags](../../SOURCES.md#s06-depth-and-posture) give
estimates of body orientation. We assume comparable heading references
and stable tag positions. We have no track of where either animal is
relative to the other. Pointing in a similar direction says little about
distance, swimming velocity or hearing. See the
[orientation methods](../../SOURCES.md#s90m-orientation-methods).

## What failed

The [plan](https://github.com/KarimovDev/whales2human/blob/4a47e6d074360e4d0e254eefebc62cd2fec97700/experiments/alignment-plan.md)
preceded paired angle calculations. Prior work on
[one wearer's turn](https://github.com/DenisSergeevitch/whales2human/pull/13),
[descents](https://github.com/DenisSergeevitch/whales2human/pull/14) and
[strokes](https://github.com/DenisSergeevitch/whales2human/pull/76)
overlaps these data. Shared travel could explain both turns.

At each local fifth arrival take the last ten 10 Hz samples through
that tick. Average the unit vectors from heading and pitch, normalize,
and measure the 3D angle between the two axes. Repeat five seconds later.
Predict the reduction using the median change from five similar moments
10–180 seconds earlier on this pair. Match on angle, trend and both
wearers' depth, pitch, vertical speed, turn and annotated activity.
Each comparison ends at least five seconds before the forecast.

For an opening linked across tags, add 10% of the current gap, at most
5°, to this prediction. Both forecasts respect the possible angles.
This tests a specific adjustment at a marked event. Earlier windows can
contain calls. The annotations cannot establish silence. No settings
were fitted across dates.

| Date | Windows | Closer | No change error | History error | With cue | B alone, history → cue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 13 | 6 | 12.161° | 15.342° | 16.110° | 5.698° → 7.747° |
| 2015-03-19 | 2 | 1 | 3.747° | 2.258° | 2.827° | 2.975° → 2.025° |
| 2015-03-31 | 51 | 24 | 5.819° | 6.738° | 6.831° | 5.650° → 6.098° |
| Equal weight per date | 66 | 31 | 7.242° | 8.113° | 8.589° | 4.774° → 5.290° |
| 2015-04-01, separate | 23 | 7 | 5.032° | 5.914° | 6.207° | 4.073° → 4.733° |

The rule needed to save at least 0.5° of mean absolute error and improve
B's forecast. It cost 0.477° and 0.516° respectively. Joint forecasts
improved 31 times, worsened 34 times and tied once. Dropping one date at
a time in table order gave savings of −0.331°, −0.430° and −0.669°.
All eight whole-date sign flips did at least as well as observed.
This is a descriptive check with just three groups, one contributing
51 windows and another only two. We cannot count independent animals
or infer a population effect from these windows.

## Could the timing or calibration explain it?

- In 17 of 31 closures the angle was already shrinking in the five
  seconds ending just before click one. Among all 29 windows without
  prior closure, the cue cost 2.193° jointly and saved 0.258° for B.
- Move both anchors back 10, 15, 20, 25 or 30 seconds and rebuild the
  comparisons. Joint savings were +2.186°, −1.493°, −1.400°, +0.376°
  and −2.034°. Two earlier anchors beat the event. These controls use
  known event times retrospectively.
- Shifting B by −0.2 or +0.2 seconds gave −1.540° or −0.251°. Rotating
  B's heading −10° or +10° gave −0.131° or **+1.345°**. The reversal
  depends on the two March 19 windows. Remove them and the +10° saving
  becomes −0.468°. B's forecast worsened under all four perturbations.
  These are sensitivity checks with no measured error bound.
- In a [follow-up planned after the first scores](https://github.com/KarimovDev/whales2human/blob/c208de30a1b7a15abacca97871333fdfedafc429/experiments/alignment-checks.md),
  adding the same cue to a no-change forecast increased joint error
  from 7.242° to 7.770° and B's error from 4.579° to 5.612°.

## How much can we trust the roles?

Across [seven development dates](../../experiments/README.md#which-recordings-count),
[Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) supplied 3,030
annotated series with 17,053 clicks. Of these series, 2,686 opened with
four gaps of at least 15 ms spanning at most two seconds. Requiring
each gap to differ by less than 2 ms across the two views gave
283 candidate links. A unique modal offset rounded to seconds with at
least five matches retained 273 links (74, 11 and 188 by date). Shifting
that offset by ±1 through ±10 seconds gave two links in total. There
were no repeated row assignments in the retained links.

We provisionally credit local role 1 to the wearer. We excluded 45
links crediting both wearers, 114 crediting neither and
17 with a competing annotation within 2 ms on either tag through click
five. See [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
and [#66](https://github.com/DenisSergeevitch/whales2human/pull/66).
All 97 remaining links had coverage from −222 to +6 seconds after
allowing for release flags. A five-second exclusion on both tags removed
31 overlaps. Each retained pair counts once. Matching whole-record
offsets is retrospective. We assume direct arrivals and use local fifth
clicks because clock differences and sound travel are confounded.
Coincident echoes, incorrect labels and unmarked sources remain possible.

The later audit matched [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
by onset, four gaps and focal status, then compared pulse spacing within
clicks to other focal openings on each tag. The two examples above were
the only ones supporting A under the [specified cutoffs](../../experiments/alignment-checks.md)
(S19A rows 1474/1333 and 1336/1477). Reference medians were too similar
in 60 cases, two lacked sufficient pulse data and two lacked an agreed
match. Shared annotations, viewing angle and possible prior use of pulse
spacing preclude independent identification. See
[#71](https://github.com/DenisSergeevitch/whales2human/pull/71) and
[#85](https://github.com/DenisSergeevitch/whales2human/pull/85).

For all nine combinations of clock and heading shifts, four March 31
pairs closed while B moved away from **both** A's initial and final
directions (2153/2438, 2171/2456, 2182/2470, 2288/2576). In 2153/2438
the gap shrank 1.61°–11.88° while B moved 6.07°–7.61° away from the
initial axis. None of the four passed the pulse check. Conversely, in
1350/1501 B's change toward A's final axis ranged from −4.70° to +0.64°.
No proposed counterexample passed every guard.

## Separate date and verification

The [locked implementation](https://github.com/KarimovDev/whales2human/commit/c208de30a1b7a15abacca97871333fdfedafc429)
also lost on 1 April, already used in [F04](dive-state.md). This date
stays separate. Of 249 series (1,468 clicks), 246 qualified. We found
88 candidate links, 60 at the modal offset and three at displaced
offsets. Exclude six double credits, two with neither credit, four
conflicts and 25 overlapping windows. All had sufficient coverage.
The cue helped 8 of 23 joint forecasts and hurt 15.

Codex devised and tested the rule. A separate local calculation used
integer arrival times, a four-gap range search, direct vector sums and
angles from cross and dot products. All 89 paired row IDs, forecasts,
changes and errors agreed to six decimal places, as did all 66 audit
ranges and role classifications. The [published script](../../experiments/alignment.py)
rebuilds each row. This checks computation on the same recordings.

**Next test.** On new encounters with synchronized, calibrated tags,
assign the source independently of the timing and measure the recipient's
own change relative to the caller's direction at arrival. Keep the
caller's movement separate even when the pair becomes better aligned.

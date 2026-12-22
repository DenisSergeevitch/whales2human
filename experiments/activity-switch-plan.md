# T02 · Does a recent switch on A anticipate a switch on B?

@artkruglov with OpenAI Codex · 22 December 2026 · [Shared rhythm](../theories/current/shared-rhythm.md)

Exploratory. We have seen these deployments and results from
[#1006](../theories/failed/buzz-timing.md), [#368](../theories/failed/buzz-direction.md),
[#613](../theories/failed/buzz-order.md), [#866](../theories/failed/omnibus-voices.md),
[#1028](../theories/current/half-second.md) and
[#1209](https://github.com/DenisSergeevitch/whales2human/pull/1209).
The plan precedes the switch scores. No new encounters or untouched test.
An earlier slowdown in #1209 motivated testing the **leading animal's
change** against a forecast that knows both animals' earlier activity.

## Prediction before B's next bin

One means at least one annotated start in a fixed bin, zero no marked
start. After two equal bins on B, predict whether B's next bin changes
state. Use A's last completed bin before a guard interval. Require A to
end opposite B. At fixed final state and fixed amount of earlier activity
on A, does a **fresh switch** on A make the same switch on B more likely
than an established difference? Include both directions of change.
A zero does not establish silence or the end of a bout.

Use five past bins on each channel. Of the three A bins immediately
before its last, let k count those in B's current state. Require k=1 or
2 so either order is possible. Fresh means the immediately preceding
A bin was in B's state. For B ending 00, A endings 0101 and 0011
have the same count and end active. The first just changed. Shared
conditions, dive phase, persistent bouts, changing detection or competing
roles could produce a lead without either whale anticipating the other.

- Use the [#368](buzz-direction/score.py) standardized logistic ridge
  (penalty 10). Forecast a switch from B's older three flags and recent
  state, plus its motion in Norway. Context adds A's oldest flag, k,
  state by k interaction and in Norway A motion, absolute depth gap and
  lag. Use the same cases. Add log(1.5) times (fresh − k/3) to the
  context log odds. Centering is a fixed order reference. Compare the
  identical update using the oldest instead of newest of the three bins.
- Score mean squared probability error (Brier), positive gain if context
  error falls. Average within deployment group, then equally across
  groups. Report raw counts by direction, very small cells, removal of
  each group, and 999 rotations (seed 1209) of fresh flags within group,
  ordered pair, B state and k, including immovable cells. Keep order by
  forecast time. Count shifts tying or beating the observed gain.
- Require lower mean error than context, B alone and the older-bin rule
  on the four 2019 groups, improvement over context in at least three,
  positive gain after deleting any one and fewer than 50/999 matching
  shifts. Missing groups or a missing change direction limit scope.
  Failure retires this update on the sample. No score proves cognition.

## Primary series, separate wearers

Use [S148M](../SOURCES.md#s148m-norwegian-minute-records) and
[S160W](../SOURCES.md#s160w-norway-2019-paired-tags). Use the pinned
#368 reader, five-bin motion histories and baseline masks, explicit
buzz-start records, UTC minute starts and first boundary depth.
Every complete minute on B at ≥20 m is a possible target. End A's last
minute 30 to <90 s earlier. No fallback for missing data. Select on
history before checking the B target's mask and mark. Count all ordered
pairs, including all six directions of the 2005 trio, with the whole trio
one group. Report any reused target minutes.

Leave one early group out in development (2005 199, 2017 182 and 186).
Train on all three and score 2019 groups 241, 244/245, 255b/c and 259.
Keep nights and both directions together. Check ±15 s A clock changes.
Report 241 separately per [#401](../theories/failed/norway-pair-separation.md).
Keep same-animal, ambiguous-extra and cross-experiment pairs outside
primary evidence. Check eligibility on those overlapping deployments.
Timing is retrospective. No direct arrival, exposure or hearing inferred.

## Separate check on social codas

Reuse local labels on all [S01](../SOURCES.md#s01-dominica-dialogues),
[S19A](../SOURCES.md#s19a-retagged-deployment),
[S81A](../SOURCES.md#s81a-april-annotations) and
[S04](../SOURCES.md#s04-may-recordings) first sheets. B is local role 1
or marked focal, A pools the other marked sources. Use 3 s bins from
file zero in May or first mark within exact REC elsewhere. End at
file duration or last mark, whole bins only. Split sw061b00 as in
#1028. Exclude windows containing unclear labels or disputed focal
credits (equal lengths, intervals within 2 ms on another same-day tag).
Use all May views to check credits but remove b19/21/26 from scoring.
Check removing b27 and sw143a 8. Require one full bin of guard and use
the same update, without sensor features. Leave one date out per table.
All views stay together. Score separately, never add reused annotations.
Count excluded sources and missing support. Recheck with the bin origin
moved half a bin. Partial labels, excerpt selection and source switches
make this a check on annotations only. No raw clip or detector peak
without separable roles counts as an animal.

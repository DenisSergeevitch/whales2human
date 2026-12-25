# T-1199 · Can both speakers be traced through a possible clarification?

**Still open.** The two tags give two overlapping three-coda windows
with complementary source labels on every coda. In time order they read
**a–b–b and b–b–a**. Neither is an alternating exchange. In the wider
one-tag analysis one five-click return lasted 24% longer
than the opener. Its speaker assignments are uncertain, and we found no
comparable pair of exchanges. The data cannot tell us whether either
animal asked for clarification.

[PR #1199](https://github.com/DenisSergeevitch/whales2human/pull/1199)
· @ildarshidullin-png with OpenAI Codex
· [Frozen plan](https://github.com/ildarshidullin-png/whales2human/blob/58bcc177b8268dbec6300a15c1fabbc8ca5e224f/experiments/reply-source/plan.md)
· [Additional checks](../../experiments/reply-source/challenge.md)
· [Reproduction](../../experiments/README.md#reply-source-check)

## What would count

Keep [T-357](clarification-repeat.md) from [#357](https://github.com/DenisSergeevitch/whales2human/pull/357) fixed. At the last marked click
of B0 compare **fewer clicks than A0** with the same count. Predict
that A1 repeats A0 more slowly. All three marks must be consecutive
in the clip, each with ≥3 clicks and a pause of 0.1–10 s after each completed
coda before the next. A repeat preserves count and normalized gap shape
(total variation ≤0.10). Require at least 10% greater duration and no
shorter minimum gap. Only after a hit in the fewer-click group, ask
if B1 matching A1 in count and shape predicts a change of form at A2.
Condition on a recorded return. Boundaries, attribution and screens are
retrospective. No online end detector, movement baseline or inference
from missing calls.

T-357 had 0/21 vs 2/35 slow repeats on development and 0/2 vs 1/12
later, with zero matched pairs. Both May 2018 dates below are new to
this question. Other tracks already used them. There is no fitting,
untouched reserve or pooling with previous data.

## Which records could answer it?

| Source and repeatable check | Decision |
| --- | --- |
| [Diamant et al. and DSWP, S82R](../../SOURCES.md#s82r-recording-identifiers), pinned `Results.xlsx`, sheet `allcodas` | Filter `codaNUM2018` 1–4930. Count 1,639 nonzero `IDN` entries. No start time in `TsTo` or `Tag on + TsTo` for these historical rows. A recording key cannot measure a pause. |
| [Hersh et al., S02](../../SOURCES.md#s02-pacific-codas), [Beguš, S03](../../SOURCES.md#s03-galapagos-codas), [Hersh et al., S782M](../../SOURCES.md#s782m-mediterranean-dialects) | Inspect the ledger CSV headers and count 24,237, 687 and 5,291 data rows respectively. Within-coda intervals, no explicit individual plus timed starts. Group or coda codes cannot fill in either field. |
| [Oliveira et al., S365O](../../SOURCES.md#s365o-azores-arrival-angles), Tables I–II and Figure 1 | The Azores tags pm10_222a/b are a lead for directional source checks. The paper does not supply two synchronized, complete, click-level sequences. No inference from sharing a date. |
| [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings), Dominica | May 20, sw140a/b, 586 codas and 3,468 clicks in the launch set, plus 89 codas and 518 clicks in three omitted views used only for checking sources. May 23, sw143a, 172 codas and 953 clicks. Keep each date together. |

These are checks of specific releases. No claim that a field team
lacks better data. The 2014–16 [S81A](../../SOURCES.md#s81a-april-annotations) workbook
[overlaps the earlier sample](../failed/wearer-transfer.md). Do not count another export
as a new observation.

## What two tags can establish

Reproduce the [T-202 links](../failed/sensor-shape.md) using seven
worksheets and their mono 60 kHz recordings. Unique equal-length codas
with ≥4 clicks and all intervals within 2 ms link views of one event.
Require ≥4 links in a clip pair and an onset offset within 15 ms of
the median of the *other* links. The 22 links cover 111 click positions.
Largest absolute residual 5.09 ms or less. Shifting either way by one
second keeps zero. The offsets are local and include propagation.
They do not bound absolute clock drift or identify the emitting animal.

| Clips on a / b | Linked | Both focal | Neither focal | One focal | Consecutive runs of single credits in time order |
| --- | ---: | ---: | ---: | ---: | --- |
| 15 / 19 | 9 | 3 | 2 | 4 | b · a · b · a |
| 16 / 21 | 13 | 6 | 0 | 7 | bb · abba · b |

A dot breaks adjacency on at least one tag. A letter means that only
that tag credits its wearer. On a16/b21, worksheet row pairs including
headers go **19/15 → 20/16 → 22/18 → 21/17**. Row 22 begins at 124.973 s
on a, before row 21 at 125.818 s. Taking rows in file order would
manufacture a–b–a–b. Dropping intervening events would also make the
first clip pair appear to alternate.

Of four adjacent pairs with complementary assignments on both events,
two alternate and pass the timing and duplicate gates. Just one survives
the additional waveform check. For 10/11 single credits, ≥2 of the first
three click positions had peaks ≥3 times background on both tags without
a near-full-scale flag (≥0.999 absolute in the 3.5 ms window). At +30 ms
0/11 did. Even before this gate **zero** alternating triples or five-turn
chains qualify. This is a missing denominator, not a failed response.

## The separate one-tag test

On 27 launch sheets A is labelled wearer. B pools nonwearer calls and
might change individual. Of 758 rows, 274 are focal, 241 nonfocal and
243 unassigned. Sort all rows by onset, then row. Unknowns block
adjacency. The collision screen uses all clicks within a clip (six
rows within 2 ms of another). Compare wearer gaps across **all** tags
on the date including the omitted sheets (nine disputed launch wearer
rows). Veto opposite-role copies within 2 ms per gap. No May release
flags from the earlier deployment are applied.

Of 704 complete three-row windows, 102 have the requested label order,
36 also pass both pauses. A shared-pulse flag removes sw140b clip 25
rows 54/55/56. Equivalently, starting at an eligible B0 and then
looking ahead gives the following coverage.

| B0 vs A0 | Eligible starts | Clip ends | Wrong next role | Pause fails | Returns | Any repeat | Slow | Fast |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fewer | 53 | 0 | 12 | 25 | 16 | 12 | 1 | 0 |
| Equal | 24 | 0 | 7 | 10 | 7 | 4 | 0 | 0 |
| More | 17 | 1 | 2 | 2 | 12 | 10 | 0 | 0 |

- May 20 gives 0/10 after fewer clicks and 0/9 after more, with no
  equal-count returns. May 23
  gives 1/6, 0/7 and 0/3. Omitting May 23 loses the sole hit and all
  equal controls. Omitting May 20 leaves only one date.
- Only two of 16 fewer-click cases have an equal-count control in
  the same clip. Neither shares its prior A count. No pair reaches
  duration (factor 1.20), time (60 s) or disjointness matching.
  The date-mean risk difference is undefined. Requiring 250 ms before
  A returns leaves 16 vs 6. Greedy disjoint windows leave 13 vs 6.
  Rotating within clip, role and prior count changes **zero** cues.
  No sensitivity produces a pair. The rotation cannot distinguish the explanations.
- Without [the two disputed clips](may-join.md), sw140b 27 and sw143a
  8, the 28 remaining returns give 0/9 vs 0/7 and 0/12. The previously
  specified minimum per step remains 20 pairs on ≥4 dates with ≥5
  discordances. Neither step can be decided. The sample lacks independent comparisons.

## One slow repeat under scrutiny

In sw143a clip 8, rows 3/4/6, the five-click series lasts **1.0066 s**
and its five-click return **1.2497 s**. Shape distance 0.01153, minimum
gap 156.25 → 197.28 ms. The intervening four clicks last **1.0469 s**,
longer than the opener. Only 10/16 fewer-click replies are briefer.
Rows 7 then 5 are both focal. There is no qualifying B1 to test.
A miss is sw140b clip 13 rows 2/3/4, seven, five and seven clicks.
The form returns in 1.3053 s after 1.3367 s, without slowing.

[After seeing the candidate](../../experiments/reply-source/challenge.md)
we checked all 14 marks in its original audio. At the strongest local
peak within ±2 ms the repeat still passes. The two pauses are 199.4 ms
and 4.119 s. Moving each endpoint ±10 ms still leaves positive gaps
above 100 ms. This tests arrival order on a single recorder. No direct
path, travel time to a listener or hearing is established.

All 14 peaks clear three background deviations, as do three of 14
shifted windows at +30 ms. Nine reach the near-full-scale threshold. Every
mark has another qualifying peak 3.03–3.28 ms after the main peak,
compatible with internal pulse spacing. Worksheet IPIs of 3.13, 3.16
and 3.20 ms offer no clear separation. Echoes, masking, missing calls
and disputed attribution remain possible.

As a further exploratory check, score three consecutive wearer labels
with the same timing and near-copy vetoes. Slow repeats occur in 0/9,
3/39 and 0/2 windows respectively (0/7, 2/36, 0/1 after exclusions).
Ordinary pacing can also produce this shape change. These windows are
not matched controls.

**Next test.** Obtain continuous paired or localized recordings on
several dates. Retain all starts and unresolved source assignments.
Verify the two direct paths independently of rhythm and the disputed
speaker labels. Check for both B counts after similar A openings in
the same minute and enough five-turn follow-up before scoring. The
[independent recount](../../experiments/reply-source/check.py) agrees
on all 35 windows, cue classes and repeat outcomes on these same recordings.

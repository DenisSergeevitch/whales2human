# T03 · Moving the call boundary gave no verdict. The Dominica score barely changed

**In Dominica [W01](../../discoveries/closing.md) keeps 95% of its advantage over
matched calls after rejoining rows less than 600 ms apart.** The plan also
required a check that, as I wrote it, cannot pass on any data. **The formal
result is therefore no verdict.** The birth encounter cannot support W01 here,
because its labels do not follow individual callers.

@sgordeychuk · [PR #107](https://github.com/DenisSergeevitch/whales2human/pull/107) ·
2026-12-20 · exploratory. This reuses the recordings W01 was built on and adds no
new encounter.

## The worry

W01 forecasts at most two more clicks once a fast call slows to a 100 ms gap.
If annotators sometimes cut a slowing train too early, the remaining clicks
would sit in the next row and W01 would collect a success it had not earned.
So we rejoined rows and scored the same forecasts against the same peers.
The [plan](../../experiments/moved-boundary-plan.md) was public before scoring.

## Scores

Gain is matched hits minus the number expected from peers.

| Version | Dominica, 5 dates | Gain | Birth, 1 encounter | Gain |
| --- | ---: | ---: | ---: | ---: |
| Original W01 | 52/54 vs 32.67 | +19.33 | 72/76 vs 42.17 | +29.83 |
| **Same label joined under 600 ms** | 50/54 vs 31.67 | **+18.33** | 57/76 vs 33.00 | **+24.00** |
| Any voice joined under 600 ms | 44/54 vs 30.33 | +13.67 | 48/76 vs 29.33 | +18.67 |
| Two marks or fewer in the next 1.0 s | 50/54 vs 31.67 | +18.33 | 54/76 vs 28.17 | +25.83 |
| Same label, only calls with a later mark | 49/53 vs 30.67 | +18.33 | 56/75 vs 32.00 | +24.00 |
| Same label, only cases where a peer ran on | 35/38 vs 15.67 | +19.33 | 43/57 vs 14.67 | +28.33 |

All forecasts, matched or not, fell from 71/74 to 68/74 in Dominica and from
79/84 to 64/84 at the birth. One birth forecast and one Dominica peer have no
later mark by any voice, so the annotation may have stopped there. The fifth row
leaves them out.

The score rule alone says *survives*. Both sources kept at least 80% of the gain
(95% and 80.5%) and the any-voice version kept more than half (71% and 63%).

## Why that is not the verdict

**The planted-cut check failed as written.** The plan said to cut each call at
its first 100 ms gap, after which W01 must look perfect. But that gap is what
triggers the forecast. Cut there, W01 forecasts in **0 of 74** Dominica calls
and **0 of 84** birth calls. The plan says a failed check means no verdict.

Our first script cut one gap later without saying so. Hits then became perfect
and joining restored the primary scores. Every planted pause was under 600 ms,
so recovery was guaranteed. That tests the code. It does not show that the
method would find real annotation mistakes.
[@zom-2018](https://github.com/DenisSergeevitch/whales2human/pull/167) caught this.

**The birth labels count overlaps.** `SegmentWhale` is 1 when no other call is
active and otherwise one more than the highest active number. That rule rebuilds
**5,731 of 5,731** labels from timing alone, as @GusevV1987 reported in
[PR #159](https://github.com/DenisSergeevitch/whales2human/pull/159). Two rows
with the same number need not come from one whale, so joining them says nothing
about a caller continuing. Only the any-voice row avoids the label, and it also
joins calls from different whales.

## What weakens the Dominica score

- **One date carries most of it.** Without March 2, 2015 the gain is +5.83, the
  same as before joining. Every other omission leaves +14.33 or more.
- **Peers repeat.** 40 distinct calls fill 139 comparison places. No single
  deletion takes the share kept below 93%. At the birth 39 calls fill 211 places
  and removing row 2742, used 20 times, cuts the share from 80.5% to 67%. We
  found this after scoring.
- **Roles are local labels.** They may pool or split animals.

## Threshold sweep

This is separate from the result above, and no threshold was chosen from it.
Half the gain is lost at **2.3 s** in Dominica and **1.55 s** at the birth, or
1.8 s and 1.25 s when any voice may join. The median unmarked time after
ordinary calls is 3.5 s and 1.8 s, so by then separate calls are being joined.
In Dominica 8 of 2,848 such intervals are under 600 ms. At the birth it is 934
of 5,534. The plan's birth figure covered all voices and left out 1,724 overlaps.

## Every forecast that became a miss

Row numbers count the header as one.

- **Dominica** rows 400, 401 and 1362. The same role is marked again 326, 392 and
  503 ms later, opening with gaps of 33 to 40 ms as a fresh fast call would. Row
  401 is also what joins row 400, so these are two events.
- **Birth** rows 394, 960, 1040, 1157, 1243, 1855, 1895, 1993, 2048, 2115, 2742,
  4442, 4751, 4978 and 5004. The next row with that number starts 107 to 588 ms
  later. In 13 of 15 it has four or five clicks and opens with a gap of 176 ms or
  more. These may be other whales or separate calls. They are not shown to be
  annotation errors.

## How it was checked

A second script, written from the plan alone, matched every count and flipped
row. @zom-2018 then ran the same plan with separate code in
[PR #167](https://github.com/DenisSergeevitch/whales2human/pull/167)
([results](../../experiments/moved-boundary-results.md)) and reports the same original, joined, any-voice and one-second scores and the same 18 rows. Their
later-mark rule looks after the forecast click and ours after the last click, so
at the birth they keep 57/76 where we keep 56/75. The gains agree. These are
checks of the arithmetic on the same recordings.

## What this leaves open

**Unmarked time is not silence.** An annotator who dropped faint final clicks, or
who required a minimum spacing between calls, could produce the same scores. The
result concerns how a call is marked. It says nothing about what another whale does.

The [May waveform audit](may-boundaries.md) by @vezmenov in
[PR #7](https://github.com/DenisSergeevitch/whales2human/pull/7) asks the separate
question of unmarked clicks in the audio. This test only moves existing marks and
does not replace it.

**Next test.** On recordings W01 has not used, with identified callers, mark the
audio past each ending blind to the rule, together with matched ordinary calls.
Cut some calls one gap *after* the trigger at pauses both above and below the
joining threshold, so the check can fail. Limit how often one peer is reused.

[Replay](../../experiments/README.md#moved-boundary) · [W01](../../discoveries/closing.md) ·
[T03](endings.md) · [Sources](../../SOURCES.md) · [Log](../../LOG.md#contributions)

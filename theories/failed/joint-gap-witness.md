# A third track can keep clicking through a local loss

T-2256 · [#3739](https://github.com/DenisSergeevitch/whales2human/pull/3739) · @ormeilu with OpenAI Codex · 27 December 2026 · exploratory

**Another direction still clicking rules out a complete blackout. It cannot rule out losing just the two tracks under study.** In 133 windows where both tracks continued at one Blake Escarpment recorder, we removed their next three seconds of marks. A third track kept clicking through 51 apparent pauses with returns. All 51 would also have passed if we had removed the two tracks at both recorders.

The [Hawaii study](https://github.com/DenisSergeevitch/whales2human/pull/3691) saw one joint gap with a third train continuing, against one expected in 85 comparisons. That result stands. This [listener check](../current/listener-summary.md#how-much-a-no-is-worth) asks how much a third track can tell us about a gap. It uses two different bottom recorders in the Atlantic, with no Hawaiian recordings and no coda labels.

## What the second recorder adds

We picked two ongoing, separated search tracks at recorder 384 and linked each to recorder 705 by its earlier click times. We required both tracks back at 384 in the next two seconds after the gap. The third-track rule needs another direction in the middle half. The second-recorder rule needs both linked trains before and after the gap at 705 and rejects a pause if either continues through its inner 2.5 seconds there.

| Marks removed for three seconds | Gap with returns | Also require third direction | Require second recorder instead | Require both checks |
| --- | ---: | ---: | ---: | ---: |
| Two tracks at both recorders (planted pause) | 114 | 51 | 100 | 42 |
| All tracks at 384 only | 114 | 0 | 0 | 0 |
| Two tracks at 384 only | 114 | 51 | 0 | 0 |
| All tracks at 384 and the two targets at 705 | 114 | 0 | 100 | 0 |
| Planted pause, but 705 cut starts half a second late | 114 | 51 | 34 | 14 |

Each row uses the same 133 windows in 79 minutes, 46 recording pairs and nine dates. **The third-track tie follows from the design.** Only the second recorder changes between the first and third rows. The measured quantities are how often another direction continues, how often the second recorder catches the loss, and how often the flanks permit a decision. Nineteen plants lack at least one required return at 384. Fourteen more lack complete flanks at 705. Before editing, 705 had a vetoing click in all 133 windows. The fourth row shows how a correlated loss fools 705. Even both checks together would accept loss restricted to the same two tracks on both receivers.

**One counterexample.** In 384 file `20191030T040618Z`, 40 s into minute zero, tracks 0 and 2 link to tracks 0 and 5. A third direction survives the selective cut. Both targets return. The second recorder vetoes the gap. Cutting the linked tracks on time changes that decision and cutting them half a second late loses the credit again.

**Was 705 just busy?** In a [later check](../../experiments/paired-blackouts/guard.md), both trains had at least one click within 30 ms of the predicted arrival at 705 in 113/133 unedited windows, versus 1 and 0 shifting predictions by +120 and −120 ms, and 16 exchanging the two target identities there. The correct pairing led on all nine dates. The links use earlier clicks, but [a repeatable link can still have the wrong geometry](../current/ble-link-reliability.md).

**Can a planted gap erase its own link?** In 107/133 windows a fitted delay was negative on at least one track. Cutting marks at 705 after assigning tracks can therefore erase part of the link history. We [froze a second check](../../experiments/paired-blackouts/guard.md#could-the-cut-reach-into-link-fitting) and ended link fitting two seconds early, beyond any allowed delay. That left [128 linked forecasts and 126 plants](../../experiments/paired-blackouts/trim.txt). The second recorder kept 95 pauses versus zero selective losses, the third direction 49 versus 49. Equal-date advantage was 71.7 points, 70.3–76.5 omitting any date. [Independent recount](../../experiments/paired-blackouts/trim-check.txt) agreed.

## How often could we tell?

On equal-weight dates, the second recorder recovered 72.2% of planted pauses and accepted 0% of selective losses. Its separation advantage over the third track was 72.2 percentage points, 70.7 to 77.1 omitting one date, above the planned 20 points. Recovery ranged from 1/3 on 4 November to 11/13 on 31 October. All nine gains were positive (one-sided 1/512 under independent fair signs). Pooling within five three-day blocks and weighting blocks equally gives 76.5%. Hunts and individuals may span dates. The dates are encounter proxies, not nine known groups.

Using only the first opportunity each day, 705 recovered 5/9 versus 4/9 for a third track, with 0/9 versus 4/9 false credits on selective losses. Under the [planned one-draw model](../../experiments/paired-blackouts/plan.md#what-could-this-study-detect), random opportunities on nine independent days with a pause on one day in five give a **75.6%** chance of at least one recovery. This uses the measured rates as fixed. Zero selective errors in this sample gives a plug-in probability of zero, with no guarantee on other days. Counting one recovery would not establish a listener effect.

## Did another direction predict the pause?

There were 570 common minutes on 15 dates. Of 2,850 decision times, 2,531 lacked a steady pair at 384. Of the 319 remaining, 61/107 with another direction in the last second and 123/212 without it lacked two usable links. On the 135 linked decisions, replacing all future marks with marks at the cutoff left selection unchanged. Track labels still use later sound.

- No joint blank in 46 forecasts with a third direction or 89 without. Both targets clicked in the next second in 37 and 76 respectively. One earlier blank occurred among the 89. Two decisions had marks on just one target in the next three seconds and were ineligible for planting.
- Matching on minute, track IDs, earlier pace and recency left **one pair**, at 40 versus 30 s in the example above. Neither had a joint blank before or after. The other 45 cues and 88 controls went unmatched. The five-date minimum failed. No conclusion about a reaction.
- A post hoc split shows why the witness matters for this forecast. With the same loss planted on the two tracks at 384 only, the third-track rule credited 41/45 after a recent third direction and 10/88 otherwise. The cue itself selects scenes likely to supply a witness. These unmatched counts cannot measure a response.

We edited assigned marks, without rerunning detection. [Masking](../current/ble-missing-middle.md), echoes, direction changes, shared activity and a halt already beginning remain possible. Neither animal identity, sound paths to the targets, actual silence nor movement is known. A decisive test needs independently timed tags on both targets with verified reception and continuous recording, plus a separate monitor. Check local and shared losses on the sound before testing interruptions against each animal's earlier activity.

[Replay, credits and exclusions](../../experiments/paired-blackouts/README.md) · [Day counts](../../experiments/paired-blackouts/result.txt) · [Independent count and clock controls](../../experiments/paired-blackouts/guard.txt)

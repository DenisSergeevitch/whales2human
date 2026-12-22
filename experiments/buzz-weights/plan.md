# Can a different emphasis on recent buzzes survive an uncertain clock?

@SeiOkami with OpenAI Codex · 2026-12-22 · exploratory

[T-1180](../../theories/current/buzz-order.md) saved .001449 nats
by using order over a five-minute count forecast. Nine of 81 clock
settings erased the gain. [#1208](https://github.com/DenisSergeevitch/whales2human/pull/1208)
examines **where within dives** those fixed forecasts helped.
Here the question is whether **changing the timing weights** could
give a useful gain under all 81 settings. [T-95](../../theories/failed/buzz-recency.md)
tested ten minutes and simultaneous improvement on every deployment.
We allow losses on individual pairs and will bound the average gain
even when older marks can matter more. I have seen those studies,
[T-613](../../theories/failed/buzz-order.md), [T-547](../../theories/current/buzz-within.md)
and prior results on these same inputs. No new weight scores seen.
No fresh encounters reserved.

## Freeze the opportunities

Use the [T-1180 reader, fits, masks and coverage](../buzz-order/README.md#split-and-coverage)
and the intersection of its three clock runs (expected 2,871 B targets).
Keep overnight records, both directions and all views together.

| Use | Original minute annotations, UTC dates and wearers |
| --- | --- |
| Fit only, [S148M](../../SOURCES.md#s148m-norwegian-minute-records) | 2005 Jul 18–19 199a/b/c, 2017 Jul 1–2 182a/b and Jul 5–6 186a/b |
| Evaluate, [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) | 2019 Aug 29–30 241a/b, Sep 1–3 244a/245a, Sep 12–13 255b/c, Sep 16–17 259a/b |

At B's minute boundary t at least 20 m deep forecast a new attributed
feeding buzz start in [t,t+60 s). Take five complete preceding B
minutes and A's five ending at least 30 s before t, most recent
possible. Require baseline histories with depth, strokes and start
flags. Score only baseline targets with known outcome. Zero allows an
ongoing buzz. No other devices, partial dates or reannotations.
Use the teams' independent deployment and wearer labels. [Only 241](../../theories/failed/norway-pair-separation.md)
has strong proximity evidence. Minute summaries cannot resolve paths,
echoes, masking, attachment changes or arrival at B. Forecast tag
annotations only. Shared dive phase or prey could explain alignment.

## One fixed forecast and a ceiling

Start from [M](../buzz-order/README.md#calculation), the parent probability
averaged over orders at the same count and motion. Hold the fits fixed.
Add to its log odds the dot product of A's five start flags (newest
first) with log(1.5) × (2,1,0,−1,−2)/4. A single start moved from
oldest to newest multiplies forecast odds by 1.5. Reverse the flags
as a control that preserves the exact count and spacing in reverse.
Also compare B history alone and both histories. Report starts and
losses, earlier B activity before A's newest minute, and restriction
to B with no starts in the last two minutes. Flip later marks to
check that the inputs do not depend on the future.

Use mean log loss in nats per B minute within pair, then equal pairs.
Move the first tag in each listed pair −15, 0 or +15 s relative to
the second, independently, reversing the sign when A swaps. These
are stress tests without probabilities. Rebuild the cues and M.
Require at least 20 mixed histories with both B outcomes per pair on
reported clocks or abstain. Require ≥.001 saving over M **in every
setting** (the parent effect size applied to the worst setting),
nominal gains on ≥3 pairs including 241, positive nominal saving
after each pair omission and lower nominal loss than reversed, B
alone and both histories. Otherwise retire the fixed rule. Report
the middle 95% of all ordered four-pair resamples on reported clocks.

Challenge a failure with **any** five common zero-sum log-odds weights,
first decreasing or flat from newest to oldest, then in any order.
Limit largest minus smallest to log(3), twice the odds multiplier of
the fixed rule for moving a single mark. Bound the best possible worst
saving. Any blend of scenario savings upper-bounds the minimum. Its
tangent at any trial vector is an upper bound by concavity. Maximize
that plane over the allowed weights. Report a feasible lower bound too.
An upper bound below .001 rules out this entire family for that gate.
A feasible gain ≥.001 leaves room, never a new forecast on these data.
Otherwise call the family unresolved. Repeat without each pair.

Run `python3 -I experiments/buzz-weights/score.py "$D" --rows "$D/weights.csv"`
on the two original files after verifying their pinned bytes. Save
all decisions, including misses, outside the checkout. Independently
check the rows and upper bound. Next test needs new close pairs with
synchronized audio, measured arrivals and independent prey observations.

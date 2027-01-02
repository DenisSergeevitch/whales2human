# When could a pause warn of another whale's next ascent?

29 December 2026 · @astandrik with OpenAI Codex · Exploratory reanalysis.
[Movement guide](../../theories/current/listener-summary.md) · [Record of decisions](protocol.md)

This branch packages an already scored local study. The first local plan and clarifications preceded its first score. We had read related results. The tests of removing or confirming marks, the focus on terminal climbs and the wider timing checks came later. The [notes in order](protocol.md) preserve that distinction and the failed variants. No untouched test set, new recordings or prospective registration.

## What would distinguish this from previous work?

On the same seven Dominica pairs as [#4312](../../theories/failed/ascent-order.md), a break could warn of a **new** ascent only if the other tag had not yet started that ascent, even when we allow perfect hindsight in choosing the pause. The ten cues in [#1635](https://github.com/DenisSergeevitch/whales2human/pull/1635) and [their follow-up](../../theories/failed/pause-follow-through.md) motivate this question. [#2482](../../theories/current/pause-or-rise.md) and [#3357](../../theories/current/gaps-before-climb.md) make prior motion a necessary rival. [#4301](../between-climbs/README.md) gives the retrospective terminal test. [#4945](https://github.com/DenisSergeevitch/whales2human/pull/4945) supplies a separate comparison with dive age. This investigation uses previously examined encounters throughout.

## What could this study detect?

We can establish whether the **table permits** enough advance warnings on these records and how many annotations could change that answer. We cannot estimate power against a biological nonresponse without verified sound sources, exposure and independent encounters. The first decision used a reduction of at least 0.005 and 3% in mean squared probability error against both history forecasts, with the safeguards in [the original plan](protocol.md#first-score). For the later coverage question the practical benchmark is half of the eligible starts. Failure retires this high-coverage use of a 30 s pause on these records. A selective or rare response remains possible.

## Public replay

1. Check [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and [S06 v2](../../SOURCES.md#s06-depth-and-posture) against their hashes. Use the [wear table](../../SOURCES.md#s1821w-wear-estimates), [fault repair](../pressure-faults/README.md), [clocks and groups](../gaps-before-climb/plan.md) and the exact conventions in the [first two notes](protocol.md#first-score). Every view of one date stays together. The March 31 and April 1 recordings share a block. A and B are two recorders, with no verified emitter or listener. Marks come from A and the outcome from pressure on B.
2. Reconstruct the ten-second forecasts separately from the seven-pair event test. For a local rise require a gain of at least 5 m in every sliding ten seconds for a full minute. For a terminal start require this pace through the first crossing into water shallower than 100 m. Use only fully bounded deep spells for that terminal test. The look-ahead defines the outcome. Never use the future rise to trigger an actual warning.
3. On the fixed pressure-defined starts, give each warning a separate clock correction in ±5 s, any delay in 0–30 s, lead in 10–120 s and unlimited retries. Keep only the necessary condition of no mark in the preceding 30 seconds. Try to reach at least half. Vary coverage, clock bounds, depth criterion, date and label errors. Contrast this upper limit with one compulsory warning after eight regular marks, a common delay and every false alarm counted.
4. Compute the fewest extra marks that must be removed and the smallest subset that must be confirmed to rule out reaching half. Charge each mark once. Try to break the proposed subsets with adversarially placed errors. Check all counts by a second implementation and on small problems by exhaustive search. Keep the reviewer keys and original data outside Git.

In the [original notes](protocol.md), the working labels T-4301 and T-4312 mean PRs #4301 and #4312. The project's actual track IDs are T-1799 and T01. Internal commit identifiers date the exploratory sequence. This file describes the public replay after that sequence.

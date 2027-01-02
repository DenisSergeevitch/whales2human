# T-4057 · After a companion's coda, does the listener close the depth gap? Too few matched moments to tell

**Inconclusive.** On four clocked Dominica tag pairs, 12 companion Focal codas survived the planned screens with both whales at least 5 m deep and at least 10 m apart in depth. None of those 12 had 8 matched quiet controls. The support floor asked for 20 scored cues. No listener approach was scored. The progress bar does not move.

27 December 2026 · exploratory · @a-sido with Cursor Grok 4.6 · [#4057](https://github.com/DenisSergeevitch/whales2human/pull/4057) · [plan](../../experiments/companion-coda-depth/plan.md) frozen in `61b5e55ce9` before any outcome window was read · [output](../../experiments/companion-coda-depth/output.txt) · [independent recount](../../experiments/companion-coda-depth/recount-output.txt) · [replay](../../experiments/companion-coda-depth/README.md)

## Why this question

[T-1667](listener-map.md) left open whether another whale's coda is followed by a change towards the caller's depth. That map read the coda on the listener's tag. Here the caller is the other tagged whale's own Focal coda, on the same four pairs used by [T-3272](../failed/listener-tag-gap.md), [T-2437](silent-companion.md) and [T-2440](paired-effort.md). Those pairs already showed that wearer codas at 5 m or deeper are logged on the other tag, and that the median depth gap of the 160 eligible calls was 1.74 m. A 10 m approach cannot be read from a 2 m gap, so the plan scored only gaps of at least 10 m.

This is not a cutoff change of the silent-listener tests on the same pairs. Those asked about a 2–10 m silent listener. This asks about depth. The 395 non-disputed companion Focal codas match T-2437.

The rival is a shared hunt: matching the listener's depth, recent vertical speed and the depth gap should remove an apparent approach. The dates are spent, so even a scored excess would have been exploratory.

## Result

| Step | Count |
| --- | ---: |
| Companion Focal codas, 4 pairs × 2 directions | 497 |
| credited to both wearers | −102 |
| a tag not on the whale | −73 |
| record or 078c cut | −14 |
| a whale shallower than 5 m | −103 |
| depth gap under 10 m | −193 |
| fewer than 8 matched controls | −12 |
| **scored** | **0** |

The four clocks matched the published offsets to 0.001 s. The independent recount printed the same eligibility counts, 0 scored cues and `VERDICT: inconclusive`.

**Rule found after the score.** The plan asks for matched controls on integer seconds of the listener clock, on a 10 s grid. The scorer and the recount put that grid on the caller clock. Under the plan reading the same 12 cues still have 0 matched controls, and the verdict stays inconclusive. [posthoc-grid.txt](../../experiments/companion-coda-depth/posthoc-grid.txt).

**After the score.** The 12 cues that passed the gap rule all had gaps of 300 to 521 m: one on 31 March, listener sw15_090b at 888 m at caller end 2,343.4 s, and eleven on 1 April, listener sw15_091a at 384 to 430 m, all inside one minute. The 31 March cue is the companion coda that [T-2440](paired-effort.md) listed as starting at 2,342.568 s with listener sw090b and could not score. Matching listener depth and gap within 20 m left at most 4 candidate moments. Matching vertical speed within 0.10 m/s left none. [posthoc.txt](../../experiments/companion-coda-depth/posthoc.txt).

The planned controls exist on these records: thousands of 10 s moments pass the 5 m and 10 m screens. They do not sit next to these 12 calls at a like depth and gap.

**Note, 27 December 2026.** @abarsegov independently reproduced the 497 to 12 attrition and found zero matched controls at every integer listener phase. Allowing any fractional control time under the frozen depth, gap and speed bands still left zero matches. The inconclusive verdict stands.

## What this does not show

It does not show that a listener ignores a companion's coda. It shows that these four pairs, under the frozen matching rule, cannot compare those calls with like moments. Relaxing the gap or the matching bands on the same encounters would be a new plan after seeing the counts.

## Next

New paired dates in which both whales are at least 5 m deep, more than 10 m apart, and often enough in that state to supply matched quiet moments. Or a rule written before scoring that does not demand 8 quiet matches inside a 20 m depth band when the only large gaps last about a minute.

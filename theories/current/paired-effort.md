# T-2440 · Does a silent listener swim harder after its tagged companion’s coda, even when the companion does not?

**Inconclusive.** Two silent-listener starts survived the frozen rules on four reused Dominica dates. Both listeners ranked at the top of their quiet moments (`R_L = +0.500`), and both companions also ranked above zero, so the planned restricted set was empty. The support floor asked for 12 starts, 3 dates and 8 restricted starts. Only 12 cues passed the call and coverage rules before any underwater or effort check, so that floor was practically out of reach.

2026-12-23, wording corrected 2026-12-26 after review · exploratory · @a-sido · [#2440](https://github.com/DenisSergeevitch/whales2human/pull/2440) · [Plan](../../experiments/paired-effort/plan.md) frozen in `185211746` before scoring · [Output](../../experiments/paired-effort/results/). Same four pairs and the same shortage of silent-listener moments: [T-2437](silent-companion.md) · [#2437](https://github.com/DenisSergeevitch/whales2human/pull/2437). Together the two counts are one feasibility result: these pairs cannot support a silent-listener test after a companion coda.

## Why this question

[T-1493](woken.md) found that a silent listener’s effort rose by 6 rank points after another whale broke a 10 s silence (p = .20). That page asked for a tag on the caller, to see whether both whales start to move together. [#2437](https://github.com/DenisSergeevitch/whales2human/pull/2437) asked a 30 m descent after a companion coda and found one eligible moment. This test keeps T-1493’s effort score and adds the companion’s own tag.

The cue is a non-disputed Focal coda on one tagged whale after 10 s without another listed coda on that tag. The listener is the other tag, with no Focal or blank-Focal coda from 10 s before the mapped start through 34 s after the mapped end. Both tags had to be at least 2 m deep through the T-1493 window. Effort is T-1493’s change of body acceleration over 0.2 s. The decisive score was the listener’s rank on starts where the companion’s own effort rank was at or below zero.

## Result

The plan’s definition of a listed Focal coda gives 497 companion rows in both directions. The scorer also drops rows whose start lies outside the usable sensor record `[0, n)`. That extra cut was not in the frozen plan. It removes 14 Focal codas on `sw078c` after the 16,346 s cut, and the table below starts from 483. Under the plan’s reading the two scored starts do not change.

| Step | Count |
| --- | ---: |
| Companion Focal codas after the sensor-record cut | 483 |
| Disputed credit | 102 |
| Companion silence not met | 358 |
| Listener silence not met | 4 |
| Listener Focal or blank call in the window | 5 |
| Outside on-whale cuts | 2 |
| Under-water or T-1493 start checks failed | 6 |
| Fewer than 15 quiet moments | 4 |
| **Scored starts** | **2** |
| Companion rank ≤ 0 | **0** |

The exclusion counts follow the scorer’s order, not the plan’s numbered steps.

| Date | Listener | Companion | Companion start (s) | Listener rank | Companion rank | Listener depth change in 10 s | Companion depth change in 10 s |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | sw119b | sw119a | 3845.879 | +0.500 | +0.049 | −0.39 m | −1.70 m |
| 2015-03-31 | sw090b | sw090a | 5838.698 | +0.500 | +0.500 | +11.83 m | +11.15 m |

`R_C` was +0.275. The scorer printed a quiet-moment `p` of 0.0001 for `R_L`. That value is an artefact of the planned null: each quiet moment is ranked in a set that contains itself, so a null rank cannot reach +0.500. It carries no evidence. Two starts on two dates miss the floor in any case. `R_quiet` and `p_shift` are undefined because the restricted set is empty. A second program written from the plan matched both starts and all three ranks.

On 29 April the companion start maps to 1975.718 s on sw119b; the listener table lists a Focal 0 coda at 1975.731 s. On 31 March the companion start maps to 4388.983 s on sw090b; the listener table lists a Focal 0 coda at 4388.896 s. Both starts open a bout: later Focal codas of the companion follow within a few seconds, and the listener table lists those as Focal 0.

Without the pre-score note that treats a listener-table copy of the cue as not breaking the listener’s 10 s silence, the 31 March start fails listener silence. Only the 29 April start remains (`R_L = +0.500`, `R_C = +0.049`). The 31 March listener window also lists Focal 0 codas at +7.2 s, +12.7 s and +18.1 s after the mapped cue, so click-driven shaking is not excluded for that start either.

## Rules found after the plan

These rules lived in the programs and were not written in the frozen plan. They are named here with the count under the other reading. None of them changes the two scored starts under the copy note, or the inconclusive verdict.

- Rows whose start lies outside `[0, n)` are dropped. Plan reading: 497 companion Focal codas. Scorer reading: 483.
- The listener must also meet `a ≥ 30`, `e ≤ n − 40` and silence-so-far of at least 10 s. The plan states those checks for the companion. One abstention, companion start 2,342.568 s on 31 March with listener `sw090b`, has no finite listener silence-so-far, so those checks place it in “under” rather than “quiet”.
- The “under 6” bucket mixes one companion check with five listener checks.
- The shift null keeps disputed cues and does not ignore the cue’s own row. `p_shift` is undefined here, so the scored set is unchanged.
- `check.py` recounts the two starts and the three ranks, not the funnel.

A later review of the two `+0.500` listener ranks found that they also sit on unusually quiet 16 s pre-windows, and that both scored 32 s post-windows already contain later listed activity on both tags. Those windows cannot separate an effect of the first coda from the rest of the sequence. The verdict stays inconclusive.

## Attempts to disprove a listener rise

The 16 s before the start ranked −0.376 against earlier quiet moments, so the later rise was not already present in that window. Five own-coda starts gave listener rank +0.282, below the companion-coda `R_L`. Three future-cue seconds gave +0.237, and none had companion rank ≤ 0. These checks do not rescue the missed floor.

The March 31 start is a counterexample to a listener-only reading of the two cases: both tags went about 11 m deeper in the next 10 s. This start corresponds to [S19A lines 2067 and 2352](../../tools/coda-pairs.csv#L71), distinct from the three openings named in [#1821](before-answer.md#three-openings-on-two-tags). It also appears in [W02](../../experiments/listener-evidence-overlap/README.md) and has a [possible caller mismatch](voice-marker.md).

The restriction to companion rank ≤ 0 is depleted by the cue itself. A companion Focal coda opens a bout, and T-1493 already names click shake as a simple reading of an effort rise. Both companions here ranked above zero, and the five own-coda starts gave companion rank +0.421.

## Limits

Four reused dates cannot confirm a pattern. Focal credit is the annotator’s, not proof that the other whale heard the coda. Untagged whales can call. Listed silence is not biological silence. Effort can rise because clicks shake the sensor; both scored windows contain a bout of clicks. No translation, intent or word is inferred.

The companion-silence rule mostly selects bout openers. Of the 358 companion-silence failures, 319 are blocked by the companion’s own earlier Focal coda and 39 by Focal 0 rows alone. That strictness was inherited from T-1493 and was not tuned here. Together with the 12 cues that pass the call and coverage rules, it is why the floor of 12 starts was practically unreachable.

A later test needs new paired tags, not a looser cutoff on these four dates.

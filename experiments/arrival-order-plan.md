# T-NEW · Does the wearer start after another voice's onset has reached it? (plan)

Owner: @maxoon-netizen. Agent: Claude Code (Opus 5.5) under the repository's [`$autoresearch`](../.agents/skills/autoresearch/SKILL.md) skill. **Frozen plan, committed before any statistic below is computed.** Later changes go in a dated *Revisions* section.

## Why this test

[T-866](https://github.com/DenisSergeevitch/whales2human/pull/866) found that the only timing information other voices carried about the tag wearer's next start came from codas starting within 0.5 s of each other. It left open whether that is a **reaction** or a **shared trigger or beat**. The travel time between whales is unknown, but it is not needed for one direction. **The tag rides on the wearer**, so another voice's coda is recorded on the tag within a few milliseconds of reaching the wearer's head. On the wearer's own tag, the arrival order of the other voice's onset and the wearer's own onset is therefore the order in which the wearer **received** the cue and **emitted** its call. No range estimate is needed.

Let δ = arrival of the other voice's first click on the wearer's tag − the wearer's first click on the same tag.

| Explanation | Predicted excess over a rhythm-preserving null |
| --- | --- |
| **Wearer reacts to a heard onset** | δ in the *heard window* H = [−0.50, −0.05) s: the cue arrived, then the wearer started after a reaction time. More excess in H than in the mirror window M. |
| **Shared trigger or shared beat**, both emitting at nearly the same time | The other's sound reaches the wearer D/c later, so the excess sits at δ ≥ 0, in the *mirror window* M = (+0.05, +0.50] s and near 0. No more excess in H than in M. |
| **Other whale reacts to the wearer** | Excess in M at δ ≈ 2D/c + reaction time |

The ±50 ms core is reported but excluded from both windows. It mixes double credits, echoes and exact co-onsets.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605…9856`. Columns: `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`. Wearer = `Focal == 1`, other voices = `Focal == 0` on the same tag and REC. Dates and tag lists are as in T-866.
- **Primary:** the 7 development dates (13 tags). **Secondary:** reused later dates and sw103a (sw133b excluded), as a once-only check, not confirmation.
- **Exclusion (pre-specified):** other-voice codas with the same click count as a wearer coda on that tag and REC, every gap within 10 ms, and a start within 2 s. These are possible double credits or echoes of the wearer's coda.
- **Already seen (so exploratory):** T-866's diagnostic counted other-voice starts within 0.5 s of the nearest wearer start. Development: 161 other-first, 197 wearer-first. Reused: 63 and 60. Offset quantiles were also shown. **No null comparison, per-window excess, date breakdown or asymmetry statistic has been computed.** The windows, null and rule below are fixed now.

## Statistic

- **Pairs:** every (wearer start, other-voice start) pair on the same tag and REC with |δ| ≤ 2 s.
- O_H and O_M are the observed pair counts in H and M. E_H and E_M are the means of the same counts over 1,000 null replicates.
- **Null:** shift the whole other-voice stream of each tag and REC by an offset drawn uniformly from [−10, −2] ∪ [+2, +10] s, wrapped within that REC's span (first start to last end of any coda), independently per REC and replicate. This keeps both voices' rhythms and slow bout state and breaks fine alignment. RECs with a span under 20 s keep their pairs and are shifted modulo the span. They are counted and reported.
- **Excess:** X_H = O_H − E_H and X_M = O_M − E_M. **Asymmetry:** A = X_H − X_M. Its null distribution is A_r = (O_H,r − E_H) − (O_M,r − E_M) over the replicates r.

## Decision rule (development dates)

1. **Co-onset exists:** O_H + O_M exceeds the null 97.5th percentile of the same sum.
2. **Reaction by the wearer is supported (exploratory)** if 1 holds and also:
   - (a) O_H exceeds its null 97.5th percentile;
   - (b) A exceeds the 97.5th percentile of its null distribution;
   - (c) X_H > X_M on ≥ 5 of 7 dates;
   - (d) A stays > 0 without the largest date (2015-03-02).
3. **Co-onset without a hearing order** if 1 holds and 2(b) fails, with A ≤ 0 or not above its null. That favours a shared trigger or beat, or the other whale reacting.
4. **No co-onset** if 1 fails.
5. Anything else is **inconclusive**.

## Also reported

The δ histogram in 50 ms bins from −2 to +2 s beside the null mean and 95% band. Per-date O, E and X for H and M. The ±50 ms core count and the number of double-credit exclusions. The secondary reused-date result under the same rule. Under a post hoc label: H and M split into 50–150, 150–300 and 300–500 ms. A separately written checker recounts O_H, O_M and the exclusions with plain loops and recomputes E with its own random stream. Counts must match exactly, and E within 2%.

## Limits fixed in advance

The tag is not exactly at the ears. Placement behind the blowhole adds a few milliseconds, far below 50 ms. The wearer also cannot hear well while clicking. "Other voices" pools every non-focal whale. A reaction to an onset in H is still not shown to be caused by that onset: a third event heard first by the other whale could produce the same ordering. Focal labels are the source authors'. This is a reanalysis of reused annotations.

## Revisions (after the plan commit 1bfee68c)

- **Post hoc, labelled in the results:** the `--per-tag` breakdown on dates with two or more tags, added after the primary verdict to look at the "simultaneous emission plus travel time" reading. The 50/150/300/500 ms split was announced in the plan as post hoc. Neither changes the frozen verdict.
- **Clarification:** other-voice starts are counted only in tag-recordings that contain at least one wearer coda (1,450 of the 1,876 used in T-866). Without a wearer start, no pair can form. No rule changed.
- **2026-12-22, after review (wording only):** the result page, LOG, DISCOVERY_REVIEWS and failed-theories row had said the wearer reaction was "ruled out" or "retired". The frozen rule tests a before-over-after advantage, not the absence of a reaction, and H alone exceeded its null 97.5% (136 vs 105). The wording now says "not supported, not excluded". Two counted pairs on 2015-03-31 (both in M) appear on both sw090a and sw090b with the same roles; this is disclosed on the result page. No count, rule or verdict changed.

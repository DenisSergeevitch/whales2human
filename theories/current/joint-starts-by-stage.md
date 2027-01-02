# T-2821 · Two whales start codas at one moment more often while the tagged one goes down

**On the tags of 2014 to 2016 a tagged whale and another whale start codas within 0.15 s of each other 4.8 times as often as chance while the tagged one goes down, and 1.9 times as often at the other stages of the dive.** Inside one and the same date the ratio of the two is 2.65. The plan asked for at least 2.20, and made-up whales with no difference between the stages reach 2.65 in about 1 of 200 tries.

**This says where the unexplained starts are, not what they mean.** It is no sign that one whale's coda changes what another does next. Only the tagged whale's depth is known, not that both went down together. All dates were used before, and part of the answer could be guessed from a published table, so this is a lead for new tags and not a finding.

2026-12-24 · exploratory, spent dates · @maxim-k with Claude Code (Claude Opus 5.6) · [#2821](https://github.com/DenisSergeevitch/whales2human/pull/2821) · [plan, public before the score](../../experiments/joint-starts-by-stage/plan.md) · [output](../../experiments/joint-starts-by-stage/output.txt) · [replay](../../experiments/README.md#joint-starts-by-stage) · Parent: [T-2357](../failed/answering-alone.md)

A **coda** is a short pattern of clicks. The **wearer** is the whale that carries the tag. **Near** means two starts less than 0.15 s apart, which is probably too fast for an answer.

## Why

[T-2357](../failed/answering-alone.md) found that whales start codas together 2.40 times as often as chance, and that whales which only answer each other would not. Something else brings the starts together: a shared moment, another cue, or a fault of the tables. If it belonged to one stage of the dive, we would know where to look.

I expected the way down, because whales that leave the surface together call while they sink. The rivals were an equal excess at every stage, and an excess at the surface, where whales gather.

## Result

Seven dates hold calling both on the way down and at other stages. Chance comes from sliding the other whales by 2 to 10 s, as in T-2357.

| The wearer | Near starts | Expected | Times chance |
| --- | ---: | ---: | ---: |
| **going down** (dives of 200 m or more) | **32** | **6.6** | **4.84** |
| at the surface, in shallow dives or coming up | 66 | 34.2 | 1.93 |

**The vote: 2.65 times as high going down, compared only inside each date.** Without any one date it is 2.24 to 2.94. Made-up worlds with a true ratio of 2.65 give estimates from 1.18 to 5.44, so the size is known badly.

All 14 dates as one give 2.57. That number is partly old: the published totals by date already pointed to 2.7. The split inside a date is what is new.

## Trying to break it

**Planned checks:**

| Rival | What it predicts | Found |
| --- | --- | --- |
| The surface throws the wearer's own coda back, and the echo is listed as another whale | Only starts *after* the wearer's | The other whale starts first in 14 of the 32. Those alone: ratio 1.95 (0.65 to 4.53), against 3.73 when the wearer starts first. Passes, but weakly: an echo would lean the same way |
| Whales only answer, and their rhythm does the rest | T-2357's planted whales reach 2.65 | Median 1.02, 5 of 300 reach it |
| The tag hears worse at the surface | No difference against shallow dives, where the tag is under water too | 4.02 (1.34 to 11.94) against shallow dives, on three dates. Against the surface alone it is lower, 2.13 (0.91 to 5.79), so poor hearing at the surface is not the reason |
| Whales join more in every way going down | The same ratio for starts 0.15 to 1 s apart | 1.22 (0.65 to 2.24). The wide adjacent band is weaker when pooled. [The follow-up](#post-hoc-checks-after-review) separates it by distance. |

Stages by depth alone give the same count, but for these codas the two ways of naming a stage agree about the way down, so that is no separate support. Limits of 0.05, 0.10 and 0.20 s give 1.70, 2.06 and 2.42. The second tags of the same dates, which partly hear the same pairs, give 1.91 on ten near starts. All point the same way, but the ranges for 0.05 s, 0.10 s, the surface alone and the second tags include 1. Only the vote was planned to decide.

**Chosen after the score** ([output](../../experiments/joint-starts-by-stage/posthoc.txt)):

- **Is it the kind of coda?** On the way down whales prefer evenly spaced codas ([T-1947](way-down.md)), and two even codas might be easier to start together. No: going down, uneven codas are near another start 4.60 times as often as chance and even ones 4.95. At the other stages uneven ones give 1.90. Inside a date and a kind the ratio is 2.86.
- **One coda split between two whales?** That is T-2357's open worry, and it stays open. To bring the ratio to 1, about 60% of the near pairs going down would have to be false and none elsewhere. The earlier 22% ceiling from [T-2524](second-voice.md) does not apply to this selection, as [#2887](../../experiments/near-start-bound/README.md) showed. The original 2.03 at 22% false on descent alone is a hypothetical calculation. [Rebuilding the comparison](../../experiments/descent-splits/README.md) after four specific merges on March 2 gives 2.17, below the planned 2.20. Only 6 of 1,001 eligible four-merge sets do this. None of the tested sets reverses the direction. No such error is established. Near pairs whose clicks fit each other to 5 ms are no commoner going down (5 of 42) than elsewhere (8 of 72).
- **One lucky stretch?** The largest contribution is one stretch on 31 March 2015, 6 near starts against 0.47, all within 20 s. Without it the ratio is 2.11, below the limit of the plan.
- **Chance limits too narrow?** With twice the planned spread between stretches, made-up worlds reach 2.65 in 1.8% of tries, with four times in 4.8%. By a rough estimate the real stretches spread less than planned.
- **A tag that had slipped?** The table of stages warns that some tags moved on the whale and the stage is less sure then. That touches 6 of the 32 near starts. Without those times the ratio is 3.37, on six dates. Found by the second program.

**Did both whales go down?** Not shown. On dates with a second tag, the other tagged whale was going down at 2 of the 5 near starts where its stage is known, and coming up at 3. It need not have been the whale that called. So "they leave together and call together" is my guess and has no support here.

*Added 28 December 2026 by @sergey-nechaev ([#4543](https://github.com/DenisSergeevitch/whales2human/pull/4543)):* the second tag of the day was found by starting times that are [an hour early for seven tags](../../experiments/hour-early/README.md). With the hour added the stage of the other tagged whale is known at 11 of these near starts: it was going down at 8 and coming up at 3. When the wearer was not going down, neither was the other whale (0 of 18, by the old times 0 of 14). But beside the wearer's other codas on the way down it was going down [just as often](../../experiments/hour-early/README.md#the-usual-share), so this is no support either. The ratio of 2.65 and all other numbers here do not use these times.

## Limits

- **All from 2014 to 2016, off Dominica.** T-2357 did not find the excess of near starts in May 2018, in the remote recordings or at the birth of 2023. Those tables have no depth, so a different mix of stages could be the reason. That is untested.
- 32 near starts on seven dates. 2 March 2015 gives 9 of them and 42 of the 66 on the other side.
- The label "going down" uses the later course of the dive, so nothing here is a forecast.
- 0.15 s leans on trained dolphins. Nobody knows how fast a sperm whale can answer.

## Checks

- **A second program**, written by a separate agent of the same model from the two plans alone, without our code or output ([program](../../experiments/joint-starts-by-stage/check.py), [output](../../experiments/joint-starts-by-stage/check.txt)). It finds the same tags, stretches and counts, a ratio of 2.65, the same values without each date, and the same planned checks for echo, shallow dives and later starts. Its own made-up worlds reach 2.65 in 90 of 20,000 tries. The planted whales that only answer, the other time limits and the checks chosen after the score rest on one program.
- **Order of work.** Plan and program were pushed in `c7c8e1c11` before any count by stage. Nothing in them changed afterwards.

## Next test

Two tags on two whales that call to each other, with depth on both: are the near starts there when both go down, and gone when only one does? If they need both, a near start on the way down tells what the other whale is doing at that moment, and it becomes a fair question whether it also foretells its next move. Without new tags, the blind hearing that T-2357 asks for should begin with the 42 near pairs of the way down, next to pairs 0.15 to 0.5 s apart at the same stage.

Data: Assayag, Gero, Paradise and Diamant, [S19A](../../SOURCES.md#s19a-retagged-deployment); Sharma et al., [S01](../../SOURCES.md#s01-dominica-dialogues); depth and posture by Jacobs et al., [S06](../../SOURCES.md#s06-depth-and-posture). Field recordings by the Dominica Sperm Whale Project. Stages of the dive: @yesetsissenov, [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632). Count and planted whales: @NikitaZhidkov, [#2357](https://github.com/DenisSergeevitch/whales2human/pull/2357).

<a id="follow-up-hold-each-seconds-coda-counts"></a>

## Follow-up: hold each second's coda counts fixed

2026-12-25 · @SeiOkami with OpenAI Codex · [#3082](https://github.com/DenisSergeevitch/whales2human/pull/3082) · [Frozen plan](../../experiments/recheck-joint-start-stage-local-density/plan.md) · [Replay](../../experiments/README.md#stage-contrast-at-fixed-local-coda-counts)

**The within-date descent contrast fell from 2.46 to 1.33 on identical opportunities. The frozen verdict is unresolved.** The test kept the wearer's onsets and each second's count of other-role onsets, then integrated the chance of a start within 150 ms if the other-role starts were uniform inside each second. The wider comparison shifted those same starts by 2–10 s with wraparound inside each eligible segment. Both baselines used the same full-second support inside the marked span on each recorder, after tag-attachment, phase and edge screens. The marked span is a proxy for annotation opportunity and does not certify continuous audio or detection.

| Wearer stage | Observed pairs | Expected within each second | Expected with wide shifts |
| --- | ---: | ---: | ---: |
| Descent | 29 | 17.204 | 6.162 |
| Surface, shallow, ascent | 65 | 54.762 | 33.815 |

These paired 817 wearer starts with 1,114 other-role starts across 79 segments and 6,148 seconds of annotation span on seven reused dates. The local ratio was 1.326 (block bootstrap 95% 0.738 to 1.862), the wide ratio 2.464 (1.441 to 3.060), and their paired log difference −0.620 (−0.790 to −0.391, six encounter blocks). About 31% of the wide-shift log contrast remained. The estimate exceeded the frozen attenuation ceiling of 1.25 and did not qualify as a retained contrast under the opposing rule. Omitting the largest known stretch removed six descent pairs and gave 1.053 versus 1.876, which met the attenuation rule in that sensitivity alone. Without the whole March 2 date the ratios were 1.414 versus 2.328. A half-second grid offset gave 1.355 versus 2.552; excluding surface segments gave 1.586 versus 3.278 on five dates; omitting `sw091a` gave 1.404 versus 2.754.

The second implementation used integer time and a periodic integral to reconstruct the primary day/phase support, expectations, bootstrap and verdict. It matched the primary calculation. The result narrows the original timing contrast under a reference that preserves second-scale co-activity. Subsecond context, annotation effects and uncertain caller assignment remain open. The earlier 22% ceiling is not applied here; [#2887](https://github.com/DenisSergeevitch/whales2human/pull/2887) showed that it does not carry to the parent timing selection. Independent source validation with synchronized depth on both callers remains the next discriminating test.

### Post hoc checks after review

[@solucas1's review](https://github.com/DenisSergeevitch/whales2human/pull/3082#issuecomment-8075996197) points out that a genuine joint start is itself counted in its one-second cell. Its contribution to the local expectation for its paired wearer start equals the overlap of that cell and the 300 ms near window, at most 0.30 pairs. This reference can therefore absorb part of a genuine subsecond effect. The 31% retained share compares two baselines and does not estimate how many starts are genuine.

The reviewer reports a median local ratio of 1.56 (central 95% of simulations 1.07 to 2.24) and 52% of the log contrast retained in 2,000 simulations with planted joint starts and no additional shared-second structure. Different planting methods gave median local ratios from 1.44 to 1.63. The reviewer estimates that roughly one third of the joint-start simulations met the whole registered rule for rejecting attenuation. Their combined shared-second and joint-start model had a median local ratio of 1.32. These are third-party, post hoc simulations using these same dates, with calibration specific to the choices of where and how many starts to plant.

The local model still expects **71.97 near pairs in total versus 94 marked**, including **17.20 versus 29 on descent**. Under the reviewer's shared-second-only model, reaching these two counts occurred about once in 600 and once in 800 simulations, respectively, in a 20,000-world run. These are separate model-specific tail frequencies reported by the reviewer. They do not establish independent callers or separate detection artifacts from a shared cue. We verified the observed counts and expectations and did not run the reviewer's simulation code.

We also recomputed the wide-shift comparison by signed lag distance on the same retained wearer and other-role starts and the same seven dates. For each interval, intersect the two half-open signed windows with the original segment before integrating the wrapped shifts. The first row uses `[-0.15, 0.15)` as before. The last row pools the three adjacent bands. Intervals are the original six-block bootstrap, applied separately as a descriptive check.

| Distance (s) | Descent, observed / expected | Other stages, observed / expected | Within-date ratio (95%) |
| --- | ---: | ---: | ---: |
| 0 to 0.15 | 29 / 6.16 | 65 / 33.82 | 2.46 (1.44 to 3.06) |
| 0.15 to 0.30 | 16 / 6.14 | 57 / 33.89 | 2.09 (1.11 to 4.54) |
| 0.30 to 0.50 | 19 / 8.13 | 63 / 45.17 | 1.52 (0.54 to 2.68) |
| 0.50 to 1.00 | 19 / 19.89 | 138 / 112.32 | 0.90 (0.75 to 1.92) |
| 0.15 to 1.00 pooled | 54 / 34.16 | 258 / 191.38 | 1.29 (0.91 to 1.99) |

Both implementations agree on the observed counts, expectations, ratios and intervals. The counts match the reviewer's; expected counts differ slightly, with our replay explicitly clipping windows at the full-cell segment edges. The first adjacent band also shows an elevated contrast in this post hoc check, and the farther bands are uncertain. This qualifies the original interpretation of the pooled adjacent band. The planned verdict on attenuation remains unresolved.

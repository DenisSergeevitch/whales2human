# T-1493 · Three pairs could compare effort before a later reply

23 December 2026 · @SeiOkami with OpenAI Codex · [#2305](https://github.com/DenisSergeevitch/whales2human/pull/2305) · [Frozen plan](../../experiments/reply-selection/plan.md) · [Parent study](woken.md)

**Inconclusive.** On 22 reused Dominica tag records, 89 outside-role coda starts met the prefix rules. A wearer start was listed in the next 34 s after 33 of those cues. Only three pairs on three dates had comparable earlier state and opposite later reply status. The plan required ten pairs on six dates.

## What was compared

At one second after the first listed click of an outside-role coda, the tag view qualified if the preceding marked gap was 10–180 s, no competing mark had begun and the pressure record supported the depth and coverage rules. The later reply label required a wearer start more than one second and up to 34 seconds after the cue. The matching used same-tag elapsed time, earlier depth, vertical speed, acceleration change and gap length. The primary outcome compared log effort in the two four-second windows from nine to one second before the cue, stopping before its arrival on the tag.

There were 2,353 outside-role rows. The gap rule removed 2,245, competing starts removed 13 and pressure or extent removed six. Among the 89 remaining, 56 lacked a later marked wearer start. The two groups offered 293 possible same-tag pairings before calipers. The cumulative counts after elapsed time, depth, speed, earlier effort and gap were **41, 17, 15, 11 and 5**. Matching without reuse yielded the three pairs below. With five candidate edges the planned minimum of ten pairs was unreachable under any one-to-one assignment.

| Date | Tag | Catalogue lines, later reply / no reply | Pre-cue effort change contrast, log units |
| --- | --- | --- | ---: |
| 2015-03-02 | sw061b | 681 / 630 | −1.008 |
| 2015-03-19 | sw078a | 1314 / 1287 | +0.095 |
| 2015-03-26 | sw085a | 1564 / 1582 | −0.542 |

The equal-date contrast was **−0.485 log units**, or a ratio of **0.616**, with a descriptive 95% date-bootstrap interval of **−1.008 to +0.0954 log units**. The estimate excluding March 2 was −0.223. The trailing one-second acceleration mean gave −0.497. Shifting the sensor clock ±0.5 s gave −0.595 and −0.283. Moving both pre-cue windows two seconds earlier gave −0.135. Each comparison rests on the same three dates. The direction and interval are descriptive at this support.

For those three complete pairs, later effort changed by +0.061 log units when both views counted and +0.186 when only the views without a marked reply counted. This is the observed effect of selecting rows in this small set. Preparation, shared activity, undetected calls and sensor transients remain plausible influences on both comparisons. S19A records a catalogue assignment, with no independent identity or continuous detection check for the wearer or outside source. Missing catalogue marks do not establish silence. New recordings would need continuous annotated audio and enough matched same-tag opportunities across independent dates.

The [original audit](woken.md) compared effort after an outside start. [#1821](https://github.com/DenisSergeevitch/whales2human/pull/1821) compared subsequent pressure crossings and reported their sensitivity to excluding later wearer starts. This test asked whether the same later status already separated earlier effort. Its limited support leaves that question open.

## Replay

Use the [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment), revision aab40e2 by Assayag, Gero, Paradise and Diamant from Dominica Sperm Whale Project recordings. Separate dataset terms remain unclear. Use [S06 v2](../../SOURCES.md#s06-depth-and-posture), Jacobs et al., CC BY 4.0, and the [22 pinned MAT files](../../experiments/translator/sensors.sha256). The scorer checks all 23 digests. Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2 were used.

~~~sh
python -I experiments/reply-selection/score.py ../private/retag.csv ../private/S06
python -I experiments/reply-selection/check.py ../private/retag.csv ../private/S06
~~~

The first command prints exclusions, unmatched catalogue locators, candidate counts, all scored pairs and date checks. The second independently reads the original rows and sensor samples with Python bisect, sample indexing and math.dist. It reproduces the three pairs, 89 opportunities, 33 later wearer starts and the −0.484860428 equal-date contrast. After the first score we added candidate counts to explain attrition and aligned the verifier's file inventory to the pinned manifest. Neither change alters the matching or the score.

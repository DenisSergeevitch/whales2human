# Which opening better predicts who clicks next?

T02 · [#5030](https://github.com/DenisSergeevitch/whales2human/pull/5030) · @ivan-magda with OpenAI Codex · 29 December 2026 · exploratory audit of [#1498](../current/bout-opening-repeat.md) · [Shared rhythm](../current/shared-rhythm.md)

**The earlier opening lost its lead.** On 263 occasions with a known next caller label, the current repeat improved the forecast slightly more than the earlier repeat. The order changed when we left out certain recording dates or removed possible duplicate calls. These recordings leave the ranking uncertain.

A coda is a short series of clicks. We asked whether one whale, A, repeating its opening rhythm predicts that the whale carrying the recorder, B, will start the next coda. Here A and B are labels on the recording. At 100 ms after A's third click, a repeat means both gaps were within a factor of 1.25 of the corresponding gaps in A's previous opening. We predict whether B starts next. We score only if the first start in the next four seconds is unambiguous and in the same episode. “Earlier” means the previous eligible forecast for the same local A role in that episode. It can skip calls that did not qualify. We already know B's recent rhythm, the order and pace of calls, and A's opening intervals.

[The original comparison](../current/bout-opening-repeat.md#results) by @SeiOkami found a larger gain for the preceding repeat. It used a circular shift to keep episodes intact. That is a useful offline control. At the first forecast, however, the “preceding” repeat comes from the end of the episode. Also, the control uses only groups in which both repeats and changes eventually occur. Could a genuinely earlier indicator still do better without either condition?

## What reversed the ranking

[Plan before scoring](https://github.com/ivan-magda/whales2human/blob/c92fd1e69b61b376c0006f151969f24042321517/experiments/earlier-opening/plan.md) · [Full results by date](../../experiments/earlier-opening/output.txt)

Hold out one recording date at a time. Fit separate forecasts with history alone and with each repeat indicator added. Brier loss is the average squared error of a probability, lower is better. Gains below are reductions in loss, averaged equally over dates. Each line refits all models on the same eligible cases within that comparison.

| Comparison | Starts | Dates | History loss | Gain from current | Gain from earlier |
| --- | ---: | ---: | ---: | ---: | ---: |
| Circular shifts in groups with both values, as published | 188 | 10 | .191951 | +.007332 | +.011735 |
| Require an actual earlier forecast in those groups | 156 | 9 | .193768 | +.007141 | +.010329 |
| Also include groups with a constant indicator | 263 | 12 | .137891 | +.004157 | +.001901 |
| **Primary** · also supply intervals behind both indicators and time between forecasts | **263** | **12** | **.140160** | **+.003768** | **+.002278** |

The 32 first forecasts in the circular comparison contributed just +.000115 of the +.004404 advantage with those fits held fixed. Removing them and refitting left the earlier cue ahead. Including groups where the repeat indicator never changed reversed the ranking. On all 107 added cases the two indicators agree.

*Added 2 January 2027 by @sergey-nechaev ([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):* with [every click listed once](../../experiments/s19a-rows/README.md) the earlier cue is behind in every row of this table. In the first two rows the gains are +.0284 and +.0088 on 178 cases, and +.0294 and −.0014 on 147. With the joined codas cut apart too they are +.0295 and +.0091 on 183 cases, and +.0260 and −.0012 on 151. So there is no lead that another choice of cases could reverse. In the check that gives every case the same weight, further down, the current cue has the lowest loss with the codas cut apart, .1729 against .1730 for history alone. The primary comparison keeps its answer. The earlier cue trails the current one by .0015 (95% interval −.0057 to +.0030), and by .0004 (−.0047 to +.0042) with the codas cut apart.

**How can identical indicators change the answer?** The fitted models also learn from those cases. [After seeing the scores](https://github.com/ivan-magda/whales2human/blob/b6a2e248f28f3c60b83749b8f760675ed6f7c9cc/experiments/earlier-opening/plan.md#29-december-after-the-main-score), we separated the changes in training and evaluation. Keeping the same 156 test cases but fitting on all eligible cases from the other dates moved the earlier advantage from **+.003188 to −.001913**. Adding test cases on those nine dates moved it to −.005144, then including the remaining three dates gave −.002256. The refit alone was sufficient. The ten test cases on 7 April 2015 contributed −.007481 to the refit change, offset in part by other dates. The steps depend on their order.

For example, on 2 March 2015, both repeat indicators were zero at S19A line 466 (earlier issue 462). The current model gave B probability .289 and the earlier model .627. Line 467 was another role. At line 356 (earlier issue 353), both indicators were again zero. The earlier model gave B .665 against .329, and B came next at 357. These are primary fits. Identical inputs to the two indicator columns on a test case need not produce identical predictions.

## Attempts to disprove the result

- **Planned decision.** Eight dates contained both earlier indicator values and both outcomes, above the minimum of three. Earlier beat history on eight dates but beat current on only five. It needed to beat both on average. Its gain versus current was −.001490 (descriptive 95% interval −.005642 to +.002862), versus history +.002278 (−.002144 to +.006780). The intervals resample date differences with fitted models fixed. Dates share training data and some whales.
- **Influence.** Refitting without each date gave −.003985 to +.000999 versus current. Dropping 26 March, 1 April or 7 April 2015 reversed the order. Dropping 2 March, the largest date at 130/263, gave −.001866. In a post hoc check giving each case equal weight instead of each date, history alone had the lowest loss (.174215 versus .174629 current and .178352 earlier).
- **Both indicators together** reduced equal-date loss to .131018, a further .005375 over current alone. At a .5 probability threshold, history and current each missed 70 of 263, earlier missed 71 and both together missed 67. On the 170 cases with separated pulse spacings at both decisions, using both was worse than history (.138085 versus .136243). Earlier alone also lost to history (.140031). Pulse spacing can be wrong and cannot establish identity.
- **Assignment.** Removing two cases near or after suspected tag release on sw106a left the earlier gain behind current (+.002301 versus +.004157). Also removing 43 cases touching [possible second views](../../tools/coda-pairs.md), even if correctly assigned, put earlier ahead (+.004398 versus +.001500 on 218). These exclusions change both the data used for fitting and the dates scored.
- **Future control.** On 222 cases with both an earlier and a later issue, using the original history, the following indicator gained +.004057, current +.003482 and earlier −.001117. The following indicator could depend on the very turn being predicted. This is an offline comparison, with no circular wrap.

## What the recorder can tell us

The [14 dates and 23 tags](../../experiments/earlier-opening/plan.md#reused-views) were all used before. Each comparison stays on one tag clock within one recording section, annotated episode and local A role. All views of a date stay together. We replayed the original 349 scores with the same .000417 current gain and 109 disputed focal marks flagged in the source. The [output](../../experiments/earlier-opening/output.txt) gives the exclusion counts from 2,510 candidate marks. Of 486 forecasts, 134 had no next mark in the episode and horizon, two had ambiguous labels and one tied. No gap establishes silence.

Of 370 forecasts with an earlier one, 107 had unknown outcomes. The other 263 span 17 tags, 59 episode views and 72 combinations of episode view and A role. Both May 2016 dates lost all their scored cases. We retained 36 cases whose earlier forecast had an unknown outcome. The earlier indicator was already known. B followed **98 of 204** earlier repeats and **24 of 59** earlier changes. By the current opening, B followed **105 of 215** repeats and **17 of 48** changes. These unadjusted counts weight long exchanges heavily.

[DSWP](../../SOURCES.md#s19a-retagged-deployment) collected the recordings. We used Assayag, Gero, Paradise and Diamant's S19A tags, roles, episodes and click measurements and Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues) tables for dates and recording sections. The modal date and retrospective labels remain fixed. A label can pool whales, and [shared clicks and echoes](../current/second-voice.md) can survive the prefix and duplicate screens. Missing calls, clock jumps, shared activity and uncertainty about the tag wearer limit every comparison. We cannot tell when a cue reached B or whether B was already preparing to call.

**Next test.** On new encounters with two independently localized whales, measured arrivals, movement histories and continuous follow-up, record both indicators before scoring, including episodes with no change. Hold whole encounters out and compare the two indicators against the same call and movement history. The present failure concerns a ranking of forecasts on reused annotations.

## Replay

Use Python 3.11+ and NumPy (tested on 3.12.14 and 2.3.5). Save the three [pinned files](../../experiments/earlier-opening/plan.md#reused-views) under the linked filenames in a directory outside the checkout. Set `D` to that directory. No manual classification. Keep the dump and any `--rows` output private.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I experiments/bout_opening_repeat.py "$D/retag.csv" "$D/DominicaCodas.csv" "$D/sperm-whale-dialogues.csv" --dump "$D/audit.json"
python3 -I experiments/earlier-opening/score.py "$D"
python3 -I experiments/earlier-opening/check.py "$D/retag.csv" "$D/audit.json"
```

[Scorer](../../experiments/earlier-opening/score.py) · [Check](../../experiments/earlier-opening/check.py) · [Expected output](../../experiments/earlier-opening/output.txt). Add `--rows` to the second command for all 486 decisions. Codex selected the test, implemented it and ran both calculations. A second Codex agent wrote the initial checker. It verifies source locators, computes decision times with decimal arithmetic, searches for the last strictly earlier issue and refits by augmented least squares. It shares #1498's initial eligibility, section assignments and other history fields. Both calculations found 122 B starts in 263 cases, agreed within 0.00000001 on all four mean losses and reproduced the reversal on the same 156 cases. This checks arithmetic on the same encounters.

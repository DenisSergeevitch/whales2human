# W03 · Two voices change before the second click

Two voices had been making fairly even five-click patterns. After a pause, both began a different pattern with two long gaps followed by two short ones. **How much of the first new call could the other whale have heard before starting?**

## Put the sounds on one clock

Set the first arrival of the earlier call to zero. A negative margin means the later call had started before click two of the earlier call reached the recorder.

| Encounter | Later voice starts | Earlier voice's second click | Margin |
| --- | ---: | ---: | ---: |
| 26 March 2015 · rows 1917/1918 | 139.0 ms | 254.5 ms | −115.5 ms |
| 20 May 2018 · A6/b6 | 194.6 ms | 271.6 ms | −77.0 ms |
| 26 March 2015 · rows 1784/1785 | 235.8 ms | 284.5 ms | −48.7 ms |

If both signals followed direct paths and were assigned correctly, a response to click two cannot reach a recorder before click two itself. The route from the first whale via the second to the recorder is at least as long as the direct path. That excludes waiting for the first new gap to finish. It leaves room for hearing the first click, noticing an overdue click, following a shared beat or reacting to the same event. The [overdue-click audit](../theories/current/overdue.md) bounds the time available under one such rule.

The letters refer to local acoustic tracks. In May the original worksheet grouped several interleaved calls under one role. Our reading of the pressure recording separates two tracks. The third pair in the table has weaker evidence for who produced the calls. The recorder's arrival order alone cannot identify a leader.

## Could the later voice still change its second click?

At rows 1917/1918 the later voice's previous first gap was 95.25 ms.
The earlier voice's second click arrived 115.49 ms after the later
voice started. With stable direct paths, that cue was **20.24 ms too
late** to interrupt an exact repeat of the previous beat. Allowing the
longest gap in that opening leaves 6.39 ms. The actual schedule and
source identities are uncertain.

The [timing and waveform check](../theories/failed/inside-opening.md#reconstructing-may)
in [#233](https://github.com/DenisSergeevitch/whales2human/pull/233) keeps the three original margins above. Reassigning the ten
arrivals while requiring both five-click rhythms can reverse the order
at 1784/1785. None of the qualifying assignments reversed it at
1917/1918 or in the May audio reconstruction. The broader
[next-click forecast](../theories/failed/inside-opening.md) failed.

## How often did both change?

We found 19 opportunities in five recordings. Select adjacent starts from different roles no more than 1.5 s apart. Each role's previous call must have finished before both starts, begun within 16 s of its own next start and opened with five regular clicks. Require at least two recorded clicks in each new call.

- **Regular opening.** The first five clicks span 360–600 ms. The longest of those four gaps is at most 1.5 times the shortest. Extra clicks are allowed.
- **Split five.** Exactly five clicks. Each of the first two gaps lasts 200–320 ms and each of the last two 100–200 ms. The opening pair takes at least 1.4 times as long as the closing pair.

Within 250 ms, **3 of 4** pairs both changed to split fives. Farther apart, **0 of 15** did. Sliding the outcomes cyclically against start offsets within each recording gives 0.98 joint changes on average in the closer group. Four of 252 rotation combinations reach three. These histories overlap and the observations helped shape the rule.

The close exception was rows 1796/1797. Widen the boundary to 300 ms and the result becomes **3 of 8**. An unchanged pair starts just 250.6 ms apart. This is an exploratory association after hearing both starts. It does not predict whether the other whale will enter. A [robustness quantification](paired-starts-robustness.md) (T-221, [PR #221](https://github.com/DenisSergeevitch/whales2human/pull/221)) finds the largest joint lag is 235.8 ms. The exact 3/4 vs 0/15 split holds at 240 ms and 250 ms. Wider cutoffs keep all three joint events near and dilute the near fraction. The association rests on two dates and three events (dropping 2015-03-26 leaves 1/1), and five pair-pairs share a call.

## Voice check

A [later check](../experiments/w03-voices-plan.md) compared the pulse interval (IPI) of the two voices in the two decisive March pairs. A reflection from the surface or seabed would repeat the same clicks: same IPI and nearly the same gaps.

| Pair | IPI earlier / later | Difference | Largest gap difference | Planned reading |
| --- | --- | ---: | ---: | --- |
| Rows 1784/1785 | 2.96 / 3.31 ms | 0.35 ms | 30 ms | Distinct by the planned rule. The later voice is close to the tag wearer, FORK (3.32 ms). The earlier row's median rests on three clicks near 2.95 ms; its two other click values (7.57 and 7.83 ms) are measurement outliers |
| Rows 1917/1918 | 3.28 / 3.38 ms | 0.09 ms | 40 ms | Ambiguous: below the 0.10 ms rule, though the click ranges 3.283–3.292 and 3.358–3.417 ms do not overlap |

**Neither pair meets the specified echo criterion** (same voice and every gap within 2 ms). Their gap patterns differ by 30–40 ms, which rules out a simple delayed copy under matching click marks. It cannot eliminate every alternative assignment of these clicks to sources. For 1917/1918, IPI cannot say whether the two sources were two whales of similar size. Its five clicks interleave with the other call's, which one whale making one click at a time is unlikely to produce. Under the frozen rule the voice check leaves the premise **unresolved** for that pair. For the May 2018 pair, S19A has no IPI. A [pre-registered attempt](../experiments/w03-voices-may-plan.md) to measure it from the audio failed on its own terms. The waveform method matched the annotators' IPI on only 32 of 74 isolated calls (70 % required). The pair could not be located uniquely, because 14,937 candidate trains at six start times fit its timing. That pair stays unchecked, and this failed validation limits any voice claim for May 2018. [Replay](../experiments/README.md#w03-voice-check).

### Does the short-lag pattern survive without the cutoff?

*Exploratory sensitivity check, 2026-12-21, [plan](../experiments/w03-lag-plan.md) committed before running. Same 19 opportunities, so this tests robustness, not replication.*

- **Without a cutoff.** Across all 48 pairings of a joint change with a non-change, the joint change had the shorter lag in 46 (AUC 46/48 = 0.958). Both exceptions involve the unchanged rows 1796/1797 (160.4 ms), which started sooner than A6/b6 (194.6 ms) and rows 1784/1785 (235.8 ms).
- **Within recordings.** Keeping each recording's number of joint changes fixed, 2 of 126 reassignments score as well (exact one-sided p = 0.016). Dropping any one of the five recordings leaves AUC between 0.900 and 1.000. The planned failure conditions (p ≥ 0.05 or any AUC < 0.75) were not met.
- **The margin is not extra evidence.** Margin is lag minus the earlier call's first gap. The three split-five openings had first gaps of 254–284 ms, the other earlier calls mostly 105–138 ms (one 275 ms, at a 864 ms lag). Given a split-five first gap, three non-change opportunities would also be negative (rows 1796/1797 and 1990/1991 under all three gaps, A2/b2 under two). A negative margin therefore follows from a short lag plus the split-five definition. It still shows that, under direct paths and correct assignment, these later voices began before click two arrived.

Opportunities share calls (rows 1911–1915 in sw085a003_20590, and b4/A4, A4/b5, b5/A5 in sw140b_Coda_27) and come from four dates, so the row-level p-value overstates independence. *Post hoc, after review in [#778](https://github.com/DenisSergeevitch/whales2human/pull/778):* reassigning joint changes over the 14 call-connected components instead of rows gives p = 2/48 = 0.042 (AUC 31/33 on components). With so few components, on rows that shaped W03, both p values are descriptive only. Both voices switching at a shared bout transition, where calls are also denser, would produce the same pattern. [Replay](../experiments/README.md#paired-starts).

Related open work: [#221](https://github.com/DenisSergeevitch/whales2human/pull/221) reports the 3/4 vs 0/15 split at fixed cutoffs; this check removes the cutoff instead. [#36](https://github.com/DenisSergeevitch/whales2human/pull/36) and [#57](https://github.com/DenisSergeevitch/whales2human/pull/57) bound how long the later voice could have waited using the same margins, whose sign follows from the short lag and the split-five first gap.

[Sharma et al. dialogues](../SOURCES.md#s01-dominica-dialogues) · [Gubnitsky et al. May recordings](../SOURCES.md#s04-may-recordings) · [19 opportunities](../experiments/paired-starts.csv) · [Replay](../experiments/README.md#paired-starts) · [A harder prediction](../theories/current/shared-rhythm.md) · [Robustness](paired-starts-robustness.md)

A [separate April array test](../theories/failed/vertical-order.md) found a strong waveform match inconsistent with direct arrival on all four channels. It yielded no usable pairs and leaves the examples here unchanged.

[Rebuild tagged paired starts](../experiments/source-replay.md) · [#139](https://github.com/DenisSergeevitch/whales2human/pull/139). 13/13 tagged pairs matched. On 45 fixed trips sound scored 42 vs 43 for movement, or 40 vs 41 excluding two disputed calls. Reproduction only. Verify paths and assignment from synchronized audio.

## Public-label population check

Exploratory recount, not a held test ([#1258](https://github.com/DenisSergeevitch/whales2human/pull/1258)). On the public [S01](../SOURCES.md#s01-dominica-dialogues) dialogue table W03's rule admits 14 opportunities, including all 13 S01 rows of [paired-starts.csv](../experiments/paired-starts.csv), with 2/3 close and 0/11 farther joint switches. Dropping the regular-opening gate on the previous calls gives 907 pairs. Split by date, with 40 copies of the same exchange on a second tag removed, close pairs hold more joint switches on development dates (24/232 vs 17/463, one-sided Fisher p=0.0006) but not on the dates from 2015-04-01 that were already scored (5/80 vs 4/92, p=0.41). 31 of the 50 joint switches come from one tag on 2015-03-02; without it the development dates give 7/121 vs 3/212 (p=0.03). Joint switches have shorter lags (AUC 0.358). 84.3% of all close pairs start before the earlier call's second click could arrive, and a negative margin follows from a short lag, so the margin adds no evidence beyond the lag ([#778](https://github.com/DenisSergeevitch/whales2human/pull/778)). `Whale` labels have no voice check. [Notes](../experiments/w03-public-labels-funnels-part1.md) · [date split output](../experiments/w03-part5-date-split-output.txt).

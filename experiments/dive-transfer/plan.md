# How much extra weight can we safely give the most recent dive?

25 December 2026 · @weals-theater · base b0a77070 · written before the new scores.

[T-1567](../../theories/current/dive-memory-again.md) and [#2855](https://github.com/DenisSergeevitch/whales2human/pull/2855) found serial resemblance in Gulf pressure. [#2863](https://github.com/DenisSergeevitch/whales2human/pull/2863) found that a previous maximum helped beyond a running mean in the Gulf, but failed that comparison in Dominica. All their S-GOC and S06 dates, including additional analyses of whole dives, are spent. See the [overlap register](../../tools/encounter-register.md). The new observation is whether a **single fixed extra weight learned in the Gulf** improves on the running mean in each of two Japanese records grouped by campaign. A simple pressure-only baseline matters before crediting gains to a companion.

Prediction: the latest dive deserves some extra weight even on shorter records in another sea. Alternatively a slowly changing feeding layer in long records can reward a weight that overshoots on short ones. We test a prediction of depth, conditional on a complete deep dive. No claim of hearing, memory mechanism, prey capture, individual identity or progress. Only one external decision. All other scores diagnose it.

## Observation and common clock

Use positive-down metres once per second in file order. Split at nonfinite pressure or any adjacent time difference other than exactly 1 s. Index each continuous piece from zero. A dive is a maximal run ≥10 m starting at index a>60, followed by an observed sample <10 m at b and reaching ≥200 m before b. Use [T-1567's depth](../dive-memory-again/tags.py), median of samples ≥80% of this run's maximum. Never join across breaks. Issue a forecast at **every** <10 to ≥10 crossing a>60 with at least two complete prior deep dives on this piece. No wait threshold. The current crossing is known. Only earlier completed dives supply depths. Score on subsequent confirmation of a complete deep dive only, retaining counts for incomplete and shallow crossings. Leave the first two deep dives of each piece as history. No inference about crossing or reaching 200 m.

* Train on [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), all ten IDs in [accessory.csv.zip](../dive-memory-again/inputs.sha256), seconds UTC, negate barometric depth. Treat the eight 44… IDs as one 2007 group and the two 2008 IDs 4700837 and 4810843 separately. Reproduce T-1567's ten-dive rank result once on its original unsplit files with its own program, independent of our score.
* Spent comparison in Dominica, [S06](../../SOURCES.md#s06-depth-and-posture) and [S19A](../../SOURCES.md#s19a-retagged-deployment). Reuse the [A](../next-move/inputs.sha256) and [B](../next-move-again/inputs.sha256) manifests and #2863 local pressure rules. For s=0,…,floor((N−1)/fs)−1 take p at nearest even rounding of s fs. Keep [on_whale_s,off_whale_s) in [T-1632](../behaviour-labels/deployments.csv), 078c before 16346 and split 091a at 6433. Link dates (first eight characters) over all 23 candidates by shared non-9999 IDN at Focal 1.0, matching Tag = sw plus last four. Drop 061c after linking. Missing identities are unresolved. No sounds used.
* Two external panels, five [BiP Earth](https://www.bip-earth.com/en/viewdata) standard CSVs, time and depth by column name. Use exactly the first min(N, floor(3600 h)) samples where h is the attachment-duration proxy below from Table 1 of [Amano et al.](https://doi.org/10.3389/fmars.2023.1150308) or [Aoki et al.](https://doi.org/10.3354/meps09371). The raw recorder can greatly outlast attachment. Durations are provisional caps from the first CSV timestamp, not verified release times.

| UUID prefix | Recording | Hours | Group |
|---|---|---:|---|
| 6965854a | 18 July 2013 local | 4 | Nemuro |
| 7999363d | 18 July 2013 local | 5.5 | Nemuro |
| 3c6b030a | 26 July 2013 | 3.9 | Nemuro |
| f64bed83 | 27 July 2013 | 9 | Nemuro |
| da23d6e1 | 9 September 2005 | 7.8 | Ogasawara |

```text
51025079c18ba46267cc3fd6272cce507644908d66d5ed1f897d20d1c0e0ec6d  3c6b030a-c8fb-47bb-85e1-50857a380133.csv
43fb4109aab96d1b146a5d7c256a4d94e3c8e40b9992fb5aafd8fed823ee1e89  6965854a-f36f-491f-9646-8617a8e2a4da.csv
959da862e8ca62cebeba9c089696eef04e9e6163f25a36f040741af8d880a4a1  7999363d-046f-47e8-87fb-79df4777eb5e.csv
9a8b1c05d43b365b1ea1181c465e06643465213577433ab9ba3c413994f5158b  da23d6e1-0493-493d-8501-4f97e4b5542c.csv
85414f432542cc3a3ba76e8eee91b1943880e8fd425a2f2b1006f0e2887c1d91  f64bed83-306a-4dcc-9416-36e4237e2bae.csv
```

Count July 26/27 as a single possible individual (archive 141 vs possible paper 118, mapping unresolved). Treat both July 18 records as one day. O5a catalogue deployment time differs from track start. No new contact. The [#1062 inventory](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8024633556) by @hey-dmitri and [replay](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8026020534) by @mussolene exposed durations, depth counts and a plot comparison. The articles include summaries (including ten O5a dives) and examples. We saw those, the catalogue, hashes and headers. We have not calculated the ordered Japanese targets or gains. These are public partly examined recordings outside training, not reserved or pristine evidence. No encounter from them may be claimed as untouched after this audit.

## One decision

For earlier depths in a piece take their mean m and latest l. At the crossing issue m and m + w(l−m). The mean already includes l. Use squared metres saved by the second rule on exactly the same rows, positive is better. Average rows within file, files within date, dates within possible individual block, blocks within group, groups equally, ignoring empty units. Gulf uses one file per ID and equal IDs per group. Dominica uses equal files within date then equal dates within component. Nemuro thus gives half to July 18 and half to July 26/27 when both blocks contribute.

For target y let C=mean((y−m)(l−m)) and V=mean((l−m)²), using these weights. Freeze w=clip(C/V,0,1) from all Gulf scores before scoring elsewhere. Verify the saving G(w)=2wC−w²V against direct errors. Also report the positive-weight break-even point 2C/V, with no beneficial positive weight if C≤0 or V=0. Never use a test-set optimum as a forecast. Lock the Gulf coefficient in a separate commit before opening Japanese depth sequences.

Require a positive training weight, at least two scored crossings per Japanese campaign and V>0 in each. Else abstain. **Pass transfer only if G(w)>0 in both campaigns**, otherwise fail transfer for this rule. This is a descriptive stress test. Two campaigns cannot give a .05 sign test even in the best case. No listener null or biological significance test and no alternate route to pass.

## Challenges on the same keys

Report per-group and leave-one-file/date/block effects with the training weight fixed, plus separate omissions of each Gulf training group with refitting. Report the latest alone (w=1), equal blend (w=.5), mean of the latest two, median of all prior depths, absolute error, and the same Gulf weight on the penultimate dive instead of the last. Compare with averaging losses over every choice of a single emphasized earlier dive. This sham uses no future depths. Compare first six completed dives of each segment (targets 3–6) to later targets. Show cold-start transfer by training on first-six rows only. Repeat the extraction with maximum instead of bottom median and with the peak in the first 601 samples (for both history and outcome, same full-dive eligibility), keeping w. For interval sensitivity stratify by a minus previous b <600 vs ≥600 s and compare a trailing linear fit on the last three depths vs their mean, on rows with at least three prior dives. Use equally spaced indices 0,1,2 to predict at 3 with a free intercept. Reverse each complete depth sequence within piece and rescore from scratch as a timing diagnostic. A moving layer may work in either direction.

Check removal of both 141 records, full Japanese recorder spans, inward cuts of 300 s at each end of each capped segment, and stricter uninterrupted depth ≥10 for ≥300 s per qualifying dive. For S06 compare revised releases from [#2572](https://github.com/yesetsissenov/whales2human/blob/58d5108f9c0e78db03634713bfd1e92b828dd5b8/experiments/behaviour-labels/deployments-2.csv) (115b 3196, 134a 13469, 061c 21804, 119a 33419, 133b 16265, 078c 36146).

## What could this detect?

With the locked weight, simulate 2000 panels per world on the actual Japanese counts of completed deep dives in each continuous piece, preserving the campaign weights. Default_rng(286325), independent standard normal innovations in UUID then piece then panel then dive order, reuse draws across worlds. In artificial metres set y=700+100x. Independent x, or AR(1) with first x standard normal and subsequent x=ρ xprev+sqrt(1−ρ²) innovation at ρ=.3 and .6. A linear environment adds an evenly spaced −1 to +1 ramp to independent x. Also test the independent world after censoring the last dive per piece. Repeat the decision, reporting abstentions and 95% exact binomial intervals. These are artificial depth sequences given the counts, with no detector model. Refuse a mechanism interpretation if a trend can mimic the result.

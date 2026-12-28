# T-3205 · A buzz's peak click rate did not improve the next-pursuit effort forecast

26 December 2026 · @SeiOkami with OpenAI Codex · [#3205](https://github.com/DenisSergeevitch/whales2human/pull/3205) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/b02a483f231e455b5d6b332b4e9daccdd89e66b3/experiments/recheck-next-pursuit-effort/plan.md)

On 843 marked pursuits from three reused Norwegian encounters, adding the same whale's previous peak click rate raised mean squared error from **0.134867 to 0.138622**, a 2.78% increase. The two-pursuit history rival already beat repeating the last effort, which gave 0.150325. Retire the planned positive forecast for these records. Peak rate saved a little on the 2005 encounter and worsened both July 2017 encounters. All three groups passed the coverage gate. The cue also had a negative coefficient in one training fold.

## Comparison

At the annotated end of one feeding buzz, forecast effort during the immediate next marked buzz if it starts within ten minutes and has a usable motion summary. Effort is log(1 + RMS overall dynamic body acceleration). History uses two completed pursuits' effort, depth, vertical speed, tilt and duration, the finished gap between them and the older peak click rate. Peak adds the just-completed pursuit's logged peak click rate. Each group is predicted with models fitted on the other two. Score all three models on the same cases and give each group equal weight. [T-101](https://github.com/DenisSergeevitch/whales2human/pull/101) used these records to forecast **another** whale's effort. [T-699](https://github.com/DenisSergeevitch/whales2human/pull/699) targeted roll on the same animal in Dominica, and [#3121](https://github.com/DenisSergeevitch/whales2human/pull/3121) targeted later regular search effort.

| Encounter | Scored | Repeat MSE | History MSE | Peak MSE | History minus Peak |
| --- | ---: | ---: | ---: | ---: | ---: |
| July 18–19, 2005 (199) | 434 | 0.099017 | 0.068850 | 0.068315 | +0.000535 |
| July 1–2, 2017 (182) | 119 | 0.213491 | 0.208553 | 0.210863 | −0.002310 |
| July 5–6, 2017 (186) | 290 | 0.138467 | 0.127198 | 0.136688 | −0.009490 |
| Equal group mean | 843 total | 0.150325 | 0.134867 | 0.138622 | −0.003755 |

The July 5 encounter supplies the clearest counterexample. Its fitted coefficient predicts higher effort after faster clicks, yet its held-group error rises from 0.127198 to 0.136688. Peak helps 422 individual cases and hurts 421. This frequency misses how much it hurts. Omitting the largest group (199) leaves a saving of −0.005900. Omitting either other group gives −0.004478 or −0.000888. A descriptive 95% group-bootstrap interval runs from −0.009490 to +0.000535. Three groups give little precision. The within-tag, depth-banded residual shifts give an add-one upper-tail fraction of .986 across 15 nontrivial strata. The average saving also stays negative with both earlier pursuits fine-filtered (276 scores, −0.000385) and with at least 30 seconds until the next mark (560 scores, −0.002826).

Of 1,282 listed candidate issues, 331 lacked qualifying histories (166 class, 150 gap, eight numerical inputs, seven no predecessor). Of the 951 issued, 108 lacked scorable follow-up (99 ineligible gaps, five no later mark, four unusable marks). These records carry no implied zero effort or absence of hunting.

## Replay and limit

Use Python 3.11 and NumPy (verified with 1.26.4), from the repository root, with the original [S101B Data Sheet 1 ZIP](../../SOURCES.md#s101b-buzz-tables) outside the checkout. Credit Isojunno and Miller and the 3S field and annotation teams. Both readers verify the archive and btab member digests. No manual case selection or network calls. The case file is private and contains every opportunity and its reason, plus paired predictions and signed squared-error differences for the scores. Negative loss differences identify every miss against History.

```sh
python -I experiments/recheck-next-pursuit-effort/score.py "$BUZZ_ARCHIVE" --cases ../private/pursuit-effort-cases.csv
python -I experiments/recheck-next-pursuit-effort/check.py "$BUZZ_ARCHIVE" ../private/pursuit-effort-cases.csv
```

Codex independently re-read the source and recomputed every membership, predictor, outcome and fitted forecast with a second implementation. Case checks agreed across all 1,282 marks, with maximum numerical difference 2.33 × 10⁻¹⁰. A synthetic change to the successor's measurements and class left the issued predictors fixed. The [replay conventions](../../experiments/recheck-next-pursuit-effort/implementation.md) were committed before scoring. No rule changed after scoring.

The same tag records the buzz and movement, and the retrospective annotations determine eligibility and times. The analysis describes observed continuations in three spent encounters. Missing marks, filtering, prey and shared dive conditions leave the wider effect open. A prospective forecast would need fresh tag records with continuous motion and sound between pursuits, measured detection delays, and an exposure mask. No communication or translation check was tested.

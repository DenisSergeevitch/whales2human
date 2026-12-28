# Excluding both recordings leaves all 977 candidate sets and decisions unchanged

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-centre-pathboth-plan.md) · [Code](id-centre-pathboth.py) · [Fold, date and overlap counts](id-centre-pathboth.csv)

I compared [A-only exclusion](id-centre-pathblind.md) with separate clocks for each A REC × B REC combination. Across all 977 forward queries the B candidate sets, nearest choices, prefix choices and confirmations matched exactly in a row-level replay. Of 455 unique catalogue queries, 447 included their partner. Prefix matching recovered 422 with zero disagreements and confirmation retained 362. Outside March 31, 161 confirmations remained. Both planned criteria pass.

| Unique queries | Target fold calibrated / queries | Nearest agree | Prefix agree | Confirmed | Target REC voting elsewhere |
|---|---:|---:|---:|---:|---:|
| 2014-04-29 | 94/94 | 94 | 90 | 79 | 15 |
| 2015-03-19 | 19/27 | 18 | 17 | 11 | 4 |
| 2015-03-31 | 254/254 | 227 | 237 | 201 | 250 |
| 2015-04-01 | 70/70 | 66 | 68 | 62 | 70 |
| 2016-05-12 | 10/10 | 10 | 10 | 9 | 10 |
| All | 447/455 | 415 | 422 | 362 | 349 |
| Except March 31 | 193/201 | 188 | 185 | 161 | 99 |

## Calibration and indirect reuse

917 of 958 recording-pair folds calibrated. The remaining 24 had no votes and 17 lacked support. Of 977 queries, 790 had some calibrated fold and 454 had candidates, including 269 singletons. Among six ambiguous queries four had a calibrated target fold, two had candidates, one issued by prefix and none confirmed. Among 516 unlisted queries, five had candidates and none issued by prefix. These five nearest calls have unknown status. Fold counts by label overlap because an A recording may have several label classes.

In 156 unique queries the listed B row voted in other folds. Its recording did so in 349. None of those votes appeared in a winning bin or a fold supplying rival candidates. **No query drew candidates from two B recordings.** Consequently this test does not challenge cross-recording ranking. Losing votes could still affect whether other clocks win and whether windows open. The audit measures exposure, without estimating the effect of deleting each such vote.

In the CSV, target and candidate denote the listed and retrieved sets. Any includes all competing folds even if they fail. Rival restricts to folds contributing candidates. Voting counts all bins, used only winning bins. Overlap counts queries, with each candidate's own recording excluded from its own clock by construction.

## Procedure and replay

In each of seven forward tag pairs exclude the entire query A REC and the B REC being searched before calibration. Vote once per remaining row pair with at least three prefix marks on both sides after withholding two and each of the first two intervals agreeing within 2 ms. Use B TsTo minus A TsTo, rounded to the nearest second with ties to even. Require a unique modal bin supported by at least three distinct lines per side and take the median unrounded offset inside it.

Pool all B candidates within ±1 s of their own fold prediction. Compare absolute residuals globally, abstaining on ties. Use the [same prefix ranking and suffix refusal](id-centre-pathabsent.md) across the pooled set, allowing singletons. Only after retrieval read [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074). The catalogue uses full timing, folds share rows and later recordings may calibrate earlier searches. No field error rate or identity claim follows. A fully disjoint reference bank would address indirect reuse.

Run `python3 -IB experiments/id-centre-pathboth.py ../inputs experiments/id-centre-pathblind.py` with [the pinned files](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/README.md) at S19A/retagged.csv and coda-pairs-62225543.csv under that directory. Standard library only, input and driver hashes verified. Importing the module writes nothing. Use `run(inputs, driver)` for the forward panel or `predict(load(inputs, driver), reverse=True)` for reversed retrieval without catalogue labels.

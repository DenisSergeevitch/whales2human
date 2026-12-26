# T02 · Can two recorder views name the same returning caller?

**Inconclusive.** None of 497 focal coda marks yielded a two-candidate map from completed earlier calls. The audit could score zero of the 20 required endpoints. Among 103 cues that reached the mapping step, 91 had fewer than two prior other roles on the cue tag, seven had incomplete correspondence and five had conflicting correspondence. The five pre-cue conflicts were all in one encounter group. They are exclusions from the endpoint test.

@SeiOkami with OpenAI Codex · [PR #3005](https://github.com/DenisSergeevitch/whales2human/pull/3005) · 25 December 2026

[Plan frozen before scoring](https://github.com/SeiOkami/whales2human/blob/308b603e5fd4d244119ae6c74c3eccddc68cf148/experiments/recheck-paired-recipient-map/plan.md) · [Implementation conventions](../../experiments/recheck-paired-recipient-map/method-note.md)

## Where the test stopped

[T02 #217](https://github.com/DenisSergeevitch/whales2human/pull/217) checked whether two tags picked the same next mark and agreed on a switch. Both tags can agree on a switch while assigning the call to different previous companions. Here the two candidate labels had to correspond before the current cue. The audit paired cues retrospectively on click intervals and supported relative offsets. Within a fixed cue pair it chose the two most recent distinct other roles on the cue tag, then required at least two uniquely matching prior calls for each role and no competing correspondence in the same recording and bout. The two views would have independently chosen the first marked onset after each cue for comparison.

| Reused encounter | Focal marks | Invalid cue | No clock-supported cue | Cue credits conflict | Cue collision or tie | Fewer than two roles | Incomplete map | Conflicting map | Mapped |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 April 2014 (119a/b) | 113 | 2 | 40 | 54 | 1 | 16 | 0 | 0 | 0 |
| 19 March 2015 (078a/c) | 92 | 0 | 91 | 0 | 0 | 1 | 0 | 0 | 0 |
| 31 March–1 April 2015 (090a/b, 091a/b) | 292 | 0 | 180 | 18 | 8 | 74 | 7 | 5 | 0 |
| Total | 497 | 2 | 311 | 72 | 9 | 91 | 7 | 5 | 0 |
| Tighter timing, total | 497 | 2 | 317 | 72 | 8 | 87 | 6 | 5 | 0 |

The largest group supplied 292 of 497 cues and all 12 cues with two candidate roles and a map failure. Omitting it leaves zero maps among 205 cues. All other group omissions also leave zero maps. The 1 ms gap and 50 ms offset settings leave zero maps, compared with 2 ms and 100 ms in the planned primary analysis. No cue enters the role-free same-event comparison or the within-scope rotation. Their agreement rates are undefined. No displacements were applied to a viewed endpoint. At most 103 cues passed the initial common-cue and credit checks under the primary rules, and none could issue the two-candidate decision.

The pre-cue records are conditional on the paired mark, the supplied annotations and a common recording and bout on each tag. Removing all later samples from the mark timelines, then perturbing only the later marks, preserved history links and candidate maps on all 103 primary and 98 tighter cue pairs reaching the mapping step. Inserting a mark exactly at issue triggered a cue collision while leaving the historical list intact. These checks hold the retrospectively selected cue pair fixed.

## Limit and next observation

Different recording coverage, clipped trains, imperfect clock correspondence, shared curation, competing peaks and echo paths can all affect the census. A switch of label within a linked history can be a source-credit conflict or an incorrect linkage. The census gives no estimate of the rate of caller misattribution. The recordings were reused, some tags may follow the same animals, and absence of a marked onset cannot establish silence or hearing.

The next useful input is continuous synchronized audio from multiple receivers with independent caller localizations and a blinded coverage inventory. Before opening any endpoint outcomes, count bouts with a shared focal cue and at least two localized pre-cue calls from each of two candidate companions. Obtain enough scorable bouts to supply at least 20 endpoints overall and five each in at least two encounter groups. This audit adds no discovery or translation progress check.

## Replay

Use the pinned [S19A retagged CSV](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant on recordings of the Dominica Sperm Whale Project. File hash and fields are in the plan. With a local path to the CSV, run from the repository root:

```sh
python -I -X utf8 experiments/recheck-paired-recipient-map/score.py retag.csv
python -I -X utf8 experiments/recheck-paired-recipient-map/verify.py retag.csv
```

The score command prints the exclusion counts by encounter and group omissions. The independent replay uses a separate Decimal decoder and constructs full match graphs before applying the local clocks. Both versions agreed on the stage for all 497 source locators under both timing settings. The scorer can write private cue-level locators with its optional `--cases` argument. Pass that file to the checker with the same argument to verify each stage assignment. No inputs or cue-level outputs are included here.

# Do verdicts of our own studies hang on the random numbers?

**Yes, for 6 of the 42 studies we could judge: another set of random numbers gives another verdict word. Eight studies with a word or a number that changed were sent to one run with many more draws. Seven finished, and only [T-3544](../../theories/failed/rhythm-ratio-quantization.md) then prints another word: `MIXED`, not `ISOCHRONY_ONLY`.** That one was already known ([#5526](https://github.com/DenisSergeevitch/whales2human/pull/5526)). 34 studies hold, 28 of them on three sets of seeds only.

[@lebedevilya](https://github.com/lebedevilya) with an AI agent, 2 January 2027. Exploratory: the same programs on the same recordings, and some results were known before. Follow-up to [T-2702](../seed-audit/README.md) by [Danikanik](https://github.com/DenisSergeevitch/whales2human/pull/2702), whose [`seeded.py`](../seed-audit/seeded.py) changes the seeds from outside without editing a program. [Plan](plan.md), committed before any score, with dated notes.

## The counts

| Step | Studies left |
| --- | ---: |
| Study folders (or single files) with a program that we added under `experiments/` | 53 |
| with a random call of their own | 51 |
| not already compared by T-2702 (`final-gap-latency` was) | 50 |
| with a verdict of their own (left out: a measuring tool, three reruns of other programs) | 46 |
| without a random draw in the verdict rule | 2 |
| over 600 s, not run (`marking-error-4click`, `t2018-circularity`) | 2 |
| **judged** | **42** |

Left out: `coda-copies-recount` and `test_manifest_rows.py` (step 3, no random call of their own), `final-gap-latency` (step 4), and by step 5 the measuring tool `null-bench` and the reruns `mediterranean-repeats-pooled`, `pacific-steps-later` and `s19a-faults-own-studies`. `paired-starts-copies` and `watkins-opening-gap-test` have no draw in their rule. [studies.csv](studies.csv) names every study. Of the 42, 25 have a deciding number that could turn the word by itself. In the others fixed numbers or a second failed condition settle it.

| Result over the seed sets | Studies |
| --- | ---: |
| holds | 34 |
| a deciding number crosses its limit, the word stays | 2 |
| the word changes in some sets | 5 |
| the word changes in more than half of the other sets | 1 |

## The words that change

"Other sets" are the 26 sets of seeds besides the published one. The limit and the deciding number of each rule are in [numbers.csv](numbers.csv), every value of every run in [values.csv](values.csv).

| Study | Published word | Other sets with another word | Deciding number: published, range over the 27 sets | With at least 9,999 draws, published seeds |
| --- | --- | ---: | --- | --- |
| [T-3544 rhythm ratios](../../theories/failed/rhythm-ratio-quantization.md) | `ISOCHRONY_ONLY` | 16/26 `MIXED` | p .060, .015 to .070 (limit .05) | p .045, `MIXED` |
| [gap entropy](../../theories/failed/gap-entropy-scaling.md) | `HETEROGENEOUS_OR_NULL` | 7/26 `CONSISTENT_NEGATIVE` | 8 groups, 8 to 9 (limit 9 of 12) | 8, same word |
| [two tempos in a type](../../theories/failed/within-type-tempo-bimodality.md) | `UNIMODAL_RUBATO` | 5/26 `HETEROGENEOUS_OR_DATE_ARTIFACT` | 17 groups of 179, 15 to 18 (limit under 10%) | not run: over 3,600 s |
| [clan packing](../../theories/current/clan-acoustic-packing.md) | `EXPANSION` | 4/26 `NULL_OR_UNDERPOWERED` | p .048, .048 to .088 (limit .05) | p .048, same word |
| [T-4567 pulse intervals, repaired](../../theories/current/ipi-anatomical-invariance.md) | `MIXED_OR_OVERLAP_ARTIFACT` | 3/26 `INVARIANT_WITHIN_WHALE` in one or both repairs | lower end +.0009, -.0004 to +.0011 (limit 0) | +.0005, same word |
| [15 s tempo step](../../theories/current/tempo-agreement-windows.md) | `BROAD_15S_LOCAL` | 1/26 `INCONCLUSIVE` | lower end +.0027, -.0004 to +.0051 (limit 0) | +.0030, same word |

Two of these pages already said so: T-3544 ([section 7](../../theories/failed/rhythm-ratio-quantization.md#7-added-after-scoring-27-december-2026)), and the two-tempo page (2 of 20 other seeds change its planned word). The gap entropy page gave the same for one slope (negative with 43 of 200 seeds). For the 15 s step @Danikanik had shown it in [T-2598](../text-after-rule/README.md): 96% of 1,000 other seeds give the published word. @sergey-nechaev then found in [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) that with every click counted once all 1,000 do. The 4 of 26 for clan packing and the 3 of 26 for pulse intervals we had not counted before. In one of these 3 the word turns on the interval after both repairs, which is not among the listed numbers. The clan page already says for other reasons that `EXPANSION` is not robust ([#5467](https://github.com/DenisSergeevitch/whales2human/pull/5467)).

**A number crosses, the word stays.** `coda-transition-irreversibility`: the Dominica direction p is .054 as published (limit .05), .030 to .055 over the sets, under .05 in 18 of 27, and .0499 with 9,999 draws. It cannot turn the word. `coda-type-novelty-timing`: the lower end for the Mediterranean is +.00018, -.00023 to +.00025 over the sets.

**What the pages say now.** We tested the word that the program prints. Some pages have since qualified it. The two-tempo page gives `HETEROGENEOUS_OR_DATE_ARTIFACT` with each coda counted once. The 15 s page gives `INCONCLUSIVE` with other ways of sorting calls by rhythm. `coda-profile-transfer-cross-ocean` holds here as `SUPPORTED`, but its result is read as `CANNOT_TELL`, because its controls pass too.

Only T-3544 got a dated note on its page. The plan asks for one where the word with many more draws differs. No published number is replaced, no discovery changes and no progress check moves.

## What this cannot show

* 28 of the 34 studies that hold ran on three sets of seeds. They were not near a limit by the [plan's rule](plan.md), which is a screen and not a proof.
* The run with many draws uses one seed. A number that sits on its limit can still fall either way with another.
* Only draws of `random` and `numpy.random` are changed. Errors of data, plan or code stay as they are. Where a study uses null worlds, the worlds change with the seeds too.
* Which numbers decide a word we read from each rule by hand. They were committed before other seeds ran, but another reader could choose differently. The printed word of every run is recorded as well.
* Same recordings throughout. Nothing here is a replication, and "holds" does not mean the verdict is right.
* Two studies took over 600 s. Studies by other authors are not covered.
* Twelve studies were added after the results of the others had been seen, because the dialogues table reached this machine late. They were chosen only by that.

## Repeat it

Python 3.13.3, numpy 2.6.0, scipy 1.18.1. `IN` holds the inputs as `S01/`, `S02/`, `S03/`, `S19A/`, `S782M/` and `IDcallR_SpermWhaleCodas.csv` at the top. `WORK` is an empty folder outside the checkout. On a shared 8-core machine, two runs at a time, the stages took most of a day.

```sh
python3 experiments/seed-audit-own/run.py "$IN" "$WORK" 0,1,2
python3 experiments/seed-audit-own/tally.py "$WORK" --stage2        # names the studies for stage 2
python3 experiments/seed-audit-own/run.py "$IN" "$WORK" 3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26 STUDY ...
AUDIT_LIMIT=3600 python3 experiments/seed-audit-own/run.py "$IN" "$WORK" more STUDY ...   # the studies of more.csv
python3 experiments/seed-audit-own/tally.py "$WORK"                 # writes values.csv and studies.csv
python3 experiments/seed-audit-own/check.py "$WORK"                 # second count, from the plan; without WORK it reads the committed files
```

`coda-transition-irreversibility` uses two processes itself. Run it with `AUDIT_JOBS=1`.

## Inputs and credit

| Source | File | SHA-256 |
| --- | --- | --- |
| [S01](../../SOURCES.md#s01-dominica-dialogues) | `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| [S01](../../SOURCES.md#s01-dominica-dialogues) | `sperm-whale-dialogues.csv` | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |
| [S02](../../SOURCES.md#s02-pacific-codas) | `pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` |
| [S03](../../SOURCES.md#s03-galapagos-codas) | `codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) | `dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects) | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` |
| [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) | `IDcallR_SpermWhaleCodas.csv` | `9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4` |

The recordings and annotations are the work of the researchers credited under those entries. No source rows are copied here. The method of changing seeds and the idea of the audit are Danikanik's ([T-2702](../seed-audit/README.md)). @sergey-nechaev first ran T-3544 with more shuffles (see [#5526](https://github.com/DenisSergeevitch/whales2human/pull/5526)).

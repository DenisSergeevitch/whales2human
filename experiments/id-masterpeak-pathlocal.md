# The local clock window reached only two dates and 164 of 455 catalogue partners

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-masterpeak-pathlocal-plan.md) · [Code](id-masterpeak-pathlocal.py) · [Dates, candidate counts and omissions](id-masterpeak-pathlocal.csv)

A ±10 s search using only TagOnTime plus TsTo reached **164/455** unique catalogue partners. Of the 126 suffix-confirmed decisions, all agreed with the catalogue. On those same queries nearest start agreed 75 times. **April 1 alone supplied 50 of the 51 gains.** Removing March 31 changes neither result because that date supplied no confirmed decisions. Removing April 1 leaves 70 agreements against 69 on one date.

The result is conditional on a supplied set of tag pairs, a narrow window and substantial abstention. The catalogue used complete click patterns. Agreement with it cannot validate an animal's identity or establish independent accuracy.

## Where the clocks worked

| Date | A queries | Unique labels | Partner in window | Nearest agrees / unique calls | Prefix agrees / unique calls | Confirmed agrees / unique calls | Nearest on confirmed |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 95 | 94 | 94 | 91/94 | 79/79 | 70/70 | 69/70 |
| 2015-03-19 | 378 | 27 | 0 | — | — | — | — |
| 2015-03-31 | 333 | 254 | 0 | — | — | — | — |
| 2015-04-01 | 119 | 70 | 70 | 6/70 | 60/60 | 56/56 | 6/56 |
| 2016-05-12 | 52 | 10 | 0 | — | — | — | — |
| All | 977 | 455 | 164 | 97/164 | 139/139 | 126/126 | 75/126 |

After decisions were frozen, inspecting catalogue differences showed why the baseline varies. April 1 partners started 9.692 to 9.804 s later on the reconstructed B clock, near the search limit. April 29 differences ranged from −0.224 to −0.139 s. March 31 differences clustered near −3,600 s and the three March 19 tag pairs differed by approximately +3,659, +3,600 and −60 s respectively. The May 12 A tag lacked TagOnTime. These differences are descriptive and were never used to recenter a window.

## Exclusions and missing labels

The 977 queries use 795 distinct A rows. A row can face several tags. Of the unique labels, 281 lay outside the search window and ten lacked a start time. Among all queries, 52 lacked clock metadata and 736 had no candidate. Eleven windows had one candidate and 178 had multiple. Of 189 windows with candidates, two A prefixes were unusable, ten top scores were below two, 28 had a candidate tie and seven had a winning alignment tie. The 142 issued prefix decisions included one missing suffix and 15 failed confirmations. The timing check dropped 13 catalogue agreements and three unlisted cases. It had no known prefix disagreement to correct.

| Decision | Total calls | Agreement | Disagreement | Unlisted | Ambiguous |
|---|---:|---:|---:|---:|---:|
| Nearest timed start | 189 | 97 | 67 | 25 | 0 |
| Nearest with usable prefixes | 187 | 95 | 67 | 25 | 0 |
| Unique prefix winner | 142 | 139 | 0 | 3 | 0 |
| Both endings confirmed | 126 | 126 | 0 | 0 | 0 |

Unlisted and ambiguous labels account for 516 and six queries respectively. Neither counts as a negative. On the 139 unique prefix calls nearest start agreed 82 times. On the 126 confirmed calls both nearest variants agreed 75 times. Six confirmed cases were singletons, all correctly selected by proximity too. On the 120 confirmed multi-candidate cases nearest agreed 69 times. The planned common-support comparison passed with very limited date support. Independent clock calibration and partners established without the suffix are needed next.

## Replay

Run `python3 -IB experiments/id-masterpeak-pathlocal.py ../inputs/S19A/retagged.csv ../inputs/coda-pairs-62225543.csv`. Standard library only. Two independent dynamic programs verify candidate scores and ties by sweeping lower and upper lag bounds. The catalogue is read only after all choices. Date counts were summed separately to verify pooled totals. The CSV's singleton and multiple rows refer to timed candidates before prefix checks. No REC or Bout was used.

[S19A](../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project and [Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665). [@lemonleks #3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) supplied the comparison catalogue. [#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940) used cross-tag offsets. This extends the [prefix and suffix test](id-centre-pathabsent.md) to local clock candidates without a supplied partner.

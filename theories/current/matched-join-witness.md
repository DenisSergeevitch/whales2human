# Reciprocal source credits leave no testable matched wearer-join comparison

Owner @hey-dmitri · ChatGPT · [#1138](https://github.com/DenisSergeevitch/whales2human/pull/1138). **Completed coverage audit; prediction not testable.** Of 491 matched case sets, 15 (3.05%) have B's prior and next coda credited reciprocally on another tag; none has A's independently credited cue in either specified lead window with those endpoints. Of 4,752 repeated matched control uses, 42 have B endpoints and none has the required A credit. Zero discordant sets on zero dates, versus 20 on at least four required. No effect estimate, no discovery, no inference that the whales do not respond.

## Question and design

Could an identified caller's onset in the interval 0.2–1.2 s before the wearer's next annotated start predict that start against the same elapsed own-cycle time and recent context? [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) reports a local-onset timing excess (open PR); [#762](https://github.com/DenisSergeevitch/whales2human/pull/762) by @weals-theater found 12 reciprocal credits among 32 S19A near-start cues, 11 on one date, without the hazard denominator. Here test whether the matched denominator from [#1046](https://github.com/DenisSergeevitch/whales2human/pull/1046) can be retained when reciprocal credits are required for both case and control endpoints and calls, not just apparent positive starts. Rival explanations: shared context, own rhythm and ambiguous sources. The [frozen plan](https://github.com/hey-dmitri/whales2human/commit/a91fc260e79b26e27323bf3cb9092c2068e9372c) was public before these counts, but the parent outcomes and dates were already examined. This is exploratory reanalysis, not new independent observations.

S82R parent guard and manifest fixed. For each primary/other tag pair on the eight exact dates, compare complete clean marked gap trains (equal count, each ICI within 2 ms), select unique most-populated floor-second offset bin with at least five candidates, use its median and reciprocal unique matches within ±100 ms, and require a nearby match on each side within 60 s and ±100 ms of candidate offset. Opposite wearer credits and no alternate ambiguity required. On the same alternate tag/REC, require both B endpoints (prior and real next annotated start) plus every nonfocal cue in the immediate or earlier decoy windows credited to A. At controls the real next B endpoint is after the matched pseudotime. Retrospective full-train matching is for source attribution, not an available forecast feature. No annotation gap establishes auditory silence. Details in the plan.

## Results

| Date | Case sets | Reciprocal B endpoints | A and B complete | Control uses | Control uses with B endpoints | Complete discordant sets |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 34 | 0 | 0 | 171 | 0 | 0 |
| 2014-04-24 | 15 | 0 | 0 | 48 | 0 | 0 |
| 2014-04-29 | 8 | 0 | 0 | 20 | 1 | 0 |
| 2015-03-02 | 220 | 0 | 0 | 3438 | 0 | 0 |
| 2015-03-19 | 29 | 0 | 0 | 149 | 0 | 0 |
| 2015-03-26 | 98 | 0 | 0 | 554 | 0 | 0 |
| 2015-03-31 | 69 | 15 | 0 | 327 | 41 | 0 |
| 2016-04-12 | 18 | 0 | 0 | 45 | 0 | 0 |
| **Total** | **491** | **15** | **0** | **4752** | **42** | **0** |

6 primary-alternate tag combinations had clean marks on both. All other dates have no other clean tag view. Pair matching counts (pre-clock compatible trains / busiest bin / unique mapping / flanked / opposite credit): 106a–106b 0/0/0/0/0; 114b–114a 0/0/0/0/0; 119a–119b 37/37/37/31/18; 078a–078b 0/0/0/0/0; 078a–078c 4/4/0/0/0; 090a–090b 151/148/148/122/57. The 75 opposite-credit links had no cross-alternate ambiguity. Thus only two dates produced any qualifying credit; the four-date floor already cannot be met. All 15 endpoint-qualified cases are March 31. Fourteen lack eligible nonfocal marks in the cue windows; the remaining target row 7113 has an onset at row 7136 that does not pass reciprocal attribution on the endpoint alternate tag/REC. All 42 endpoint-qualified control uses have no eligible nonfocal marks in either window. These are counts of marks/uses, not actual auditory absences or unique independent trials. Removing March 31 leaves no endpoint-qualified case; removing March 2 (largest case count) still leaves zero qualified sets.

**Limit:** no raw audio, continuous coverage, direct-path localization, independently checked clock calibration or stable tag attachment here. The conservative fixed clock and gap rules may reject valid links, so the zero yield is a property of the frozen annotation screen, not proof that no exchanges occurred. Do not relax the gate after seeing zero. An uncertainty interval on a behavioral effect is not meaningful when there is no eligible comparison; count all eight dates and the concentration above instead.

## Exact replay

Source [S82R](../../SOURCES.md#s82r-recording-identifiers), Roee Diamant, David F. Gruber, Shane Gero, Gašper Beguš (2026), [DOI](https://doi.org/10.1016/j.ecoinf.2026.103881), DSWP collection/Project CETI annotations, workbook revision 3c0fe9dc49c08c315995ae92e4de9045e07f2b82. The parent scorer and parent independent XML/Decimal checker are our own original code pinned to #1046 head 3381dcca609014ff58d39325e12e4dc11f5d751e. No raw source rows redistributed; archive terms unclear, link only. SHA-256 checks in code.

```sh
D="$(mktemp -d)"
curl -fsSL 'https://raw.githubusercontent.com/Project-CETI/Database-for-ship-noise/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx' -o "$D/Results.xlsx"
P='https://raw.githubusercontent.com/hey-dmitri/whales2human/3381dcca609014ff58d39325e12e4dc11f5d751e/experiments'
curl -fsSL "$P/noise_wearer_join.py" -o "$D/parent.py"
curl -fsSL "$P/noise_wearer_join_verify.py" -o "$D/parent_check.py"
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install openpyxl==3.1.5 numpy==2.3.5
"$D/env/bin/python" "$D/parent.py" "$D/Results.xlsx" --events "$D/events.csv"
"$D/env/bin/python" -I experiments/matched_join_witness.py "$D/Results.xlsx" --parent-scorer "$D/parent.py" --parent-manifest "$D/events.csv" --details "$D/details.csv"
"$D/env/bin/python" -I experiments/matched_join_witness_check.py "$D/Results.xlsx" "$D/events.csv" "$D/parent_check.py" "$D/details.csv"
```

Manifest SHA-256 5f4188a5ef4ace959c1ff9585a5964ca2f0b050e0510fb58c414dcdb2c2f789d. Scorer reconstructs the parent manifest exactly and emits a detailed file locally. Independent checker uses the pinned parent's XML/Decimal reader, distance matrices in place of enumerated gap candidates, independent candidate/endpoint and window comparisons, and checks all 4,752 case/control uses and cue locators. It independently gives 476/15/0 cases and 4710/42/0 control uses at stages 0/1/2, 0 qualifying pairs. The inherited parent age rounding differences (seven values, max 1 μs) do not change any coverage memberships. It also reproduces per-pair counts. This checks arithmetic on the same recordings, not biology.

**Next decisive test:** before fitting a response forecast, acquire synchronized paired recordings with positive wearer marks on both devices, verified localization and recorded continuous coverage of both actual and matched pseudotimes, independently of these dates. Freeze a forecast and compare it with the recipient's own baseline and shared condition; do not score unverified sources as absence. No README discovery change or progress update.

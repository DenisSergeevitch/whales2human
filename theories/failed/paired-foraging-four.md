# T-3818 · Four partner foraging forecasts beyond recent state

**All four specified forecast rules failed their cross-date requirement.** On two reused Norwegian paired-tag dates, all four increased prediction loss on 1 July and improved it on 5 July. No rule cleared the planned two-date gain, sign, and shifted-cue tests. The closest lead, gaps between regular click trains, also lost on both dates after click-detector quality screening. This is a negative result for these four rules, not a demonstration that whales do not communicate.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* "All four" does not hold without the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out). H4 then gains on both dates, by 0.22% and 0.94%. If such trains are left out *before* the next one is looked for, H2 gains on both, by 0.32% and 5.22%, and H4 gains on 1 July and loses on 5 July. The pattern hangs on few trains: of 20 copies that lack as many trains drawn by lot it comes out in one, or in none if they are left out beforehand, and of 20 more that keep the doubtful ones in none and in two. On 5 July the shifted fractions of H3 and H4 fall below .05 (.025 and .02), and stay above .5 on 1 July. No rule passes on any copy ([T-5512](../../experiments/norway-trains/README.md)).

@hey-dmitri · [#3818](https://github.com/DenisSergeevitch/whales2human/pull/3818) · OpenAI Codex designed and ran the analysis and independent checking implementation. [Frozen plan](../../experiments/paired-foraging-four/plan.md) (commit `24bd2cdd`) · [pre-score decision](../../experiments/paired-foraging-four/decisions.md) · [aggregate results](../../experiments/paired-foraging-four/results.json) · [post-score audits](../../experiments/paired-foraging-four/audit.json).

## Four research questions

A buzz is the rapid packet of echolocation clicks associated with attempting prey capture; RC is a regular search-click train. At the end of B's current mark, select A's latest required mark ending 30–600 s earlier. At that deadline predict B's **next recorded action**. Comparison: B's recent state (depth, movement, duration, own prior gaps and click timing where relevant) plus A's recent state and cue age; add just the specific partner cue. Fit on one date, test on the other, reverse dates, keeping both directions together. Thus these are distinct cue/target pairs, not multiple endpoints of one cue.

| Hypothesis | A cue | B outcome | July 1 n (distinct A) | July 5 n (distinct A) | July 1 gain | July 5 gain | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| H1 opportunity | Acceleration within regular clicks | Next immediate mark being a buzz | 179 (101) | 295 (167) | −0.41% | +0.92% | Retire |
| H2 pursuit length | Buzz duration | Next marked buzz duration | 53 (27) | 95 (35) | −21.71% | +3.59% | Retire |
| H3 search pacing | Median interclick interval | Next regular train median interval | 115 (87) | 205 (133) | −1.54% | +0.59% | Retire |
| H4 pauses | Gap before partner's last RC | Gap before B's next RC | 138 (100) | 264 (170) | −0.17% | +3.21% | Retire |

1,344 forecast evaluations, **not** 1,344 independent observations: targets overlap between hypotheses, A marks are reused, and there are only two independent-date clusters (four tags, both dates already spent). H2/H3/H4 are conditional on the target type; H4 is an annotation gap, not necessarily silence or listening. Gain means reduction in test-date loss. H1 measured binary log-loss in nats, others MSE on the specified log transform.

| Test/date | Baseline | Plus cue | Fitted standardized cue coefficient | Better / worse | Shift fraction as good |
| --- | ---: | ---: | ---: | ---: | ---: |
| H1 July 1 | 1.006106 | 1.010239 | −0.0578 | 72/107 | .640 |
| H1 July 5 | .723454 | .716822 | +.1273 | 174/121 | .155 |
| H2 July 1 | .352898 | .429510 | −.1105 | 19/34 | .965 |
| H2 July 5 | 2.264481 | 2.183173 | −.0372 | 64/31 | .380 |
| H3 July 1 | .038128 | .038713 | −.0148 | 53/62 | .700 |
| H3 July 5 | .135423 | .134624 | −.0167 | 101/104 | .185 |
| H4 July 1 | 1.035138 | 1.036925 | −.0142 | 36/102 | .525 |
| H4 July 5 | 2.284143 | 2.210764 | +.0303 | 200/64 | .060 |

The binary positives were 65/179 and 116/295. No ties in the loss comparisons at tolerance 1e-12. Equally weighted date baseline/full losses were H1 .864780/.863530; H2 1.308689/1.306342; H3 .086775/.086668; H4 1.659640/1.623845. Those small aggregate gains hide failure to transport across dates. All exceeded the .05 shifted-fraction threshold, let alone .0125 for four tests. H2 and H3 even had negative fitted cue coefficients on both dates, opposite the anticipated copying direction. H4 July 5's .060 is not a pass. These shifts are descriptive, not valid independent randomization p-values; prey and dive state are autocorrelated.

## Efforts to disprove

Percent gain on July 1 / July 5 (counts and full losses in [results.json](../../experiments/paired-foraging-four/results.json)):

| Test | 60 s cue lead | A clock −10 s | A clock +10 s | Original detector quality screen |
| --- | ---: | ---: | ---: | ---: |
| H1 | −.34 / −.34 | −.87 / +1.26 | −.19 / +3.86 | −.03 / −1.60 |
| H2 | −13.44 / +3.40 | −11.81 / +3.63 | −16.62 / +.94 | −47.56 / +14.65 |
| H3 | −.31 / −.34 | −.54 / +.31 | −1.25 / +.91 | −.61 / −5.52 |
| H4 | −.26 / +4.69 | −.26 / +3.37 | −.95 / +14.93 | −.78 / −.21 |

The 60 s rule and clock shifts rebuild the selection and refit with the same model structure. The author detector screen leaves respectively 130/227, 25/55, 86/154 and 75/149 targets. The H4 apparent positive effect is fragile to this screen. The exact H4 held-July-5 gain ranges .0708–.0786 MSE units after deleting any one selected A mark from the scored forecasts; on July 1 the gain ranges −.00299 to −.00082. For every H1–H4, dropping any one A on July 1 still increases loss. The worst single-case loss increments on July 1 and 5 were H1 .061/.673 nats; H2 .722/1.481; H3 .043/.166; H4 .134/.237 in their transformed MSE units. A counterexample on every date therefore exists even in the sets with aggregate gains. No rows or exact individual timings published.

Shared observed time from the two tag record boundaries before first recorded active-exposure marks is 7.26 h on July 1 and 8.83 h on July 5, not a proof of continuous detection. One RC pair had both starts and ends within one second on July 1; zero on July 5 and no BUZZ duplicates under this coarse check. As a post-score rival, mark both of those RC rows unusable everywhere without replacement; refit (July 1/5 counts/gains: H1 172/295, −.42/−1.02%; H2 50/95, −20.03/+2.46%; H3 113/205, −1.43/+0.84%; H4 134/264, −.16/+3.49%). This does not resolve source assignment or echoes.

Travel-time audit (post-score only): modeled horizontal positions at the marks' starts, approximate great-circle distance / 1,500 m/s. Compare A mark completion to B decision at the end of its preceding mark. All scored rows have positions. No July 1 rows, and 19/3/12/12 July 5 rows respectively for H1–H4, have less time than the rough estimate. Hold fitted forecasts fixed and exclude those rows: July 5 baseline/full losses .715389/.711807, 2.265228/2.189633, .134393/.133327, 2.282410/2.206625. July 1 unchanged. This **cannot prove arrival or hearing**, because positions were modeled, not direct paths, and they refer to earlier mark starts. No clock drift bound or receiver sound verified. In some cases B's action may have begun before A's signal arrived; B is already actively foraging. Causal response claims are unwarranted.

## Coverage, version and correction

Original [S299R](../../SOURCES.md#s299r-regular-search-trains) from Saana Isojunno, Alexander von Benda-Beckmann and coauthors (2021), 3S crews, [paper](https://doi.org/10.1111/mms.12890); source [pinned table](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv) hash `6727f0d7...005587d`. Separate terms unclear, link only. The authors audited stereo audio at 96 kHz and processed movement at 5 Hz. The tag is the animal-unit, no listener track or click arrival inferred. Source overlap and clock origins from [T-148](../../experiments/README.md#norwegian-tag-clocks); prior [T-440](buzz-rebound.md), [T-2472](../current/s299r-search-to-buzz.md), [T-2951](s299r-buzz-train-duration-preceding.md), [T-2982](../current/s299r-rc-dur-vs-nonbuzz-pause.md), [T-2674](s299r-post-buzz-recovery.md) use the same release or encounters. No independent new recordings. First-exclusion counts by tag and hypothesis in results.json, with all invalid/absent cases retained in counts; 2,236 RC anchors for H1/H3/H4, 694 BUZZ anchors for H2, not all in the shared exposure window. The raw `Focal` flag is constant within each tag (tag suffix a False, tag suffix b True; model sender/receiver roles reversed between directions), and represents experimental role, not a mark-level assignment. Literal exclusion has zero paired coverage; corrected before scoring, documented in decisions.md.

The initial scorer accepted tiny positive floating-point durations (~1e-12 s) even though their rounded start and end were equal. Independent CSV/Decimal enumeration detected mismatched counts. Corrected by requiring rounded end > start for every used event (no replacement). Counts changed H1 485→474, H2 154→148, H3 330→320, H4 416→402. The original counts/losses are preserved in [superseded-primary.json](../../experiments/paired-foraging-four/superseded-primary.json). All four verdicts unchanged. For example H2 July 1 originally .334861 vs .405752; now .352898 vs .429510. The corrected independent check re-enumerated all 1,344 keys/features/outcomes using stdlib CSV and Decimal times; solved the ridge normal equations and independent logistic Newton/trust-region optimization. All 16 primary losses agree to 3e-6 (the largest observed difference below 2e-7). This is arithmetic verification on the same recordings, not biological replication. All 16 future-measurement mutation checks (one scored anchor per direction per hypothesis) leave selected A and the predictors unchanged with coverage/timestamps held fixed. No target fields enter predictor construction; the coverage screen and next-type conditions are retrospective. The source cannot validate real-time detection of train endings or arrival at B.

## Reproduce

From repository root, store the original outside the checkout. Python 3.11+ with tested dependencies pinned in requirements.txt; source checksum verified by both scripts.

```sh
D=$(mktemp -d)
curl -fL 'https://raw.githubusercontent.com/Saana-I/MaskingIndicators/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv' -o "$D/Supplement_data.csv"
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install -r experiments/paired-foraging-four/requirements.txt
"$D/env/bin/python" experiments/paired-foraging-four/score.py "$D/Supplement_data.csv" --check > "$D/results.json"
"$D/env/bin/python" experiments/paired-foraging-four/check.py "$D/Supplement_data.csv" "$D/results.json"
"$D/env/bin/python" experiments/paired-foraging-four/audit.py "$D/Supplement_data.csv"
```

Expect 179/295, 53/95, 115/205, 138/264 forecasts, respectively; 16 primary losses verified. No manual matches. Never commit the original file.

**Next decisive test:** retire these fixed four rules for this table. If newly synchronized paired tags with independently verified received clicks and prey/depth covariates become available, choose the pause-marker idea as a single frozen hypothesis with the authors' acoustic quality gate, sufficient new dates and matched prior movement; check response timing strictly after verified arrival. Do not select another threshold on these same two pairs to salvage the result. No finding or translation-progress check changed.

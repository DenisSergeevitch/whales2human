# T02 · A five-series profile cannot safely name an unfamiliar caller

**Retire this identification rule.** When a known wearer was in the candidate list, the closest combined profile picked the right one on 65 of 91 five-series blocks. When allowed to reject an uncertain identification it named only 2 of those 91 correctly, and still gave 54 of 139 unfamiliar blocks a known name. Do not assign those names to remote clicks. Rechecking the next role with local pulse spacing leaves too few reliable comparisons.

@artkruglov with OpenAI Codex · exploratory · [plan](../../experiments/caller-transfer-plan.md) at 034d798a · [diagnostics](../../experiments/caller-transfer-followup.md) at 84c07c35 and 6baede28 · [replay](../../experiments/README.md#caller-transfer) · parent [T-71](../current/voice-marker.md) and [T02](../current/shared-rhythm.md). All dates have been used. No new encounter, independent reader, receiver identification or translation.

## What was measured

We used [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment), [Beguš et al. S58B](../../SOURCES.md#s58b-spectral-labels) and [Beguš and Sprouse S182C](../../SOURCES.md#s182c-click-spectra). The field work is by the Dominica Sperm Whale Project. Link by unique coda number, check duration and require focal role 1 plus a matching named wearer in both releases. These releases share attribution history. The name on a nonfocal row can still refer to the *wearer*. We do not use that name as a target.

Of 3,933 entries, 1,423 were focal. Exclude 109 with disputed same-day matches on other tags, one with 54 clicks beyond the gap list, 53 without a unique metadata join, 69 with unavailable or inconsistent names and six with invalid pulse spacing. The rule flags possible duplicate credit without trying to resolve the clock offset. Of 1,185 valid series, one is alone on a deployment and 34 remain after forming complete blocks. The other 1,150 contribute the first three clicks each (3,450 clicks) to 230 blocks across 19 deployments, 13 dates and 13 names. The model is given same-source grouping in advance. It never has to extract an animal from a mixture.

Each vector contains a median within-click interpulse interval (IPI) and the mean of three level-normalized log spectra across 38 bins from 1 to 10 kHz. A block takes the coordinate median. Each prototype is a median of deployment medians on other dates, including training tails. Distances are absolute IPI differences in units of 0.1 ms, spectral root mean square differences or their Euclidean combination. Between-click rhythm is excluded. We trained anew holding out every recorder on the test date. We also froze seven development dates and evaluated the later dates separately. Unlike [#182](https://github.com/DenisSergeevitch/whales2human/pull/182) this pools several series and omits rhythm. Unlike the large profiles in [#609](https://github.com/DenisSergeevitch/whales2human/pull/609) each test block contains just five.

## Four returning names dominate the test

| Rule | Known top choice | Mean across 10 dates | Known correct / wrong / refused after gate | False accepts among unfamiliar |
| --- | ---: | ---: | ---: | ---: |
| IPI, one series | 301/455 | 50.35% | 1 / 10 / 444 | 372/695 |
| Spectrum, one | 60/455 | 11.88% | 0 / 0 / 455 | 2/695 |
| Combined, one | 305/455 | 49.78% | 9 / 7 / 439 | 253/695 |
| IPI, five | 61/91 | 49.42% | 0 / 2 / 89 | 83/139 |
| Spectrum, five | 10/91 | 9.38% | 0 / 0 / 91 | 2/139 |
| Combined, five | **65/91** | **53.18%** | **2 / 0 / 89** | **54/139** |

The gate requires IPI difference ≤0.05 ms and a lead over the runner-up >0.5 in the stated distance. This is a fixed operating point, not a calibrated probability. The spectral row also uses the IPI gate when rejecting. Random in-gallery choice averages 8.03% by block from 11–13 names. Always choosing the most common training name gets zero. Most held-out names occur on only one deployment and are absent from training. Seven dates supplied the nine unfamiliar animals. Of 74 ATWOOD blocks, 34 were accepted as SAM and three as LAIUS. In the opposite direction 6/8 SAM blocks were accepted as ATWOOD.

| Wearer | Combined top choice by held-out tag | Correct | Correct after gate |
| --- | --- | ---: | ---: |
| FORK | 078a 10/13, 085a 37/39, 090b 3/6 | 50/58 | 0 |
| TBB | 119b 2/3, 091a 4/8, 097a 2/3 | 8/14 | 0 |
| JOCASTA | 114b 3/5, 133a 4/6 | 7/11 | 2 |
| LAIUS | 100a 0/5, 134a 0/3 | 0/8 | 0 |

Without FORK, 15/33. The date-weighted gain over single observations was 3.40 percentage points (1.56 to 6.00 omitting each test date). The gain over IPI-only blocks was 3.76 points (−2.49 to +9.73). These ranges describe sensitivity, with no refitting. On the chronological check only JOCASTA and TBB were in the nine-name gallery. The combined method got 4/17 vs 10/17 for IPI, passed four wrong names on known blocks, and named 15/27 outsiders. Test date, year, anatomy, recorder, propagation path and tag placement remain entangled. No score meets the deployment criteria.

**Retrieval diagnostic.** Of 164 distinct cross-date deployment pairs, just eight match in name. For each of ten returning deployments compare the median distance over all block pairs to a same-name track and a different-name track, averaging over available pairs per query and then queries. The same-name track was closer in 95.94% by IPI, 52.71% by spectrum, 96.18% combined (ties half). The last figure ranges from 95.22% to 97.52% dropping each query name. Restricting alternatives to other recurring names gives 100%, 53.93%, 98.57%. This easier ranking exercise uses entire labelled tracks, repeats candidates and never faces a query with no correct answer. It is unsuitable as identification accuracy. See also the contradictions in [#785](https://github.com/DenisSergeevitch/whales2human/pull/785).

## Revisit the next-role test

Preserve the [original scores and decision rule](trio-replies.md). At A's fifth click one forecast picked the most recent of two other local roles with qualifying five-click openings within 60 s (B), the other picked the shape closer to A (B or C). The prediction concerns the next annotated start 0.3–3 s later. We can only measure local acoustic resemblance for this check. Remote calls lack paired focal spectra. Some calls are heard through different paths. An IPI match may be circular, or shared by multiple animals.

The exact recording-string join missed shortened keys, notably sw061b00. Use the tag, exact decimal onset, count and every active gap, unique on both sides. No role, outcome or IPI in the key. This links 3,670 of 3,840 [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) records to S19A vs 2,730 on the previous join. All linked local roles agree across exports. This verifies consistency only. The previous labels and predictions stay frozen.

| Original 52 with B/C outcome | All four linked | IPI agrees | Favors opposite | Like A | Ambiguous Y | Templates too close |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original REC | 20 | 5 | 2 | 0 | 2 | 11 |
| Full timing key | 48 | 11 | 4 | 2 | 10 | 21 |

S01 lines 493 and 498 (header line 1) share references 474 and 472. Both labels say C. Reference medians are 1.1333 and 1.7000 ms, next calls 1.1375 and 1.0958 ms. Both favor B. These are related discrepancies. Lines 343 and 3539 are the previous opposite-direction cases. [The recorded example](trio-replies.md) at 179 still lacks its reference at 177.

Of 186 decisions, 69 have no next mark within the window and 17 have an early mark. Retain the 100 remaining observations including 32 A and 16 outside. In 89 all four rows join. Nine lack a template, one has too few pulses, 35 have indistinct templates. Among 55 with distinct templates three lack a usable next profile, 18 are ambiguous, 14 match A and 20 match B/C. Require at least three finite positive pulse gaps excluding 65535, template medians pairwise >0.10 ms, next median ≤0.05 from one and >0.10 from both others. This uses full profiles retrospectively. The next profile can resemble one of the candidates by coincidence, including when a fourth whale actually spoke.

| Subset | Trials | Recent B correct | Shape correct | Disagreements | Shape wins there |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original local B/C labels | 52 | 37 | 24 | 37 | 12 |
| Same labels, separable templates | 27 | 15 | 12 | 21 | 9 |
| Acoustic B/C within original 52 | 15 | 9 | 5 | 12 | 4 |
| Acoustic B/C among all 100 | 20 | 13 | 9 | 14 | 5 |
| 2014-04-29 | 2 | 1 | 1 | 2 | 1 |
| 2015-03-02 | 17 | 12 | 7 | 11 | 3 |
| 2015-03-19 | 1 | 0 | 1 | 1 | 1 |
| Omit 2015-03-02 | 3 | 1 | 2 | 3 | 2 |
| Disjoint source rows | 15 | 10 | 8 | 10 | 4 |
| 1–7 ms, first five, low dispersion | 6 | 4 | 3 | 3 | 1 |
| Next profile rotated one within REC | 14 | 7 | 6 | 11 | 5 |

The 1–7 ms filter alone preserves 20. The low-dispersion check also requires median absolute deviation ≤0.05 ms. Dates 085 and 090 contribute zero of the 20. Moving the profiles among all 100 can still generate links on one day. The six previously used later dates give six decisions, one scorable local outcome and no acoustic B/C. Among the 15 acoustically matched B/C outcomes with frozen model probabilities from the original 52, history alone gets 9 vs 10 adding shape (date-average losses 1.3290 vs 0.8977 bits). Only two dates contribute, and the original target labels helped select those 15. The gain cannot overturn the original failed forecast. **Only 14 direct contrasts on three dates qualify against a floor of 30 on four dates. The acoustic retest is inconclusive.** Nothing here establishes that a particular whale addressed or heard another.

## Historical and listening checks

On pre-tag-era S01 records 1–4,930, 3,307 have no single usable numeric identity, 729 others fall outside the two target types. All 894 remaining series match recording metadata and gaps in [S82R](../../SOURCES.md#s82r-recording-identifiers), 66 recording strings with no cross-date reuse. Use only other dates in the same unit and type with at least five training series on two other days per candidate. Compare the nearest median of date medians using the four gaps, fractions of total span, or total span, against the commonest training caller. Attribution can already depend on sound and group composition ([Gero et al.](../../SOURCES.md#s24g-identity-cues)).

| Type | Input / small gallery / unknown / scored | Dates / units / IDs | Gaps / fractions / span / common | Gaps vs common, equal date |
| --- | --- | --- | --- | --- |
| 5R1 | 290 / 87 / 4 / 199 | 16 / 3 / 5 | 144 / 138 / 114 / 142 | 70.80% vs 85.72% |
| 1+1+3 | 604 / 44 / 53 / 507 | 22 / 2 / 6 | 185 / 188 / 194 / 256 | 45.41% vs 48.17% |

Uniform expected correct counts 79 and 132.67. Omit-one-day gap advantage ranges −17.77 to −10.91 points for 5R1 and −7.66 to +1.87 for 1+1+3. On 5R1, U alone gives 91/123 vs 66 and both F and J favor the common caller. No clear incremental value across units. These rows have no verified onsets for the reply forecast.

Of 3,564 five-or-more click S19A series with full gaps, 147 link uniquely to [S07](../../SOURCES.md#s07-wham-clips) by length and pass the forward stereo contrast test, none pass in reverse. Of these 88 are in eligible blocks. Every one points to ATWOOD on sw061b. Clips 1219 and 1337 align with S19A lines 28 and 137. Their spans differ (1,067 and 319 ms) while first-three median IPIs agree to about 0.008 ms. No second deployment linked. [The earlier lookup](../../experiments/trio-replies-links.md) used a different row pool. These links lack an original clip manifest and independent source verification.

**Next experiment.** Hold out encounters and animals with independent audiovisual or array localization. Require unfamiliar targets, similar-sized distractors and simultaneous views of the same emission. First score verification and diarization, tracking abstentions separately. For three independently tracked whales freeze both candidates at A5 and control prior pace, distance, arrivals, activity and observation effort before looking at outcomes. Test whether any advantage generalizes to more than one encounter.

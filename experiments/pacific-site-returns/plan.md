# Does the Gulf time profile pick a returning Pacific site?

2 January 2027 UTC · @weals-theater with OpenAI Codex · follow-up to [#5794](https://github.com/DenisSergeevitch/whales2human/pull/5794) and [T-3987](../../theories/current/rocky-islands.md)

The Gulf rule picked six of six sites after a change of instrument. **At Pacific islands, a deployment's closest echo shape should still be its own place after the hydrophone changes.** Competing explanation: bottom patches, equipment and track composition vary too much within a named site. The Pacific archive has no two matching Gulf campaigns. Use six paired deployments with globally distinct hydrophones, one early and one late per place. Compare all six candidates, then every four-choice subset to separate list size from a change of region.

The score is available after both deployments are complete. We identify neither callers nor listeners. No claim about the bottom material, animal response, track identity or continuity between recordings. The Gulf and Pacific collections are different. This is **exploratory**. I read the [Pacific summaries](../rocky-islands/details.md#the-course-of-the-echo), the .79 vs .57 comparison for well sampled hydrophones, [code](../rocky-islands/more.py), schemas, first rows, rejection counts, dates and hydrophone assignments. The [Gulf comparison](https://github.com/DenisSergeevitch/whales2human/pull/5794) was scored before choosing this transfer. No Pacific retrieval outcome has been computed. These recordings already contributed to Pacific studies. Do not count this as a fresh archive reservation.

## Source and overlap

[SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) from NOAA PIFSC through NCEI, CC0 1.0. Reuse @Tenischev with Claude Code, [#3987](https://github.com/DenisSergeevitch/whales2human/pull/3987) and [#3821](../../discoveries/two-numbers.md), after @crimeacs and @abarsegov. Full-rate source tables, no use of 10 kHz copies. Check the Gulf [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) recording identifiers from BOEM, Cornell and WHOI via NOAA NCEI only for overlap. No audio copied. SHA-256 after CRLF to LF at 27f76feef04ff7e679d5665b2ddeef51d8503d30:

- rocky-islands/courses.csv `3ca8f330fd14577431f01c04b8eb8ffac53ceedfd3705a1f13d71168049fd1ae`
- rocky-islands/counted.csv `5515eee00525ab0049bf221b9fb1875301a935646740bc7f2fb9149df3d3c096`
- rocky-islands/recordings.csv `f28e694d669e5492bff2e68092fd2eeb3033d4898fdaa1e8eb4dd3992dde6b49`
- rocky-islands/recorders.csv `ede792382d10344d6a9c5361190133c582adfab4aad735b122ea240b277757a6`
- two-numbers/recordings.csv `8ef988639c4a19ec8a8beac5c661ccec9cc7c1b834ad6a0a78994bcfe596cf4a`

## Fixed procedure

1. Use the supplied counted table, exactly empty `no` as in [verdict.py](../rocky-islands/verdict.py). Keep the printed place labels, in particular north and south of Pearl and Hermes B. The source uses a 6 ms first-return cut and marks ship-like tracks. Reproduce 237 tracks and 129 recordings. Check the full-rate file digests against one another and the Gulf manifest (943 and 217 entries) and verify instrument IDs. Stop if a selected recording duplicates a file, crosses sides by UTC start date, or lacks a unique profile for a qualifying track. No reconstructed clocks or links across recorder rests.
2. For each eligible track smooth with a centred three-bin mean and zero edges. Interpolate at .30 to 2.20 ms after the first bottom echo, .05 ms steps inclusive. Centre and divide by Euclidean norm floored at 1e−12. Average these vectors equally within recording and renormalize. Reproduce [more.py](../rocky-islands/more.py) pair counts 471, 1,108, 279 and 6,398 and mean correlations .45, .39, .44 and .31 to two decimals for sharing both hydrophone and place, place only, hydrophone only, neither. Stop if they disagree. Average recordings equally within each deployment and renormalize. This last step and all profile comparisons follow the Gulf rule. No use of level, place, depth, sonar or instrument ID in the score.
3. Take the following pairs selected from coverage only. Use each place with two distinct hydrophones available, earliest deployment as query. Use latest on the other side except at Saipan where 07 shares 691 with the latest Kona and we step back to 06. Do not use Kona 31 in this split given the reported holes. One shared start date across Saipan 07 and Kauai 05 therefore also stays out. The [known faults](../../tools/known-faults.csv) include depth errors, a Saipan file with one repeated value and lower-frequency dropouts at Kauai and Pearl and Hermes A. Assert that the Saipan file is absent. Use no depth or coordinates.

| Place | Query → candidate | Hydrophones | Years |
|---|---|---|---|
| Kauai | kauai_a_01 → kauai_a_05 | 564 → 736 | 2010 → 2016–17 |
| Kona | hawaii_k_07 → hawaii_k_32 | 453 → 691 | 2009 → 2020 |
| Pearl and Hermes A | phr_a_01 → phr_a_05 | 487 → 591 | 2009–10 → 2011 |
| Pearl and Hermes B north | phr_b_08 → phr_b_10 | 716 → 678 | 2014–15 → 2016–17 |
| Pearl and Hermes B south | phr_b_11 → phr_b_16 | 695 → 993 | 2017–18 → 2024 |
| Saipan | saipan_a_03 → saipan_a_06 | 583 → 668 | 2012–13 → 2015–16 |

4. A hit requires the true correlation to exceed the best other by >1e−12. Ties fail. For an assignment using each candidate once, rank the sum for the true assignment by counting permutations reaching at least that sum minus 1e−12, including truth. Pass requires ≥5 of 6 first choices and ≤.05 of 720 assignments reaching truth. If any pair is missing, unresolved. Also give the best assignment's correct count range, all scores, reverse hits and the rank after removing each place from both sides. Treat ranks as finite comparisons subject to exchangeability, without assuming independent draws or identical deployments.
5. For each of the six queries, retain its true candidate and any three of the other five. Report the 60 four-choice outcomes without treating subsets as independent. Also repeat the main check after omitting the Kauai and Pearl and Hermes A pairs together because of dropouts and separately after restricting to first delay ≥6.5 ms. Keep only complete site pairs with profiles in that last check. To test whether one selected recording determines the result, drop each selected recording in turn when its deployment still has another and report the first-choice range. Count deployments with one recording.
6. Cross-check correlations via direct Pearson calculation and assignments by a separate search for the optimum. Test ties and four-choice counts by hand examples. Run `python3 -IB experiments/pacific-site-returns/check.py` with NumPy. A next test should use a new deployment held near the same mapped patch of seabed.

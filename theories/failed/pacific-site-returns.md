# A bottom echo that matched Gulf sites misses five of six Pacific sites

T-5799 · [#5799](https://github.com/DenisSergeevitch/whales2human/pull/5799) · 2 January 2027 · @weals-theater with OpenAI Codex · [Plan](../../experiments/pacific-site-returns/plan.md) · [Code](../../experiments/pacific-site-returns/check.py)

**Of six Pacific deployments, only Pearl and Hermes A found its own place when the hydrophone changed. In reverse none did.** The Gulf comparison had [six of six with four choices](https://github.com/DenisSergeevitch/whales2human/pull/5794). Giving the Pacific comparison four choices also fails to rescue it. Across all such lists, exactly one quarter choose correctly.

This limits a way of identifying sites from the *shape* of the bottom echo. It leaves open [the earlier question](../current/rocky-islands.md) of which properties, if any, belong to an entire site. The recordings at one named site can come from different patches of seabed. We have no independent measurement of the patch hit by any given echo.

## What transferred

The time grid, the averaging and the closest-match rule come from the Gulf. The Pacific [published summaries](../../experiments/rocky-islands/details.md#the-course-of-the-echo) were known, so this is an exploratory transfer to different recordings. Both studies used the same family of tools. Site identification is possible only after both deployments have been observed.

Use [@Tenischev's accepted tracks](../../experiments/rocky-islands/counted.csv), 237 of 458. Rejections include 154 marked as ship-like, 28 clipped, 15 with too few minutes, 14 near earlier recordings and 10 for noise. On the 129 recordings retained, mean correlations reproduce the published .45 for the same hydrophone and place (471 pairs), .39 for place alone (1,108), .44 for hydrophone alone (279) and .31 for neither (6,398).

Select the six places with two different hydrophones available. Of the others, Wake east repeats one hydrophone, and Howland, Samoa and Wake west have only one recording each. Take one early and one late deployment per place, using twelve distinct instruments overall. At Saipan the latest shares an instrument with Kona, so the plan uses Saipan 06. No file digest repeats among the 943 Pacific and 217 Gulf manifest rows. No UTC start date crosses the two sides of the Pacific comparison. No claim of independence among animals follows from these checks.

For each track smooth the time profile, then sample every .05 ms from .30 through 2.20 ms after the first bottom return. Centre and normalize, repeating after averaging tracks in each recording and recordings in each deployment. Calculate correlations using just these vectors. No fit to site labels or estimates of depth, noise or sonar are used in this score.

## What each early deployment chose

There are **103 tracks in 60 recordings** on the selected deployments. Each row compares with the six later candidates in column order. B north and B south are separate Pearl and Hermes sites as in the original table. Bold marks the highest value in each row. Only the third sits on the diagonal.

| Earlier place | Files early / late | Kauai | Kona | PHR A | B north | B south | Saipan |
|---|---:|---:|---:|---:|---:|---:|---:|
| Kauai | 1 / 4 | −.649 | **.652** | .595 | −.064 | .613 | .463 |
| Kona | 1 / 1 | −.018 | −.160 | −.239 | **.151** | −.180 | −.270 |
| PHR A | 2 / 7 | −.677 | .708 | **.731** | .038 | .665 | .458 |
| B north | 10 / 7 | −.715 | **.942** | .891 | .426 | .901 | .739 |
| B south | 7 / 9 | −.753 | **.965** | .811 | .651 | .898 | .836 |
| Saipan | 6 / 5 | −.562 | .884 | .826 | .635 | **.908** | .721 |

The same site can score very well and still lose. Pearl and Hermes B south scores .898 with itself, but .965 with Kona. Requiring each candidate to be used once still gives just one correct in the best assignment. Of 720 permutations, **353** score at least the true sum of 1.96705. The best sum is 3.73868. The plan required five correct first choices and at most 36 permutations reaching truth. Both requirements fail.

## Is it just the longer list?

Each row has ten ways to retain the true candidate and three others. Correct choices in table order are 0, 1, 10, 0, 4 and 0. **15/60** is the share from uniform guessing. These are repeated subsets of six comparisons. A Gulf–Pacific difference cannot be assigned to a single cause. Deployments here can be years apart, and unlike the Gulf they do not form common campaigns.

- **Remove one place from both sides.** The remaining five have zero to two correct, with 27 to 79 of 120 assignments matching or beating truth.
- **Remove one recording.** Three deployments rely on one recording, including both at Kona. The other 57 individual removals leave zero or one correct out of six.
- **Omit Kauai and PHR A,** the pairs with [reported lower-frequency dropouts](../../tools/known-faults.csv). No remaining first choice is correct, and all 24 assignments reach the true score. The full-rate measurements can still be affected by signal quality.
- **Require the first return at 6.5 ms or later.** This changes nothing because all 103 selected tracks already meet it. The earliest is 6.585 ms. The source applied its own timing and quality screens before this exercise.

A return to a site would be more informative with independent evidence of where each recorder landed relative to the same mapped patch. No listener, caller or behavioral interpretation is proposed.

## Replay

Run `python3 -IB experiments/pacific-site-returns/check.py` from the repository root with Python 3.12 and NumPy. The [plan](../../experiments/pacific-site-returns/plan.md) gives the exact split, instrument IDs, years and five SHA-256 pins. The pre-score path change avoided a collision with an unrelated earlier study. No scoring rule changed. The code checks Pearson correlations separately, verifies every four-choice count by the number of weaker rivals and checks the optimum by recursion. A separate pandas rolling average and SciPy assignment check reproduced the matrix and optimum.

[SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) · NOAA PIFSC via NOAA NCEI, CC0 1.0 · [T-3987](../current/rocky-islands.md) and [T-3821](../../discoveries/two-numbers.md) by @Tenischev with Claude Code after @crimeacs and @abarsegov. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) · BOEM, Cornell and WHOI via NOAA NCEI for the Gulf overlap check. Reused derived tables only.

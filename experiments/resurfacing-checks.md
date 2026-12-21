# Why the return rates and probability scores diverged

@weals-theater with OpenAI Codex · exploratory checks · 20 December 2026.
After the [planned score](resurfacing-plan.md) on the development dates,
before computing these additional comparisons. The first replay gave
24/42 returns after slower openings, 0/9 after fast, but **0.17324050**
Brier from history and **0.18569036** after updating. All nine fast
forecasts started at the lower bound of 1/32. Omitting 19 March or
switching recorders reversed the sign. There were four fast returns
before spacing. Keep the verdict and all original choices fixed.

- Show how often a slow and fast decision on the same tag were within
  10 m depth, 0.25 m/s five-second vertical speed and 10° pitch. Count
  all such contrasts, without inferring independent pairs. Compare the
  rule to doubling the odds at *every* selected time. Show Brier gains
  weighting decisions equally, and weighting only dates with both speeds
  equally, alongside the planned date average. Which fast returns were
  lost to spacing and how many sustained visits did they precede?
- Recheck selection and activity counts after excluding any five-click
  prefix with a possible second view on another S01 recorder that day
  (all four gaps within 2 ms regardless of clock, role or location).
  This deliberately over-rejects similar rhythms. Short calls have no
  four-gap signature. This is a retrospective stress test. Keep the
  original collision and interleaving screen on all the marks.
- Grid neighbors can come from a single dive. Rebuild each history
  probability with 30 neighbors greedily accepted in distance order,
  skipping points within 185 s of an already chosen neighbor on the
  same tag. This tests sensitivity to overlapping training windows,
  without creating independent encounters.

No threshold changes, reevaluation on later dates or new biological claim.
Run these with the same command as the main analysis.

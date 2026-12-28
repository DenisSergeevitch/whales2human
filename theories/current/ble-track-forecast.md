# Do two trajectories predict later arrivals better than one and its image?

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3305](https://github.com/DenisSergeevitch/whales2human/pull/3305) · #3249, #3297, #3300, #3301, #3303 and #3304

**Among 14 eligible shortlisted minutes at 280 m, unchanged directions and delays win 10, two trajectories win three and one source plus its image wins one.** Neither moving model clears the planned threshold.

We held the original track pairs fixed, fitted only the first 30 s and scored later bins. Three of 17 lacked coverage. At 280 m the equal-date scaled errors are 0.63133 constant, 0.82585 image and 0.89786 two. At 250 m they are 0.63133, 0.86568 and 0.97390. Constant wins after each date omission at both lengths. The new raw level-change test also favours zero change on average (2.030 dB versus 2.134 and 2.219 dB). It does not win every omission.

Only 11/14 image fits meet the physical checks at 280 m and 6/14 at 250 m. All 14 two-trajectory fits meet them at both spacings. At 89.037 m, 10 image and 8 two-trajectory fits hit the evaluation cap. Even in the noiseless image control the independent trajectories have lower test loss (0.265 versus 0.384). These short arcs cannot identify a body count by ranking model errors. A constant forecast winning also need not mean a stationary source.

Among the other 126 linked minutes, 97 have enough data. At 280 m the constant forecast wins 64, two trajectories 20 and the image 13. Equal-date losses are 0.62800, 0.99003 and 1.38978 respectively. Four of those 97 lack usable level comparisons. This is a related comparison, not a new population. On the shortlist the two movement models reverse order compared with this wider set. Neither beats the constant baseline on average.

Selection used the full minutes. This conditional check cannot distinguish one animal from two.

**Next.** Reserve new encounters with a time-calibrated, surveyed extra receiver and independent source IDs. Test the forecast before associating later clicks.

[Plan](../../experiments/ble-track-forecast/plan.md) · [How to repeat and credits](../../experiments/ble-track-forecast/README.md) · [Results](../../experiments/ble-track-forecast/result.txt). No discovery changed.

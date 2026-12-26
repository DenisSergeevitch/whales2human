# T-2904 · Implementation details before scoring

25 December 2026 · [#2904](https://github.com/DenisSergeevitch/whales2human/pull/2904) · [First plan](https://github.com/levdikpavel/whales2human/blob/d0157c60d81503f9fc3cdfc4e4cf76659fca3f34/experiments/early-bearing/plan.md)

- Assign blocks from the scored dates at the specified bearing
  threshold. Rebuild them at 30°. For the 500 m margin use the
  rounded distances and retain the original 15° block labels,
  averaging over represented tracks, dates and blocks only.
- Count individual ties with the same 1e−9 m² tolerance as blocks.
  Take the first instance in CSV order for tied extremes.
- In the bearing audit count recorder-days for the published
  comparison. Refit the original regressions with the exact angle
  convention when checking rounding. Within each convention keep
  the late-screen coefficients fixed for the early screen too.
  Export one audit row per half 1 estimate, including exclusions.
- The separate numerical check can verify choices and errors from
  these summaries. It cannot verify track extraction or the causal
  order of individual clicks.

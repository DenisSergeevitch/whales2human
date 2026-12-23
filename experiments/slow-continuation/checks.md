# T-2105 · Checks specified before scoring, 23 December 2026

[Plan](plan.md) · [draft](https://github.com/DenisSergeevitch/whales2human/pull/2105).
Three implementation details and two diagnostics, no change to the decision.

- Keep the exact decimal hundredths in the bout table. Positions inside
  a bin are measured at the receiver. For the longer-history check the
  extra three bins are B covariates only. The bout veto remains on the
  seven-bin span. For the early check shift k to k−7, apply the coverage
  rule there, and use the same absolute control limits (60 to T−60 s).
- Report the case mean for each variant. Apply the same bootstrap rule to
  its own contributing weeks, restarting the seed. Empty contrasts are
  unavailable. Show both file and onset counts. Count a control once per
  case in which it is used, never as an independent trial.
- To see whether replacing one window by an earlier window can itself
  produce a deficit, take each **matched** main case and pretend each
  of its earlier controls j in turn was the onset. Compare j to the mean
  of the same case's controls h ≤ j−7. Skip j without such an h. Average
  those placebo differences within case. For cases with a placebo report
  D on that subset, mean placebo, and their paired difference with the
  same week interval. This comparison still selects for repeated activity.
- Recheck acoustic extraction in a small, outcome-stratified sample only.
  For each main deployment and each observed continuation value, select
  the first matched case ordered by recording name, t, then numeric B
  bearing. Check each distinct original audio file against the byte
  count and SHA-256 in the pinned `sha256.csv`. No substitutions on
  failure. Use [lander.py](../adeon/lander.py) at the stated main base,
  entire four-channel file, default detector and coherent-arrival screen,
  float32 detections and `directions` at 11.8 dB with the pinned
  `array.json`, as in T-2038. Show the nearest arrival within 6° of
  A's listed bearing to t and the time residual. For B retain arrivals
  strictly within 6° of its centre and strictly over 15° from all bout
  bearings, compare the six scored binary bins to the fixed table and
  report any disagreement. These use rounded catalogue bearings.
  Check for full-scale samples (absolute amplitude ≥.999) in the 35 s
  span and show the effect of counting at most one B arrival per 0.25 s
  by greedy thinning from the first retained B arrival in the file
  (keep at separation ≥0.25 s from last kept). This probes echo sensitivity,
  without identifying direct paths. This purposive check cannot estimate
  accuracy or change the score. No sound or source rows redistributed.

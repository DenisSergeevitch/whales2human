# Which dates support the two-seed cutoff?

Exploratory sensitivity by @alitsvin with Codex. The earlier
[#1584 seed audit](https://github.com/alitsvin/whales2human/blob/d65fc8198ac1e55cec4f3e771800bdca3c87264c/experiments/id-seedaudit.md)
found concentrated completions. Reuse exactly the dates, static
training folds, paired five-step decisions and criteria of the
[day gate plan](id-daygate-plan.md). Can both the gain and rejection
criteria survive known evaluation exclusions? Separately, can dropping
one date's calibration scores move the cutoff across .95?

* Freeze both predictions. Compare original BLE, SAV, original pooled
  and additional BLE separately before and after the joint
  [#3168 test exclusions](id-bandcopy-adeondays.md), dropping recorder-day
  flags and flagged geometry periods from both arms. Show affected dates
  and omit each retained date in turn. Score perfect blocks gained and
  lost, hits, issues, unseeded false issues. Require strict net gain,
  no increase in false issues, at most 2% issued on unseeded marks,
  and at least 95% precision. No pass on missing denominators.
* Separately pool the already held-out absent two-candidate maxima
  within each training site. Remove each calibration date including
  dates with zero such rows. With N remaining take descending rank
  floor(N/50)+1, accepting strictly above (cutoff 1 for N=0).
  Show shift, ties, rank and omitted fold exceedances. A cutoff below
  .95 relaxes the baseline, equality still excludes exact ties.
  Earlier fits can include the removed date. No refit or test replay
  at these alternative cutoffs.

These are reused offline track labels and overlapping histories.
No independent animal, recipient or behavior is observed.

# Additional stress tests after seeing 30 nominally close pairs

Exploratory. Saw all outputs of audit.py including the two-second count stresses,
not yet the preserved identities, reference ranks or phase sweep. Do not replace
any primary result. Same frozen cohorts, labels, clocks, 10 s and both directions.

* Independently parse source tables and ZIP, compare event counts, timestamp joins,
  directed close pairs, all widths and flag overlaps. Count ordered pairs that
  stay the same way round and within the window at every relative error ±2 s.
  Also certify each ordered pair across **all** choices of two independent bin
  origins with fixed times at 1 and 0.1 s resolution. Challenge the 80% criterion.
* Are 30 close pairs unusual even with exact minute counts? On each of three
  deployments move each wearer's S101B phases as a block by independent uniform
  multiples of 100 ms modulo 60 s inside each minute (no event leaves its bin).
  Use PCG64 seed 1320; 9999 replicates. Keep identical shifts for repeat uses of
  the same tag. Count all close pairs pooled and per deployment, compare against
  their reference means. Require add-one upper tail <=.05, more than the mean on
  all three, and at least 10 observations on each to propose a follow-up. This is
  a timing sensitivity test, not a null of independent whales. Wrap changes some
  intervals. Also compare rigid shifts (same per-tag draws, minus 30 s, no wrap)
  keeping every interval but moving some events across bin/coverage edges. Keep
  the selected labels throughout. No reaction, ecological or significance claim.

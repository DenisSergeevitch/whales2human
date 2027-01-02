# Does the pace decision depend on how unrelated shifts are paired?

2 January 2027 · T-3198 · @weals-theater with OpenAI Codex

[@sergey-nechaev and @lemonleks](../../theories/failed/coda-answer.md)
got a 3.1 log-point slowing in 69 bouts at Blake Escarpment. Their
1,000-row rank for pace was 16. The four-question Holm adjustment
made that .064. The original decision stands. **Hold every shift,
recording, case and outcome fixed. Can a permutation of the shift
labels within just one encounter put the pace result on the other
side of .05 after Holm?** Check both the mathematical possibility and
frequency under random relabelling. This changes the Monte Carlo
pairing across encounters. It does not drop a date, change listeners,
recalibrate the detector, or test a new biological response.

Exploratory. I have read the original method, correction and scores,
shift table schema and encounter dates. No new or reserved sound,
training, progress claim or interpretation of an absent listener
response. [Listener guide](../../theories/current/listener-summary.md).
Use [encounters.csv.gz](../coda-answer/scored/encounters.csv.gz)
at 7c3fa798c083ac31a72abbe86505265e0ee5d7d3, SHA-256
`c27150c13db35ee8e17ea0756c1d3fc6e951b5781acfe2704a0e8caba6d2f863`.
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences via NOAA NCEI,
T-2986 and supplementary click tables by @lemonleks using @abarsegov's
detector. Aggregate reuse only. Direction, local track and hum cautions
in [known faults](../../tools/known-faults.md) remain. No sensor join,
identity or animal-level claim.

## Fixed arithmetic

- Use all 68,250 rows. Sum and cases for silent, pace, head and course
  by encounter and shift ID. IDs 1–999 shift all coda-like rows
  together around each recording by its own independently drawn amount.
  ID 0 is the actual timing. Missing cells mean zero cases and sum zero.
  Keep recordings within two dates transitively together as assigned in
  [#3198](../coda-answer/plan.md). Treat the 21 present encounter
  labels from 20180625 through 20200706 as indivisible. Retain every
  endpoint including those with no unshifted cases in some encounters.
- Parent pace is the bout average across eligible hunting directions of
  log median click interval 1–16 s after the last click minus log median
  in the 15 s before the first. The other tests concern gaps of at
  least 4 s, change in loudness and turns over one minute. We use
  reported sums only. The caller and apparent listener are directions
  at a recorder. No validated arrival, response onset or source identity.
  Shared activity can move both. See the [original score](../coda-answer/scored/encounters.txt).
- Copy [judge and Holm](../coda-answer/answer.py). For each outcome and
  encounter take total sum over total cases across all 1,000 IDs, zero
  if empty. From each cell sum subtract that mean times its case count.
  For each ID sum the residuals over encounters and divide by summed
  cases floored at one. Count absolute scores ≥ absolute score of ID 0
  minus 1e−12, including ID 0. Divide by 1,000. Sort these fractions
  ascending, break ties by the above outcome order, multiply by 4,3,2,1
  respectively, take running maxima capped at one. Reproduce all four
  fractional ranks (.523, .016, .234, .148) and adjusted values
  (.523, .064, .468, .444) or stop. Use unrounded values.
- Within an encounter permute 1–999 as a block across all four outcomes
  and both sums and counts. ID 0 stays fixed. Centring never changes.
  With one encounter free in turn, form a 999 by 999 binary matrix for
  pace. Entry i,j is one if row i of all remaining encounters combined
  with row j of this one reaches that same absolute threshold. Maximize
  ones by maximum bipartite matching on ones and minimize by matching
  zeros. Complete unmatched rows and columns in ascending order.
  Use SciPy CSR maximum_bipartite_matching, rows in ascending order,
  perm_type='column'. Validate the extremal counts by a separate
  assignment algorithm and report the adjusted pace score actually
  attained by each constructed permutation. No claim of exact Holm
  extrema when the ordering of the four tests can change.
- Separately relabel every encounter independently and uniformly,
  5,000 trials. Use NumPy 2.3.5 default_rng(319858) with permutation(999)
  once per encounter in chronological order within trial. Keep the same
  draws for all endpoints. Give the 2.5, 50 and 97.5 percentiles
  (inverse empirical CDF), range, mean and frequency of adjusted
  pace ≤.05. Give a 95% Wilson interval (z=1.96) for the simulation
  fraction only. Repeat the count at each single encounter omission
  using the same permutations for retained groups. Keep and flag any
  row with no cases. If observed pace is unsupported abstain on that
  panel.
- A witness at ≤.05 with one block free refutes a pairing-invariant
  decision. With none, use the exact raw lower bound to rule it out
  only if even unadjusted pace exceeds .05 for every permutation.
  Otherwise unresolved. Distinguish rare constructed pairings from
  random variation. The observed behavioral effect is not
  re-estimated. The simulation is conditional on this finite set of
  draws. Run `python3 -I experiments/pace-shifts/analysis.py` with
  Python 3.12, NumPy and SciPy. A fresh test needs independent recordings,
  verified sources and a Monte Carlo precision rule fixed in advance.

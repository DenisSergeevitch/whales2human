# Do shorter windows change the apparent contrast?

The original matching loses 26.66% of pairs at 1 h without setup
and retains 2.91 of 3 unequal waits on average. Rematching recovers
13.88 pairs and produces 3.85 unequal differences, more than full
recordings. I know the previously reported waits, that the long
123/479 tie frees peer 479, and that 404/479 can replace 404/415.
Two checks were motivated by these observations, before the full
conditional gain calculation.

* For each existing design, evaluate the actual signed wait difference
  with equal date weights for contributing dates conditional on ≥10
  pairs and ≥3 dates. Report the full panel separately. Retain all
  phase cells including failures. Compare phase-weighted mean, range
  and the chance of exceeding 100 ms jointly with support. Use the
  original list restricted to observable rows, and greedy rematching.
  Do not optimize by the wait. Give the retention of individual edges
  under greedy rematching, including the 061b example. Preserve
  the original two-second caps. These are retrospective selection
  checks with known outcomes. A large contrast would still fail
  the date sign test in #998.
* For a denominator sanity check, I have seen the approximate gross
  pressure-clock lower bound 58 h on the seven initial dates,
  88 h with late dates, using existing S94 and #2 coverage tables.
  Reproduce and audit those bounds and assumptions separately.
  Check why continuous annotation cannot be inferred. Compare the
  implied ceiling for *archived* counts per gross sensor hour with
  the conservative main #998 assumption. Show how little of this
  time would have to be covered to allow that rate on usable hours.
  This cannot be treated as an acoustic yield estimate. No private
  audio, new playback, date search or field collection.

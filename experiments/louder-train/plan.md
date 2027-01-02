# Can one threshold per host explain the response to a louder train?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory calibration check.** In [@codeproger's #3944](https://github.com/DenisSergeevitch/whales2human/pull/3944)
and [@a-sido's #4510](https://github.com/DenisSergeevitch/whales2human/pull/4510),
a detector searches for a faint train in the minute before a loud
beginning. Its calibration uses the **same background, direction,
pace and donor** at three intensities, plus a run with no addition.
Can we interpret the binary findings as a background hit or a donor
crossing a fixed host-specific threshold? This is an additional
assumption one might make when using a planted event to calibrate the
search in [#4506](https://github.com/DenisSergeevitch/whales2human/pull/4506).
It is not an assumption we attribute to the original authors.

I know their summaries, calibration decisions, search method and
parameters. In particular Virginia Canyons had 21 of 150 findings
without a plant and 136 of 150 at the middle level. I saw its report
of long trains among those 21, the list of unplanted findings, file
headers and hashes. I have not examined matched responses across
levels. The Virginia decision remains unscored regardless of the
results here. This checks measurement only, with no test of a
listener's reaction, identity, signal meaning or true onset rate.

## Two previously scored panels

Use the published odd and even week `planted.csv.gz` tables for
[Blake Escarpment](https://github.com/DenisSergeevitch/whales2human/tree/85e8991671f485d55ec349631cdd2e610ecd46b5/experiments/turn-to-starter/results)
and [Virginia Canyons](https://github.com/a-sido/whales2human/tree/57a132bc9d010470220642c5a9dc0af6f786581e/experiments/second-recorder/results).
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
from University of New Hampshire, JASCO Applied Sciences and NOAA NCEI
via [@lemonleks's #2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)
and both teams above. No new audio, external release of input rows or
assumption of a licence to redistribute them. Report hashes and check
source totals. Use each panel separately, both halves combined, plus
halves separately. They are reused development evidence. Hosts can
share dates or donors. No population test on independent clicks.

## Locked comparison

* Key by half and host. Require one recording and donor and all
  four levels per key, no duplicated host recording. Use the source
  rule on the rounded columns. A finding needs score ≥3.6 and
  direction error ≤5°. Order outcomes as no addition, 2.8, 5.8, 8.8 dB
  in the source units. Count all patterns. Report the number of host
  dates and donor recordings and the effect of deleting one date at a
  time wherever it appears as host or donor.
* Compare **paired gains and losses** at each adjacent step and from
  no addition to 5.8 dB. Report recovery among host negatives and loss
  among host positives. Record whether a 1→0 change falls below
  score, misses direction, or both. Flag missing measurements.
* **Primary prediction.** Each site has at least one reversal between
  strictly positive levels, including at least one on a host negative
  without insertion. Failure at either site rejects this prediction.
  Thus pre-existing detections alone would be insufficient to explain
  nonmonotonicity. One deterministic counterexample suffices on a
  panel. Report repeatability by half and deletions. Distinguish
  reversals among positive levels from losses of a background finding.
  Repeat with stricter margins on a reversal, an earlier score ≥3.7
  and error ≤4.9° followed by a score ≤3.5 or error ≥5.1°.
* **What a threshold model could say.** Hold the no-addition response
  fixed. For each host let an unknown donor threshold be reached at
  one of the three levels or never. The model reports a finding if
  the unplanted run succeeds or this threshold has been reached. Allow
  a budget of discrepant binary outcomes across the three planted
  runs. Find the least budget that fits, and sharp bounds on how many
  donor thresholds are reached at 5.8 dB at this budget, at one extra
  error and with one extra error per ten hosts (rounded up). How much
  discrepancy suffices to allow a donor share below 80%? At or above
  80%? Compare with the observed share of findings and the fraction
  of newly positive hosts. Verify optima by another implementation.
  The 80% is a reference size from the original calibration rule.
  A latent threshold share answers a different question. It cannot
  substitute for the authors' gate.

## What this can detect

For 150 hosts, 15 findings with no plant and 120 at 5.8 dB allow
zero through 15 lost findings by these marginals alone. Paired
responses settle the count, down to a single loss. A reversal can
reflect a different winning sequence of peaks, changed direction
or noise in the same recording. Retaining a finding does not show
that the original train was retained. Neither the unplanted runs
nor the planted runs supply an adjudicated roster of all trains.

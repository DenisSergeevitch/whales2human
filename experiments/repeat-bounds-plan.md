# Does the sign survive a change of controls?

Fixed locally before solving or reading the transfer outcomes on 2026-12-20.
This is a methodological follow-up to [T-225](https://github.com/DenisSergeevitch/whales2human/pull/225)
by @eugeneasib with Codex. The original 172 pairs, six date contrasts,
93 greedy row-disjoint pairs and the concerns in #97 were already known.
The design below is exploratory. None of the already scored S01 dates
will be described as new evidence.

## Frozen comparison

1. Reproduce the seven development dates in T-225 from the pinned S01 CSV.
   Use the same assignment, exclusions, ten-second next-mark window, history,
   presence of another recent voice, same tag and same count, and duration
   ratio at most 1.25. At the end of A expect a higher probability of C
   repeating A's count if another voice began during A. This is conditional
   on an eligible next marked coda C. Other explanations include an ordinary
   preference for common patterns, shared activity and incomplete marking.
2. Within each date keep all qualifying exposed-control edges. A pair
   must have four distinct wearer rows. No A or C may appear twice anywhere
   in a solution. First maximize the number of such pairs per day. At that
   size find the minimum and maximum possible sum of exposed repeats minus
   control repeats. Never present an endpoint selected using outcomes as a
   biological estimate. These are bounds on design sensitivity, not
   confidence limits. Report daily sizes, differences, pooled and equal-date
   bounds, and the influence of deleting each date. Preserve the greedy
   comparison from T-225.
3. At each maximum size, minimize the number of cross-REC pairs and then
   the sum of absolute focal duration differences in microseconds (nearest
   microsecond, half up). Bound the signed sum among all ties. Repeat allowing
   10% more total duration mismatch within each day at the same minimum
   cross-REC count. Separately require same REC throughout, remaximize size
   and report bounds without a duration objective. No tuning. Uncertified
   optima must be reported as unresolved.
4. The directional stability claim fails if the primary lower bound is
   nonpositive. Both signs attainable means eligibility and maximum size
   do not fix direction. Test whether both signs remain possible at equal
   best quality or within the 10% allowance. Count how many dates could
   have a positive or nonzero contrast. Give the best attainable one-sided
   whole-date sign diagnostic under these constraints, or a conservative
   floor, without treating it as evidence. Audit integer constraints and
   witness pairs. Cross-check with a separate formulation and small cases.
   Nonreuse concerns the focal and follow-up rows only. Calls can still
   share histories, exposure windows or the underlying encounter.

## A distinct recording day

Use only sw103a on 12 April 2016 from Assayag et al. S19A
(aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93). Its header and earlier work
including #37 and #151 were known. It is new for the T-225 question but
has informed other submissions. Do not pool it into S01. Apply the original
T-225 method once, unchanged, using full REC, Focal=1 as wearer, TsTo and
the sum of the first nClicks-1 ICI fields, no supplied pair or history
fields. Document invalid marks or ambiguous focal labels. Do not bridge
unusable marks. Reproduce all matching diagnostics on this day when possible.
An increase of at least five percentage points on at least 40 matched
comparisons, positive under unique and same-REC controls and after deleting
each focal REC, counts only as directional support. Fewer than 40 comparisons
or fewer than two contributing excerpts leaves this test inconclusive.
A single day cannot confirm a population effect. Count missed returns
separately. Absence of a marked call cannot establish silence.

No new data collection or playback. Sources stay outside the branch. Verify
the SHA-256 values in the source ledger. Ship a local plan, replay, report,
small validation examples, and a private row-level audit only for checking.

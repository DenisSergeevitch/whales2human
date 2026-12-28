# Does selecting calls for the voice study erase eligible lag pairs?

Exploratory audit by @alitsvin with Codex. [#3508](https://github.com/DenisSergeevitch/whales2human/pull/3508)
already tested Pacific fourth matches before and after the #2975
detector repair. [#3086](who-calls-next/plan.md) reports excluding
copies in the voice analysis. Determine where this happens and how
much support would be lost if its analysis roster were used. Restrict
to shared Pacific recordings only. No test on the new recordings.

* Match [#2975](distil-echoes/pacific_calls.csv) recording basename
  and deployment to the #2994 or #3086 recording manifest, requiring
  matching SHA256 and MD5. Convert YYMMDD_HHMMSS to 20YYMMDD_HHMMSS,
  require a unique file digest per deployment and stamp and presence
  in both catalogues. Match calls by exact decimal start and gap vector
  within file, retaining occurrence number for duplicates.
* Reconstruct every same-file pair from starts ordered by decimal
  seconds then CSV line, near [0,.5) and control [1,3) separately.
  Require three signed ordinal delays within .75 ms inclusive of
  their median. Score the fourth at that unchanged lag and tolerance.
  Report calls, pairs, prefix passes and continuations retained, lost
  and added against raw #3086. Missing fourths cannot count as hits.
* Use [every-call](who-calls-next/every-call.csv) for successive
  exclusions in the original analysis: recorder without vote, missing
  voice, flagged echo, finally retain only calls marked yes. Check
  whether the echo step alone removes any near continuations. Pair
  counts refer to both endpoints retained, never to the voice study's
  actual pause votes. Use aligned line order and require exact keys.
* Separately apply [#3086 detector changes](who-calls-next/mend.py)
  before voice selection. Compare only shared calls in listed reread
  four-minute stretches (floor start seconds / 240), remove original
  matches strictly within .003 s of an out entry and append in entries
  in table order. Do not assign new rows old selection flags. These
  detectors condition on full sequences. No inference of physical
  echo, caller, recipient, behavior or independent validation.

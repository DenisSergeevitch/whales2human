# Does pulse variability distinguish returning whales of similar pulse spacing?

@weals-theater with OpenAI Codex · exploratory · 2026-12-21 · before scoring

[Voice marker](../theories/current/voice-marker.md) found repeatable
medians. We have seen its deployment comparisons, the coverage, rough
separations and published misses. #166 tests a single remote prefix,
#182 and #215 add spectra, #486 and #592 use click timing. Test a new
distinction instead. **Once ten marked series are available, does
variation inside and across the series separate names that a median
alone confuses?** The strongest rival is that spread reflects recording
conditions, annotation or individual coda types. These are proxy labels
of tag wearers. No audio-based identity, recipient or behavior claim.

## Protocol

1. [S19A](../SOURCES.md#s19a-retagged-deployment), all dates. Within
   each deployment take the first ten focal starts by TsTo (tie CSV
   line) with a named ID other than 0 or 9999 and ≥3 usable internal
   pulse intervals among the first nClicks, at most 40. Keep positive
   finite values except 65535. Enforce the 30 s release guard in
   dive.py. Abstain under ten series. Use the earliest qualifying date
   per name as an enrollment. For every later deployment of that name
   search **all** enrollments on strictly earlier dates. No fitting.
   Do not reuse a name's second visit to improve the library.
2. For each coda take its median IPI and the median absolute deviation
   from that median, in ms. A ten-coda passport has three numbers:
   median of the medians, median absolute deviation of the medians,
   median within-coda deviation. Match by minimum sum of the three
   absolute differences. Compare with location alone, and the two
   spread terms alone. Tied first counts as failure. Require ≥4 return
   queries from ≥3 names, else inconclusive. Require at least half
   correct and a strict gain over location both overall and omitting
   each name in turn to favor the richer signature. Score by visit,
   report ranks, errors and equal-name accuracy. Show same-unit
   competitors and all competing medians within 0.10 ms of the true
   reference. No claim of a calibrated threshold.
3. Unknown challenge: hold back the true name at each return and
   separately score first visits against all prior names. Record false
   acceptance at a common 0.05 ms distance cutoff for both rules.
   For each query with alternatives, ask whether **any** threshold
   can accept the correct match yet reject every other name if the
   same target arrives unregistered. Intersect those intervals across
   returns. Quantify best achievable correct accepts at zero false
   accepts over the full unknown challenge. This is a hindsight bound.
4. Stress checks: require no other focal mark on another tag on the
   date with equal count and all click gaps within 2 ms. Repeat with
   exactly five clicks. Also use last ten instead of first ten.
   Compare on common returns and report any lost support. If the
   S06 sensors can be checksum verified, record a separate context
   audit before measuring shifts with depth and angle. Never infer
   distance or orientation from the tag ID. Check selections, distances
   and ranks independently against the source. Earlier observations
   preclude biological validation.

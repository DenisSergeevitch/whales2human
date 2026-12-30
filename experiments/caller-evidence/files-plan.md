# Checking the four long cuts and the month of the paired recordings

29 December 2026 · T-2648 · [original plan](plan.md)

After the catalogue recount and paper read, before opening any
audio, four cuts reach 11.75 s and both same-click sets are from
May 2016. The catalogue fields below and the cross-tabulation of
length and other whales heard are **post hoc**. These checks
cannot promote a candidate to a verified source.

- Use both conversions. Reuse [#1575's note checks](../independent-recording-leads/check.py)
  (lowercase, literal "lone clicker - tagged whale" and "two other
  whales heard"). Count cuts with the latter separately above or
  at the length limit and below. Count distinct nonempty position
  cues and their intersection across groups. Inspect whether a vocal
  animal list or non-null position time would allow a join.
- Check each long cut against the matching record number with
  suffix .flac in the [S63W mirror](https://archive.org/details/wmmsdb).
  Verify file digests against the item inventory before reading
  STREAMINFO. Count channels, samples divided by stated rate, and
  distinct nonzero PCM digests. Apply the same 11.75 s screen.
  A header is a duration check, never a calibration, an independent
  sighting or a count of clickers. Mark unavailable or mismatched
  files unresolved. No listening or re-attribution.
- For the May join use only the [S06 v2 sensor inventory](../behaviour-labels/inputs.sha256)
  and [#4614 date split](https://github.com/ivanbaluta/whales2human/blob/ee886a90152c276de3c77bc544602eb643487322/experiments/rhythm-transfer/plan.md).
  Read the two-digit year and day of year from every swYY_DDD
  sensor name. Retain 2016 days 122 through 152 inclusive. Check
  for corresponding deployments in the [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  tag column only, substituting sw16_134ad for Dominica sw16_134a.
  Do not infer any click counts or join animal numbers from these
  matches. No new exposure to movement or response outcomes.

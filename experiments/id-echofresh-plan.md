# Which #3086 annotations have distinct recordings for the fourth-click test?

Exploratory audit after [#3508](https://github.com/DenisSergeevitch/whales2human/pull/3508).
The original Pacific screen found 15 continuations in 16 passing
prefixes and no deployment-day with a passing control alongside.
[#3086](who-calls-next/plan.md) evaluated pauses and voices. It says
the Gulf was previously used, while its Pacific inventory mixes
earlier annotations, rescans and new searches. Distinct filenames or
revised detections alone cannot validate a new sample. No new audio.

## Freeze before counting

Use every original row of #3086 calls.csv and gulf.csv. Do not select
by voice, encounter, level, echo labels, full-call length or #3086 votes.
Compare deployment, file UTC stem, decimal start and numeric gaps with
[#2975](distil-echoes/pacific_calls.csv) and [#2871](gulf-fast-start/plan.md)
(calls, whole and practice-calls). Separate exact reuse, changed gaps
at a matched start and other starts in old files. Count repeated keys.
Audit the #3086 Pacific mended changes separately without adding rows.

Normalize paths to deployment and YYYYMMDD_HHMMSS. Use the complete
#2975 and #2871 recording manifests for the exclusion list, including
the Gulf hours. Link candidates only to unambiguous per-recording
checksums in #3086 or #2994 (including Samoa), with matching size,
MD5 and SHA-256 wherever both list them. Exclude old keys, old SHA-256
or MD5 aliases, missing or conflicting hashes, and duplicate-content
keys. No Gulf promotion by filename or a whole-bucket checksum.
Exclude whole files sharing a file or call UTC day with the earlier
catalogues in that ocean. Require all file starts to agree with the
published clock minus nominal origin within 2 ms (rounded clock and
start), and unique starts per file. This conservative clock check
limits hidden recorder rests without verifying every sample. Reuse
of #2994 material remains possible and must be identified.

Only on remaining files reuse the [unchanged #3508 rule](https://github.com/alitsvin/whales2human/blob/65693782af514c9322f19ef07f5f69fc082d7789/experiments/id-echotail-plan.md).
In file order by start then line, test pairs 0 to under 0.5 s apart
versus 1 to under 3 s. Require the first three ordinal delays within
0.75 ms inclusive of their median, then test only position four at
the same lag and tolerance. No alignment search. Count short records
as unavailable. Report continuation and coverage, matched by deployment
and day and omitting each day and deployment. Require majority near
continuation surviving omissions and a higher matched conditional rate.
Missing shared support means unresolved. The detection pipeline and
nonrandom availability of hashes preclude independent validation of
a physical echo or caller. Publish aggregate counts only.

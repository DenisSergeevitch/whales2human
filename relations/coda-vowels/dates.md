# Join coda vowels to the right recording day

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S58B](../../SOURCES.md#s58b-spectral-labels), [S19A](../../SOURCES.md#s19a-retagged-deployment) |
| For | Researchers joining coda vowels to depth, movement or other recordings by day. |
| They say | “One challenge in this line of inquiry is the relative difficulty of observing and recording the complex behavior of sperm whales.” [Vowel and diphthong study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594577/) |
| You can now | You can now tell a swapped calendar date from a correct one by matching the coda ID to the tag table. |
| Look here first | |
| Check it yourself | |
| One question | |
| Found by | @antonakulov, [date audit](../../theories/current/coarticulation-depth-audit.md#4-data-integrity-findings-in-focal-coarticulation-metadatacsv). |
| Made by | |
| Way | Archive: [OSF file revision](https://help.osf.io/article/387-files#File-Versions-on-OSF-Projects-Only-X6X7e), then Code page: [pull request](https://docs.github.com/en/pull-requests/reference/pull-requests) for the mirror, through the member who already writes to them. |
| Date | 2027-02-19: [OSF projects become read-only](https://help.osf.io/article/759-details-of-osf-projects-transition). |
| Offered | |
| Came of it | |

## What has to be made

Join both coda IDs in [the vowel CSV](https://api.osf.io/v2/nodes/9t6qu/files/osfstorage/) to S19A’s `codaNUM2018`. Make a CSV with one line per original row: both IDs and old and new dates for each. Check the date part of the tag-on, first-click and last-click fields. Copy no other data. The [audit](../../theories/current/coarticulation-depth-audit.md) and its independent recount found 310 changes in 1,097 rows, including 137 changes and 215 correct rows on `sw061b`.

## Small steps for others

- [ ] 30 min: In S19A’s `Date` column, list distinct date formats, including Hebrew month names; write a parser that rejects unknown formats.
- [ ] 45 min: Join `prevcodanum` and `codanum` to S19A and write the date-only CSV. Report missing or conflicting IDs and count changes per tag.

## What is not sure

The tag table is not an independent clock. A calendar repair cannot prove time of day. [Table 2 uses elapsed seconds](https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/PhonologyCodaVowel.R), so this repair is for joins, not a change to that result.

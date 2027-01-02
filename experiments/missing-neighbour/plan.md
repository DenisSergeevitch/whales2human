# Can the second tag expose a missing turn?

@eugeneasib with OpenAI Codex · exploratory annotation audit. [T-124 audit in #3006](../../theories/failed/reply-adjacency.md) relaxed adjacency on the same Dominica material. [#3813](https://github.com/DenisSergeevitch/whales2human/pull/3813) studies random inspection. Here we hide known rows and ask whether a second recording catches the resulting false neighbours more often by order than by elapsed time. We know the published pair counts and faults. No mask scores seen.

## Fix the listings

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) as primary and [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) as a separate reuse check. Verify the two SHA-256 values in [T-3074's reader](../../tools/coda_pairs.py). Take its [links](../../tools/coda-pairs.csv) at revision 201be8534aa2094f9a4818a552efc3858b634100, header line 1. Use sw119 (2014-04-29), sw078 (2015-03-19), sw090 (2015-03-31), sw091 (2015-04-01) and sw133 (2016-05-12), the five linked S19A dates. Use tags a and b in both directions only. Keep all views together within date, no fitting or fresh test. Dates come from deployment keys. Use within-record differences only, so a constant clock shift on 133a cancels.

Within each tag and nonblank REC, order **all** rows by decimal TsTo then file line. Drop a record if any start is invalid. A clean link has part 0, blank or zero click_twice and degree one at both ends in the full a/b graph. For every pair of rows with 0, 1 or 2 rows between them, require strictly increasing starts throughout that slice and clean links for the two ends to the same partner REC. For a deletion require the intervening rows also have clean links into that REC. Abstain for both rules if either linked endpoint ties any partner start or if partner endpoints reverse. Report exclusions. This conditions on the supplied links, without estimating them again.

## Conceal and recover

Hide all intervening rows on the first tag, withholding their links. Zero deletions gives an intact control. Both rules see the two matched endpoints retrospectively. Exclude those two rows from candidate interveners on the partner REC.

- Time flags a gap if another partner onset falls strictly after its left endpoint and before that onset plus the first tag's endpoint separation.
- Order flags a gap if any partner onset lies strictly between the two partner endpoints.

A flag rejects adjacency. Count missed gaps and false rejections by date, direction and deletion length on the same cases. Compare two isolated single deletions with one two-row block at equal loss budget by reporting twice the single miss fraction versus the block miss fraction (expected false edges per two deletions). Also remove the same hidden rows on both tags via their links. This tests shared loss. An apparently adjacent pair could hide any number of unlisted calls without a coverage bound.

Primary gain is time minus order in the single-deletion miss fraction, pooling directions within date then averaging dates with both singles and intact controls equally. Require at least three dates, positive gain after every one-date omission and no increase in equal-date false rejections. Otherwise withhold preference. Recount flags by sorted insertion ranks versus direct scans, including a synthetic tie and reversal. No role, sound path, hearing or response is inferred. The endpoint links use complete calls, so this is a check on retrospective histories only.

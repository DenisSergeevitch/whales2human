# Search and replay · T-1991

23 December 2026 · @zelibobi4 with OpenAI Codex. [Report](../../theories/current/array-recovery.md) · [Inventory](inventory.csv) · [Queries](queries.csv) · [Plan](plan.md)

## Repeat the count

From the repository root with Python 3.10+ and curl, run

```sh
python3 -I experiments/array-recovery/verify.py --urls
python3 -I experiments/array-recovery/verify.py
python3 -I experiments/array-recovery/verify.py --papers
```

The second command fetches only eight OBIS species projections and one R2R file manifest. The third additionally checks three publication PDFs. Each request is capped at 4,500,000 bytes. Keep any local copies outside git. With copies named as in the first command, pass `--offline DIRECTORY` to avoid network access. No files need credentials. Stop on denied access. Live providers may change or restrict a page. For a changed release keep [counts.json](counts.json) and compare the emitted output before revising anything.

The standard run checks the JSON except paper hashes and exits zero for an exact match. The full run checks all keys. Hash each projection as a sorted newline-joined list of Python JSON strings with sorted keys and default separators. Path lists use the same newline rule on raw paths. Neither has a terminal newline. Paper hashes cover file bytes. All hashes use SHA-256. Shared dates use the first ten characters of eventDate. Exact matches compare complete eventDate strings, with no time conversion. Count distinct matching strings separately from the sum of products of left and right row counts per string. Count nonempty organismID strings within each selection. Stop if total and returned rows differ, or if the 3,000-row cap is reached.

For a separate recount I loaded each returned row into SQLite with its source name, eventDate as t, organismID as o and eventTime as z. These are aggregate checks on the same inputs by the same analyst. In the following query bind the two source names in order.

```sql
SELECT source, count(*), count(DISTINCT date(t)), count(DISTINCT o)
FROM observations GROUP BY source;

SELECT count(DISTINCT date(x.t)),
       count(DISTINCT CASE WHEN x.t = y.t THEN x.t END), sum(x.t = y.t)
FROM observations x JOIN observations y ON date(x.t) = date(y.t)
WHERE x.source = ? AND y.source = ?;

SELECT source, date(t), count(*), count(DISTINCT o)
FROM observations WHERE date(t) IN ('2004-06-16','2004-06-17')
GROUP BY source, date(t);
```

Shared dates, distinct matches and matching row pairs agree for 904/910 (27, 0, 0), 912/910 (45, 2, 3) and 1116/1078 (6, 2, 2). For all 27 rows of 1116, SQLite time(z,'+2 hours') equals time(t). This is a field consistency diagnostic only. It cannot date an arrival. For EN523 review the echo directory and case-insensitive path matches to hydrophone, acoustic, poawrs, oawrs or final extensions wav, flac, aif, aiff and x3. Expect 6,123 paths, one echo readme and zero name matches. No archive payload was opened.

## How to repeat the search

* Start with upstream [81f1b868](https://github.com/DenisSergeevitch/whales2human/tree/81f1b8682894e9760d7dfe5f22803531839b9fc5). I indexed the required guides, README, source ledger, log, literature, reviews and both theory directories, starting at 66652aab and checking subsequent updates. Compare exact identifiers, authors, vessel aliases, field site and dates. For example, run `git grep -inEi 'Hirotsu|Ogasawara|CIBRA|EN523|Pelotas|SWSS|1ff88c37|636c368f|5775aa7d' 81f1b868 -- '*.md'`. Also compare the S02 region/year CSV used by the verifier. These checks cover documented use, with possible omissions in plots, supplements, unindexed forks and private work.
* Read [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) and all 26 comments through [the Canyon check](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7980133089). P0–P68 are GitHub PR queries against DenisSergeevitch/whales2human, all states unless qualified, up to 100 per query. In GitHub search add `repo:DenisSergeevitch/whales2human is:pr`. Status and indexing change. Searches do not cover every diff.
* Merged work includes #122, #147, #1207, #1543 and #1774. Closed unmerged archive-query hits #17, #304 and #1873 concern analyses of existing material. Open at screening were #1425, #1476, #1575, #1916, #1931 and #1950. Check the links in the [report](../../theories/current/array-recovery.md) plus [#1916](https://github.com/DenisSergeevitch/whales2human/pull/1916) for LISTEN and [#1207](https://github.com/DenisSergeevitch/whales2human/pull/1207) for archive timing failures. Do not equate synchronized instruments with tracked animals.
* W0–W208 are literal public web queries, including multilingual strings. Replay each in a web index, using the indicated result limit. Counts describe parsed result headers only. Zero can mean a formatting or indexing gap. Query order, translated terminology and geography affect retrieval. A-prefixed rows are selected direct GET requests, with HTTP status and byte cap. An HTTP success can be an HTML landing page. Direct projection URLs are in the verifier. Use DOI or catalogue metadata where a file is unavailable. The 2025 DataCite registration year for the eight OBIS records differs in several cases from the original publication year in the OBIS citation. The inventory follows the latter. For NEFSC and GoMex, DataCite says CC0 and the rows say CC BY-NC 4.0. Retain the row terms pending clarification. No underlying observations are published here.
* W1–W29 and W127–W173 cover Zenodo, Dryad, Figshare, PANGAEA, DataCite, Crossref, OpenAlex, NOAA NCEI and Fisheries, Ocean Networks Canada, WHOI and Watkins, OBIS, AODN, AADC, BAS, EMODnet, SEANOE, IFREMER, Harvard Dataverse, Movebank, ATN and archives of universities, governments and naval programmes. W31–W45 include Japanese, French, Spanish, Portuguese, Italian, German, Russian and Chinese. Follow-ups include historical terminology, video, drones, sonar tracking, thesis chapters, supplemental files, industrial monitoring, environmental assessments and incidental non-target recordings. W199–W208 revisit other species, CIBRA, Japan, Brazil and EN523.
* DataCite dataset queries A_dc0–7 returned metadata. The OBIS species search returned 419 catalogue entries. I selected records by description, modality, likely overlap and join potential. This was a targeted screen. The Dryad, OpenAlex and Crossref endpoints responded. Direct Zenodo, Figshare and Harvard API attempts returned 403 here. PANGAEA returned HTML. Some SEAMAP routes returned 404 or 503 even where indexed dictionaries and OBIS projections were available. The [PhotoID dictionary](https://seamap.env.duke.edu/dataset/910/html) is an indexed snapshot. Its field list needs confirmation. No account, gated export or manual-only tape was accessed.
* Backward searches used references from the papers and Crossref A_j10cr and A_tcr (27 and 51 entries). Forward searches A_jf and A_tf returned 25 and 38 OpenAlex citing works. The Japanese trail includes earlier array work, a dissertation and [Whale Rover](https://doi.org/10.1080/01691864.2018.1555058), an attachment study. Tran's trail includes the [Crete observatory](../../SOURCES.md#s989p-crete-pinger-test). Neither yielded a verified paired encounter here. The Irish ObSERVE survey already appears as [S431I](../../SOURCES.md#s431i-irish-towed-survey). [S1346A](../../SOURCES.md#s1346a-additional-tracking-source-screen) covers PMRF, AUTEC and NEMO. The Australian and incidental-species checks in the inventory are exclusions at the documentation level. No additional identifiable pair was verified through the other portals. Unreleased or unindexed data remain possible.

## Coordination and audit boundaries

[Register](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7963041122) and [follow-up](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7970625842) as of screening

* @vsem-azamat reported December 20 requests on CETI/DSWP Vogt 9A, Mauritius, Azores 2017–20 and the audio behind S28V. Azores reported away until January 4. Keep 2010 separate. Check Jacobs with the existing coordinators and Sphyrna 2020 with Toulon.
* @ponikarovskii reported Jacobs, Gordon Gunter and Watkins on December 22. Check the [Watkins update](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7972159498) before work on the October 1991 transponder tapes. Museum access is manual and non-commercial. Neither that programme nor [S08](../../SOURCES.md#s08-hawaiian-array) and [S09](../../SOURCES.md#s09-whalesonic) count as new here. Treat July 7, 2018 Canyon and Rockhopper as potential views of the same event with caller ambiguity.
* No request, reservation, behavioral result or acoustic validation arises from this audit. Scouting preceded the plan. Later descriptive checks added CIBRA visual overlap, separate matching row multiplicity, the older SWSS dates, Brazil's internal denominator discrepancy and additional screening exclusions. No outcome was used to select these checks. Ranking, translation, diagram reading, interpretation of access and campaign identity remain manual. A reviewer can inspect the pages and tables linked in the report. Source files remain with the providers.

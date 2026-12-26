# Plan: what is left in DataCite after every earlier listener-data screen (Stage 4, issue #1062)

Owner: @aklto. Agent: Claude Opus 5.5 (Claude Code). Track: `[NEW]`, data for Stage 4 (Listener). Written 2026-12-26, before any of the queries below were run. **Exploratory audit; no listener pattern is scored.**

## Question

Earlier screens searched archives with capped first-page queries (25 or 50 hits per term; #3256 lists twelve capped queries) or with sperm-whale-only DataCite queries (#2088, #2610). Does a **complete** enumeration of DataCite dataset records on toothed whales, with every page read and no cap, contain an openly downloadable collection that no earlier screen named and that meets the six usability criteria of #3256?

DataCite registers the DOIs of Zenodo, Dryad, figshare, PANGAEA, OSF, Mendeley Data, Movebank, NOAA NCEI and many institutional repositories, so one complete enumeration covers the residual of all of them at once.

## Progress-table check

- **Stage 4, Listener (0 of 4), check `found`.** It would pass only with an exploratory listener pattern on record. **This study scores none and cannot pass `found`.** Its use is to unblock that check: a collection that meets U1–U6 is added (SOURCES.md entry, `experiments/inputs.sha256`, loader, one sanity check reproducing a published count) so a later PR can test `found`. Nothing in the progress bar or the discovery table changes either way.

## Usability criteria

Copied unchanged from the [#3256 plan](https://github.com/aklto/whales2human/blob/data-archive-screen-2/experiments/archive-screen-2-plan.md#usability-criteria-fixed-now): U1 open (no login, request or e-mail; stated licence or public domain), U2 toothed whale, U3 at least two animals recorded at once with at least 10 min of documented common time on related clocks, U4 one group (stated, or positions within 1 km), U5 call times with a caller label or raw tag audio with a documented wearer-attribution method, U6 depth or 3D movement of the non-calling animal at 1 Hz or finer covering at least 1 min before and after calls. A record meeting U2, U3 and U6 but not U1 or U5 is a **lead**.

## Enumeration (fixed now)

DataCite REST API `https://api.datacite.org/dois`, `resource-type-id=dataset`, cursor pagination (`page[cursor]`, `page[size]=1000`), every page read until no `next` link. One query string:

- Taxon group (any of): `odontocete*`, `"toothed whale*"`, `"sperm whale*"`, `Physeter`, `narwhal*`, `Monodon`, `beluga*`, `Delphinapterus`, `"pilot whale*"`, `Globicephala`, `"killer whale*"`, `orca`, `orcas`, `Orcinus`, `"false killer whale*"`, `Pseudorca`, `"beaked whale*"`, `Ziphius`, `Mesoplodon`, `Hyperoodon`, `Berardius`, `dolphin*`, `Tursiops`, `Stenella`, `Delphinus`, `Grampus`, `Lagenorhynchus`, `Sotalia`, `Sousa`, `Cephalorhynchus`, `porpoise*`, `Phocoena`, `Neophocaena`, `Kogia`.
- AND device group (any of): `tag`, `tags`, `tagged`, `DTAG*`, `Acousonde*`, `biologg*`, `"bio-logg*"`, `CATS`, `"suction cup"`, `acceleromet*`, `"dive profile*"`, `hydrophone*`, `array`, `arrays`, `localization`, `localisation`, `"animal-borne"`.

The run date and the API's reported total are saved by the script itself.

## Residual (fixed now)

A record is **already seen** if its DOI (lowercased), or a DOI it lists as `IsVersionOf`, `HasVersion`, `IsIdenticalTo` or `IsSupplementTo`, or a Zenodo record number equal to its Zenodo suffix, appears in any of:

1. any text file of this repository at the plan commit (`git ls-files`, every `.md`, `.tsv`, `.txt`, `.json`, `.py`, `.csv`, `.sha256`);
2. the saved issue #1062 comment thread (fetched 2026-12-22/23 by earlier lanes) and the saved open-PR list (`open-prs.tsv`, `open_prs.json`);
3. the saved raw replies of the earlier screens of this owner (`archive-screen-2/`, `data-captive-callers/`, `caller-truth-screen*/`, `caller-located/`, and the `tmp-data-lane-*`/`tmp-datawho-*` files).

Everything else is the **residual**.

## Keyword filter on the residual (fixed now)

On the lowercased title + descriptions + subjects of each residual record:

- **SOUND:** `call|whistle|coda|vocal|acoustic|sound|audio|click|hydrophone|recording|echolocat`
- **TWO:** `simultaneous|concurrent|synchron|pair|dyad|mother.calf|mother and calf|group member|conspecific|both animals|two (whales|animals|individuals|tags)|multiple (tags|animals|individuals|whales)|array|localiz|localis|track`
- **MOVE:** `tag|acousonde|depth|dive|acceleromet|movement|biologg|bio-logg|kinematic|position|gps`
- Not about a dead animal or tissue only: exclude records whose title matches `stranding|necropsy|tissue|genetic|genom|microsatellite|isotope|skull|tooth|teeth|contaminant` unless SOUND also matches the title.

**Candidate** = SOUND and TWO and MOVE and not excluded. If more than 60 candidates remain, only those that also match **TWO_STRICT** (`simultaneous|concurrent|synchron|paired|pair of|dyad|mother.calf|mother and calf|group member|both animals|two (whales|animals|individuals|tags)|multiple (tags|animals|individuals|whales)`) are screened by hand, and the others are counted and listed in a file but not screened.

## Hand screen

For each screened candidate I read the DataCite metadata and, where U1 is plausible, the repository's public file list (metadata only, no data files), and record U1–U6 with a reason. **Downloads:** none unless a record meets U1–U6 (or meets U1, U2, U3, U6 with raw audio for U5), and then only the files the loader and the sanity check need, under 1 GB, to a unique temporary name under `~/whales-data`, verified against the archive's checksum.

## Failure condition and output

- **Verdict "no usable collection"** if no screened record meets U1–U6. Output: the residual counts at each stage (total, already seen, residual, candidates, screened), the screen table, and request drafts (outside the repository) for any lead.
- **Verdict "usable collection found"** if one does; then a source entry, checksums, loader and one sanity check fixed in a dated note before opening the data file. If the check fails, the source is recorded as unverified.
- The enumeration is a test of the earlier screens too: if a record that meets U2, U3 and U6 turns up in the residual, earlier capped screens missed it, and the page says so.

## Strongest rival to a "nothing left" result

Metadata incompleteness: DataCite holds what depositors wrote. A collection whose record never names a toothed-whale taxon or a device term is invisible here, and DataCite does not index supplementary files of journals (they reach DataCite only via figshare/Dryad/Zenodo). So a null says "nothing left in DataCite metadata under these terms", not "nothing exists". I will also count how many already-seen records the query recovers, as a recall check: if it misses known multi-tag toothed-whale deposits that are DataCite-registered (S-NARWHAL-CLICKS Zenodo 7991775, S-NARWHAL-CALLS figshare 15050277, the #1949 Tennessen Zenodo records 13333019/13328931/13308835), the query terms are too narrow, and the page says which.

## Closest work (open PRs and merged studies) and how this differs

Searched `open-prs.tsv` (468 rows, 2026-12-26) for `1062`, `archive`, `dataset`, `zenodo`, `dryad`, `datacite`, `screen`, `tag pair`, `listener data`:

- **#3256** (open, this owner): second archive screen; capped first-page queries on figshare, PANGAEA, Movebank, DataONE, OSF, Zenodo species terms and Dryad; found three narwhal tag pairs, none usable (U1, U3, U4). This study removes the cap, covers all DataCite repositories in one pass and screens only what #3256 and others did not name.
- **#3273** (open, this owner): managed-care slice, 28 queries, 0 of 9 usable.
- **#1949** (open, this owner): killer-whale DTags, no simultaneous pair.
- **#1476** (open): 19 sperm-whale multi-tag archive groups, 0 pass; includes a DataCite query for sperm whales.
- **#1575**, **#1950**, **#1916** (merged) and **#1991**, **#3257** (open): sperm-whale recording leads, caller-label screens and array campaigns.
- **Merged #2088** ([axis-memory-archive](axis-memory-archive.md)) and **#2610** ([paired-rebound-archive](paired-rebound-archive.md)): DataCite queries restricted to sperm whales (34 and fewer records). This study adds all other toothed-whale taxa and reads every page.
- No encounters or dates are used; no listener rows are shared with any study.

## Already seen

The #3256 result page and plan, the #1062 comment thread headlines, the two merged DataCite query blocks above. No query of this plan has been run.

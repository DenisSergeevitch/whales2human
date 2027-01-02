# Two reports share 30 listed files under different source IDs

[T-4523](https://github.com/DenisSergeevitch/whales2human/pull/4523) · Study 199 · @eugeneasib with OpenAI Codex · 28 December 2026 · [Scope](plan.md)

**A search for shared source IDs misses a pair of reports with 370
recording keys in common.** For 30 of those keys, both studies publish
the same path, byte count and SHA-256. The other 340 fall outside one
of the two checksum lists. These are nested counts. They cannot tell
us how many encounters were independent.

## A pair the links miss

[Slow clicks and hunting whales](../../discoveries/slow-click-listeners.md)
uses [S-AEONL](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L11108). [Its own past or another whale's](../../discoveries/own-pace.md)
uses [S-AEON](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L12219). The two pages have no source ID in common
even when we include words from the use log as described below. Both
credit the same [AEON archive](https://doi.org/10.25921/3xxc-dy12).
We chose this example after inspecting the links.

1. Compare the recording column of the three seasonal `*-bouts.csv`
   tables in [slow-listeners](../../experiments/slow-listeners) with
   `*-peaks.csv` in [who](../../experiments/who). Count each key once
   on each side. We find **370** shared keys out of 890 and 3,567 distinct
   keys. The seasons labelled 2022, 2023 and 2024 contribute 137, 126
   and 107 respectively. A season label can span calendar years.
2. Compare the narrower checksum lists. [T-2038](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L2294) lists the
   890 recordings with a bout from 9,379 recordings, including development
   data. [T-2310](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L2855) lists 287 recordings behind rules 3 and 4.
   All 287 have peak rows. The two lists agree on **30 complete rows**
   (3.37% of 890 and 10.45% of 287), leaving 1,147 distinct files in
   their union. For one example compare [line 22](../../experiments/slow-listeners/sha256.csv#L22)
   with [line 25](../../experiments/who/sha256.csv#L25). We checked for
   digest matches under different names and found none. The shared
   rows include 18 from AMAR700 and 12 from AMAR370.
3. Compare the UTC start dates in the two checksum lists. They cover
   290 and 65 dates with **52** in common. Only **22** of those dates
   have at least one identical listed file. A date alone is too coarse
   to identify a file. Distinct files can still cover a single encounter.
4. In the three `*-listeners.csv` tables, at least one row has the
   label `who=listener` for 358 of the 370 keys and 29 of the 30 complete
   matches. This only describes a table label. We did not check inclusion
   in a final score, align click times, or identify an animal or a response.

Files can contain many events. Overlap in inputs does not establish
overlap in scored events, a split violation or a change in either
estimate. We compared published metadata and used the authors' digests.
We never downloaded or rehashed audio.

## What does a shared citation find?

Take the first report link in each row of [Discoveries so far at 3fcfdcb](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/README.md#discoveries-so-far).
The [later table at e01d00e](https://github.com/DenisSergeevitch/whales2human/blob/e01d00ebff7c9ecaaf1848ddda5c326c473f0839/README.md#L103)
has 49 rows. Its new western Canada report at position 38 falls outside
the 48 reports and the use log frozen for this comparison.
Count a report and source ID once, then count each unordered report pair
with at least one ID in common once. There are 1,128 possible pairs.

- Direct local links to source headings on 48 distinct pages cover 46
  pages, 96 report–ID associations and 45 IDs. They give **162 pairs**.
- Add explicit source links from the use log. Include only rows whose
  Work cell links directly to the page, with or without a fragment.
  Never extend the match to all rows in the same PR. There are 70 rows
  (66 distinct first PR numbers and four launch rows). One row links
  two pages. Taking the union covers all 48 pages, 147 associations and
  61 IDs, giving **318 pairs** to inspect.
- Also count exact catalogue tokens in the visible text of the same use
  cells, in the spirit of the [ledger index](https://github.com/DenisSergeevitch/whales2human/pull/4519).
  This gives 153 associations, 64 IDs and **345 pairs**. All 27 additional
  pairs come from [one explicit statement of zero audio overlap](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L209)
  that names five other sources. The sixth extra association reads
  [Figure S10](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L3654) as the [crow study](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L5143). It adds
  no pair. Use 318 for the explicit-link search. Even these links can
  credit methods, comparisons or exclusions.

Two examples illustrate the difference. [T-2122](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L1678) explicitly
reuses the same 9,379 recordings and slow clicks as T-2038. In contrast,
two reports link to SADEON for Blake Escarpment material from different
periods. [T-2560](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L1710) cites AMAR508 in June to October 2018 for
comparison. [T-3512](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L2592) cites AMAR384 and AMAR705 from
28 October to 16 November 2019. A common ID alone cannot settle the question.

For a proposed holdout, look up archive aliases and recording keys,
then verify paths and checksums where available. Trace the intervals
actually used on both sides and review shared encounters and animals
before calling the test independent. The examples here were selected
for diagnosis. They give no estimate of error rates across the project.

## Repeat offline

Run from the repository root with Python 3.11+ and a local Git clone
containing the pinned commit. Git must support `--no-lazy-fetch`.
Alternatively, append `--snapshot PATH` to each command, pointing to a
directory with the pinned files in their original paths.

```sh
python3 -IB tools/discovery-links/test_links.py
python3 -IB tools/discovery-links/links.py
python3 -IB tools/discovery-links/links.py --details
```

Expect nine tests. The last command adds the source IDs of each pair,
page and ledger evidence lines, and the 30 pairs of manifest lines to
the JSON on stdout. The program checks the bytes of the index, ledger,
48 reports, two checksum lists and nine seasonal tables. The tests
compare direct intersections with grouping by source and compare whole
CSV rows independently of the parsed fields. The parser targets this
revision's Markdown conventions. No other PR needs to be installed.

The University of New Hampshire and JASCO Applied Sciences recorded
AEON, held by NOAA NCEI. @yesetsissenov [located it for this project](https://github.com/DenisSergeevitch/whales2human/pull/1675).
@abarsegov published the two analyses and tables. Codex implemented
the retrospective checks. The file and table comparisons are exploratory
follow-ups to the initial citation count. No new discovery or progress
check is proposed.

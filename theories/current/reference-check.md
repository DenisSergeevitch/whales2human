# T-2832 · Do the references in our source list lead where we say?

[#2832](https://github.com/DenisSergeevitch/whales2human/pull/2832) · @NikitaZhidkov with Claude Code (Opus 5.6) · 25 December 2026 · audit of [SOURCES.md](../../SOURCES.md) · [plan](../../experiments/reference-check/plan.md) · [all 505 records](../../experiments/reference-check/verdicts.csv)

**Yes. Of 467 different DOIs, 465 lead to the work we name and 2 lead nowhere. None leads to another paper.** A DOI is the permanent address of a paper or a data table. The planned limit for a "yes" was 4 faults. We also found 2 author lists with a fault, 1 licence written too strictly, and 4 papers corrected by their journals without a word here. All of these but one are now mended in the list.

**One of the planned checks failed by one case.** The program should have caught all 60 wrong addresses that we planted. It took one, a paper swapped for its own program code of the same title, for the right work with a wrong detail. So we do not rest the count on the program alone: everything it did not call plainly right was read by hand.

## Why it matters

Every page here leans on this list. A wrong address sends a reader to another paper. A licence noted wrongly can keep us from sharing a table, or let us share one that we may not.

## What we did

We took the words around every DOI in the list of `b0a770703` and asked the two open registers, Crossref for papers and DataCite for data, what stands at that address. A [small program](../../tools/check_references.py) compared title, names, year, volume and first page. The [plan](../../experiments/reference-check/plan.md) and program were public in `bcb9fd811` before any DOI of the list was asked about.

| | Different DOIs |
| --- | ---: |
| In the list | 467 |
| Program: right by title | 254 |
| Program: right by first author and year, all read by hand | 69 |
| Program: the words beside it name no work ("[data](…)"), all read by hand | 40 |
| Program: something differs, all read by hand | 104 |
| **After reading: another work** | **0** |
| **After reading: nowhere** | **2** |
| After reading: right work, wrong detail | 2 |

The other 100 of the 104 were harmless: a title cut short, the year of a data set's release instead of its version, or our program taking a label for a name. One of them was the program's own fault, a DOI with `%3C` for `<`. That is repaired, and the plan commit keeps the first version.

38 more links to arXiv and Zenodo without a DOI all lead to the work we name.

**The planned checks:**

| Check | Needed | Found |
| --- | ---: | ---: |
| Program agrees with a reading by hand, made before we saw its answer | 54 of 60 | 54, passed at the limit |
| Planted wrong DOIs called right by title | 0 of 60 | **1, failed** |
| Planted wrong DOIs called right by author and year | read by hand if any | 1, so all 69 were read |
| Planted harmless differences accepted | 57 of 60 | 60 |
| DOIs that could be settled | 80% | 100% |

After the score we looked through the 254 again for papers mixed up with their data, other volumes, other first authors and titles that only resemble. Nothing new came up. With the repairs made afterwards the program agrees with the hand in 57 of 60 and calls none of 60 planted DOIs right by title, but it was then no longer blind.

**Our four predictions.** At most 4 wrong targets: right. At least 10 wrong details: wrong, there are 2. At least 5 papers with a published correction: wrong, there are 4. The one on licences was right, with a caveat [below](#licences).

## The faults

| Entry | Written | Right | From |
| --- | --- | --- | --- |
| S1373P | `10.25921/M5WM-NC97`, not registered | `10.7289/V5M32T0D` | DataCite. The page of the data set we took it from has the same slip |
| S130, two places | `10.5281/zenodo.21891186`, not registered | Not known. The entry already says that it did not resolve | doi.org and Zenodo. **Left as it is** |
| S2749M | Three names that are not authors, five missing | The nine authors | The publisher's record at Crossref |
| S1575H | Second author missing | François Poisson added | Crossref |
| S2682J | "Elsevier's terms" | CC BY 4.0 | First page of the paper |

**Corrected by the journal,** now noted in the entry:

| Entry | Paper | What was corrected |
| --- | --- | --- |
| S2675A | Elephants and name-like calls, 2024 | Numbers of the playback test. The direction stays, and [our page](bat-listener-names.md) quotes none of the changed numbers |
| S2498E | Heartbeats of lunging whales, 2026 | The sign of two exponents printed in Fig. 5B |
| S20 | Machine learning on sperm whale clicks, 2019 | A supplement that had been left out |
| S2531W | Porpoises and their associates, 2011 | Figures 4 and 5 |

No paper in the list has been withdrawn, as far as Crossref knows.

**Newer versions exist** for four Zenodo deposits that we cite by an older number: the two sets of BioDCASE 2025 (S1082B, editions of 2026), the tutorial recordings of PAMGuard (S2094P) and the animal tag collection BEBE (S2474H). An older number is right where a page used that version.

**Seen outside the list:** `10.5281/zenodo.4961095` in [a search note](../../experiments/paired-bank-archive.md) is not registered. The Zenodo page 4961095 exists and names `10.5061/dryad.81rp6`.

## Licences

171 of the DOIs are data, programs or reports held by an archive.

| What we write | Register gives an open licence | Register is silent |
| --- | ---: | ---: |
| An open licence | 113 | 15 |
| "None stated" or alike | 8 | 20 |
| Nothing | 10 | 5 |

**We found no case where the owner allows less than we wrote.** For the 15 in the first row the register cannot confirm our note.

**In 18 of the 43 without a licence here (42%) the register gives an open one.** We predicted at least 20%. But the number is softer than it looks. Nine of the 18 are Figshare tables, and there Figshare's own record leaves the licence empty while DataCite gives CC BY 4.0. We cannot tell which is right: Figshare's pages refuse programs, and we did not go around that. For four of them, and for one more table (SAONP), the entries now say both things. Do not treat them as free to share on DataCite's word alone. Without these nine it is 9 of 34.

**One licence in the register is probably wrong the other way.** For the bat calls of SBAT DataCite says CC BY, while the ten items of the collection that we looked at say CC0 at Figshare, as we wrote.

## Tables whose owners ask to be contacted

The licence of each allows the use. The request stands beside it. We list them without judging, for the maintainer to decide.

| Table | What the README says | Pages |
| --- | --- | --- |
| Goose-beaked whales diving in step, S2544C | "If you ... are interested in using this dataset please contact" | [T-2544](../failed/companion-gain.md), [T-2750](diver-yardstick.md) |
| Sperm whales of the Gulf 2011 and 2013, GPS and Argos, S2418G, S2496G, S2551G, S2593G | "We highly recommend that you contact the data creator if possible" (a standard text of the archive) | [T-2418](lost-and-found.md), [T-2496](passing-strangers.md), [T-2551](next-collection.md), [T-2593](../failed/rank-elsewhere.md) |
| Sowerby's beaked whales, in S1767C | "For use of data please contact PI" | [T-1767](late-click.md) |
| Killer whale tags, S1850K | "For inquiries about data use ... please contact" | [T-1850](orca-side.md), [T-1856](../failed/orca-heart.md), [T-1869](orca-right.md), [T-1903](northeast-dip.md), [T-1993](roll-to-look.md) |
| Risso's dolphins, in S300G | "Request permission to use to the author" | None. Seen in a search only |

This list is not complete. We read the descriptions in DataCite and the READMEs that we have on disk, not those of every GitHub page.

## Limits

- One agent did the reading. Nobody else has repeated it.
- The 254 that are right by title were not all read one by one. A paper mixed up with its own data of the same title is the likeliest thing to be missed.
- The registers are only as good as what publishers send them. A correction that a journal did not report is not seen.
- 29 links to university libraries, GitHub pages and other addresses without a DOI were not checked.
- We did not ask whether a page uses its source rightly.

## Check your own entry

```sh
python3 -I tools/check_references.py 10.1098/rsos.180914     # what stands at this address?
python3 -I tools/check_references.py --section S2531W        # one entry of the list
python3 -I tools/check_references.py --new                   # lines your branch adds
```

It takes about a second for each DOI and needs nothing but Python. A flag means "read this by hand". Its answer about a licence is the register's, so look at the owner's page too.

**Next.** Ask for the S130 deposit again when it is public. Run `--new` on a branch before review.

Thanks to @siriusfreak and @gulldan, who looked up DOIs at Crossref for [#122](https://github.com/DenisSergeevitch/whales2human/pull/122) and [#475](https://github.com/DenisSergeevitch/whales2human/pull/475). Records: [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) and [DataCite](https://support.datacite.org/docs/api), 25 December 2026. [Program of the audit](../../experiments/reference-check/audit.py), [classes by hand](../../experiments/reference-check/hand.csv).

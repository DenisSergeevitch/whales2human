# T-2832 · Do the references in our source list lead where we say?

[#2832](https://github.com/DenisSergeevitch/whales2human/pull/2832) · @NikitaZhidkov with Claude Code (Opus 5.6) · 25 December 2026 · audit of [SOURCES.md](../../SOURCES.md) · [plan](../../experiments/reference-check/plan.md) · [all 505 records](../../experiments/reference-check/verdicts.csv) · [replay](../../experiments/README.md#t-2832-references)

**The planned verdict was not reached, because one of the four checks that had to pass first failed.** We planted 60 wrong addresses, and the program was to call none of them right by title. It took one for the right work, a paper swapped for its own program code of the same title. So the program's word is not enough, and the plan gives neither a "yes" nor a "no".

**All 467 different DOIs have now been read against the registers: 465 lead to the work we name and 2 lead nowhere. None was found to lead to another work.** A DOI is the permanent address of a paper or a data table. 213 were read with the score. The other 254, which only the program had matched, were read on 25 December 2026 after the score, when @DenisSergeevitch asked for it. So this is a full count made afterwards and not the planned test. We also found 2 author lists with a fault, 1 paper's licence written too strictly, and 4 papers corrected by their journals without a word here. All are now mended in the list, except one dead address whose right form nobody can know yet.

**The reading was done by the AI agent and not by a person.** "Read" and "reading" mean this on the whole page. The registered title, first author and year of every DOI now stand in [the table](../../experiments/reference-check/verdicts.csv), so that anybody can repeat it.

**A second count agrees.** Another agent of the same model wrote its own program from the plan and found the same two dead addresses, no wrong work, the same two author lists and the same four corrected papers. We then asked the registers about the whole list a second time, later the same day, and every count came out the same. The review also showed that our first table on licences was wrong. That is [corrected below](#licences).

## Why it matters

Every page here leans on this list. A wrong address sends a reader to another paper. A licence noted wrongly can keep us from sharing a table, or let us share one that we may not.

## What we did

We took the words around every DOI in the list of `b0a770703` and asked the two open registers, Crossref for papers and DataCite for data, what stands at that address. A [small program](../../tools/check_references.py) compared title, names, year, volume and first page. The [plan](../../experiments/reference-check/plan.md) and program were public in `bcb9fd811` before any DOI of the list was asked about.

| | Different DOIs |
| --- | ---: |
| In the list | 467 |
| Program: right by title, all read after the score | 254 |
| Program: right by first author and year, all read | 69 |
| Program: the words beside it name no work ("[data](…)"), all read | 40 |
| Program: something differs, all read | 104 |
| **After reading all 467: another work** | **0** |
| **After reading: nowhere** | **2** |
| After reading: right work, wrong detail | 2 |

One more address of an arXiv paper is written as a DOI in the list. We counted it among the links below. A strict count is 468 DOIs and 37 links.

The other 100 of the 104 were harmless: a title cut short, the year of a data set's release instead of its version, or our program taking a label for a name. One of them was the program's own fault, a DOI with `%3C` for `<`. That is repaired, and the plan commit keeps the first version.

38 more links to arXiv and Zenodo without a DOI all lead to the work we name.

**The planned checks:**

| Check | Needed | Found |
| --- | ---: | ---: |
| 1. Program agrees with a reading made before we saw its answer | 54 of 60 | 54, passed at the limit |
| 2. Planted wrong DOIs called right by title | 0 of 60 | **1, failed** |
| · 30 that lead to another work | | 1 by title, 1 by author and year, 28 caught |
| · 30 with one letter or figure changed | | 0, none of them is registered |
| 3. Planted harmless differences accepted | 57 of 60 | 60, but only 41 of them changed anything. Repeated with 60 real changes: 60 |
| 4. DOIs that could be settled | 80% | 100% |

**Check 3 was weaker than its number.** In 19 of its 60 cases the link stayed as it was, because it had no accent to lose or no colon to cut at. @siriusfreak found this. We ran it again after the score with 60 links that really change, and all 60 were still called right, by the scored program and by the repaired one ([every case](../../experiments/reference-check/harmless.txt)). Lost accents stay thinly tested: only 5 links in the list have one.

Only the first 30 planted DOIs test the fault that matters, a DOI of another work. There the program misses 2 in 30. For that reason all 69 places that were right by author and year were read too.

**From the nearby words alone, 12 of the 60 in check 1 could not be told.** For these the rest of the entry decided, and we call 11 right and 1 a wrong detail. The [table of all records](../../experiments/reference-check/verdicts.csv) now gives a reason for each place that the program did not call plainly right.

**The 254, read one by one.** On 25 December 2026, after the score and after the review by @DenisSergeevitch, we set each of them, at every place where it stands, beside the registered title, first author, year, journal, volume and page. All 254 lead to the work we name, and so do the 10 links without a DOI that only the program had matched. We looked above all for a paper mixed up with its own data, because that is how the planted one got through. There is no such case. One title differs for another reason: the sound archive `10.25921/5zsb-7z22` is registered as "BOEM Northern Gulf of Mexico Passive Acoustic Monitoring Program Audio Data", and [NOAA's own record](https://data.noaa.gov/waf/NOAA/NESDIS/NGDC/MGG/passive_acoustic/iso/xml/BOEM_NGoMexPAM_Raw_Audio.xml) asks to cite this DOI under the title that we use. [Every place where the link does not repeat the registered title](../../experiments/reference-check/registered.txt), with the records behind our corrections of the list.

With the repairs made afterwards the program agrees with the reading in 57 of 60. It then calls none of the planted DOIs right by title, but 3 of the 30 other works by author and year. It was no longer blind.

**Our four predictions.** At most 4 wrong targets: 2 found, but check 2 failed, so by the plan it does not count as passed. At least 10 wrong details: wrong, there are 2. At least 5 papers with a published correction: wrong, there are 4. The one on licences was [right](#licences).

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

**Newer versions exist** for four Zenodo deposits that we cite by an older number: the two sets of BioDCASE 2025 (S1082B, editions of 2026), the tutorial recordings of PAMGuard (S2094P) and the animal tag collection BEBE (S2474H). DataCite also names a newer DOI for four tables read through GBIF. For three of them our entries already give it (S2418G, S2496G and S2551G share one, S2744W has two). Only S300P does not: its `10.15468/3u6f5p` is now `10.82144/a75a0355`. An older number is right where a page used that version.

**Seen outside the list:** `10.5281/zenodo.4961095` in [a search note](../../experiments/paired-bank-archive.md) is not registered. The Zenodo page 4961095 exists and names `10.5061/dryad.81rp6`.

## Licences

171 of the DOIs are data, programs or reports held by an archive.

| What we write about the record | Register gives an open licence | Register is silent |
| --- | ---: | ---: |
| An open licence | 106 | 6 |
| None, unclear, or only the archive's general terms | 14 | 32 |
| Nothing | 11 | 2 |

**We found no case where the owner allows less than we wrote.** For 6 records our entry names an open licence and the register has none to compare: the sea floor map ETOPO 2022, the Pacific Islands recordings (S2636P), the blue and fin whale library (S1082B), two Gulf of Mexico data sets (S397G, S1619G) and the DECAF tracks (S1575D, while S300P calls their terms unclear). The entries name another place where the licence stands.

**In 25 of the 59 without a licence here (42%) the register gives an open one.** We predicted at least 20%. So "no licence stated" is worth a second look before a table is left out. [Every record with the words we took](../../experiments/reference-check/licences.csv).

**Figshare shows its licence in one place and not in another.** For 16 of its records the usual programming interface leaves the licence empty. Our list called 9 of them unlicensed for that reason and 7 "CC BY 4.0". One file even stood both ways, as CC BY 4.0 in SADEONP and as "no license inferred" in SAONP. Figshare's own [harvest service](https://docs.figshare.com/), made for libraries, gives CC BY 4.0 for all 16, and so does DataCite. It is no fixed answer: other records there show CC BY-NC-ND. The entries now say this. Our entry S2740D reports CC BY 4.0 on the web page of one of the 16. We have not seen the other pages, because they refuse programs.

**Corrected on 25 December 2026.** The first version of this section gave 113 and 15, 8 and 20, 10 and 5 in the table, and 18 of 43 (42%). Those were the program's guesses: it took the first licence word of an entry, which often belonged to the paper, to another data set or to this repository. We then read all 171. The first version also said that nobody can tell which Figshare answer is right. The reviewer asked the harvest service, and we asked it again. The review's own correction came to 24 of 59: it counted the St Andrews record in S300B ("underlying terms unverified") as open, and ETOPO 2022 ("not subject to copyright") as not.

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

- One AI agent did the reading. A second agent of the same model read all flagged places again and agreed. No person has.
- The 254 that are right by title were read only after the score, by one agent that knew the count. The second agent did not read them. A paper mixed up with its own data of the same title is the likeliest thing to be missed.
- The registers are only as good as what publishers send them. A correction that a journal did not report is not seen.
- 29 links to university libraries, GitHub pages and other addresses without a DOI were not checked.
- We did not ask whether a page uses its source rightly.

## Check your own entry

```sh
python3 -I tools/check_references.py 10.1098/rsos.180914     # what stands at this address?
python3 -I tools/check_references.py --section S2531W        # one entry of the list
python3 -I tools/check_references.py --new                   # lines your branch adds
```

It takes about a second for each DOI and needs nothing but Python. **A flag means "read this yourself". It is no fault.** On this branch 15 of 23 places were flagged, and all lead to the right work: 10 because the words in the link do not repeat the title, 1 for a double surname, 4 because a journal corrected the paper. Its answer about a licence is the register's, so look at the owner's page too. An unknown entry name is an error.

**Next.** Look at the Figshare pages in a browser. Ask for the S130 deposit again when it is public. Run `--new` on a branch before review.

## Changed after review

**From @DenisSergeevitch**, 25 December 2026. The first version of this page opened with "Yes" and called that the planned verdict, although check 2 had failed. That was wrong and is corrected here, in the records and in the title. The 254 DOIs matched by the program only have been read, and [the table](../../experiments/reference-check/verdicts.csv) names the registered title, first author and year of all 467. The register itself gives no author and no year for one supplement and no year for one conference paper. No count changed: 465 and 2.

**From @siriusfreak**, who [repeated the audit](https://github.com/DenisSergeevitch/whales2human/pull/2832#issuecomment-8057619591) on 25 December 2026 with the same 465 and 2: check 3 counted links that were not changed. It is [repeated above](#what-we-did) with 60 real changes. The first number stays in the table.

**From an AI agent of the same model**, the same day, before that:

- The licence table was read again and corrected. 18 of 43 became 25 of 59.
- The doubt about Figshare is largely settled by its harvest service. Entries S2624L, S2682J, S2745B and SAONP are reworded, and S300R and S363A now say it too.
- The two kinds of planted DOIs are reported apart, and so are the 12 places that could not be told from the nearby words.
- `verdicts.csv` gives a reason for each place that the program did not call plainly right.
- The newer DOIs of four GBIF tables, the count of 468 and 37, and the rate of false alarms are named.
- The tool stops at an unknown entry name.

Thanks to @siriusfreak and @gulldan, who looked up DOIs at Crossref for [#122](https://github.com/DenisSergeevitch/whales2human/pull/122) and [#475](https://github.com/DenisSergeevitch/whales2human/pull/475). Records: [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) and [DataCite](https://support.datacite.org/docs/api), 25 December 2026. [Program of the audit](../../experiments/reference-check/audit.py), [first 60 classes](../../experiments/reference-check/hand.csv), [columns from the registers](../../experiments/reference-check/registered.py), [second count](../../experiments/reference-check/check.py) and [its output](../../experiments/reference-check/check.txt). Sources: [S2832R](../../SOURCES.md#s2832r-registers-of-papers-and-data).

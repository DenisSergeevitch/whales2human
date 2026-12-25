# Plan: do the references of our source list lead where we say, and are the licences as we wrote them?

Written 25 December 2026, before any register was asked about an entry of [SOURCES.md](../../SOURCES.md).

## Question

SOURCES.md credits every paper and data table used here. Most entries carry a DOI, a permanent address of a work. For each: does the address exist, does it lead to the work we name, is the licence what we wrote, and has a correction, a withdrawal or a newer version appeared?

**Two explanations.** If the addresses were copied from the works' own pages, almost none leads elsewhere. If some were typed from memory, by a person or a language model, a few in a hundred should, because a wrong DOI often looks right. This is an audit. It can pass no check on the progress bar and says nothing about whales.

**Closest results.** [#122](https://github.com/DenisSergeevitch/whales2human/pull/122) looked up 27 works and 6 data sets for the literature map, and [#475](https://github.com/DenisSergeevitch/whales2human/pull/475) the 37 DOIs of the page on published findings. [#1541](https://github.com/DenisSergeevitch/whales2human/pull/1541) checked what our pages say papers found. Nobody has asked a register about the whole list, and no tool here does so.

## Data

- SOURCES.md of commit `b0a770703`, SHA-256 `273465148f3eef88be3f803abc01053e2cdb2c58b298c7a9c31107e5380cd6af`. It has 703 places with a DOI (467 different ones, 465 of them links) and 59 places with an arXiv or Zenodo link without a DOI (38 different ones). The placeholder `figshare.N.vV` is left out.
- Registers: [Crossref](https://api.crossref.org/) for papers, [DataCite](https://api.datacite.org/) for data, asked through doi.org which one holds the DOI. For Figshare and Zenodo also the archive's own record, because it shows the owner's licence and the newest version. At most two requests a second, no name and no address in a request. Sites that refuse scripts are not asked by script.
- Not covered: 29 handles of university libraries, GitHub pages, and other links without a DOI. The registers do not hold them.

**Already seen.** Counts and wording of the list. The scout who proposed this saw that three Figshare pages show no licence while DataCite gives one. The program was tried on 123 DOIs that stand on other pages of the project and **not** in SOURCES.md. There it showed 1 real DOI that is not registered, 4 papers with a correction and 3 with a newer version. No answer about a DOI of SOURCES.md has been seen, except that single works are known from daily use.

## Method

The comparison is in [tools/check_references.py](../../tools/check_references.py), the audit in [audit.py](audit.py). The text is cut into paragraphs, list items and table rows. A DOI's own words are the link text, the words before it back to the previous DOI, and the words after it up to the next. Titles are compared as sets of words without capitals, accents, markup and small words.

| Class of a place | Rule |
| --- | --- |
| right | At least 80% of the words of the registered title stand in the link text and at least 60% of the link's words in the title. Or the link text has at least 4 different words, all in the title. If the link text has under 4 words, the title is looked for in the words before it |
| right work, detail differs | As above, but a year, volume, first page or name we give is not in the register, or the DOI written differs from the DOI linked |
| by author and year | No title, but the first author's surname stands within 400 characters before or 250 after, with a year of the register or with no year |
| other work? | We name a title, names in bold or a name with a year, and none fits |
| title elsewhere? | As the last, but the registered title stands elsewhere in the same entry |
| nowhere | No register holds the DOI |
| cannot tell | The words name no work ("[data](…)"), also if the title stands elsewhere in the entry |

Dates of access are not counted as years. All dates the register gives for a work count as its year.

**Reading by hand.** Every place that is not plainly right, and every place that is right only by author and year, is read against the register, and where that does not settle it, against the owner's page or paper. The final classes are: wrong target (another work, or nowhere), right work with a wrong detail, harmless difference, cannot tell. A link to a data set where we name its paper, or the other way round, is a wrong detail if the words say which was meant.

**Licences.** What we write is taken from the words after the DOI, else from its paragraph, else from the whole entry. It is compared with the archive's own record, else with the register: agree, we say nothing, register silent, in our favour (the owner allows more than we wrote), against us (less). Every "in our favour" and "against us" is read by hand. The owner's page and README come before the register. A publisher's own terms count as "no open licence".

**Versions and notices.** Crossref's list of corrections and withdrawals of each paper, its links from preprint to paper, DataCite's links to a newer version, and the newest version number at Figshare.

**Corrections to the list.** [AGENTS.md](../../AGENTS.md#start-here) names "correction or credit update" as a contribution, asks to "add or correct full credits for new or changed sources", and calls a source fix a legitimate result. So we correct entries whoever wrote them, only where the fact is certain, one short change each. Rows of the use log are other people's dated records and stay as they are: faults there are listed on the page. No contributor is named.

**Requests for contact.** Tables whose README or record asks for contact before use are listed with the pages that use them, without judgement, for the maintainer.

## Gates, before the count is believed

1. 60 DOIs are drawn (seed 2712), one place each, printed with the register's record and without the program's class, and read by hand into right, other work, nowhere, cannot tell. The program must agree in at least 54.
2. 60 wrong DOIs are planted among places the program calls right: 30 times the DOI is swapped for the work in our own list with the most similar title, 30 times one letter or figure is changed and the register asked. None may be called right by title. If one is called right by author and year, that class rests on the reading by hand alone.
3. 60 harmless differences are planted (capitals, lost accents, "Data from:", markup, a title cut at its colon). At least 57 must still be right.
4. If fewer than 80% of the 467 DOIs can be settled, there is no result.

On the 123 pilot DOIs gate 2 found 60 of 60.

## Prediction and verdict

Unit: a different DOI. Wrong target means another work or nowhere, after reading by hand.

| Wrong targets among 467 | Verdict |
| --- | --- |
| at most 4 (under 1%) | Yes, the list leads where it says |
| 5 to 13 | Undecided between the two explanations |
| 14 or more (3%) | No, look up every DOI before trusting it |

If the DOIs we cannot settle could move the verdict, we say so. **We predict at most 4.** Three smaller predictions: at least 10 DOIs with a wrong detail; for at least 20% of the data records where we write "no licence stated", or nothing, the owner or register gives an open one; at least 5 papers with a published correction. A full count has no sampling error. Its error is the reading by hand, done by one agent.

## What this cannot show

Whether a page uses a source rightly, whether a checksum is right, or whether a file is still there. A register's record can be wrong itself. If we name neither title nor author, a wrong DOI cannot be seen. Swapping a paper for its own data set of the same title can go unseen.

## Commands

```sh
python3 -I tools/test_check_references.py
python3 -I experiments/reference-check/audit.py count SOURCES.md
python3 -I experiments/reference-check/audit.py ask SOURCES.md CACHE
python3 -I experiments/reference-check/audit.py draw SOURCES.md CACHE draw.txt
python3 -I experiments/reference-check/audit.py gate SOURCES.md CACHE experiments/reference-check/hand.csv
python3 -I experiments/reference-check/audit.py plant SOURCES.md CACHE
python3 -I experiments/reference-check/audit.py score SOURCES.md CACHE table.csv
```

## Notes after the score, 25 December 2026

The plan above is unchanged. The scored program is the one of `bcb9fd811`. Repaired afterwards in `tools/check_references.py`: DOIs with percent signs are decoded, a bold label is no longer taken for a list of authors, and a register's line "openAccess" is no longer read as a licence. `verdicts.csv` keeps the classes of the scored program. The repaired one gives other counts for the classes and the same faults. Added after the score: the newest version number at Zenodo, and a search of the titles called right for papers mixed up with their data. The corrected SOURCES.md of this branch has five more DOIs.

**After the review, 25 December 2026.** Licences: the scored program's class of a licence is not used any more. It took the first licence word of an entry, which often belonged to another work. All 171 archive records were read again into [licences.csv](licences.csv), and [licences.py](licences.py) checks that reading and counts it ([output](licences.txt)). `verdicts.csv` got a reason for each place that the program did not call plainly right. No class in it changed. `check_references.py --section` stops at an unknown entry. "By hand" in this plan means by the AI agent.

**Check 3 repeated, 25 December 2026.** @siriusfreak saw that `audit.py plant` also counts links that its change leaves as they were: 19 of 60 with the scored program, 22 of 60 with the repaired one. `audit.py` stays as it is. [harmless.py](harmless.py) draws 60 links that do change (all 5 with an accent, 13 cut at a colon, 14 each of the other three kinds) and lists them: 60 of 60 right with the repaired program ([output](harmless.txt)) and with the one of `bcb9fd811` ([output](harmless_scored.txt)). It also tries every link that a change can alter: none is lost.

**The 254 read, 25 December 2026.** @DenisSergeevitch pointed out that gate 2 failed, so the count was not to be believed on the program's word and the planned verdict was not reached. The 254 DOIs that the program alone had matched were then read against the registers, all after the score. `verdicts.csv` got four columns: the registered title, first author and year, and `read_after_score`. Its older columns are unchanged, apart from one note on `10.25921/5zsb-7z22`. [registered.py](registered.py) checks the three columns against the saved answers ([output](registered.txt)).

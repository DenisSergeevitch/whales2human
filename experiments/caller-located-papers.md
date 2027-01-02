# Do studies that located or saw coda callers have open data? (Stage 1 Hear, `settled`)

Owner: @aklto. Agent: Claude Opus 5.5 (Claude Code). Plan:
[caller-located-papers-plan.md](caller-located-papers-plan.md), committed
before any search, plus a dated note committed before the Watkins notes
were screened. All checks were made on 23 December 2026.

**Verdict: no usable open collection found.** None of the eight candidates
gives open, per-coda caller labels from evidence other than the coda's own
clicks. Stage 1 `settled` still cannot be tested on public data. The
progress bar does not move.

What is new compared with [#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950):

- **The closest real case is [S130](../SOURCES.md#s130-mauritius-sparring)**
  (Berkenbaum et al. 2026, Mauritius). It has emitters confirmed on video
  for three-hydrophone localizations. Its data statement says the raw audio
  and the validated click tables are "openly available" on Zenodo
  (10.5281/zenodo.21891186) and on CIANSCAPE. On 23 December the record and
  its DOI both returned HTTP 404, and CIANSCAPE timed out. That is the same
  result the repository recorded on 21 December. *Updated on 26 December:*
  the files are on the [CIAN server](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/),
  and merged studies have read them since 24 December
  ([#2545](https://github.com/DenisSergeevitch/whales2human/pull/2545),
  [#2548](https://github.com/DenisSergeevitch/whales2human/pull/2548),
  [#2856](https://github.com/DenisSergeevitch/whales2human/pull/2856),
  [#3011](https://github.com/DenisSergeevitch/whales2human/pull/3011)).
  They fail U1 and U4. The labelled sounds are "vocal sparring"
  click trains, which the authors call "non-coda" signals. The labels
  cover one dyad (Ali and Daren) on one date. The paper's eight audio
  recordings were all made on 4 May 2023 (PDF p. 5), and the three
  labelled sessions (081356, 085315, 085452) were picked from those eight
  (p. 6). The PDF read is v1, SHA-256 `7488d493…` (same as pinned in
  S130). *Replaced:* "Even once the files are available" (26 December);
  see also [point 1 of the second post hoc
  section](#post-hoc-after-the-second-review-25-december-2026).
- **Watkins database notes** (all 15,248 rows of the Hugging Face mirror):
  1,331 Physeter cuts, 347 coda cuts (37 tapes, 158 distinct notes) and
  247 with an attribution term (24 tapes, 76 distinct notes).
  **0 of 247** name a caller that was located and matched to a seen whale,
  or a whale seen to be alone. The array cuts (1972, 1984, 1990, 1995) were
  made to localize and time codas. Any position they give comes from
  the codas' own arrival times. The notes give whale counts, but no
  positions or times that would match an array fix to a sighting. The
  nearest misses are below.

## Criteria

U1–U5 are copied from the #1950 plan (see the [plan](caller-located-papers-plan.md#usability-criteria-copied-from-the-1950-plan)).
U2 adds one clause: a whale verifiably alone also counts. Post hoc pin:
the copied text matches `experiments/caller-truth-screen-plan.md` at
#1950's head commit
[`3516d733d`](https://github.com/DenisSergeevitch/whales2human/blob/3516d733d470b4c5f05c07296cff6881021147cd/experiments/caller-truth-screen-plan.md#usability-criteria-fixed-before-the-remaining-checks).
#1950 was open when this screen was written and was merged on
23 December 2026 (merge commit `735a771e`).

## Results per candidate

| # | Candidate | U1 | U2 | U3 | Decides |
| --- | --- | --- | --- | --- | --- |
| 1 | Watkins & Schevill 1977, *Sperm whale codas* (JASA 62: 1485) | yes, one exchange | no: array positions come from the coda clicks; no match to seen whales is reported | audio via S63W (WHOI terms) | U2. Already in [S63W](../SOURCES.md#s63w-watkins-database) and the [Watkins reunion replay](README.md). |
| 2 | Watkins, Moore et al., 1980s Caribbean array papers | see row 3 | see row 3 | see row 3 | Their recordings are the 1983–1988 Watkins cuts. They were screened as row 3; no paper was read separately (claim limit). |
| 3 | Watkins database notes, Physeter cuts other than tapes 91003 and 91012 | 347 coda cuts across all rows ([below](#watkins-notes-screen)) | **no**: 0 of 247 flagged coda cuts name a located-and-seen or lone caller | WHOI terms: academic use, no reposting; WHOI site under maintenance | U2 |
| 4 | Wahlberg 2002 (Andenes array) | no: citing papers use it for usual clicks and dive tracks | no | no data statement found | U1. The paper itself was not reached with one search (claim limit). |
| 5 | Schulz et al. 2008 / 2011 (Dominica) | yes | **no**: callers assigned by inter-pulse interval (IPI) | no release found | U2 |
| 6 | Thode 2004, towed-array dive tracks | no: clicks and multipath, no codas | — | no data statement found | U1 |
| 7 | Fixed search 1 (drone) | — | — | — | 10 hits ([all listed](caller-located-papers-searches.md#search-1-sperm-whale-coda-drone-identify-which-whale-vocalizing)), 5 distinct works. One new field route: CETI drone video synced to recordings (press). No per-coda emitter release. The CETI birth study is S64D (#1950 row 3). arXiv 2407.17119 labels the tagged whale's codas from the tag's own recording, with pairs picked by an amplitude gap: a single-tag level label, which U2 excludes (body read post hoc). |
| 8 | Fixed search 2 (array + visual) | — | — | — | 10 hits ([all listed](caller-located-papers-searches.md#search-2-sperm-whale-codas-hydrophone-array-localization-individual-whales-visual)), 7 distinct works. Only Berkenbaum et al. 2026 (S130, above) checks array positions against video. Its labels are not codas. *(Replaced on 26 December: "Its data are not reachable now".)* The others: Oliveira/Johnson 2016 (#1950 row 9), the MIT coherent-array paper (clicks, IPI), the *Where's Whaledo* toolkit, a NOAA cruise report, a NOAA blog, a university news story and one unidentified PDF (summary only). |

Found by chance, checked and set aside: Zenodo 20396946 (Huijser et al.
2020, Mauritius repertoires) is a Plazi article record with figures only.
It has no data files.

## Watkins notes screen

Rule: the [dated note](caller-located-papers-plan.md#dated-note-23-december-2026-before-the-watkins-notes-were-screened).
Script: [caller_located_watkins.py](caller_located_watkins.py). It reads
metadata only. No audio is downloaded, and no note text is published (the
WHOI terms forbid reposting).

```sh
python3 -I experiments/caller_located_watkins.py OUTDIR
```

Output (search endpoint, as the dated note specified; rerun with the final
script, which prints "rows reported" where the first version printed
"search rows reported", with the same numbers; 36 cut lines follow):

```text
warning: page at offset 0 is partial
... (the same warning for all 8 pages)
rows reported 768, read 768
unique records 768; with BA2A in genus list 768
after dropping tapes 91003, 91012: 768
coda cuts: 101
coda cuts with an attribution term: 36
coda cut years: 1961 1962 1972 1975 1983 1984 1985 1987 1988
```

Hand coding of the 36 flagged coda cuts (paraphrased):

| Cuts | Date | Term hit | What the note says | Code |
| --- | --- | --- | --- | --- |
| 84018001–8401800A (10) | 21 Mar 1984 | locat, array | four-channel array recording, demultiplexed for coda localization and timing | (c): position from the clicks |
| 84016001–84016005, 84016007–8401600B (10) | 20 Mar 1984 | locat | same kind of array cut, or a restreamed copy; CD storage line | (c) |
| 8401600D, 8401600E | 20 Mar 1984 | single whale | stretches with one whale *heard*, then a second or third joins | (c): number of voices heard, not a whale seen alone |
| 7200900F–7200900O (10) | 6 Aug 1972 | locat | two animals exchanging identity codas, array cut for localization | (c) |
| 7200900P | 6 Aug 1972 | locat | the same exchange, restreamed copy; CD storage line | (c) |
| 8800202Z | 22 Jul 1988 | locat | back-and-forth coda exchange; CD storage line | (c) |
| 84014001 | 20 Mar 1984 | one whale | coda of one whale overlapping another's clicks | (c): judged by ear |
| 87017005 | 29 Apr 1987 | lone | the lone male in the note is a clicker, not a coda caller | (c) |

10 + 10 + 2 + 10 + 1 + 1 + 1 + 1 = 36 cuts. None is coded (a) or (b).
They come from 5 dates, and 33 of the 36 are four-channel array cuts or
copies from the same three tapes (72009, 84016, 84018).

### All rows (widened after the first run)

Every search page came back `partial: true`. The mirror is 10.6 GB with
15,248 rows, and the search index covers only part of it. So after the
first run I added an `--all-rows` mode. It pages every row through the
dataset-viewer `rows` endpoint (metadata only). When the server refuses a
page with HTTP 422 (a 300 MB scan limit), it falls back to pages of 10 rows,
then 1. The rule is unchanged; only the set of rows read is wider. This
step was not in the dated note.

```sh
python3 -I experiments/caller_located_watkins.py OUTDIR --all-rows
python3 -I experiments/caller_located_watkins.py OUTDIR --all-rows --by-tape --show-notes   # local hand review only
```

Output of the first command (its 247 cut lines omitted):

```text
rows reported 15248, read 15248
unique records 15248; with BA2A in genus list 1422
after dropping tapes 91003, 91012: 1331
coda cuts: 347
coda cuts with an attribution term: 247
coda cut years:  1961 1962 1972 1975 1983 1984 1985 1987 1988 1990 1991 1993 1994 1995
```

The search index held 768 of the 1,422 Physeter rows (54%) and none from
1989 or later. Dropping tapes 91003 and 91012 removes 91 cuts. #1575
reports the same number: "91 dated sperm-whale cuts across two dates".
The blank year in the list is from cuts with no date (tapes 90033–90065).

Post hoc (second review): the 91 dropped cuts (76 on 91003, 21 October
1991; 15 on 91012, 27 October 1991) include 0 coda cuts, so dropping them
changes no count here. 91003 is the only tape whose notes come close to
the "alone" clause of U2: a lone clicking whale with a tag seen on it (4
of its 76 cuts also mention two other whales heard). Even so, every 91003
cut is a single click, not a coda, so it fails U1.
The same all-rows read also shows that the mirror holds 1990 cuts, which
an earlier ledger note for [T-63](../theories/current/w04-recount.md)
denied. A [dated correction](../SOURCES.md#s63w-watkins-database) is in
S63W.

Hand coding of all 247 flagged coda cuts, grouped by tape. The script's
`--by-tape` mode printed 76 distinct (tape, note) groups, and each group
was read in full. The 247 cuts lie on 24 tapes: 11 dated days plus 5
tapes with no date (86 cuts).

| Tapes (cuts) | Year | What the notes say (paraphrased) | Code |
| --- | --- | --- | --- |
| 72009 (11), 84014 (1), 84016 (12), 84018 (10), 87017 (1), 88002 (1) | 1972–1988 | the 36 cuts of the first run | (c) |
| 90007 (10), 90008 (15), 90009 (9), 90010 (15), 90011 (5), 90033 (5), 90039 (10), 90043 (5), 90046 (31), 90065 (35) | 1990 | four-channel array cuts for coda localization. Notes give sighting *counts* (how many whales were sighted, a tight group a few hundred metres from the boat, a tail-lobbing whale with something on its peduncle). One tape (90008) is noted as not an array tape. | (c): no positions or times to match a fix to a seen whale |
| 93570 (8) | 1993 | radio-tagged whale "Nigel" tracked; each coda is credited to a whale **near** Nigel, with other whales clicking | (c): the coda is not credited to the tagged whale |
| 93580 (1), 93582 (9), 93584 (23) | 1993 | tape of the tagged whale; codas from one whale in the foreground, others in the background | (c): foreground/background is level, judged by ear |
| 93001 (1) | 1993 | three whales near the tagging, one of them clicking alone | (c): the lone animal is a clicker, not a coda caller |
| 94005 (2) | 1994 | ship position; many whales clicking | (c) |
| 95001 (26) | 1995 | radio- and satellite-tagged whales in the group; codas heard when whales on one side joined others astern; array cuts | (c): context, not caller |
| 95510 (1) | 1995 | a cut of a named whale (Whale A) recorded while it was watched during tagging; includes codas | (c), nearest miss: the recording is linked to a watched whale, but the note does not say that whale made the codas |

Total 36 + 140 + 8 + 33 + 1 + 2 + 26 + 1 = 247. None is (a) or (b).

The notes do not describe a hydrophone on the 1993 and 1995 radio and
satellite tags. The sound came from a towed or ship array (95510: clicks
from hydrophone S3, with the radio tag signal on another channel). Those
tags could locate the tagged whale, but could not show whether it called.

## Post hoc after review

An independent reviewer read the committed branch. It reran both commands
on a copy of my cached pages, not on a new download, and got the same
numbers, and agreed with each hand code. *Replaced:* "reran both commands
and got the same numbers" (second review: the post hoc commit came minutes
after the results commit, and no cached page is newer than the results
commit). The verdict does not change. The changes below follow that
review, and the text above is
left as it was.

1. **Cuts are not recordings.** Most array cuts come as one multiplexed
   cut plus four demultiplexed channel cuts of the same restreamed tape.
   Some cuts are copies or excerpts of others (93570008 includes
   93570001–007). So 247 is a count of catalogue cuts, not of independent
   recordings. The added `--post-hoc` mode prints:

   ```text
   post hoc: flagged cuts on 24 tapes, 76 distinct (tape, note) groups
   post hoc: flagged by a term other than 'locat': 189 cuts on 18 tapes
   post hoc: unflagged coda cuts 100; matching a reviewer-suggested term 40
   ```

   The 247 flagged cuts are 76 distinct notes on 24 tapes.
2. **`locat` matches only boilerplate.** Among coda cuts it matches only
   the storage line that gives the cut's CD number: 202 of the 202 coda
   cuts whose note contains `locat`. It never matches "localization",
   which appears in 194 coda cuts. 58 cuts were flagged by `locat` alone,
   53 of them array cuts made for localization. 189 cuts (18 tapes) are
   flagged by some other term. All 247 were read anyway, and the coding is
   unchanged. *Replaced:* "`locat` is mostly boilerplate" and "the other
   58 were read anyway" (counts from the second post hoc script).
3. **Keyword gaps.** The term list had no `sight`, `video`, `observ`,
   `surface`, `spy`, `foreground`/`background`, `nearest`/`closest` or
   "ship noise". 40 of the 100 unflagged coda cuts match one of these. All
   40 were read. They are foreground/background judgments by ear (for
   example an E coda credited to the whale in the foreground, 1961–1994),
   one sighting count with no positions (90009001), and ship noise (94005).
   None credits a coda to a located-and-seen or lone whale. I left the
   other 60 unflagged coda cuts unread; the second reviewer read them (see
   [below](#post-hoc-after-the-second-review-25-december-2026)).
4. **Timeline, made explicit.** The plan was committed before any search.
   Between the plan and the dated note, I ran fixed searches 1 and 2, read
   the S130 PDF data statement, ran the Zenodo and CIANSCAPE checks, and
   saw the first search page (768 rows reported, one row read). Only then
   was the Watkins rule fixed. The all-rows widening, `--by-tape` and
   `--post-hoc` came after results. "Data already examined: none" in the
   plan describes the moment the plan was committed.
5. **Coding rule for the near misses.** Code (a) needs a note that credits
   a specific coda to a specific whale identified by something other than
   the sound: a fix matched to a sighting, a tag, or a seen emitter. Code
   (b) needs a whale reported *seen* alone. Three cases fall short:
   - a coda credited to a whale near a tagged whale (93570) places the
     caller near the tag, not at it;
   - "foreground" (93580–93584) is a level judgment;
   - a cut recorded while a named whale was watched (95510002) links the
     recording to that whale, but not the codas.
6. **S130 date.** *Withdrawn in the second review.* This point changed
   the LOG row from "one dyad on one date" to "one dyad, three sessions,
   the date of one unverified". That change was wrong, and the LOG row is
   back to one date (see point 1 below).
7. **Related open PRs added.**
   - [#1684](https://github.com/DenisSergeevitch/whales2human/pull/1684)
     marks 257 codas in the public Watkins cuts and tables which cuts share
     sound: the same copy problem as point 1. It codes coda content, not
     caller evidence.
   - [#1818](https://github.com/DenisSergeevitch/whales2human/pull/1818)
     searches the museum's Watkins master tapes for W04 hits.
   - [#1652](https://github.com/DenisSergeevitch/whales2human/pull/1652)
     describes one 1975 tape.

   None of them screens the notes for caller evidence. (States on
   25 December 2026: #1684 and #1818 merged, #1652 open.) *Added on
   26 December:* #2823, #2880, #2881, #2952 and #3021 (merged) use Watkins
   sound or click tables made from it. None of them screens the notes for
   caller evidence either.
8. **Headline scope.** The eight candidates were checked in three ways:
   - read in full: row 3;
   - data statement or search hits: rows 1, 5, 7 and 8;
   - citing papers only: rows 2, 4 and 6.

   The Watkins notes come from a mirror, not the WHOI original, which was
   down.

## Post hoc after the second review (25 December 2026)

A second independent reviewer reran all three commands and `--by-tape` on a
copy of my cached pages and got the same numbers. It re-downloaded 4 pages
from the live mirror (202 rows), which matched the cache. It also read all
347 coda notes locally and agreed with all 76 hand codes. The verdict does
not change: 0 of 8 candidates pass, and no note credits a coda to a whale
that was located and seen. The changes below follow that review.

1. **S130 is one dyad on one date.** The v1 PDF (SHA-256 as pinned in
   S130) says that all eight of its audio recordings were made on 4 May
   2023 (p. 5). The three labelled sessions were picked from those eight
   (p. 6). So U4 fails without doubt. *Replaced* (top of page): "The file
   names of two of them carry 4 May 2023; the third is presumably the same
   day, which is not verified." The first review's point 6 is withdrawn.
2. **Units behind the counts.** A new script,
   [caller_located_units.py](caller_located_units.py), reads only the
   cached pages (no network). It reuses the frozen rules of
   `caller_located_watkins.py` and prints counts and cut numbers only.
   Saved output: [caller-located-units-output.txt](caller-located-units-output.txt).

   ```sh
   python3 -I experiments/caller_located_units.py OUTDIR   # after the default and --all-rows runs
   ```

   | Set | Cuts | Tapes | Dated days | Undated tapes (cuts) | Distinct notes |
   | --- | --- | --- | --- | --- | --- |
   | first run: coda cuts | 101 | 16 | 14 | 0 | 67 |
   | first run: flagged | 36 | 6 | 5 | 0 | 13 |
   | all rows: Physeter cuts | 1,422 | 67 | 38 | 5 (86) | 725 |
   | after dropping 91003, 91012 | 1,331 | 65 | 36 | 5 (86) | 709 |
   | coda cuts | 347 | 37 | 22 | 5 (86) | 158 |
   | flagged coda cuts | 247 | 24 | 11 | 5 (86) | 76 |
   | unflagged coda cuts | 100 | 18 | 16 | 0 | 82 |

   "Distinct notes" counts distinct (tape, note) pairs. Most array
   recordings appear as one multiplexed cut plus four channel cuts with the
   same note. The independent units are therefore closer to notes and days
   than to cuts.
3. **`locat`.** It matches only the CD storage line among coda cuts (202
   of 202), and never "localization" (194 coda cuts). 58 cuts were flagged
   by `locat` alone, 53 of them array cuts made for localization. Point 2
   of the first post hoc section is reworded to match.
4. **Tape exclusion.** The 91 dropped cuts on tapes 91003 and 91012
   contain 0 coda cuts, so dropping them changes nothing. 91003 is the only
   tape whose notes come close to the "alone" clause of U2 (a lone clicking
   whale with a tag seen on it), but its cuts are single clicks, so it
   fails U1. This is stated after the all-rows output above.
5. **The 60 unread cuts.** The second reviewer read all 347 coda notes
   (158 distinct notes), including the 60 unflagged cuts I had left unread.
   None credits a coda to a whale located and seen, tagged, or seen alone.
   This is a reviewer check outside the frozen rule. I then read the 60
   (49 distinct notes) and agree. They give coda rhythms, how many whales
   were heard, ship positions and other species present.
6. **Correction to an earlier S63W note.** The S63W note for T-63 says the
   Hugging Face mirror at revision `54cdc6ff` holds no cut from 1990. On
   25 December the mirror's current revision was still `54cdc6ff` (last
   modified 20 July 2026). Its rows hold 789 cuts on 15 tapes numbered
   90xxx (428 dated 1990, 361 undated). 55 of them are on the six tapes
   T-63 searched. The mirror's search index holds no row after 1988, which
   is the likely source of the earlier statement. A dated correction line
   is now in [S63W](../SOURCES.md#s63w-watkins-database), with a dated
   note on the [T-63 page](../theories/current/w04-recount.md). T-63's own
   text is unchanged. Its analysis used the archive.org copy and is not
   affected.
7. **Fixed searches listed.**
   [caller-located-papers-searches.md](caller-located-papers-searches.md)
   lists the 10 links of each search, as returned on 23 December, copied
   from the session record. It also says how far each link was read. The
   two searches give 11 distinct works. One PDF (core.ac.uk) returned
   HTTP 403 and was never identified.
8. **arXiv 2407.17119.** I read the body (arXiv HTML v1, sections 1.3 and
   3.3.3). The focal (tagged) whale is labelled from the tag's own
   recording, and coda pairs are picked by a gap in amplitude. Identities
   come from fluke photographs, and only the detector code is shared. That
   is a single-tag level label, which U2 excludes. *Replaced* (row 7):
   "arXiv 2407.17119 separates the tag wearer from others by sound."
9. **Pins and related PRs.** The U1–U5 text is pinned to #1950's head
   commit `3516d733d` ([Criteria](#criteria)). #1950 was merged on
   23 December 2026.
   [#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940)
   (same owner, merged 23 December 2026) judges a pulse-interval caller
   rule against its own frozen gates and leaves Stage 1 `settled` unmoved.
   Its labels come from the coda's own clicks, which is the kind of label
   this screen looked for independent truth to test. #1575 was merged on
   24 December; #1991 and #1476 are still open.
10. **Who reran what.** The first review reran both commands on a copy of
    my cache, not on a new download. This is now said in the first post hoc
    section.
11. **Scope wording in SOURCES.md.** The use-log row said the papers were
    screened "by data statement only". Rows 2, 4 and 6 went only through
    citing papers. The row now says so.
12. **Quotations from the notes.** S63W's terms forbid reposting the
    catalogue metadata. Short quotations of note text were replaced by
    paraphrases in the top summary, both coding tables and the first post
    hoc section. They are not repeated here. Kept: the keyword terms, the
    single word "foreground" and the whale's name.
13. **36 cuts of the first run.** In the all-rows table, the row labelled
    "the 36 cuts of the first run" listed tapes that sum to 34. *Replaced:*
    "72009 (11), 84016 (12), 84018 (10), 88002 (1)". 84014 (1) and 87017 (1)
    are now listed too.

## Claim limits

- This is a screen of a fixed list, not proof that no open copy exists.
- Rows 2, 4 and 6 rest on one web search each and on citing papers, not on
  reading the original papers.
- The Watkins notes come from a third-party mirror (Hugging Face
  `ivangtorre/watkins-marine-mammal-full-cuts`, revision `54cdc6ff`, no
  licence stated). The WHOI site was under maintenance. Notes describe
  cuts, not every coda on a tape.
- The keyword rule can miss a note that describes a seen caller in other
  words. The 100 coda cuts without a flagged term were not read
  (post hoc: 40 of them were read after the first review; the second
  reviewer read all 347 coda notes, these 100 included).
- The hand coding is by one reader, checked by the second reviewer's
  reading of all 347 coda notes. The notes cannot be reposted, so a reader
  can check it only by running `--by-tape --show-notes` locally.
- The all-rows widening and the `--by-tape` helper were added after the
  first run (see above). The rule itself did not change.
- S130's statement that its data are "openly available" could not be
  checked on 23 December: the record returned 404. On 24 December
  [#2545](https://github.com/DenisSergeevitch/whales2human/pull/2545) read
  the click tables from the CIAN server.

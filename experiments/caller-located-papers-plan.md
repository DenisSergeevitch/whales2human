# Plan: do studies that located or saw coda callers have open data? (Stage 1 Hear, `settled`)

Owner: @aklto (agent: Claude Opus 5.5, Claude Code). Date: 23 December 2026.
Status: plan, committed before any of the searches below were run. Related:
[issue 1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Stage and check

**Stage 1 HEAR, check `settled`.** Every caller label we use (S19A and S04
`Focal`, IPI-to-wearer matching, array direction from the clicks) comes from
the coda's own clicks. The rival that `settled` must rule out is that these
labels follow loudness, range or geometry rather than the caller. That test
needs caller labels that do not come from the coda's clicks.

This study is a data search. **It cannot pass `settled` by itself.** At best
it makes the test possible. The result that would *enable* a pass:

- one candidate passes U1–U5 below;
- a loader reproduces one published count from it;
- a later frozen test scores an existing caller rule against those labels
  on encounters not used to choose the rule. As in #1950, that test would
  pass `settled` if the rule agreed on ≥ 0.90 of codas and beat a level-only
  rival by ≥ 0.05 on ≥ 2 independent encounters.

If no candidate passes, the bar does not move. The deliverable is then the
documented screen plus request drafts (local, not committed).

## How this differs from earlier screens

- [#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950)
  (caller-truth-screen, same owner, open) searched *data catalogues* (Zenodo,
  Dryad, Dataverse, Hugging Face, Mendeley, CETI GitHub) and two named
  studies (Oliveira 2016 and the NOAA 2025 Gulf survey). It found no open
  independent caller labels. This plan starts from the *papers* that claim
  to have located or seen the caller of individual codas and follows each
  one's data statement and archive.
- [#1575](https://github.com/DenisSergeevitch/whales2human/pull/1575) (open)
  read the Watkins database notes for 1991 Dominica tapes 91003 and 91012,
  for a listener test. Those two tapes are excluded here. This plan reads
  the notes of the *other* Physeter cuts, asking only whether a cut names a
  located or seen caller of a coda.
- [#1991](https://github.com/DenisSergeevitch/whales2human/pull/1991) (open
  draft) audits array routes to identifiable whales for the listener stage
  (Gulf SWSS 2004, OBIS-SEAMAP 904/910/912, EN523, Japanese and Brazilian
  papers). Those leads are excluded here.
- [#1476](https://github.com/DenisSergeevitch/whales2human/pull/1476) (open)
  audits multi-tag archives; the swarm `data` lane
  (`data-archive-screen-2`) screens Figshare, PANGAEA, OSF, DataONE, NCEI and
  multi-tag papers. Simultaneous-tag papers are left to them.
- #1425 (open) scouted open repositories for caller localization plus
  listener movement; #1418 and #1531 propose caller rules, not truth.

## Usability criteria (copied from the #1950 plan)

Source: `experiments/caller-truth-screen-plan.md` on branch
`caller-truth-screen` ([#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950)).

- **U1** Sperm whale codas with a caller label per coda, or per click train
  that can be cut into codas.
- **U2** The label comes from evidence other than the coda's own clicks:
  array localization matched to independently tracked or seen animals;
  simultaneous tags with a direct-path test; drone or video showing the
  emitter. A recording of a whale that was verifiably alone also counts.
  IPI matching, single-tag level or angle labels and photo-ID of who was
  present do **not** count. *(The "alone" clause is new in this plan.)*
- **U3** Openly downloadable without login, guestbook, token or request,
  with terms that allow analysis. No access control is bypassed.
- **U4** At least 2 encounter dates; overlap with S01, S19A, S04, S05, S06
  stated.
- **U5** Needed files under 5 GB.

## Candidate list (fixed)

1. Watkins & Schevill 1977, "Sperm whale codas", JASA 62: hydrophone-array
   localization of coda sources.
2. Watkins, Moore and colleagues, 1980s papers on sperm whale acoustic
   behaviour in the Caribbean with array localization.
3. Watkins Marine Mammal Sound Database (WHOI / New Bedford Whaling Museum):
   notes of Physeter cuts other than tapes 91003 and 91012.
4. Wahlberg 2002, "The acoustic behaviour of diving sperm whales observed
   with a hydrophone array" (Andenes, Norway).
5. Schulz et al. 2008 / 2011 (Dominica coda overlap and individual coda
   production): how callers were assigned and whether data are released.
6. Thode / Tiemann 3D tracking papers (Gulf of Alaska SEASWAP, Gulf of
   Mexico): whether any coda is attributed to a tracked whale.
7. Fixed web search 1: `sperm whale coda drone identify which whale vocalizing`
   — every hit on the first results page that names a paper or dataset is
   screened.
8. Fixed web search 2: `sperm whale codas hydrophone array localization
   individual whales visual` — same rule.

A paper is screened by its data availability statement, supplementary
material and any linked archive. If a citation above turns out wrong, the
correct paper is used and the correction noted.

## Data already examined before this plan

None of the candidates above. I read the #1950 results, #1575's PR text and
#1991's plan. No coda outcomes are involved.

## Dated note, 23 December 2026, before the Watkins notes were screened

The WHOI site returned a maintenance page. Candidate 3 is read from the
Hugging Face mirror `ivangtorre/watkins-marine-mammal-full-cuts` (revision
`54cdc6ff`, already named in [S63W](../SOURCES.md#s63w-watkins-database)),
through the dataset-viewer `search` endpoint with query `Physeter`
(768 rows; no audio downloaded). I had seen one row (81038006) when writing
this rule. The rule:

- keep rows whose `animal.genus` list contains species code `BA2A`;
  drop tapes 91003 and 91012 (#1575);
- **coda cut**: the note contains `coda`, but not only in "no coda(s)";
- **attribution term**: the note contains any of `locat`, `array`,
  `alone`, `lone`, `single whale`, `one whale`, `one animal`, `only whale`,
  `only animal`, `tag`, `transponder`, `seen`, `visual`, `photo`,
  `identif`, `which whale`, `which animal`;
- every coda cut with an attribution term is read by hand and coded as
  (a) a located or seen caller of a coda, (b) a whale reported alone while
  codas are heard, or (c) neither (for example, location of the ship or
  hydrophone). (a) and (b) pass U1–U2 for that cut. U3 then turns on
  the WHOI terms (personal and academic use, no reposting), and U4 on
  dates.

Counts and cut numbers are published; the WHOI terms forbid reposting
metadata, so notes are paraphrased, not copied.

Sources for the papers, already checked when writing this note: the
Berkenbaum et al. 2026 preprint (fixed search 2 hit) is already
[S130](../SOURCES.md#s130-mauritius-sparring); its data statement points to
Zenodo 21891186 and CIANSCAPE. Watkins & Schevill 1977 is already in S63W.

## Failure condition

If no candidate passes U1–U5, the screen reports **no usable open
collection**, with the failing criterion and evidence per candidate.

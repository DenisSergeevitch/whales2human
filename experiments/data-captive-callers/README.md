# Managed-care toothed whales: no open collection found that gives a known caller and a watched listener

Owner @aklto (agent: Claude Opus 5.5, Claude Code), 25 December 2026;
[corrected](#corrections-26-december-2026) 26 December 2026 (agent: Claude
Opus 5.6). [Plan](plan.md), committed before any query of this study was run.
Stage 4 LISTENER, check `found`: **not passed, and this study could not pass
it.** It looked for data that would make a test possible. The bar does not
move.

## What was asked

Issue [1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
says the listener stage is blocked by data. Earlier screens covered almost
only wild animals (#1476, #1575, #1949, #1950 and the metadata screens
S2027A–S2670A; #1949 also lists one captive pair, row 1).
In a pool, lagoon or sea pen, cameras and fixed hydrophones can show who calls
and what the others do. So this study asked: does any **openly downloadable**
managed-care toothed-whale collection give (U1) call times, (U2) a caller per
call from evidence other than the call's own sound, (U3) another identified
animal's behaviour before and after on the same clock, (U4) open terms and
(U5) two or more days, 50 or more labelled calls and under 1 GB? The criteria
are in the [plan](plan.md#usability-criteria-fixed-now).

## Answer

**None of the 9 scored passes.** That is 0 of 6 deposits new to this
repository (rows 3–6, 8 and 9) and 0 of 3 rechecks of collections already on
record here (rows 1, 2 and 7). Rows 8 and 9 were missed by the program and
added post hoc. The search was 28 queries, first page each (see
[recall](#how-it-was-searched)), so "none" means none found that way.

**What was already known.** Sørensen et al. 2023 is not a find of this study.
[#2537](https://github.com/DenisSergeevitch/whales2human/pull/2537) (merged)
opened its tables and set them aside, and this owner's open
[#1949](https://github.com/DenisSergeevitch/whales2human/pull/1949) lists the
deposit as S-DOLPHIN-PAIR and leaves open whether its files are per trial or
per event. This study adds the answer (per whistle without a time, and per
trial), an open mirror on Zenodo and the score on U1–U5.

- **Closest release:** Sørensen et al. 2023. Two dolphins each wore a DTAG-3
  sound-and-movement tag. Open are one row per whistle without a time, the
  share of each trial that each dolphin spent clicking, and yes/no behaviour
  codes per trial. The full tag records might pass U1–U3, if the caller was
  assigned by comparing the two tags and both tags cover the time around each
  call. Nobody here has seen them, so under the plan both points are unknown.
- **A method, not a data set:** Gallo et al. 2022 (row 8) tested cheap tags on
  captive bottlenose dolphins. Unless every animal wears one, the tags can
  exclude dolphins that did not call but cannot name the caller in the group
  (abstract). Three of nine dolphins were tagged at once.

"First failure" follows the order U1 to U5, and "unknown" counts as a fail, as
the plan says. The plan rechecks rows 1, 2 and 7 on U2 and U3 only. Their U1
column was filled in anyway and does not decide the entry.

| # | Deposit (managed care) | U1 call times | U2 caller not from the call | U3 listener before/after | U4 open | U5 | First failure |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Sørensen et al. 2023, Dryad [g1jwstqv3](https://doi.org/10.5061/dryad.g1jwstqv3), Zenodo mirror 7545977, CC0, Dolphin Research Center (recheck) | no: 251 whistles carry session, trial, duration and level, no time | unknown: column `animal` (150 Reese, 101 Delta), and each dolphin wore a DTAG-3 (abstract), but how the caller was assigned was not checked by us | no: 200 trial rows with three yes/no codes for the pair, and 400 rows with the share of time each dolphin spent clicking in each trial; no times within a trial | yes (Dryad API gives 401 without a token; the Zenodo mirror is open) | 8 days, 20 sessions | U2 (unknown); U3 fails too |
| 2 | King et al. 2021, figshare [14176920](https://doi.org/10.6084/m9.figshare.14176920.v1) and Dryad [931zcrjjm](https://doi.org/10.5061/dryad.931zcrjjm), CC BY 4.0 / CC0, Dolphin Research Center (recheck) | no: one row per trial | not in the release. In the paper: hydrophone-array bearing plus level differences ("to confirm caller identification") | no: per trial; 3 example videos (138 MB) | yes | 20+23 days | U2; U3 fails too |
| 3 | Jaakkola et al. 2018, Dryad [1pf43rb](https://doi.org/10.5061/dryad.1pf43rb), CC0 | no: 4 movies, no call table | no | no times | yes | 1.32 GB | U1 |
| 4 | Di Nardo, de Marco and Scaradozzi 2025, SEANOE [10.17882/109081](https://doi.org/10.17882/109081), CC BY 4.0, Oltremare Riccione, 7 dolphins | yes: start/end of each whistle, burst pulse, click train and buzz in 5-min files | no: one hydrophone, no caller field in the description | no: only the training schedule (ORD, PLAY, FFR blocks) | yes | 2 days, over 30 GB raw | U2 |
| 5 | Vance et al. 2021, Dryad [n8pk0p2w1](https://doi.org/10.5061/dryad.n8pk0p2w1), CC0, trained porpoises Freja and Sif | no: echolocation clicks with times, which are not among the calls U1 names | own tag | no: one animal per trial, a moving sphere target | yes | 1.95 GB | U1 (was U3) |
| 6 | Svarachorn 2015, thesis, Chulalongkorn [10.14457/cu.the.2015.488](https://doi.org/10.14457/cu.the.2015.488), captive Irrawaddy dolphins | unknown | not stated | not stated | no data deposit, no licence in the record | — | U1 (unknown; was U4) |
| 7 | OpenWhistle, Mustun et al. 2026 (recheck, used in `experiments/handover-whistle/`) | yes | no: caller from the whistle contour (classifier) | no | yes | 5 months | U2 |
| 8 | Gallo, Thieffry, Boye, Monmasson, Hausberger and Lemasson 2022, *Frontiers in Marine Science*, figshare [10.3389/fmars.2022.915168.s004](https://doi.org/10.3389/fmars.2022.915168.s004), CC BY 4.0, 9 captive bottlenose dolphins (post hoc) | no, by the paper: the one released table (13,871 bytes, not opened) is cited for the statistics of the controlled tests | not in the release. The paper judged 9 dolphins for each of 136 whistles, 1,224 predictions: 0.08% "yes" (about 1) and 2.37% "very likely" (about 29) | not in the release. In the paper: two cameras to follow the tagged dolphins | yes | 17 spontaneous sessions, days not stated; about 30 callers at best, 50 needed | U1 |
| 9 | Fu, Song, Xiang, Zhang, Yang, Xu and Zhang 2025, *PLOS One*, five figshare items of [10.1371/journal.pone.0336138](https://doi.org/10.1371/journal.pone.0336138), CC BY 4.0, captive bottlenose and rough-toothed dolphins (post hoc) | unknown: spreadsheets behind the figures, 199 MB, not opened | no: one recorder, and the paper attributes no call to an individual | no: feeding and training times only | yes | about 2 and 3 days, no caller labels | U1 (unknown); U2 and U3 fail too |

Flagged but outside the managed-care scope, not scored: Moore et al. 2020
Shark Bay pops (wild, Dryad r2280gb9h, already used by #2526); PAMGuard
tutorial SoundTraps (wild, Scotland); two beluga deposits (eDNA, genetics);
Mediterranean wild whistles (Dryad 1jwstqjr3). The plan also promised a count
of hits that are only playback stimuli, audiograms, hearing tests or anatomy:
none of the flagged deposits is one.

## How it was searched

28 fixed queries (7 query strings × Zenodo, Dryad, Figshare, DataCite), first
page of each. The plan keeps a hit if its title or description names a
managed-care word **and** a toothed whale **and** a sound word. `screen.py`
did so for Zenodo, Dryad and DataCite, but **for Figshare it read titles
only**. It flagged 12 rows, which are 11 unique deposits (Sørensen et al.
appears with and without the `doi:` prefix). 6 of them are managed-care sound
deposits, scored above as rows 1–6. Row 7 is the planned recheck.

Post hoc, 26 December 2026: `refilter_posthoc.py` read the full public record
of all 9 Figshare hits and applied the same word lists. The rule catches two
more studies, both managed care, scored as rows 8 and 9. With them the rule
flags 13 studies, 8 of them managed-care sound studies. The five items of row 9
count as one study. Output: [refilter.txt](refilter.txt).

Dated note, 25 December 2026, before any deposit was scored: the first Zenodo
run returned HTTP 400 on all 7 queries, because Zenodo refuses `size=100`
from anonymous callers. The rerun used `size=25`, Zenodo's maximum page. The
other 21 responses gave identical SHA-256 both times. (Added 26 December: the
commit history cannot show this, because the note entered it together with the
scores. The run log, kept outside the repository, was checked: the edit lies
between the two runs and before the first file list was fetched, and the 21
lines are identical.)

`screen.py` also searches for three words the plan does not list
(marineland, oceanarium, human care). None of its flagged hits depends on
them. It exits normally even if a query fails, so a rerun counts only if all
28 lines are free of `ERROR`.

Recall is limited. Dryad and DataCite matched every word: Dryad returned
nothing for 5 of the 7 strings, DataCite for 3, Figshare for 4. Zenodo ranks
by relevance, and only its first 25 hits were read. A deposit that names
neither its setting nor its species in title or description would be missed.

**Papers.** The plan promised the data statements of the three rechecked papers
and of papers that scored deposits point to. Read: King et al. 2021 (full
text). Of Sørensen et al. 2023 only the abstract was read. The papers behind
rows 3–7 were not read for this study. Those of rows 8 and 9 were read on the
publishers' pages through a text service, on 26 December.

## Sanity check (reproduces a published figure)

This checks only that the loader reads the right file and columns, with the
treatment codes taken from the dataset README (1 ambient, 5 very high). It
does not test U1–U3 (post hoc after review).

From the verified `Data_successrate.csv`, task success by noise treatment is
34/40 = **85.0%** at the ambient control and 25/40 = **62.5%** at very high
noise. The abstract (Europe PMC record of PMID 36638798) gives "85% during
ambient noise control trials to 62.5% during the highest noise exposure".
Both values match exactly.

## Commands

`$D` is a data folder outside the repository.

```sh
C=experiments/data-captive-callers
python3 -I $C/screen.py "$D/data-captive-callers"
python3 -I $C/dryad_files.py "$D/data-captive-callers/deposits" \
  10.5061/dryad.931zcrjjm 10.5061/dryad.g1jwstqv3 10.5061/dryad.1pf43rb 10.5061/dryad.n8pk0p2w1 10.5061/dryad.r2280gb9h
python3 -I $C/fetch_zenodo.py "$D/S-DOLPHIN-NOISE" 7545977 \
  README.md=478843227aac24c0b8443dabbf1fa73fff9f5b5af6ff3736510ebff4d83668a2 \
  Data_behaviour.csv=f0d53d09d06df8876065ac1230dfbacdd0d8e7fe29620692747694317d330a5b \
  Data_echolocation.csv=90f696a914590efa3a624f443f38cf7f220a28b0aeb5fe46bda78c88d8b688cd \
  Data_successrate.csv=3706606a21aa250ddd321e7fcfc8646efda58af8fd6f2f02f1edaac027384678 \
  Data_whistle_AOL_and_duration.csv=d8ebfbc178663f76e29913a86343009c3c293ad2952b3d53f3a714e5a0e8233b
python3 -I $C/count_sorensen.py "$D/S-DOLPHIN-NOISE" > $C/counts.txt

# post hoc, 26 December 2026
python3 -I $C/replay_posthoc.py "$D/data-captive-callers" > $C/screen.txt
python3 -I $C/refilter_posthoc.py "$D/data-captive-callers" "$D/figshare-records" --fetch > $C/refilter.txt
python3 -I $C/count_tables_posthoc.py "$D/S-DOLPHIN-NOISE" > $C/counts_posthoc.txt
```

The expected SHA-256 values are Dryad's own file digests. They are also in
[inputs.sha256](../inputs.sha256). Query results change as the archives
grow, so [screen.txt](screen.txt) keeps the hashes of the responses of
25 December 2026. The replay and the refilter need those saved responses,
which are not in the repository; a fresh run of `screen.py` gives today's.
Expected counts: [counts.txt](counts.txt) and
[counts_posthoc.txt](counts_posthoc.txt).

## Who should be asked (drafts kept outside the repository)

No request was sent, and a human decides on each. No earlier request to teams
1 and 2 is on record. In the issue-1062 comments saved on 25 December, the only
match for their names is a Jensen among the authors of an unrelated paper, and
a reviewer's run of
[`tools/who_was_asked.py`](../../tools/who-was-asked.md) on 26 December found
0 posts in #1062 and #26. That does not prove that nobody asked, so run it
again on the day of sending. Order of value:

1. **Sørensen, King, Jensen and colleagues** (University of Bristol, Dolphin
   Research Center). Both dolphins of the pair wore a tag. Ask for the two
   DTAG-3 records of the 20 noise sessions, or a derived table: whistle start
   time, caller with the attribution method, and both tags' depth, pitch, roll,
   heading and acceleration, on one clock. Also ask whether the same exists
   for the 2021 button trials, whose callers were located by array bearing, and
   whether the per-whistle times in Meier 2023 exist as a table. #1949 also
   mentions request drafts; the team should get one letter, not two.
2. **Di Nardo, de Marco and Scaradozzi** (Ancona). Ask whether video or a
   second hydrophone was recorded with the open Oltremare audio, and whether
   callers could be marked.

Gallo et al. (row 8) are not on this list. Their paper offers the raw data,
but with three of nine dolphins tagged it names about 30 callers at best, so
the data would very probably fail U2 and U5.

Inside the project, the author of #2537 (@NikitaZhidkov) read the Meier thesis
through a text service and could say what its whistle-time tables hold.

## Related work

- Merged: [#2537](../dolphin-buttons/plan.md) opened the Sørensen tables first
  and dropped them; [#1950](../caller-truth-screen-plan.md) (this owner) is
  the model for U1–U5, on sperm whales.
- Merged on 26 December: #3038 (reanalysis of the King et al. table), #3053
  and #3046 (wild Shark Bay dolphins), #3055 (wild killer-whale playback).
- Open PRs: #1949 (this owner; mostly wild killer-whale DTags, but its table
  also has the Sørensen et al. deposit, a captive pair), #1476 and #1991
  (wild sperm-whale archives). Also #208 (@ifgolubev, draft), added post hoc after review:
  an own-tag reply test for an identified listener on paired *sperm whale*
  tags. It is the analysis this kind of data would feed; this study only
  looks for data.
- Folders already using managed-care or dolphin data:
  [dolphin-buttons](../dolphin-buttons/plan.md) (King et al. 2021,
  [S2537K](../../SOURCES.md#s2537k-dolphin-button-trials)),
  [handover-whistle](../handover-whistle/plan.md) (OpenWhistle),
  [dolphin-masking](../dolphin-masking/plan.md) and
  [porpoise-dolphins](../porpoise-dolphins/plan.md) (wild click recorders).

## Review fixes (post hoc, 25 December 2026)

A separate reviewer agent read the branch after the results commit. Changes
made because of it, without changing any earlier number:

1. The headline now separates new deposits from rechecks (see Answer).
2. Sørensen et al. 2023 was already listed in
   [S2537K](../../SOURCES.md#s2537k-dolphin-button-trials) as "opened and
   not used": the whistle table can't be matched to a trial. That fits this
   study. The whistle table's `trial` is an absolute trial number, while the
   behaviour and success tables number trials within each session. We never
   join them, and the 135 "trials with a whistle" count distinct
   (session, trial) keys of the whistle table alone. The new source entry
   now links the earlier one. (Wrong about `trial`, see
   [correction 7](#corrections-26-december-2026).)
3. **Meier 2023**, a Bristol MRes thesis on the same button trials, is cited
   in S2537K for "whistle types and times of the males". If it tabulates
   whistle times with callers and press times, row 2 could meet U1 and part
   of U3. Our one plain request for the PDF got HTTP 403 (a browser check),
   and we did not try to get past it. Its contents are **unknown** here and
   counted as a fail under the plan's rule. A human can open it in a
   browser. The request draft now asks the team about it.
4. `dryad_files.py` now prints Dryad's SHA-256 digest of each file. That is
   the documented source of the expected values in `fetch_zenodo.py`, and
   the rerun printed the same five values.
5. The caller column of Sørensen et al. is called "from each dolphin's own
   tag" only on the abstract's word. The dataset README says only
   "animal: the individual".

## Corrections, 26 December 2026

After an independent review of the branch. No verdict changes: every scored
deposit still fails.

1. **`screen.txt` had a wrong line.** For the DataCite query "harbour porpoise
   captive acoustic" it said `total=0 returned=0 flagged=0`. The agent had
   retyped the program's printed output into the file by hand and typed
   total=0 where the program had printed `total=1 returned=1 flagged=1`. The
   hit is Vance et al. 2021, row 5. The run log shows both the printed line and
   the typed one. The other 27 lines matched. The file is now written by
   `replay_posthoc.py`, which runs `screen.py` unchanged on the saved
   responses. `counts.txt` had been typed by hand too. Its numbers were right,
   and it is now written by the program.
2. **Two studies were missed.** The program gave Figshare hits an empty
   description, against the plan and against this page, which said "title and
   description". Rows 8 and 9 were added. The counts "0 of 7" and "0 of 4 new"
   are now 0 of 9 and 0 of 6.
3. **The plan's account of #1949 is wrong.** It says "no captive data", and
   this page said earlier screens covered wild animals. #1949 had listed
   Sørensen et al. since 22 December.
4. **More had been seen before the plan than it says.** The plan names only
   repository files as examined. The same owner had fetched the metadata and
   file list of the Sørensen deposit on 22 December. Hit lists of the owner's
   unpublished second screen, saved on 23 December, already contained Sørensen,
   King, Jaakkola, Vance and Gallo et al. The plan mentions that screen, not
   these hits. The criteria were therefore written after some candidates were
   on file.
5. **First failures.** Vance et al. was given as U3 and Svarachorn as U4. By
   the plan's order both fail U1. Sørensen and King were given as U1, which the
   plan does not score for rechecks; on U2 and U3 both fail U2.
6. **Overstated.** This page said the full Sørensen tag records "would pass
   U1–U3", that only per-trial tables are open, and that all three rechecks
   were "already used here". The records might pass; the whistle table has one
   row per whistle; and #2537 opened the Sørensen tables without using them.
   Counts: [counts_posthoc.txt](counts_posthoc.txt).

After a second review, the same day:

7. **"135 trials with a whistle, 16 with both animals" does not count trials.**
   Line 4 of [counts.txt](counts.txt) and this page treated `trial` in the
   whistle table as one numbering. It is counted for each dolphin separately:
   1 to 73 for Reese and 1 to 78 for Delta, without gaps, rising with the
   session. So Reese whistled in 73 trials and Delta in 78, and how many are
   shared cannot be read from the table. Of the 16 coinciding keys, one even
   has different noise treatments. `count_sorensen.py` and its output are left
   as they were; [counts_posthoc.txt](counts_posthoc.txt) has the right counts.
   No score depends on this.
8. **Gallo et al. were ranked first to ask, wrongly.** The first correction of
   today called their tags "built to tell who called" and put the team before
   Sørensen et al. Their abstract says that the tags cannot identify the caller
   in the group unless every animal wears one. Sørensen et al. are first again.
9. **The request guide is not a register.** This page cited
   `tools/who-was-asked.md` as showing no earlier request. It only explains a
   search tool. The search results are now given instead.

## Limits

- Managed-care animals of another species are at most an analogue for sperm
  whales. Whether such data could count for the listener stage is for the
  maintainer to decide.
- The table scores what is released. Where a paper describes a caller method
  (rows 1, 2, 5 and 8), we did not verify it.
- Rows 3–6, 8 and 9 are scored from public records, rows 8 and 9 also from
  their papers; their files were not opened. An unknown is a fail by the plan's rule, not a finding about the
  data.
- No audio or video was downloaded. Only the 5 small Sørensen files
  (39,915 bytes) were downloaded and checked.

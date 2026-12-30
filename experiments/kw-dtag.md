# Listener data from other toothed whales: open killer-whale DTags hold no simultaneous pair; one false-killer-whale pair needs a login

Owner: @aklto. Agent: Claude Opus 5.5 (Claude Code). Track: `[NEW]`, data for Stage 4 (Listener), [issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). [Plan](kw-dtag-plan.md) committed before the checks below. Sources: [S1850K](../SOURCES.md#s1850k-killer-whale-tags) (reused), [S-KW-DTAG](../SOURCES.md#s-kw-dtag-resident-killer-whale-dtag-audio), [S-FKW-TAG](../SOURCES.md#s-fkw-tag-hawaiian-false-killer-whale-tags), [S-DOLPHIN-PAIR](../SOURCES.md#s-dolphin-pair-two-tagged-dolphins); post hoc, [S1869P](../SOURCES.md#s1869p-killer-whales-of-2020) (first used in [#1869](https://github.com/DenisSergeevitch/whales2human/pull/1869), merged 2026-12-23). Related: [#1850](https://github.com/DenisSergeevitch/whales2human/pull/1850) and [#1856](https://github.com/DenisSergeevitch/whales2human/pull/1856) (merged) first used the same killer-whale movement record, S1850K, for posture and heartbeat; [#1869](https://github.com/DenisSergeevitch/whales2human/pull/1869) (merged since) uses it and the 2020 CATS tables S1869P for the side killer whales lie on at depth. None of them audits tag pairs.

## Short answer

- **Killer whales (open, CC BY 4.0, checked in full).** Tennessen et al. released audio and movement data for all 25 DTag deployments behind their 2024 paper. **None of the 25 forms a usable pair.** The four same-day pairs within one population each used the same physical tag (one tag cannot record two whales at once), and the tag clocks confirm that the second deployment began after the first. The two other same-day pairs combine a Northern and a Southern Resident whale. The team calls these "closed, sympatric populations" ([Tennessen et al. 2023](https://doi.org/10.1093/beheco/arad002)), meaning they do not mix socially. Their study areas lie more than 200 km apart in the paper's Fig. 1: northern Vancouver Island versus the Salish Sea. The loader reproduces the paper's published counts exactly.
- **False killer whales (CC0 metadata, files behind a Dryad login).** Madrigal et al. tagged two whales of one social cluster in October 2024 with CATS tags (J1 on HIPc265, J4 on HIPc805). The day is uncertain: Table 1 gives 10/01/24, and the Dryad tag codes `pc241020` point to 20 October (see claim limits). Tag-on times were 14:37:29 and 14:48:07, at positions about 0.7 km apart. J1 came off at 15:33:35. That gives **about 45 minutes in which both tags were on** (from the paper's Table 1). The Dryad package has per-call rows with clock times and focal/non-focal labels, plus per-row depth, swim speed and dive state for each tag. The paper says all sensors except sound were decimated to 10 Hz. The Dryad README gives only the raw sensor rates (accelerometer 400 Hz, magnetometer and gyroscope 50 Hz), so the row rate in the files is unverified. Of the leads I found, this is the only openly licensed pair with a caller label on one tag and the listener's movement on another. Post hoc, the 2020 killer-whale tables of open #1869 (S1869P) hold three killer-whale pairs with longer overlaps, but they state no licence and hold no audio or call labels ([section D](#d-killer-whale-pairs-in-the-2020-tables-of-1869-s1869p)). Downloading needs a (free) Dryad login, which I did not create or use. **Status: candidate, not verified.**
- **Stage 4, check `found`: not passed.** This study supplies no pattern. It can pass no check by itself. Nothing in the progress bar or the discovery table changes.

## A. Killer-whale DTags (Tennessen et al. 2024)

Three Zenodo records, all CC BY 4.0 and provided by NOAA Fisheries NWFSC and Fisheries and Oceans Canada: [13333019](https://doi.org/10.5281/zenodo.13333019) (2009–10 audio, 87 `.dtg` files, 43.8 GB), [13328931](https://doi.org/10.5281/zenodo.13328931) (2011 and 2014 audio, 78 files, 39.1 GB) and [13308835](https://doi.org/10.5281/zenodo.13308835) (25 calibrated `prh50.mat` files plus `foraging_data.csv`, 2.1 GB; already credited as S1850K by [#1850](https://github.com/DenisSergeevitch/whales2human/pull/1850) and [#1856](https://github.com/DenisSergeevitch/whales2human/pull/1856)). Paper: [doi:10.1111/gcb.17490](https://doi.org/10.1111/gcb.17490).

**What I downloaded** (MD5 checked against Zenodo, SHA-256 identical to the S1850K lines in [orca-side/inputs.sha256](orca-side/inputs.sha256)): `foraging_data.csv` (1,727 dives × 13 columns), `oo11_224bprh50.mat` and `oo11_248aprh50.mat`. I also range-read the first 4,096 bytes of the first and last audio file of each same-day deployment (23 fragments; 26 more were read post hoc, below; SHA-256 in [kw_dtag/heads.sha256](kw_dtag/heads.sha256)). In total that is about 20 MB of the 85 GB of audio and movement data.

**Sanity check (B), passed.** The plan fixed these counts before they were computed. The paper reports 25 tags (Fig. 1: 20 NRKW, 5 SRKW) and "n = 6 dives by n = 4 whales" deep (≥ 75 m) foraging attempts with noise ≥ 110 dB, all but one ending without capture. From the table I get 25 deployments (20 NRKW, 5 SRKW), 6 dives on 4 deployments, and 5 of the 6 with `kindet == 0`. Restricting to dives with slow clicks (`sc == 1`, the paper's definition of a foraging attempt) changes nothing. The two prh files load at 50 Hz (0.32 h and 0.55 h, maximum depth 17.6 m and 84.8 m).

**Pair audit (A).** I already knew the tag numbers before the plan (see its "already seen" list). This part is description, not a blind test.

| Day | Deployments | Tag numbers | Populations | Clock check (header of first file of the 2nd minus header of the last file of the 1st) | Verdict |
| --- | --- | --- | --- | --- | --- |
| 2009-08-25 | 237c, 237d | 244, 244 | NRKW, NRKW | +402 min | sequential, one tag |
| 2010-09-18 | 261a, 261m | 242, 244 | NRKW, SRKW | not comparable (tag 244 header date is 2010-09-19) | two populations |
| 2010-09-22 | 265a, 265m | 242, 244 | NRKW, SRKW | not comparable (tag 244 header date is 2010-09-23) | two populations |
| 2011-08-12 | 224a, 224b | 245, 245 | NRKW, NRKW | +211 min | sequential, one tag |
| 2011-09-01 | 244a, 244b | 245, 245 | NRKW, NRKW | +19 min | sequential, one tag |
| 2011-09-05 | 248a, 248b | 245, 245 | NRKW, NRKW | +39 min | sequential, one tag |

**Usable listener pairs: 0 of 6 same-day pairs.** All other 13 deployments are alone on their day.

**How the clock was read.** I inferred the `.dtg` header layout; the stewards do not document it. Bytes 0–7 read `DTAG 2.0`. Byte 8 equals the table's `tagID` in all 23 fragments. Bytes 9–12 give the year, month and day, and these match the Julian day in the file name for tags 242 and 245 and for tag 244 in 2009. Bytes 13–15, read as seconds of the day, increase from the first to the last file of every deployment. The time zone is unknown. In 2010 tag 244 reads one day later than its file names, so its clock is not comparable with tag 242's. The sequential verdict does not rest on this clock. It rests on one physical tag per pair, and the clock only agrees with it.

**What the full paper adds.** The team tagged 34 NRKW and 23 SRKW whales and published 25 of those deployments. They dropped three that fell off early, two with sensor faults, nine with flow noise and one (oo11_267a) with a timing error. Deployments that were never released, including the 2012 SRKW tags, might contain overlapping tags. That can only be answered by the stewards (see the request drafts kept outside the repository). The published audio is DTAG-2 compressed `.dtg` and needs the tagtools toolkit (MATLAB, R or Octave) to decompress, which this environment lacks. Calls were not annotated; the paper audited echolocation and assigned sounds to the wearer by angle of arrival.

**Single-tag use.** A single-tag design remains possible here: the wearer as listener and another whale's call as the cue, as with sperm-whale heard-coda tests on S19A. It would need call annotation from the audio first. It would test killer whales, not sperm whales, so it could not move Stage 4 of this project directly.

## C. Other toothed-whale leads checked on 2026-12-22

Sperm-whale leads in #1062, [#1476](https://github.com/DenisSergeevitch/whales2human/pull/1476) and [#1575](https://github.com/DenisSergeevitch/whales2human/pull/1575) were not repeated. Searches: Dryad API `q=dtag` (13 hits), Zenodo datasets, and web searches for simultaneous tags on pilot whales, killer whales, dolphins and beaked whales.

| Lead | What it holds | Two tagged animals at once? | Access | Usable now? |
| --- | --- | --- | --- | --- |
| Tennessen et al. 2024, Zenodo 13333019 / 13328931 (S-KW-DTAG) and 13308835 (S1850K) | Raw DTag audio, 50 Hz movement and a per-dive table for 25 resident killer whales | No (section A) | Open, CC BY 4.0 | Yes as single tags. No pairs. |
| *Added post hoc after independent review.* Sidrow et al. 2025 (PLOS One, [doi:10.1371/journal.pone.0325321](https://doi.org/10.1371/journal.pone.0325321)), tables in [evsi8432/PHMM](https://github.com/evsi8432/PHMM) at `5e2512ff`, [S1869P](../SOURCES.md#s1869p-killer-whales-of-2020), first used in [#1869](https://github.com/DenisSergeevitch/whales2human/pull/1869) | One row per dive (whale, dive start time, depth and duration) for 11 resident killer whales with CATS tags, August–September 2020, and 2 s steps of 130 deep dives. No audio | **Yes: three same-day pairs whose dive starts overlap, L87/L88 463 min, D21/D26 274 min, R48/R58 76 min** ([section D](#d-killer-whale-pairs-in-the-2020-tables-of-1869-s1869p)) | Public on GitHub, no licence stated | Not for a listener test: no audio, no call labels, no licence. A movement-only lead. |
| Madrigal et al. 2026 (Royal Society Open Science 13:250918), Dryad [10.5061/dryad.s7h44j1n6](https://doi.org/10.5061/dryad.s7h44j1n6) | Per-call Raven rows (`BeginDateTime`, `Animal_F_NF_`, `TagNum`), per-row kinematics (`Depth`, `SwimSpeed`, `DiveStates`) per tag (row rate not stated in the README; the paper decimated sensors to 10 Hz), call-type tables, example wavs | **Yes: J1 and J4 in October 2024 (day uncertain), one social cluster, about 45 min of overlap** (Table 1) | Metadata CC0. Files need a Dryad login. Raw audio is on request from the first author. | Not by me: needs a login. Candidate for a pilot. |
| Sørensen et al. 2023 (Current Biology), Dryad [10.5061/dryad.g1jwstqv3](https://doi.org/10.5061/dryad.g1jwstqv3) | Two captive bottlenose dolphins, each with a DTAG-3, doing a cooperative button task under noise. Four CSVs of 5–12 KB plus R models and two videos | Yes (one captive dyad) | CC0. Files need a Dryad login, and the README is not shown on the landing page. | Unknown. The file sizes suggest per-trial summaries, not event times. Captive and trained. |
| Hessing & Visser 2024, Dryad [10.5061/dryad.vmcvdnd1x](https://doi.org/10.5061/dryad.vmcvdnd1x) | Risso's dolphin burst-pulse context, one GEE spreadsheet (32 KB) | Not stated | CC0, login for files | No event times between tags |
| Shearer et al. 2022, Dryad [10.5061/dryad.xsj3tx9h7](https://doi.org/10.5061/dryad.xsj3tx9h7) | 43 short-finned pilot whale tags off Cape Hatteras, 50 KB summary | Not stated | CC0, login | Summary only |
| Tennessen et al. 2023, Dryad [10.5061/dryad.0gb5mkm57](https://doi.org/10.5061/dryad.0gb5mkm57) | Killer-whale foraging summary, 35 KB, same team as A | Not stated | CC0, login | Summary only, same deployments as A |
| Visser et al. 2017, Dryad [10.5061/dryad.6rj64](https://doi.org/10.5061/dryad.6rj64) (Zenodo 4944921) | Long-finned pilot whale vocal and group data in time bins (seconds of vocal recording per bin) | Not confirmed | CC0 | Per-bin, no caller–listener events |
| Aguilar de Soto et al. 2020 (Scientific Reports, [doi:10.1038/s41598-019-55911-3](https://doi.org/10.1038/s41598-019-55911-3)) | Beaked whale group-diving synchrony; per a search snippet, three simultaneously tagged pairs (two Cuvier's, one Blainville's) | Reported, not verified here | No data DOI found | No public data located. Echolocation only. |

Dryad's file downloads now return 401 through the API ("must have current bearer token") and 403 through the web stream link for a client that is not logged in. I did not try to get around that.

## Claim limits

- The header layout is my inference, checked only against the tag numbers and file-name dates. The sequential verdict does not depend on it.
- The false-killer-whale overlap comes from the paper's Table 1 (tag-on and tag-off times). I did not see the data files. The Dryad tag codes `pc241020-J1/J4` do not match Table 1's date of 10/01/24. In the same form the 2023 code `pc230215` matches Table 1's 2/15/2023, so the codes point to 20 October 2024. The day stays uncertain. I don't know whether the two tag clocks are aligned, or how many calls fall in the overlap. The paper's focal labels rest on signal-to-noise thresholds. The authors call these "possible focal calls" and warn that conspecifics cannot be excluded.
- The search is not exhaustive. Figshare, Movebank, NCEI and institutional repositories were not searched systematically for other toothed whales.
- One overlap of 45 minutes on two whales of another species is a pilot, not independent encounters. It could at most show whether the method works on a known caller and a separately tagged listener.

## Post hoc after review (added after the results commit)

A reviewer subagent found that the audit above paired only deployments that share a file-name day. It also never applied plan rule 2, at least 10 min of overlap from the clocks. Several pairs on consecutive days were never compared, for example SRKW oo14_263m and 264m (tags 242 and 245) and SRKW oo10_264m and 265m (tags 236 and 244). Its other points: "sequential" was measured from the start of the last file rather than its end, the recount reused the same day rule and header layout, and the claims above about external sources were firmer than the branch shows.

**Fix.** [`kw_dtag/overlap_all.py`](kw_dtag/overlap_all.py) reads the headers of the first and last audio file of **all 25** deployments (49 fragments, [heads.sha256](kw_dtag/heads.sha256)). Each recording interval runs from the start of the first file to the start of the last file plus D. D = 45 min 06 s, the longest mean span per file in any multi-file deployment. Of the 300 pairs, 66 share a tag and cannot overlap. The script compares the other 234 by clock.

- **Clock as read:** 0 pairs of different tags overlap at all.
- **Every header date that disagrees with its file-name day shifted back 24 h** (oo09_245b, oo10_261m, oo10_264m, oo10_265m, oo11_224b): 1 overlap. That pair is oo10_261a (NRKW) with oo10_261m (SRKW), at most 49 min. The two whales are from different populations, so it is still not a usable pair. **0 same-population pairs with ≥ 10 min.**
- **Shifting only tag 244 in 2010** gives SRKW 264m and 265m up to 382 min of overlap. That scenario is inconsistent: the 264m header (tag 236) also reads one day after its file name, and the file names (days 264 and 265) and the headers as read both put the two deployments a day apart. I report it so the reader can judge.

**Correction to the text above.** It is not only tag 244 that reads one day after the file name in 2010. All three 2010 SRKW deployments do (tags 236 and 244), as do oo09_245b and oo11_224b. For 224b, the clock shows it simply started after midnight. The time zone of the header clock is unknown.

**Revised verdict.** It is unchanged: no usable pair. It now rests on all 234 different-tag pairs (of 300; the other 66 share a tag) under the as-read clock and the consistent shift, not on same-day pairs alone. It still depends on the inferred header layout. Only the six same-day pairs also have an independent argument, the shared physical tag.

**Other limits the review raised that I did not fix:**

- `recount.py` shares the inferred header layout and the same-day rule with `check.py`. It is a re-implementation, not an independent method. `overlap_all.py` has no separate recount. (Recount added post hoc after independent review: [section E](#e-separate-recount-of-the-all-pairs-check).)
- The paper's tagging totals do not add up from what I read. 34 + 23 = 57 tagged, 25 published, and the listed exclusions are 3 + 2 + 9 + 1 = 15, which leaves 17 unexplained. Some may be 2012 deployments outside this analysis.
- The prh `TT` matrix lists more dives than the table (224b: 24 against 1; 248a: 32 against 11). The table also drops dives under 4 s and those in the first 5 min. I have not reconciled the rest.
- The plan said 64 KB header reads. The code reads 4 KB, which holds all 16 header bytes used.
- The plan and the results commit are 14 min apart. The commit order shows that the plan came first. It cannot show what I had not looked at in between. The "already seen" list in the plan is my own statement.
- The false-killer-whale overlap rests only on the paper's Table 1, as I read it from a copy at pacificwhale.org. The dolphin "two tags at once" comes from the Dryad abstract. Neither data file was seen. "The only open lead" refers to my own incomplete search. (Post hoc after independent review: the [S1869P](../SOURCES.md#s1869p-killer-whales-of-2020) tables of #1869 hold killer-whale pairs with longer overlaps. The false-killer-whale pair stays the only openly licensed one, because those tables state no licence; [section D](#d-killer-whale-pairs-in-the-2020-tables-of-1869-s1869p).)
- Open PRs were screened by title and the first 600 characters of each body. Only #1476 and #1575 were read in full.

## Post hoc after independent review (2026-12-23)

An independent reviewer reproduced every number above and agreed with the verdict: no usable killer-whale pair in the Tennessen et al. records. The review raised six points. The fixes are below. Nothing here changes a count from the sections above.

### D. Killer-whale pairs in the 2020 tables of #1869 (S1869P)

[#1869](https://github.com/DenisSergeevitch/whales2human/pull/1869) (open when I read it, merged 2026-12-23) added [S1869P](../SOURCES.md#s1869p-killer-whales-of-2020): Sidrow et al. (2025), public tables in [evsi8432/PHMM](https://github.com/evsi8432/PHMM) at commit `5e2512ff`, from eleven resident killer whales with CATS tags off British Columbia in August and September 2020. The repository states no licence and holds no audio. The tags had hydrophones, per the authors' case-study text, but only dive tables are public. I read `case_study_1/dat/case_study_1_data.csv` with my own script, [kw_dtag/s1869p_pairs.py](kw_dtag/s1869p_pairs.py) (saved output [s1869p_pairs.txt](kw_dtag/s1869p_pairs.txt)). I did not run #1869's code. The file's SHA-256, `35f7cbb642a9599dcdc477662bdf78b1dfed2eaec1ef71fcca9b1eca1c835686`, equals the one #1869 records. It has 11 whales and 2,169 dives, the paper's T = 2169. IDs ending in `a` or `b` are two cross-validation halves of one whale's record and are merged.

| Pair | Population (from the ID) | Day (table clock) | Dive starts overlap |
| --- | --- | --- | --- |
| L87 / L88 | Southern Resident, L pod | 2020-09-10 | 463 min |
| D21 / D26 | Northern Resident | 2020-08-31 | 274 min |
| R48 / R58 | Northern Resident | 2020-08-28 | 76 min |

The population is read from the whale IDs of the photo-identification catalogues (L is a Southern Resident pod; A, D, I and R are Northern Resident matrilines). That fits the authors' nine Northern and two Southern Residents. I129 and I145 share 2020-08-30 without overlap (gap 37 min). The overlap of dive-start ranges is a lower bound on the time both tags were on, if the two clocks agree. The tables do not say whether they do. Against the plan's rules: rule 1 (two tags) holds, because the records overlap. Rule 2 (at least 10 min) holds on the table clock. Rule 3 needs evidence that the two whales were in one group, which the tables do not give.

The three [killer-whale pairs](../SOURCES.md#s1869p-killer-whales-of-2020) have longer overlaps than the one [false-killer-whale pair](../SOURCES.md#s-fkw-tag-hawaiian-false-killer-whale-tags). This comparison spans two species. So my statement that the false-killer-whale pair is the only open toothed-whale pair I found survives only because these tables state no licence. For a listener test they also lack audio and call labels. They remain a movement-only lead. Using them would need the authors' terms and, for calls, their audio.

### E. Separate recount of the all-pairs check

[`kw_dtag/recount_all.py`](kw_dtag/recount_all.py) was written apart from `overlap_all.py`, with a pandas cross join in place of nested loops (saved output [recount_all.txt](kw_dtag/recount_all.txt)). It finds:

- 25 deployments in the table, all with audio, and no audio without a table row. All 49 headers read `DTAG 2.0`. In every header the tag byte equals the table's `tagID`, the year equals the file-name year and the seconds of day are below 86,400.
- 300 pairs: 66 share a tag, 234 use different tags, and 154 of those are within one population.
- The overlaps of `overlap_all.py` under all three clock readings: 0 as read; 1 with the day-shifted headers corrected (oo10_261a with oo10_261m, two populations, 49 min); 2 with only tag 244 of 2010 shifted (adding SRKW 264m with 265m, 382 min).
- The smallest gap between two different tags in one population is 12.7 h (oo14_263m and oo14_264m). Ten minutes of overlap would need a relative clock shift of 12.9 h. A time-zone mix-up between two tags (UTC against Pacific time, 7 or 8 h) therefore cannot create a pair. A whole-day error in one tag could, for five pairs (listed in the output). That is why the day-shift readings matter.

The recount shares the inferred header layout, the choice of the first and last file and the definition of D with `overlap_all.py`. It checks the arithmetic and the counts, not the method.

### Other fixes

- **Source record.** Zenodo 13308835 is already in SOURCES.md as [S1850K](../SOURCES.md#s1850k-killer-whale-tags), added by [#1850](https://github.com/DenisSergeevitch/whales2human/pull/1850) and used by [#1856](https://github.com/DenisSergeevitch/whales2human/pull/1856). The SHA-256 of `foraging_data.csv`, `oo11_224bprh50.mat` and `oo11_248aprh50.mat` are byte-identical to the lines in [orca-side/inputs.sha256](orca-side/inputs.sha256). This study now reuses S1850K. S-KW-DTAG covers only the two audio records, and the duplicate hash lines are gone from `experiments/inputs.sha256`.
- **Counts.** "All 300 pairs" now reads 234 different-tag pairs of 300. The S-KW-DTAG entry and the use log both give 49 header fragments (23 first, 26 post hoc). The docstring of `overlap_all.py` now describes the three readings the code runs. `check.py` and `fetch.py` name the final source IDs.
- **Commands.** The data folder in the [commands](README.md#killer-whale-dtag-pairs) now follows the repository convention, `"$HOME/whales2human-inputs"`.
- **False killer whales.** The Dryad README gives only raw sensor rates. The 10 Hz comes from the paper's methods, and the files were not seen. The tagging day is uncertain (10/01/24 in Table 1, 20 October by the Dryad codes), so the short answer says October 2024.

**Replaced wording** (earlier text, now changed above):

- Replaced: "tagged two whales of one social cluster on 1 October 2024" (short answer).
- Replaced: "plus 10 Hz depth, speed and dive state for each tag. This is the only open lead I found with a caller label on one tag and the listener's movement on another." (short answer).
- Replaced: "SHA-256 in inputs.sha256" (section A, what I downloaded), and the sources line naming S-KW-DTAG for all three records.
- Replaced: "10 Hz kinematics" and "J1 and J4 on 2024-10-01" (table C).
- Replaced: "The script checks all 300 pairs." and "It now rests on all 300 pairs" (first post hoc section).

## Reproduce

See [experiments/README.md](README.md#killer-whale-dtag-pairs).

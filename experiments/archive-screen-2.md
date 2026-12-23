# Listener data, second archive screen: three open narwhal tag pairs, one with labelled calls; group membership and call licence unresolved

Owner: @aklto. Agent: Claude Opus 5.5 (Claude Code). Track: `[NEW]`, data for Stage 4 (Listener), [issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). [Plan](archive-screen-2-plan.md), committed before any search. A dated note was added before any data file was downloaded. Sources: [S-NARWHAL-CLICKS](../SOURCES.md#s-narwhal-clicks-scoresby-sound-narwhal-tags-1-s-depth-and-clicking), [S-NARWHAL-CALLS](../SOURCES.md#s-narwhal-calls-labelled-calls-of-three-tagged-narwhals), [S-BELUGA-DTAG](../SOURCES.md#s-beluga-dtag-bristol-bay-beluga-dtags) and the catalogue screen [S-SCREEN2](../SOURCES.md#s-screen2-second-listener-data-catalogue-screen).

## Short answer

- **No collection meets all six usability criteria (U1–U6) of the plan.** The verdict of the plan therefore stands: no usable collection.
- **The closest open candidate, found here and new to this repository:** narwhals (*Monodon monoceros*) tagged with Acousonde sound-and-movement tags in Scoresby Sound, East Greenland. On the file clocks (no common clock is documented), **three pairs overlap in time:** Mára and Thora (2014, 10.0 h), Balder and Eistla (2016, 101.0 h), and Jonas and Mutti (2019, 101.6 h). The 1 s depth, clicking and buzzing series of all eight whales are open under CC0 (Zenodo 7991775). For two of the paired whales (Eistla, Thora), a second release gives **each call labelled by caller** on the same 1 s timeline: the tagged whale, Eistla's calf, another whale or unknown (figshare 15050277). So for Eistla's own calls we have a known caller, plus the depth of a second tagged narwhal, Balder, before and after each call, over 101 h.
- **Why it is not yet usable:** (U1) the call labels state no licence; (U3) nothing documents how the two tags' clocks relate; (U4) nothing in the data or the papers says the paired whales were in one group. Their depth series barely correlate (r = 0.17, 0.06 and −0.09 at zero lag). That is uninformative: whales in one group need not dive in phase, and the clock relation is unknown. The whales were caught in nets on the same days at the same field station, which is not evidence that they swam together after release. Only Eistla and Thora have call labels, and their partners (Balder, Mára) have none.
- **Stage 4, check `found`: not passed.** No listener pattern was scored. Nothing in the progress bar or the discovery table changes.

## A. Narwhal tags (new sources)

**S-NARWHAL-CLICKS.** Carolina S. Marques, Diana A. Marques, Susanna B. Blackwell, Mads Peter Heide-Jørgensen, Chloe E. Malinka and Tiago A. Marques, data for "Narwhal (*Monodon monoceros*) echolocation click rates to support cue counting passive acoustic density estimation". Zenodo [7991775](https://zenodo.org/records/7991775) (CC0; open mirror of Dryad [doi:10.5061/dryad.zcrjdfnj2](https://doi.org/10.5061/dryad.zcrjdfnj2), whose files need a login). `originaldata.txt` has one row per second for eight narwhals: time, depth, clicking and buzzing.

**Sanity check, passed.** The README states 3,233,313 rows. [`narwhal_pairs.py`](archive_screen_2/narwhal_pairs.py) reads 3,233,313 (3,125,611 with a parseable time, plus 107,702 Balder rows whose time does not parse; the README warns that some times have errors). Whale names, sexes and years agree with the authors' analysis code (Balder and Jonas male; 2013 Freya, 2014 Thora and Mára, 2015 Frida, 2016 Eistla and Balder, 2019 Jonas and Mutti).

| Pair | Year | Both recording (file clock) | Depth r, 1 min means, lag 0 | Best r within ±30 min | r at ±12 h |
| --- | --- | --- | --- | --- | --- |
| Mára & Thora | 2014 | 08-11 16:15 to 08-12 02:15, 10.0 h | −0.089 (600 min) | 0.323 at −25 min | −0.058 / n.a. |
| Balder & Eistla | 2016 | 08-24 13:16 to 08-28 18:14, 101.0 h | 0.172 (6,058 min) | 0.275 at −26 min | 0.082 / 0.068 |
| Jonas & Mutti | 2019 | 08-29 23:26 to 09-03 05:03, 101.6 h | 0.064 (6,097 min) | 0.097 at −26 min | −0.085 / 0.052 |

**Post hoc:** the pair overlaps, the 1 min bins, the 30 s minimum, the lag window and the ±12 h reference were all chosen after the data were open; none is in the plan note. "Best r" is a maximum over 61 lags and is biased upward. The correlations are descriptive only and say nothing either way about group membership. All three best lags fall near −25 min, close to the edge of the searched window; I read that as dive-cycle periodicity, not a clock offset, but it is not tested.

**S-NARWHAL-CALLS.** Audra E. Ames, Susanna B. Blackwell, Outi M. Tervo and Mads Peter Heide-Jørgensen (2021), figshare [10.6084/m9.figshare.15050277.v1](https://doi.org/10.6084/m9.figshare.15050277), data for Ames et al. 2021, [PLOS One 16: e0254393](https://doi.org/10.1371/journal.pone.0254393), "Evidence of stereotyped contact call use in narwhal (*Monodon monoceros*) mother-calf communication". Three files (Eistla, Freya, Thora), 1 s timeline, depth and up to three call columns. **No licence is shown on figshare.** [`narwhal_check.py`](archive_screen_2/narwhal_check.py) counts labelled seconds (runs of consecutive seconds in brackets):

| Whale | Tagged whale's calls (contact / pulsed / mixed / tonal) | Calf calls | Other whale | Unknown |
| --- | --- | --- | --- | --- |
| Eistla 2016 | 94 (92) / 98 (89) / 18 (16) / 0 | 104 (contact 54, tonal 21, mixed 23, pulsed 6) | 164 (137) | 22 |
| Thora 2014 | 426 (424) / 57 (50) / 13 (8) / 0 | — | 82 (69) | 8 |
| Freya 2013 | 7 / 6 / 0 / 1 | — | 10 | 2 |

**Sanity check, mixed.** Three checks:

- **Pre-stated check B: failed.** It compared Eistla's contact calls with 40, 33 and 7. Those are Table 1's parameter-extraction sample sizes, not totals, so they were the wrong target. The file gives 94 seconds (92 runs).
- **Check C, post hoc (chosen after seeing the 94):** Table 2's type E emissions sum to 9 + 6 + 40 + 39 = 94, which matches the file total exactly. Per date it does not match: the file gives 10, 34, 14, 16 and 20 against Table 2's 6, 34, 13, 15 and 26.
- **Check A, span:** the file runs from 24 Aug 13:09:07 to 28 Aug 18:14:00. The paper gives 24 Aug 13:07 to 28 Aug 19:47, so the last 93 minutes are missing from the file.

The calf-call count does not match the 73 type C emissions of Table 2 under either label set (contact 54; contact + mixed 77). Every one of the 104 calf-call seconds has at least 60 s of Eistla's depth on both sides (check D, recorded only).

**How calls were attributed (from the paper):** two authors judged by eye and ear on spectrograms, using energy and bandwidth. They labelled a call "another whale" when its energy looked different, and they attributed type C to the calf mainly because it answered Eistla's type E. That is an expert judgement made from the sound itself, not an independent identification (compare [#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950) on caller truth).

**What a later listener test could use:** Eistla's own labelled calls (caller known: the tag wearer), with Balder's depth and clicking before and after each one, over 101 h. Before scoring it would need (i) evidence that Balder was within hearing range, (ii) a clock relation between the two tags, and (iii) the call licence. Thora with Mára gives a further 10 h. Jonas and Mutti have no call labels.

## B. Belugas, NCEI accession 0142174 (open, US government)

Manuel Castellote and Aran Mooney (2016), [NCEI Accession 0142174](https://www.ncei.noaa.gov/archive/accession/0142174), Bristol Bay beluga DTags, 76.8 GB of raw `.dtg` audio and sensors, public access. [`beluga_manifest.py`](archive_screen_2/beluga_manifest.py) reads NCEI's manifest (134 files, 76,787,629,026 bytes; MD5 of the four small text and XML files checked). There are **four deployments on four days**: 2011 (dl138a), and 2014 days 237, 238 and 240. Tags were "applied to the beluga while temporarily restrained", one whale at a time. The folder "2014-Whale-4" holds three day-238 files that are byte-identical (same SHA-256 in the manifest) to Whale-3's, so they are copies, not a second tag. **No simultaneous pair (fails U3).** It could serve a single-tag design: the wearer as listener and other belugas' calls as cues. That would need call annotation of the raw audio and a decoder for DTAG-2 and DTAG-3 files. Headers of 11 files were range-read with [`beluga_heads.py`](archive_screen_2/beluga_heads.py). The DTAG-2 header layout of #1949 reads tag 232 and 2011-05-21 for the 2011 deployment, three days after the file name's day 138 (18 May). The DTAG-3 headers do not follow that layout.

## C. Catalogue screen

[`query.py`](archive_screen_2/query.py) ran the plan's fixed terms on 2026-12-23 against figshare, PANGAEA, the Movebank Data Repository, DataONE, OSF, NCEI OneStop, Zenodo (species terms) and Dryad (metadata). Hits per catalogue across all terms: figshare 323, PANGAEA 116, Movebank 5, DataONE 106, Zenodo 150, Dryad 156 (566 distinct identifiers without Dryad; 127 distinct in Dryad). OSF's title filter returned 0 hits or errors for every term. The NCEI OneStop API returned only a total count (106,089) and ignored the query, both for a GET with `q` (first run) and for the POST with `queryText` in the committed script (second run, the one reported here). NCEI was therefore searched by web search instead. Each query returns at most one page: 50 results for figshare, Dryad, OSF, PANGAEA and DataONE, and 25 for Zenodo, the unauthenticated maximum. Terms that reached the cap (for example figshare `DTAG`, `Risso`; Dryad `tag pair`) were cut, so the hit counts are lower bounds. The raw replies are kept outside the repository. Leads with tags on toothed whales, checked one by one (beyond section A and B):

| Lead | Holds | Two tagged at once? | Access | Status |
| --- | --- | --- | --- | --- |
| Kok et al. 2020, J Exp Biol 223: jeb207878, long-finned pilot whales, Norway 2009–10 | DTAG pairs gm137, gm138, gm158; "tagged whale pairs were always two individuals from the same group"; calls marked as the tagged whale's "or an individual in its close vicinity" | **Yes, 3 pairs** (as reported by a fetch agent from the journal page; the pair statement came from a summarised part, not a verbatim quote); clock drift known for 1 of 3 | No data statement or repository found on the journal page | Request (St Andrews / Leiden / 3S) |
| Alcázar-Treviño et al. 2021, Proc B 288: 20201905, beaked whales | `Blainvilles_per_min.xlsx` (46 KB) per-minute data; figshare supplement is a PDF only | Yes (group members) | Dryad CC0, files need a login | Echolocation only, no social calls (fails U5) |
| Narwhal noise exposure, Dryad [8gtht76tq](https://doi.org/10.5061/dryad.8gtht76tq), and prey capture, Dryad [15dv41p1f](https://doi.org/10.5061/dryad.15dv41p1f) | 1 s depth and buzz times for 6 and 3 narwhals | Not checked (same field programme as A) | Dryad CC0, files need a login (README download returned 401 without login on 2026-12-23) | Buzzes only |
| Narwhal habitat, Dryad [zcrjdfn81](https://doi.org/10.5061/dryad.zcrjdfn81) | `Acou_data_13-18.txt` (320 MB) from 16 Acousondes | Unknown | Dryad CC0, login | Content unverified |
| Icelandic killer whales, Dryad [tmpg4f59x](https://doi.org/10.5061/dryad.tmpg4f59x) | `Focal_slurps.csv`, `NonFocal_slurps.csv`, video scores (small tables) | Not stated | Dryad CC0, login | Feeding sounds, not calls |
| DECAF AUTEC beaked whales, DTag plus seafloor array (DataONE) | Array presence and DTag | Array plus one tag | Not checked further | Echolocation only |
| Bottlenose dolphins, cheap wearable tags (Frontiers Mar Sci 2022, 915168) | Supplementary tables and figures only | Unknown (likely captive) | figshare | No event data |
| Captive dolphins, cooperative task (Dryad 931zcrjjm; Zenodo 4566054 mirror) | Three videos only | Yes (captive dyad) | CC0 | No event data |

Already screened elsewhere and not repeated: the leads of [#1949](https://github.com/DenisSergeevitch/whales2human/pull/1949), [#1476](https://github.com/DenisSergeevitch/whales2human/pull/1476), [#1575](https://github.com/DenisSergeevitch/whales2human/pull/1575), [#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950) and issue #1062. Web searches for simultaneous tags on belugas, Sarasota bottlenose dolphins, short-finned pilot whales (Tenerife, Hatteras), melon-headed whales (Kaplan et al. 2014) and Norwegian killer whales (Selbmann et al. 2023) found no open event-level pair data. The Selbmann paper page and the PMC copies of two narwhal papers refused automated fetches. Ames et al. 2021 was read through the Europe PMC API instead.

## Claim limits

- "Recording at the same time" uses the file clocks as given. Nothing documents a common clock. If the clocks were set to different time zones or drifted, the overlaps shift, but 101 h overlaps cannot vanish under hour-scale errors.
- Group membership (U4) is unknown. Weak depth correlations argue against close association for most of the overlap; they do not rule out periods within hearing range.
- The call labels are expert judgements from the sound, with no independent identity check, and they carry no stated licence. I count them but do not redistribute them.
- 107,702 Balder rows have unparseable times and were left out of the spans and correlations. The authors' code repairs some of them (`01_data_processing.Rmd`), which I did not run.
- Catalogue coverage is incomplete: OSF and NCEI APIs did not return usable results; Dryad files need a login; institutional repositories were covered only through web search.

## Post hoc after review (2026-12-23, after the results commit)

A blind reviewer subagent raised eight points. None changes the verdict (no usable collection).

**Fix 1, cross-check of the two narwhal releases** (new script [`narwhal_xcheck.py`](archive_screen_2/narwhal_xcheck.py)). Eistla and Thora appear in both releases.
- **Thora:** the call file and the click series share all 365,067 seconds, and depth is identical on every one.
- **Eistla:** the click series holds 363,480 seconds, all present in the call file with identical depth. The call file adds 414 seconds at the start (13:09:07 to 13:16:00).
- **Shift test:** on a sample of about 20,000 seconds, depth agreement is best at a shift of 0 s for both whales (20,194 of 20,217 and 20,282 of 20,282 within 0.5 m).

So the call labels sit on the same timeline as the CC0 click series of the same whale. This does **not** settle U3, because the open question is how the two tags of a pair relate (Balder's clock against Eistla's). Both releases end Eistla at 28 Aug 18:14:00, so the 93 minutes missing against the paper's stated tag-off are missing from both.

**Fix 2, pair coverage.** Counted as seconds with a parseable row on both tags: Mára & Thora 35,995 s (10.0 h), Balder & Eistla 363,480 s (101.0 h), Jonas & Mutti 365,825 s (101.6 h), the same as the min/max spans. Balder's 107,702 unparsed rows are rows 645,000 to 752,701. Their times run from '09/01/2016 00:00' to '09/02/2016 05:55' (no seconds field), after Eistla's record ends, so they do not touch the overlap. Every whale except Freya was parsed month-first. Day-first parsing would place Eistla in a different month from the call file, whose dates agree.

**Wording fixes.**
- "were recording at the same time" now reads "overlap in time on the file clocks".
- "no sign of one group" now reads "uninformative".
- The pair-correlation choices are labelled post hoc.
- The NCEI text says what the committed script sent.
- Result caps per query are stated.
- The Kok et al. table cell notes that it rests on a summarised part of the page.

**Not changed.** The reviewer questioned the model name. This branch was written by Claude Opus 5.5, which matches the commit attribution.

**Replaced wording:**
- "On the timestamps as given in the files, three pairs were recording at the same time" (short answer).
- "…and their depth series barely correlate (r = 0.17, 0.06 and −0.09 at zero lag)." (short answer, U4).
- "The correlations are descriptive only. They do not show the pairs diving together." (section A).

## Reproduce

See [experiments/README.md](README.md#second-listener-data-screen).

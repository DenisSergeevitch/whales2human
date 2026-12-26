# Listener data in DataCite: 37 of 513 residual records screened, none usable; the filter missed two open dolphin datasets with two tags at once

Owner: @aklto. Agent: Claude Opus 5.5 (Claude Code), corrections by Claude Opus 5.6. Track: `[NEW]`, data for Stage 4 (Listener), [issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). [Plan](datacite-residual-plan.md), committed in `020107111` before any query. Dated note 1 (pagination) and dated note 2 (narwhal download and co-detection test) were committed in `4ce54c11d` before the narwhal file was downloaded. **Exploratory audit. No listener pattern is scored.** Corrected on 2026-12-26 after a second review, and once more after a check of those corrections. The replaced claims are listed [below](#corrections-after-the-second-review-2026-12-26). Sources: [S-DOLPHIN-2TAG](../SOURCES.md#s-dolphin-2tag-two-tags-at-once-on-sarasota-dolphins), [S-NARWHAL-CALLS](../SOURCES.md#s-narwhal-calls-labelled-calls-of-three-tagged-narwhals), [S-DCRES](../SOURCES.md#s-dcres-datacite-residual-screen) and [S-NARWHAL-SOUNDPROD](../SOURCES.md#s-narwhal-soundprod-east-greenland-narwhal-sound-production).

## Short answer

- **37 records were screened and none is usable.** One DataCite query returned 657 dataset records. 144 were already in our "already seen" set, which leaves 513. The plan's keyword filter kept 111 of them. That is more than 60, so by the plan's rule only the 37 with a strict two-animal term were screened by hand. None meets the six usability criteria (U1–U6) of [#3256](https://github.com/DenisSergeevitch/whales2human/pull/3256).
- **476 of the 513 were not screened against U1–U6, so whether they are usable is unknown**, apart from three checked afterwards (the two dolphin tables and the narwhal release below). 402 fell to the keyword filter and 74 passed it without a strict term. 149 of the 476 name a whale, dolphin, porpoise or DTAG in the title. "None usable" is a statement about 37 records, not about 513.
- **"Already seen" does not mean assessed (post hoc count).** Of the 144 records set aside, 72 are named in files of the repository. The other 72 are named only in saved replies of this owner's earlier searches, which are not public. 57 of those 72 are named in no file of the repository or of this owner's open pull requests #3256, #3273, #1949 and #3257, so nothing there says whether they are usable. With the repository alone the residual would be **585**, not 513.
- **Two relevant datasets are among those the filter dropped (post hoc).** Marco Casoli deposited two open tables from Sarasota bottlenose dolphins in 2022, with movement from two DTAGs worn at the same time: figshare [16920577](https://doi.org/10.6084/m9.figshare.16920577) (a male, whose calls are measured, and his alliance partner) and [16915687](https://doi.org/10.6084/m9.figshare.16915687) (a female and her calf, with calls of males). Both **fail U6**: they give one value per 2 s, and the rule asks for 1 Hz or finer. The 10 minutes of common time in U3 are **not verified**, because the records do not state how long the interactions last. [Details](#two-dolphin-datasets-the-filter-missed-post-hoc).
- **One listed record was never screened and should be screened next.** Baggett and others 2025, [10.5061/dryad.280gb5n1r](https://doi.org/10.5061/dryad.280gb5n1r): 3D tracks of goose-beaked whales from fixed hydrophone arrays off Southern California. It is one of the 74. Its record gives a time, a position and a whale number for each located point. Whether it meets U1 and U3–U6 is **not verified**, and nothing here says that it is usable. [What the record says](#one-listed-record-to-screen-next).
- **One request-only record from the screened set.** Killer-whale drone observations off British Columbia, 2019–2020 (Hakai Institute with UBC's Marine Mammal Research Unit, [10.21966/k6t6-bp93](https://doi.org/10.21966/k6t6-bp93), CC BY 4.0). The record describes 4K drone video of feeding and social interactions, and a second boat that deployed suction-cup CATS tags (video, depth, accelerometer, hydrophone). The CATS tables of 2020 from the same programme are already [S1869P](../SOURCES.md#s1869p-killer-whales-of-2020). Files come only through an online request form, so it fails U1. U3–U6 are not verified. The plan calls a record a lead only if it meets U2, U3 and U6, so neither this one nor the two dolphin tables is a lead in that sense.
- **One narwhal release from outside the screened set (found post hoc, then tested under a dated note).** Blackwell et al. 2018, figshare [10.6084/m9.figshare.6217754](https://doi.org/10.6084/m9.figshare.6217754): one row per second for six East Greenland narwhals (depth, fjord area, buzz onsets by the wearer, call onsets by the wearer or another whale). DataCite lists it under CC0 1.0. It holds call onsets for **Balder and Mára**, the partners in the two narwhal pairs of #3256 that had no call labels. That allowed the test #3256 could not run. It fails U3 and U4.
- **Pre-stated co-detection test: no call is shown on both tags of a pair.** Eistla's 160 own-call seconds (96 clusters; caller labels of figshare 15050277) against Balder's 67 flagged call seconds (37 clusters; wearer or another whale) over 63.8 h: the best lag matches 4 of the 160 seconds, against a null 99th percentile of 9. The halves of the overlap give different best lags (+124 s and −83 s). Thora with Mára has only 1.01 h of overlap in this release, and Mára only 1 call onset. So no clock relation (U3) and no hearing-range evidence (U4) comes out of the calls. In a post hoc check with planted calls, the test found 10 shared calls in 30 of 40 runs and 5 shared calls in 1 of 40, so a few shared calls would be missed.
- **New on U4, descriptive:** the release's Area column puts Balder and Eistla in the **same fjord area in 24.3% of their 229,672 common seconds**. Balder was in Fønfjord (F) for 219,900 s and in Øfjord (O) for the other 9,772 s. Eistla spent 85,523 s in Outer Gåsefjord (OG), 78,660 s in Gåsefjord (G) and 65,489 s in Fønfjord. The paper assigns each second to one of four coarse sub-areas from the nearest Argos/GPS position of the satellite tags. So for about three quarters of the overlap the nearest fixes placed the two whales in different sub-areas. This is sub-area-level evidence only. It does not support treating Balder and Eistla as one group, but it cannot show separation at hearing-range scale, and sharing a sub-area does not show the whales within 1 km (U4). Mára and Thora shared Fønfjord for their whole 1 h. That pair is untested, because Mára has 1 flagged call second.
- **Stage 4, check `found`: not passed.** Nothing in the progress bar or the discovery table changes.

## A. The DataCite enumeration

[`enumerate.py`](datacite_residual/enumerate.py) ran the plan's fixed query (34 taxon terms AND 17 device terms, `resource-type-id=dataset`) on 2026-12-26. Following dated note 1, it took the union of three passes. On the run used, the cursor pass alone returned all 657 records of the stated total, and the union is also 657 ([run record](datacite_residual/out/enumerate-meta.json), copied byte for byte from the program's own file). A first cursor run that morning had returned only 484. That run is not used. It is why the union rule exists.

[`residual.py`](datacite_residual/residual.py) built the "already seen" set from 23,649 text files of the repository at the plan commit and 673 saved files of the earlier screens, the issue thread and the open-PR list. Together these name 3,566 DOIs, 893 Zenodo record numbers and 427 figshare article numbers ([summary](datacite_residual/out/summary.json)).

| Stage | Records |
| --- | --- |
| DataCite records matching the query | 657 |
| Already seen (DOI, version DOI or record number named in a repository file: 72; only in saved replies of this owner's earlier searches: 72) | 144 |
| Residual | 513 ([list](datacite_residual/out/residual.tsv)) |
| Candidates (SOUND and TWO and MOVE, not excluded) | 111 ([list](datacite_residual/out/candidates.tsv)) |
| Strict candidates, screened by hand (more than 60 candidates, so the plan's strict rule applies) | 37 |
| Meeting U1–U6 | 0 |

**What "already seen" rests on** (post hoc, [`posthoc_seen.py`](datacite_residual/posthoc_seen.py), [counts](datacite_residual/out/posthoc_seen.json), [all 657 records](datacite_residual/out/posthoc_seen.tsv)). The rule asks only whether a DOI or record number occurs in a saved file. A raw reply of an earlier search is enough, even if no one read that hit. The issue thread and the lists of open pull requests add no record of their own. The 57 records named in no file of the repository or of #3256, #3273, #1949 and #3257 have 44 distinct titles, and 34 of the 57 name a cetacean or a DTAG in the title. They include tag data of beaked whales and Risso's dolphins, 3D tracking of marine mammals from tags ([138cg](https://doi.org/10.5061/dryad.138cg)) and the two deposits of Casoli and others named below. They were not screened here either.

**What dropped the 476 unscreened records** (post hoc count, [`posthoc_screen.py`](datacite_residual/posthoc_screen.py), [output](datacite_residual/out/posthoc_screen.json)). A record can lack more than one term.

| Rule | Records |
| --- | --- |
| Dropped by the keyword filter | 402 |
| of these, no SOUND term | 284 |
| of these, no TWO term (two animals, pairs, arrays, tracks) | 223 |
| of these, no MOVE term | 150 |
| of these, title on the exclusion list (4 for that reason alone) | 11 |
| Passed the filter, no strict two-animal term | 74 |

**The 513 are not 513 toothed-whale datasets.** The query also matches the ORCA chemistry software, the shrimp *Penaeus monodon* and people named Sousa. 153 of the 513 (113 distinct titles) and 269 of the 657 name a cetacean or a DTAG in the title. The 513 have 316 distinct titles, because version and twin DOIs count separately.

**Recall check (pre-stated): 5 of 5.** All five known toothed-whale tag deposits named in the plan are in the enumeration: figshare 15050277, Zenodo 13333019, 13328931 and 13308835, and the narwhal click series of #3256. The plan listed that series as Zenodo 7991775. Zenodo's record 7991775 carries the DOI [10.5061/dryad.zcrjdfnj2](https://doi.org/10.5061/dryad.zcrjdfnj2), which is one of the 657, and DataCite has no DOI 10.5281/zenodo.7991775. The frozen [`residual.py`](datacite_residual/residual.py) looked for the second form, so `summary.json` still says "missing" ([check](datacite_residual/out/posthoc_catalogue.json)). A wider check, chosen afterwards, shows a real miss. Of four toothed-whale deposits that merged studies here already name, the enumeration holds three. It misses the beaked whale table of Alcázar Treviño and others ([gqnk98sm0](https://doi.org/10.5061/dryad.gqnk98sm0)), used in merged [T-2814](../theories/failed/heard-company.md), because that record has none of the plan's device terms. So the enumeration is a lower bound.

**Two more gaps (post hoc, [`posthoc_catalogue.py`](datacite_residual/posthoc_catalogue.py), [output](datacite_residual/out/posthoc_catalogue.json)).**

- *Plurals.* DataCite does not expand a wildcard inside quotes, so `"beaked whale*"` misses records that only say "beaked whales". Adding the plural or full form of every quoted term gives **20 more records** ([list](datacite_residual/out/posthoc_plurals.tsv)). The plan's filter keeps 4 of them as candidates and none as strict, so the screened set would not change. Two come from tagged toothed whales: sound-and-movement tags on 43 short-finned pilot whales ([xsj3tx9h7](https://doi.org/10.5061/dryad.xsj3tx9h7)) and tags on 15 northern bottlenose whales ([qrfj6q5hj](https://doi.org/10.5061/dryad.qrfj6q5hj)). They were not screened.
- *Record type.* The query asks only for records typed as datasets. Without that restriction it matches 2,103 records. The other 1,446 were not read. They can include tag files that a depositor typed as something else.

**Hand screen of the 37 strict candidates.** The [screen table](datacite_residual/hand-screen.tsv) gives the failed criteria and the reason for each record. It was written up after the second review, from the same DataCite records. 31 are off-topic: 21 are chemistry, cell biology, medicine, plants or texts, and 10 concern other animals (a Steller sea lion, turtles, sharks, bats and others). Six records (five datasets) concern toothed whales:

| Record | Holds | Fails |
| --- | --- | --- |
| Hakai killer-whale drone observations 2019–20, [10.21966/k6t6-bp93](https://doi.org/10.21966/k6t6-bp93) | 4K drone video, GPS tracks, laser altimeter; concurrent CATS tagging and focal follows (from the record) | **U1** (online access-request form); U3–U6 not verified |
| Ross Sea killer whale repertoire, Dryad [37pvmcvfr](https://doi.org/10.5061/dryad.37pvmcvfr) | Call catalogue, 9 encounters, one hydrophone lowered by hand at the ice edge | U3, U5 (no caller), U6 |
| Bottlenose dolphin click sampling rates, Dryad [4f4qrfj99](https://doi.org/10.5061/dryad.4f4qrfj99) | Echolocation clicks | U3, U5, U6 |
| Harbour porpoises at an oil platform, Dryad [msbcc2fw5](https://doi.org/10.5061/dryad.msbcc2fw5) | Click-logger detections, 21 stations | U3, U5, U6 |
| Réunion marine mammal eDNA ([10.15468/b8ca8b](https://doi.org/10.15468/b8ca8b), [10.57745/u0pdjw](https://doi.org/10.57745/u0pdjw)) | eDNA detections | U3, U5, U6 |

### Two dolphin datasets the filter missed (post hoc)

The TWO term of the frozen filter has no wording for "second tag". A post hoc search of the full metadata of all 476 unscreened records for wording about a second animal gives 12 records with 9 titles ([list](datacite_residual/out/posthoc_second_animal.tsv)). I read each of them. Only these two datasets (four DOIs, two per dataset) describe calls together with the movement of two animals tagged at once. All facts below come from the DataCite and figshare records. **No data file was downloaded.**

| | [16920577](https://doi.org/10.6084/m9.figshare.16920577), second case study | [16915687](https://doi.org/10.6084/m9.figshare.16915687), first case study |
| --- | --- | --- |
| Tagged | On each of four dates an adult male and his alliance partner: 7 and 9 May 2012, 6 May 2014, 11 May 2017 | A female and her dependent calf, 11 May 2015, with allied males |
| Calls | Modulation rate and temporal occupancy (%) of the calls of the focal tagged male: **the caller is known** | Measures of "male vocalizations". The record does not say which male |
| Movement | Change in pointing angle, change in roll and activity (VeDBA) of both males | The same for mother and calf |
| U1 open, licence | Met by the records: one public file (54,657 bytes), CC BY 4.0 at DataCite and in figshare's [OAI-PMH record](https://api.figshare.com/v2/oai?verb=GetRecord&metadataPrefix=oai_dc&identifier=oai:figshare.com:article/16920577). Only the licence field of figshare's article API is empty | The same, 23,927 bytes |
| U2 toothed whale | Met | Met |
| U3 two animals, 10 min on related clocks | **Not verified.** Both tags stand in one table with a time and an interaction number, but no durations are given | **Not verified**, same reason |
| U4 one group | Met (alliance partners) | Met (mother and calf) |
| U5 call times with a caller | Caller given. Times only as 2 s steps, and the record does not describe how calls were assigned | Not met as described: no individual caller |
| U6 depth or 3D movement at 1 Hz or finer | **Fails.** One value per 2 s | **Fails.** One value per 2 s |

So neither is usable under the frozen rule. They bear on the Stage 4 question because the listener candidate's movement stands beside the calls. Whether they are the nearest in the residual is unknown, because 476 records were not screened. They belong to Marco Casoli, Mark Johnson, Katherine McHugh, Randall Wells and Peter Tyack 2022, *Parameterizing animal sounds and motion with animal-attached tags to study acoustic communication*, [*Behavioral Ecology and Sociobiology* 76: 59](https://doi.org/10.1007/s00265-022-03154-0). The two records do not cite the paper. The link comes from two sister deposits by the paper's five authors, [14040218](https://doi.org/10.6084/m9.figshare.14040218) (first case study) and [14130338](https://doi.org/10.6084/m9.figshare.14130338) (second). They carry the paper's title, and their tables have the same file names without `_with2ndtag`. Each comes with a readme file. Both are among the 657 and were counted as already seen. None of their files was opened. The paper's abstract already reports how senders and receivers moved with the features of calls. Anyone who uses these tables should start from that result. A test at 2 s steps would need its own plan, and first a check of the interaction lengths.

### One listed record to screen next

Lauren M. Baggett, Eric R. Snyder, Alba Solsona-Berga, Isabelle J. Curran, Sean M. Wiggins, John A. Hildebrand, Ana Širović, Kaitlin E. Frasier and Simone Baumann-Pickering (2025), *Long-term monitoring of Ziphius cavirostris behavior using 3D tracking from fixed hydrophone arrays off Southern California*, Dryad [10.5061/dryad.280gb5n1r](https://doi.org/10.5061/dryad.280gb5n1r). It passed the keyword filter but has no strict two-animal term, so it was [listed](datacite_residual/out/candidates.tsv) and not screened. Its title gives only the Latin name, so it is not among the 149 either. An earlier version of this page did not name it.

- **Its public record says:** 2,738 tracks of diving goose-beaked whales at four sites, 2018–2023, located from their own echolocation clicks. Groups at depth had 1 to 9 whales, 2.34 on average. Each encounter has one file with a UTC time, an XYZ position, a smoothed position, a confidence interval and a whale number for each located point. CC0, one zip of 62,181,296 bytes and a readme.
- **Not verified:** how long two whales are tracked together (U3), how far apart they are (U4) and how often a position comes (U6). The record does not state them. Access without a login (U1) was not tried, and #3256 counts Dryad files as needing one. U5 is open too: the clicks are sonar, and #3256 failed another beaked whale table because it holds echolocation only.
- **A limit by design:** a whale is located only while it clicks, so a silent listener has no position.

No file was opened. This is a pointer, not a screen and not a claim that the data are usable.

**Other unscreened records, read post hoc.** I read the titles of all 476, and the opening of the description for those that name a toothed whale (not for the satellite tracks of single false killer whales and pilot whales). They include the 2026 Zenodo satellite-tag records of Norwegian killer whales ([24394927](https://doi.org/10.5281/zenodo.24394927)) and Skagerrak pilot whales ([24396521](https://doi.org/10.5281/zenodo.24396521)), both restricted and embargoed. They also include a WHOI abstract on Sarasota dolphin playbacks filmed by drone with DTAGs ([10.26025/1912/69819](https://doi.org/10.26025/1912/69819)) and the narwhal release of section B. Among the 74 non-strict candidates, the toothed-whale records are mostly passive-acoustic arrays or single-hydrophone collections. They include the DECAF records of beaked whales off AUTEC, with tracks and click times of tagged whales, which #3256 had already listed through DataONE without checking further. Reading metadata this way is not a U1–U6 screen, and a deposit can hold more than its description says.

## B. The Blackwell et al. 2018 narwhal release (S-NARWHAL-SOUNDPROD)

Downloaded under dated note 2, 48,651,353 bytes. The MD5 matches figshare (`f487f716…`). [`codetect.py`](datacite_residual/codetect.py) wrote [codetect.json](datacite_residual/out/codetect.json). DataCite lists the release under CC0 1.0. We publish counts only.

**Contents.** 1,384,655 rows for six whales: Freya 2013, Thora and Mára 2014, Frida 2015, Eistla and Balder 2016. Steps are 1 s, with 19 zero steps in Eistla's series and 10 in Thora's. The Call column is 0 or 1 (1,587 ones). Every row parses. The release trims each record to start later than the Zenodo click series of #3256: Balder starts on 26 Aug 03:59:37, not 24 Aug. Eistla runs from 25 Aug 07:09:00 to **28 Aug 19:47:28**, which is the tag-off time the paper gives. #3256 found that both earlier releases stop 93 min before it. Mára's record is 1.0 h, which the paper attributes to a power reset.

**Clock between the two releases: shared for both whales.** On the 299,101 seconds that Eistla's series share between this release and figshare 15050277, depth agrees within 0.5 m on every second. For Thora it agrees on 81.7% of 331,122 shared seconds. The other 60,516 seconds are all of one kind: this release gives a negative depth (down to −3.19 m) and the Ames release gives exactly 0. The figshare description says that negative depths count as surface. With negative depths set to 0, Thora's depths agree on **all** 331,122 seconds, within 0.05 m ([`posthoc_narwhal.py`](datacite_residual/posthoc_narwhal.py), [output](datacite_residual/out/posthoc_narwhal.json)). The best shift in the earlier search ([`blackwell_check.py`](datacite_residual/blackwell_check.py), [output](datacite_residual/out/blackwell_check.json)) is 0 s for both. Calls agree only partly: in Eistla's shared seconds, 364 seconds are flagged in both releases, against 447 labelled in the Ames release and 489 flagged in this one.

**Sanity check (pre-stated): not passed as stated.** The plan compared "Call = 1 seconds" with the totals of Ames et al. 2021. `codetect.py` counted call rows: Eistla 508 against 500 (+1.6%, "close"), Thora 762 against 586 and Freya 21 against 26 (both no match). Repeated timestamps make the distinct seconds fewer: 489 for Eistla and 752 for Thora. By the plan's own wording Eistla is then 2.2% short, which is also "no match". The co-detection test uses distinct seconds. That was the wrong target, since this release belongs to Blackwell et al. 2018. **Post hoc**, against Table 3 of Blackwell et al. 2018 (read through Europe PMC): Frida 149 = 149 and Mára 1 = 1 match exactly. Balder 146 against 148 and Thora 762 against 768 are close. Eistla 508 against 530 and Freya 21 against 39 fall short. In all, 1,587 against the paper's 1,635. The table's note says a few early calls of Thora and Eistla were *excluded* from it, so the file being *short* is not explained.

**Co-detection test (pre-stated in dated note 2).** Lags from −600 to +600 s. A match is a partner call onset within ±1 s of cue time + lag. The null shifts the partner's series circularly by 1 to 12 h (1,000 draws, seed 1).

| Pair, cue → target | Cue seconds | Target seconds | Overlap | Best match (lag) | Null mean / 99th pct | Halves' best lags | Shown? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Eistla own calls → Balder (primary)** | 160 | 67 | 63.8 h | 4 (−83 s) | 2.7 / 9 | +124, −83 | **No** |
| Eistla all calls → Balder | 411 | 67 | 63.8 h | 9 (−84 s) | 4.6 / 15 | −190, −84 | No |
| Balder all calls → Eistla | 67 | 411 | 63.8 h | 6 (−488 s) | 4.1 / 10 | +190, −488 | No |
| **Thora own calls → Mára (primary)** | 24 | 1 | 1.01 h | 1 (−549 s, 9 tied lags) | 0.9 / 2 | one half empty | **No** |
| Thora all calls → Mára | 28 | 1 | 1.01 h | 1 | 1.2 / 2 | one half empty | No |
| Mára all calls → Thora | 1 | 28 | 1.01 h | 1 | 0.5 / 1 | one half empty | No |

For Thora and Mára the null column means nothing: their overlap lasts 3,655 s, so 32% of the null's shifts of 1–12 h wrap back into the ±600 s window. That pair is untested. At lag 0 every pair has 0 matches. A call heard on both tags would match at a lag equal to the clock offset plus the travel time, which is at most a few seconds within hearing range. No lag stands out.

**Why the test is weak, stated plainly.** Calls were flagged at 1 s resolution by analysts. A faint call of a distant whale may not have been flagged on the partner's tag. Balder's tag sampled the LF channel only and flagged 67 call seconds in 63.8 h. The paper did not expect many calls of other whales in the LF files, because most narwhal calls are made of clicks with almost no energy below 20 kHz. So "no co-detection" means no shared flagged calls, not that Balder could not hear Eistla. It cannot exclude short periods within range. The ±600 s lag window assumes the two tag clocks differ by less than 10 min. Nothing ties Balder's clock to Eistla's. Only 25 of Eistla's 160 own-call seconds have any Balder flagged second within ±600 s, so few cues can match at all. To see what the test could find, k of Eistla's own-call seconds, moved by one fixed offset, replaced k of Balder's 67 seconds, 40 times for each k (post hoc). The frozen rule then said "shown" in 0 runs for k = 3, 1 for 5, 14 for 8, 30 for 10 and all 40 for 15. It can see about 10 shared calls or more, not a few. The sub-area codes come from the nearest Argos/GPS fix (paper, Methods). The fixes themselves are not in the file, and their spacing and accuracy are not given in it.

## Checks before scoring (AGENTS.md)

- **Rows two tags both list:** this is the question being tested. No call is shown on both tags.
- **Clock offsets between joined tables:** the Ames and Blackwell releases share the file clock for both whales. The relation between the two tags of a pair remains unknown.
- **Enough outcome on later dates:** no listener outcome is scored.
- **Explanatory sentences:** the counts come from the saved outputs. Not computed are the reading of the paper's Table 3 note and the contents of the Hakai and dolphin records, which are taken from their own descriptions.

## Claim limits

- Only 37 of the 513 residual records were screened. The two dolphin datasets and the narwhal release were all dropped by the filter, so the filter does miss relevant records. How many more it missed is unknown.
- DataCite metadata only. Collections whose records do not name a toothed-whale taxon and a device term are invisible, and journal supplements that never reached a DataCite repository are absent. The query misses at least 20 dataset records that use only plural phrases, and all records not typed as datasets.
- "Already seen" was built from the repository, the saved #1062 thread, saved replies of this owner's earlier screens, the first 600 characters of the 468 open pull requests of 26 December and the full text of 100 open pull requests of 21 December. A record named only further down in a pull request, or in its files, would count as new. In the other direction, 57 of the 144 are named in no file of the repository or of the four pull requests above (section A), so "already seen" is not "already assessed". The lists here name all 657 records. A later screen that uses the same rule should leave `experiments/datacite_residual/` out of its search, or it will skip records that no one assessed.
- DataCite can answer a large query with part of the records under load. The total of 657 was confirmed by two complete repeats on the same day.
- The hand screen used the DataCite record and, for the Hakai record, the repository's public package metadata. No data file of any screened record was opened. #3256 counts Dryad files as needing a login, which fails U1. The hand screen did not mark that for its 17 Dryad records. Each of them fails another criterion, so no verdict depends on it.
- The narwhal release was found outside the screened set, by reading titles after the filter. Its test was fixed in a dated note before download, but the choice to look was post hoc.
- The pre-stated sanity target was wrong. The Table 3 comparison was chosen afterwards and reproduces two of six counts exactly.
- Co-detection uses analyst call flags at 1 s, not audio. Absence of shared flags is weak evidence of separation.
- DataCite lists CC0 1.0 for figshare 6217754 and CC BY 4.0 for figshare 15050277. The licence field of figshare's article API is empty for both, as it is for 9 of 42 other figshare articles in the enumeration, all 9 with a licence at DataCite. figshare's own OAI-PMH service does list a licence: CC0 for [6217754](https://api.figshare.com/v2/oai?verb=GetRecord&metadataPrefix=oai_dc&identifier=oai:figshare.com:article/6217754) and CC BY 4.0 for [15050277](https://api.figshare.com/v2/oai?verb=GetRecord&metadataPrefix=oai_dc&identifier=oai:figshare.com:article/15050277) and both dolphin tables. The figshare web pages were not seen. Counts only are published.

## Closest work

- **Merged [T-2629](../theories/failed/voice-or-mover.md) (#2629) asked nearly the same question first**, on 24 December: is there open data on toothed whales with a known caller and a companion that can be followed? Its [plan](voice-or-mover/plan.md) lists beaked whale, pilot whale and Risso's dolphin deposits found in Dryad, Zenodo, Figshare, Movebank and others through DataCite, and why each falls short. It does not name the two dolphin datasets above. This study is a re-check with one fixed query, every page read and fixed criteria, but it screened only 37 records.
- **Merged [T-2814](../theories/failed/heard-company.md) (#2814)** used one of those deposits, the minute table of beaked whales that hear companions on their own tag. **Merged [T-2797](../theories/current/narwhal-control.md) (#2797)** used another narwhal release of the same team.
- **[#3256](https://github.com/DenisSergeevitch/whales2human/pull/3256)** (open, this owner) found the narwhal pairs and left U3 and U4 open. This study adds a release #3256 did not have (Balder's and Mára's call onsets, and fjord areas), tests the pairs with it, and gets no answer on U3 from calls and adds sub-area evidence on U4 for Balder & Eistla. #3256 as first posted said that figshare 15050277 states no licence. DataCite and figshare's OAI-PMH service list CC BY 4.0 for it. #3256 used the Zenodo click series and the Ames call labels, all dates 2013–2019.
- **[#3273](https://github.com/DenisSergeevitch/whales2human/pull/3273)** and **[#1949](https://github.com/DenisSergeevitch/whales2human/pull/1949)** (open, this owner): managed-care slice and killer-whale DTags. The Hakai record is from the same research programme as S1869P (#1869, merged) but a different record: drone video, not tag tables.
- **[#1476](https://github.com/DenisSergeevitch/whales2human/pull/1476)** (open), **[#1575](https://github.com/DenisSergeevitch/whales2human/pull/1575)**, **[#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950)** (merged), **[#1991](https://github.com/DenisSergeevitch/whales2human/pull/1991)** and **[#3257](https://github.com/DenisSergeevitch/whales2human/pull/3257)** (open): sperm-whale screens.
- **Merged [#2088](axis-memory-archive.md) and [#2610](paired-rebound-archive.md):** DataCite queries for sperm whales only. This enumeration adds the other toothed whales and reads every page.

## Post hoc after review (2026-12-26, after the results commit)

A blind reviewer agent reran `codetect.py`, `blackwell_check.py` and `residual.py`. It recounted the decisive narwhal numbers with its own code: the maximum of 4, 0 matches at lag 0, and the same-area share of 24.26%. It also checked the commit and file times. Nothing changes the verdict: no usable collection, Stage 4 `found` not passed, no co-detection shown. The fixes:

- **"Apart" was too strong.** The Area code is the nearest Argos/GPS fix assigned to four coarse sub-areas (Blackwell et al. 2018, Methods), which the first version wrongly said was undocumented. The text now says "different sub-areas", gives the method and its limit, and states that the Mára–Thora pair is untested rather than apart.
- **Seconds, not calls.** The cue and target series are flagged seconds. The new post hoc script [`review_fix.py`](datacite_residual/review_fix.py) ([output](datacite_residual/out/review_fix.json)) counts 96 clusters in Eistla's 160 own-call seconds and 37 in Balder's 67 flagged seconds (a gap of more than 10 s starts a new cluster). Balder's flags include calls of other whales. The circular-shift null keeps the same clustering, so the test is unaffected.
- **Same-area subset, new and post hoc.** Restricted to Eistla's 43 own-call seconds in the 55,717 seconds when both whales carried the same sub-area code, the best match is 4 at −83 s. The null mean is 1.16 and its 99th percentile 5 (p = 0.087, seed 3), so co-detection is not shown. All 4 best-lag matches of the full test fall in same-area seconds. Only 25 of the 160 cue seconds have any Balder flag within ±600 s.
- **Clock.** The heading "Same clock as the Ames release" now says the clock is shown for Eistla only. The Thora disagreement starting just before the Thora–Mára overlap is stated. (Replaced on 2026-12-26: the clock is shared for both whales, see the next section.) The ±600 s window assumes the tag clocks differ by less than 10 min, which is not checked.
- **Tie rule.** L\* is the tied lag nearest zero (−83 s). The first lag reaching the maximum is −97 s. The page already lists the tied lags.
- **Timeline of dated note 2.** Note 2 says "after the hand screen". The records file was written at 12:53 and note 2 was committed at 12:55, while the per-record screen table entered only the results commit (13:00). The order of the screen and the note cannot be verified from the commits. What can be verified is that note 2 preceded the narwhal download (12:55:24 commit, 12:55:40 file).
- **PR text:** "sanity check" now reads "not passed as stated".

**Replaced wording:**

- Title: "one new narwhal release shows the paired whales apart and no call heard on both tags".
- Short answer: "Eistla's 160 own calls … against Balder's 67 call onsets".
- Short answer: "So for at least three quarters of the overlap the two tagged whales were in different fjords, which argues against treating this pair as one group. Mára and Thora were both in Fønfjord for the whole of their 1 h."
- Section B: "**Same clock as the Ames release.**" and "so they are not a clock shift. Their cause is unknown."
- Section B: "The fjord-area codes are the stronger evidence that the pair was mostly apart. The release does not say how Area was assigned (GPS, Argos or another method), and positions are not in the file."
- Table header: "Cues | Target onsets".

## Corrections after the second review (2026-12-26)

A second reviewer agent checked the page against the public records. Each point was checked again before it was changed. The frozen scripts and their outputs are unchanged, and the new checks are in three scripts marked post hoc. The verdict of the frozen rule stands: none of the screened records is usable, Stage 4 `found` is not passed and no co-detection is shown. What changed:

- **Scope.** The title said "513 records no screen had named, none usable". Only 37 of them were screened. Whether the other 476 are usable was not assessed.
- **Missed datasets.** The page called the Hakai record the "one new lead" and did not mention figshare 16920577 and 16915687, although their titles say "second available Dtag" and they were in `residual.tsv`. They are now described, with the criteria they fail and those not verified.
- **Licences.** The page said "No licence is shown (fails U1)" for figshare 6217754 and "Neither narwhal release states a licence". That came from the empty licence field of figshare's API. The DataCite records list CC0 1.0 for [6217754](https://doi.org/10.6084/m9.figshare.6217754) and CC BY 4.0 for [15050277](https://doi.org/10.6084/m9.figshare.15050277), and the saved enumeration already held both. The release is not usable because of U3 and U4, not because of its licence.
- **Recall.** The page said 4 of 5, with Zenodo 7991775 missing because its metadata "evidently names neither a toothed-whale taxon nor a device term". It is 5 of 5, and that explanation was wrong.
- **Completeness.** The page and the records called the enumeration "complete". It covers records typed as datasets that match the exact query, and quoted plurals are missed.
- **"Toothed-whale datasets".** The 657 are records matching a query. 269 of them name a cetacean or a DTAG in the title.
- **"No open PR had named".** Open pull requests were compared by the first 600 characters of their description only.
- **Thora's clock.** "Their cause is unknown" and "this unresolved doubt" are replaced: all disagreeing seconds are negative depths against 0.
- **Sanity count.** 508 and 762 are call rows. The distinct seconds are 489 and 752.
- **Hand screen.** The page listed reasons for six of the 37 records. The table now has all 37. It was written afterwards, so it cannot show when the screen was done.
- **Null of Thora–Mára, and power.** Both are now computed.

### Check of the corrections (2026-12-26)

The second reviewer then read the corrected page. The title, the verdict, "0 of 37 usable" and "no co-detection shown" stand. What changed:

- **"Closest" and "nearest".** The page said "The closest datasets are among those the filter dropped" and called the two dolphin tables "still the nearest to the Stage 4 question in the residual". With 476 records unscreened, nothing supports that. The page did not name the Dryad record 280gb5n1r, which was among the 74 unscreened candidates and also bears on the question. It is now described and still not screened.
- **"Already seen".** The page gave 144 without saying that half of it rests on saved replies that are not public, and that 57 of the records are named in no file of the repository or of the four pull requests named above.
- **The paper behind the dolphin tables.** "The paper they appear to belong to" is replaced: two sister deposits by the paper's authors carry its title.
- **Licences.** "The licence field of figshare's own API is empty" is true only of its article API. figshare's OAI-PMH service lists the licences.
- **Hand screen.** Two shark and ray records ([6611026](https://doi.org/10.5281/zenodo.6611026) and its version 6885455) say "Embargoed Access" beside CC BY 4.0. The table now says so. They fail U2 and U5 either way.
- **Null of the primary test.** The 99th percentile of 9 comes from 1,000 random shifts. Over all 79,202 allowed shifts it is also 9, and 27% of the shifts match 4 or more seconds, as the real alignment does. Other draws of 1,000 shifts give 7 to 9 ([output](datacite_residual/out/posthoc_narwhal.json)). The observed 4 is below all of these.

## Reproduce

```sh
D=/path/to/data   # shared data folder
E=experiments/datacite_residual
python3 -I $E/enumerate.py --raw $D/datacite-residual/pages2 --out $D/datacite-residual/records.jsonl
python3 -I $E/residual.py --records $D/datacite-residual/records.jsonl --repo-commit 020107111 --data-dir $D --out $E/out
python3 -I $E/codetect.py --blackwell $D/S-NARWHAL-SOUNDPROD/blackwell2018.txt --ames-dir $D/S-NARWHAL-CALLS --out $E/out/codetect.json
python3 -I $E/blackwell_check.py --blackwell $D/S-NARWHAL-SOUNDPROD/blackwell2018.txt --ames-dir $D/S-NARWHAL-CALLS --out $E/out/blackwell_check.json
python3 -I $E/review_fix.py --blackwell $D/S-NARWHAL-SOUNDPROD/blackwell2018.txt --ames-dir $D/S-NARWHAL-CALLS --out $E/out/review_fix.json
# post hoc, after the second review
python3 -I $E/posthoc_screen.py --records $D/datacite-residual/records.jsonl --out $E/out
python3 -I $E/posthoc_seen.py --records $D/datacite-residual/records.jsonl --repo-commit 020107111 --data-dir $D --branch 3256=055d0d6f0 --branch 3273=ea67a943e --branch 1949=754f95e00 --branch 3257=66edcb721 --out $E/out
python3 -I $E/posthoc_narwhal.py --blackwell $D/S-NARWHAL-SOUNDPROD/blackwell2018.txt --ames-dir $D/S-NARWHAL-CALLS --out $E/out/posthoc_narwhal.json
python3 -I $E/posthoc_catalogue.py --raw RAW --records $D/datacite-residual/records.jsonl --fetch --out $E/out   # RAW: an empty folder outside the repository
```

A new enumeration returns whatever DataCite holds on the day, so counts can change. The same goes for `posthoc_catalogue.py --fetch`. Without `--fetch` it scores saved replies and always gives the same files. `residual.py` also reads the saved replies of earlier screens that exist only in this owner's data folder, so another person's "already seen" set will be smaller unless those replies are fetched again: 72 records with the repository alone, which leaves 585. The narwhal scripts are deterministic (seeds 1 to 5) given the files with the checksums in [inputs.sha256](inputs.sha256). `posthoc_narwhal.py` takes a few minutes, and so does `posthoc_seen.py`. The latter needs the four branch commits, which are the heads of those pull requests on 26 December. The hand screen ([hand-screen.tsv](datacite_residual/hand-screen.tsv)) is a manual step.

**What can be recounted from the committed tables.** 657, 144, 72, 57, 585 and 269 from [posthoc_seen.tsv](datacite_residual/out/posthoc_seen.tsv). 513, 111, 476, 402, 74, 153, 149 and the filter terms from [residual.tsv](datacite_residual/out/residual.tsv), and 37 from [hand-screen.tsv](datacite_residual/hand-screen.tsv). The 2,103 matches without the dataset restriction are a total that DataCite reports. Their records were not saved.

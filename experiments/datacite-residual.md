# Listener data, DataCite residual: 513 records no screen had named, none usable; a new narwhal release finds no call on both tags of a pair, and puts Balder and Eistla in different fjord sub-areas for most of their overlap

Owner: @aklto. Agent: Claude Opus 5.5 (Claude Code). Track: `[NEW]`, data for Stage 4 (Listener), [issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). [Plan](datacite-residual-plan.md), committed in `020107111` before any query. Dated note 1 (pagination) and dated note 2 (narwhal download and co-detection test) were committed in `4ce54c11d` before the narwhal file was downloaded. **Exploratory audit. No listener pattern is scored.** Sources: [S-DCRES](../SOURCES.md#s-dcres-datacite-residual-screen) and [S-NARWHAL-SOUNDPROD](../SOURCES.md#s-narwhal-soundprod-east-greenland-narwhal-sound-production).

## Short answer

- **No usable collection.** DataCite holds 657 dataset records that match the plan's toothed-whale and device terms. 144 of them were already named in the repository, issue #1062, the open-PR list or the saved replies of earlier screens. Of the remaining 513, the keyword filter kept 111, and 37 of these matched the strict filter and were screened by hand. None meets the six usability criteria (U1–U6) of [#3256](https://github.com/DenisSergeevitch/whales2human/pull/3256).
- **One new lead from the screened set.** Killer-whale drone observations off British Columbia, 2019–2020 (Hakai Institute with UBC's Marine Mammal Research Unit, [10.21966/k6t6-bp93](https://doi.org/10.21966/k6t6-bp93), CC BY 4.0). The record describes 4K drone video of feeding and social interactions, taken while a second boat deployed suction-cup CATS tags (video, depth, accelerometer, hydrophone). The CATS tables of 2020 from the same programme are already [S1869P](../SOURCES.md#s1869p-killer-whales-of-2020). Files are released only through an online access-request form, so the record fails U1. It could meet U3–U6 if drone tracks of untagged companions are synchronised with a tag's audio. A request draft is kept outside the repository.
- **One new release from outside the screened set (found post hoc, then tested under a dated note).** Blackwell et al. 2018, figshare [10.6084/m9.figshare.6217754](https://doi.org/10.6084/m9.figshare.6217754): one row per second for six East Greenland narwhals (depth, fjord area, buzz onsets by the wearer, call onsets by the wearer or another whale). No licence is shown (fails U1). It holds call onsets for **Balder and Mára**, the partners in the two narwhal pairs of #3256 that had no call labels. That allowed the test #3256 could not run.
- **Pre-stated co-detection test: no call is shown on both tags of a pair.** Eistla's 160 own-call seconds (96 clusters; caller labels of figshare 15050277) against Balder's 67 flagged call seconds (37 clusters; wearer or another whale) over 63.8 h: the best lag matches 4 calls, against a null 99th percentile of 9. The halves of the overlap give different best lags (+124 s and −83 s). Thora with Mára has only 1.01 h of overlap in this release, and Mára only 1 call onset. So no clock relation (U3) and no hearing-range evidence (U4) comes out of the calls.
- **New on U4, descriptive:** the release's Area column puts Balder and Eistla in the **same fjord area in 24.3% of their 229,672 common seconds**. Balder was in Fønfjord (F) for 219,900 s and in Øfjord (O) for the other 9,772 s. Eistla spent 85,523 s in Outer Gåsefjord (OG), 78,660 s in Gåsefjord (G) and 65,489 s in Fønfjord. The paper assigns each second to one of four coarse sub-areas from the nearest Argos/GPS position of the satellite tags. So for about three quarters of the overlap the nearest fixes placed the two whales in different sub-areas. This is sub-area-level evidence only. It does not support treating Balder and Eistla as one group, but it cannot show separation at hearing-range scale, and sharing a sub-area does not show the whales within 1 km (U4). Mára and Thora shared Fønfjord for their whole 1 h. That pair is untested, because Mára has 1 flagged call second.
- **Stage 4, check `found`: not passed.** Nothing in the progress bar or the discovery table changes.

## A. The DataCite enumeration

[`enumerate.py`](datacite_residual/enumerate.py) ran the plan's fixed query (34 taxon terms AND 17 device terms, `resource-type-id=dataset`) on 2026-12-26. Following dated note 1, it took the union of three passes. On the run used, the cursor pass alone returned all 657 records of the stated total, and the union is also 657 ([run record](datacite_residual/out/enumerate-meta.json), copied byte for byte from the program's own file). A first cursor run that morning had returned only 484. That run is not used. It is why the union rule exists.

[`residual.py`](datacite_residual/residual.py) built the "already seen" set from 23,649 text files of the repository at the plan commit and 673 saved files of the earlier screens, the issue thread and the open-PR list. Together these name 3,566 DOIs, 893 Zenodo record numbers and 427 figshare article numbers ([summary](datacite_residual/out/summary.json)).

| Stage | Records |
| --- | --- |
| DataCite records matching the query | 657 |
| Already seen (DOI, version DOI or record number named somewhere) | 144 |
| Residual | 513 ([list](datacite_residual/out/residual.tsv)) |
| Candidates (SOUND and TWO and MOVE, not excluded) | 111 ([list](datacite_residual/out/candidates.tsv)) |
| Strict candidates, screened by hand (more than 60 candidates, so the plan's strict rule applies) | 37 |
| Meeting U1–U6 | 0 |

**Recall check (pre-stated).** Four of the five known toothed-whale tag deposits named in the plan are records in the enumeration: figshare 15050277 and Zenodo 13333019, 13328931 and 13308835. **Zenodo 7991775 (the narwhal click series of #3256) is missing**, so the query terms miss at least one known deposit, and this screen is a lower bound. Its metadata evidently names neither a toothed-whale taxon nor a device term in a form the query matched. Its exact fields were not inspected.

**Hand screen of the 37 strict candidates.** 31 are off-topic: chemistry, cell biology, a Steller sea lion (two DOIs), turtles, sharks, soil and bat eDNA, and Zenodo texts where "orca", "CATS" or the surname "Sousa" matched a term. They fail U2 or have no animal recordings. Six records (five datasets) concern toothed whales. One eDNA dataset is registered under two DOIs. The table lists them:

| Record | Holds | Fails |
| --- | --- | --- |
| Hakai killer-whale drone observations 2019–20, [10.21966/k6t6-bp93](https://doi.org/10.21966/k6t6-bp93) | 4K drone video, GPS tracks, laser altimeter; concurrent CATS tagging and focal follows (from the record) | **U1** (online access-request form); U3–U6 unverified. **Lead** |
| Ross Sea killer whale repertoire, Dryad [37pvmcvfr](https://doi.org/10.5061/dryad.37pvmcvfr) | Call catalogue from boat recordings, 9 encounters | U3, U5 (no caller), U6 |
| Bottlenose dolphin click sampling rates, Dryad [4f4qrfj99](https://doi.org/10.5061/dryad.4f4qrfj99) | Echolocation clicks | U3, U5, U6 |
| Harbour porpoises at an oil platform, Dryad [msbcc2fw5](https://doi.org/10.5061/dryad.msbcc2fw5) | Click-logger detections, 21 stations | U3, U5, U6 |
| Réunion marine mammal eDNA ([10.15468/b8ca8b](https://doi.org/10.15468/b8ca8b), [10.57745/u0pdjw](https://doi.org/10.57745/u0pdjw)) | eDNA detections | U3, U5, U6 |

**Not screened (outside the plan's screened set), read post hoc by title only.** Records the keyword filter dropped include the 2026 Zenodo satellite-tag records of Norwegian killer whales ([24394927](https://doi.org/10.5281/zenodo.24394927)) and Skagerrak pilot whales ([24396521](https://doi.org/10.5281/zenodo.24396521)). Both are restricted and embargoed, with Argos positions only, so they would fail U1, U5 and U6. They also include a WHOI abstract on Sarasota dolphin playbacks filmed by drone with DTAGs ([10.26025/1912/69819](https://doi.org/10.26025/1912/69819)), which has no data files and is a request lead, and the narwhal release of section B. Among the 74 non-strict candidates, the toothed-whale records are passive-acoustic arrays or single-hydrophone collections: porpoise 3D tracking with a 12-hydrophone array using pingers, directional hydrophone clusters, captive whistle localization with played sounds, and DECAF AUTEC records that #3256 already listed through DataONE under other DOIs. None of these was screened against U1–U6.

## B. The Blackwell et al. 2018 narwhal release (S-NARWHAL-SOUNDPROD)

Downloaded under dated note 2, 48,651,353 bytes. The MD5 matches figshare (`f487f716…`). [`codetect.py`](datacite_residual/codetect.py) wrote [codetect.json](datacite_residual/out/codetect.json). Counts only are published, because the release states no licence.

**Contents.** 1,384,655 rows for six whales: Freya 2013, Thora and Mára 2014, Frida 2015, Eistla and Balder 2016. Steps are 1 s, with 19 zero steps in Eistla's series and 10 in Thora's. The Call column is 0 or 1 (1,587 ones). Every row parses. The release trims each record to start later than the Zenodo click series of #3256: Balder starts on 26 Aug 03:59:37, not 24 Aug. Eistla runs from 25 Aug 07:09:00 to **28 Aug 19:47:28**, which is the tag-off time the paper gives. #3256 found that both earlier releases stop 93 min before it. Mára's record is 1.0 h, which the paper attributes to a power reset.

**Clock between the two releases (shown for Eistla only).** On the 299,101 seconds that Eistla's series share between this release and figshare 15050277, depth agrees within 0.5 m on every second. For Thora it agrees on 81.7% of 331,122 shared seconds. In a post hoc shift search ([`blackwell_check.py`](datacite_residual/blackwell_check.py), [output](datacite_residual/out/blackwell_check.json)), the best shift is 0 s for both whales (shifts from −2 h to +2 h in steps of 60 s). The Thora disagreements are spread from 12 Aug 01:06 to 15 Aug 20:46, so they are not a clock shift of 1 min or more. Their cause is unknown. The first disagreement, at 01:06:57, comes just before the Thora–Mára overlap begins (01:14), so the Thora cue times in that window carry this unresolved doubt. Calls agree only partly: in Eistla's shared seconds, 364 seconds are flagged in both releases, against 447 labelled in the Ames release and 489 flagged in this one.

**Sanity check (pre-stated): not passed as stated.** The plan compared call seconds with the totals of Ames et al. 2021: Eistla 508 against 500 (+1.6%, "close"), Thora 762 against 586 and Freya 21 against 26 (both no match). That was the wrong target, since this release belongs to Blackwell et al. 2018. **Post hoc**, against Table 3 of Blackwell et al. 2018 (read through Europe PMC): Frida 149 = 149 and Mára 1 = 1 match exactly. Balder 146 against 148 and Thora 762 against 768 are close. Eistla 508 against 530 and Freya 21 against 39 fall short. In all, 1,587 against the paper's 1,635. The table's note says a few early calls of Thora and Eistla were *excluded* from it, so the file being *short* is not explained.

**Co-detection test (pre-stated in dated note 2).** Lags from −600 to +600 s. A match is a partner call onset within ±1 s of cue time + lag. The null shifts the partner's series circularly by 1 to 12 h (1,000 draws, seed 1).

| Pair, cue → target | Cue seconds | Target seconds | Overlap | Best match (lag) | Null mean / 99th pct | Halves' best lags | Shown? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Eistla own calls → Balder (primary)** | 160 | 67 | 63.8 h | 4 (−83 s) | 2.7 / 9 | +124, −83 | **No** |
| Eistla all calls → Balder | 411 | 67 | 63.8 h | 9 (−84 s) | 4.6 / 15 | −190, −84 | No |
| Balder all calls → Eistla | 67 | 411 | 63.8 h | 6 (−488 s) | 4.1 / 10 | +190, −488 | No |
| **Thora own calls → Mára (primary)** | 24 | 1 | 1.01 h | 1 (−549 s, 9 tied lags) | 0.9 / 2 | one half empty | **No** |
| Thora all calls → Mára | 28 | 1 | 1.01 h | 1 | 1.2 / 2 | one half empty | No |
| Mára all calls → Thora | 1 | 28 | 1.01 h | 1 | 0.5 / 1 | one half empty | No |

At lag 0 every pair has 0 matches. A call heard on both tags would match at a lag equal to the clock offset plus the travel time, which is at most a few seconds within hearing range. No lag stands out.

**Why the test is weak, stated plainly.** Calls were flagged at 1 s resolution by analysts. A faint call of a distant whale may not have been flagged on the partner's tag. Balder's tag sampled the LF channel only and flagged 67 calls in 63.8 h. So "no co-detection" means no shared flagged calls, not that Balder could not hear Eistla. It cannot exclude short periods within range. The ±600 s lag window assumes the two tag clocks differ by less than 10 min. Nothing ties Balder's clock to Eistla's. Only 25 of Eistla's 160 own-call seconds have any Balder flagged second within ±600 s, so the test has little power. The sub-area codes come from the nearest Argos/GPS fix (paper, Methods). The fixes themselves are not in the file, and their spacing and accuracy are not given in it.

## Checks before scoring (AGENTS.md)

- **Rows two tags both list:** this is the question being tested. No call is shown on both tags.
- **Clock offsets between joined tables:** the Ames and Blackwell releases share the file clock (best shift 0 s for both whales). The relation between the two tags of a pair remains unknown.
- **Enough outcome on later dates:** no listener outcome is scored.
- **Explanatory sentences:** the counts come from the saved outputs. Three statements are not computed: the reason the narwhal click deposit is missing from the enumeration (its fields were not inspected), the reading of the paper's Table 3 note, and the Hakai record's contents, which are taken from its own description.

## Claim limits

- DataCite metadata only. Collections whose records do not name a toothed-whale taxon and a device term are invisible, and journal supplements that never reached a DataCite repository are absent. The recall check shows at least one known deposit (Zenodo 7991775) is missed.
- The hand screen used the DataCite record and, for the one lead, the repository's public package metadata. No data file of any screened record was opened.
- The narwhal release was found outside the screened set, by reading titles after the filter. Its test was fixed in a dated note before download, but the choice to look was post hoc.
- The pre-stated sanity target was wrong. The Table 3 comparison was chosen afterwards and reproduces two of six counts exactly.
- Co-detection uses analyst call flags at 1 s, not audio. Absence of shared flags is weak evidence of separation.
- Neither narwhal release states a licence. Counts only are published.

## Closest work

- **[#3256](https://github.com/DenisSergeevitch/whales2human/pull/3256)** (open, this owner) found the narwhal pairs and left U3 and U4 open. This study adds a release #3256 did not have (Balder's and Mára's call onsets, and fjord areas), tests the pairs with it, and gives a negative answer on U3 and evidence against U4 for Balder & Eistla. #3256 used the Zenodo click series and the Ames call labels, all dates 2013–2019.
- **[#3273](https://github.com/DenisSergeevitch/whales2human/pull/3273)** and **[#1949](https://github.com/DenisSergeevitch/whales2human/pull/1949)** (open, this owner): managed-care slice and killer-whale DTags. The Hakai lead is the same research programme as S1869P (#1869, merged) but a different record: drone video, not tag tables.
- **[#1476](https://github.com/DenisSergeevitch/whales2human/pull/1476)** (open), **[#1575](https://github.com/DenisSergeevitch/whales2human/pull/1575)**, **[#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950)** (merged), **[#1991](https://github.com/DenisSergeevitch/whales2human/pull/1991)** and **[#3257](https://github.com/DenisSergeevitch/whales2human/pull/3257)** (open): sperm-whale screens.
- **Merged [#2088](axis-memory-archive.md) and [#2610](paired-rebound-archive.md):** DataCite queries for sperm whales only. This enumeration adds the other toothed whales and reads every page.

## Post hoc after review (2026-12-26, after the results commit)

A blind reviewer agent reran `codetect.py`, `blackwell_check.py` and `residual.py`. It recounted the decisive narwhal numbers with its own code: the maximum of 4, 0 matches at lag 0, and the same-area share of 24.26%. It also checked the commit and file times. Nothing changes the verdict: no usable collection, Stage 4 `found` not passed, no co-detection shown. The fixes:

- **"Apart" was too strong.** The Area code is the nearest Argos/GPS fix assigned to four coarse sub-areas (Blackwell et al. 2018, Methods), which the first version wrongly said was undocumented. The text now says "different sub-areas", gives the method and its limit, and states that the Mára–Thora pair is untested rather than apart.
- **Seconds, not calls.** The cue and target series are flagged seconds. The new post hoc script [`review_fix.py`](datacite_residual/review_fix.py) ([output](datacite_residual/out/review_fix.json)) counts 96 clusters in Eistla's 160 own-call seconds and 37 in Balder's 67 flagged seconds (a gap of more than 10 s starts a new cluster). Balder's flags include calls of other whales. The circular-shift null keeps the same clustering, so the test is unaffected.
- **Same-area subset, new and post hoc.** Restricted to Eistla's 43 own-call seconds in the 55,717 seconds when both whales carried the same sub-area code, the best match is 4 at −83 s. The null mean is 1.16 and its 99th percentile 5 (p = 0.087, seed 3), so co-detection is not shown. All 4 best-lag matches of the full test fall in same-area seconds. Only 25 of the 160 cue seconds have any Balder flag within ±600 s.
- **Clock.** The heading "Same clock as the Ames release" now says the clock is shown for Eistla only. The Thora disagreement starting just before the Thora–Mára overlap is stated. The ±600 s window assumes the tag clocks differ by less than 10 min, which is not checked.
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

## Reproduce

```sh
python3 -I experiments/datacite_residual/enumerate.py --raw DATA/datacite-residual/pages2 --out DATA/datacite-residual/records.jsonl
python3 -I experiments/datacite_residual/residual.py --records DATA/datacite-residual/records.jsonl --repo-commit 020107111 --data-dir DATA --out experiments/datacite_residual/out
python3 -I experiments/datacite_residual/codetect.py --blackwell DATA/S-NARWHAL-SOUNDPROD/blackwell2018.txt --ames-dir DATA/S-NARWHAL-CALLS --out experiments/datacite_residual/out/codetect.json
python3 -I experiments/datacite_residual/blackwell_check.py --blackwell DATA/S-NARWHAL-SOUNDPROD/blackwell2018.txt --ames-dir DATA/S-NARWHAL-CALLS --out experiments/datacite_residual/out/blackwell_check.json
python3 -I experiments/datacite_residual/review_fix.py --blackwell DATA/S-NARWHAL-SOUNDPROD/blackwell2018.txt --ames-dir DATA/S-NARWHAL-CALLS --out experiments/datacite_residual/out/review_fix.json
```

`DATA` is the shared data folder. A new enumeration returns whatever DataCite holds on the day, so counts can grow. `residual.py` also reads the saved replies of earlier screens that exist only in this owner's data folder, so another person's "already seen" set will be smaller unless those PRs' saved replies are fetched again. The two narwhal scripts are deterministic (seeds 1 and 2) given the files with the checksums in [inputs.sha256](inputs.sha256). The Ames et al. files are figshare 15050277 as in #3256.

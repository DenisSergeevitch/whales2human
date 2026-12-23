# T-1991 · Can we link two whales to one continuous recording?

[PR #1991](https://github.com/DenisSergeevitch/whales2human/pull/1991) · @zelibobi4 with OpenAI Codex · 23 December 2026 · Open data question

**No new pair qualifies for a listener test.** Three collection leads appear new to this project. The most useful first question concerns the unsmoothed tracks off Japan. Southern Brazil offers more dates. Two known programmes also have public observation tables that narrow a request to particular days. None of the checks demonstrates that one whale heard another.

[Original plan](https://github.com/zelibobi4/whales2human/blob/7247c668defa5455e2d0e5e22468549299072a5f/experiments/array-recovery/plan.md) · [Inventory and exclusions](../../experiments/array-recovery/inventory.csv) · [Recount](../../experiments/array-recovery/counts.json) · [Methods and search history](../../experiments/array-recovery/search.md) · [Unsent requests](../../experiments/array-recovery/requests.md)

## What would change the verdict?

Start with the [paired recording requirements](paired-data.md) and [request register](https://github.com/DenisSergeevitch/whales2human/issues/1062). [#1476](https://github.com/DenisSergeevitch/whales2human/pull/1476) screened 19 grouped candidates. [#1575](https://github.com/DenisSergeevitch/whales2human/pull/1575) covers historical and public recording leads. [#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950) considers independent caller labels. This audit asks which specific recordings and observer logs might be linkable.

A steward could promote an interval by showing two separately followed animals, a direct-path assignment to A with credible echo alternatives checked, and an independent trace of B before and after the possible sound arrival. Keep assignment independent of B's subsequent timing. Bound range, propagation, clock drift, processing latency and missing coverage. An array that only finds B when B clicks loses B during silence. Smoothing across a putative turn can also move that turn backwards in time. Shared dive stage, prey and vessel operations remain alternatives even with correct attribution.

**S** requires a verified new encounter with independent identities and aligned acoustics and behavior. **A** needs only limited processing to reach a listener test. Both are empty. **B** denotes useful accessible evidence with major limits, here supporting observations only. **C** needs access, metadata or substantial reconstruction. **Rejected** refers to the specified use or claim of novelty. A publication about a recording and the recording itself have different access conditions. Priorities below rank the next information to obtain, so a C lead may come first.

## Priority 1 · Ogasawara, Japan · C

[Ura and colleagues](https://doi.org/10.11188/seisankenkyu.56.471) describe about 40 minutes with two boats off Chichijima on 21 August 2003, with five or six vocal sources (§3, p. 473). [Hirotsu et al. 2010](https://pubmed.ncbi.nlm.nih.gov/20058957/) report six inferred three-dimensional trajectories. The [2011 paper](https://doi.org/10.20697/jasj.67.11_499) describes two near-surface arrays, 50 kHz, 16 bit and boat position and attitude measurements. Figures 4–6 distinguish six labels and consider five whales as a group. The figures cover roughly 1,800 seconds. These durations and counts refer to different portions or stages of analysis. [S1991J](../../SOURCES.md#s1991j-ogasawara-arrays)

Count **one candidate campaign**, pending original deployment and file keys. The [S02](../../SOURCES.md#s02-pacific-codas) Pacific [coverage table](../../experiments/galapagos-ocean/extensions/pacific/coverage.csv) lists Ogasawara in 1994–96 and 2006–08. [S1230J](../../SOURCES.md#s1230j-nemuro-tag-schedule) concerns Nemuro in 2013–14. No date collision there. Population and individual independence remain unknown.

The [thesis review](https://waseda.repo.nii.ac.jp/record/19242/files/Shinsa-5275.pdf) describes matching using direction and timing of activity. A match selected for synchrony cannot independently demonstrate synchrony. Figure 5 uses interpolation and a 0.001 Hz smoothing step. **Ask for unfiltered, time-stamped assignments and alternative matches near crossings**, clock calibration, observer coverage and gap masks. Without independent continuity for B, retain only the source-separation question. Social exchanges are unverified.

## Priority 2 · Pelotas Basin, Brazil · C

[De Castro's 2018 thesis](https://repositorio.ufjf.br/jspui/handle/ufjf/8270) reports three R/V Atlântico Sul cruises in 2014–15 with visual transects and towed hydrophones. Table 1.1 and the adjoining text distinguish **24 encounters over 13 recording days** from **21 on-effort encounters** used for analysis. Day and night effort sum to 209 h 25 min 36 s. The three cruises contributed 2, 18 and 4 encounters respectively. Eighteen on a single cruise makes seasonal generalization precarious. [S1991B](../../SOURCES.md#s1991b-pelotas-cruises)

Maneuvers destabilized bearings off effort. The retained 178 detection events have estimates of one to four animals per event. Their sum of 216 assignments cannot establish 216 different whales. The thesis also reports 285 detections and a mean of 8.91 per encounter. Dividing 285 by 24 gives 11.875. Keep the discrepancy open and request the event definitions. No per-animal analysis depends on either value here.

The AUSET three-element array had different spacings across cruises. WAV recording used two or three channels. The methods describe 48 and 100 kHz as frequency responses. Check headers before treating either as a sample rate. Echoview positions every two seconds with Wincruz fallback track the ship. Visual effort differed, especially at night. **Ask first how many on-effort intervals have two focal animals and continuous independent visual follow-up**. Chapter 2's five Brazilian depth tags were deployed in December 2012 at 150 s sampling. The other five DTAGs were in the Azores. Neither supplies synchronized behavior for these southern Brazilian recordings.

## Priority 3 · Gulf of Mexico · B for tables, C for recordings

[Thode 2005](https://doi.org/10.1121/1.2049068) and the sailboat work are already [listed in #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7948884898). The new result is a coverage check on [three OBIS-SEAMAP views](../../SOURCES.md#s1991g-swss-observations). The register reports NOAA did not hold the requested SWSS audio. This leaves custody elsewhere open.

* [904](https://obis.org/dataset/3fd5ba07-8a11-44af-abfa-475c6f4990e9) has 2,068 human observations over 41 dates. [910](https://obis.org/dataset/90a3a911-2ac5-46f8-87a4-eaa6ae571421) has 749 PhotoID records over 103 dates with 275 distinct nonempty label strings. They share 27 dates and zero identical timestamp strings.
* On **16 June 2004**, 904 has 21 rows and 910 has none. On **17 June**, 904 has 60 and 910 has three rows with three different labels. None shares an exact timestamp with 904. The [910 dictionary](https://seamap.env.duke.edu/dataset/910/html) lists tag ID, image status, GMT and track period fields. The projection cannot verify that these fields are populated or releasable. Three labels cannot identify three acoustic tracks.
* [912](https://obis.org/dataset/b24e217a-6774-4aee-9118-b19b362f7ec5) starts on June 26, too late for either day. Of 47 dates with 1,121 observations, 45 intersect 910. Three matching row pairs reduce to **two distinct timestamps** on July 5 and 21, 2004. Both 904 and 912 lack organism labels in the projection. No common time standard is established.

**Ask for a blinded file-to-observer crosswalk on June 17**, including actual image flags and timing uncertainty. A steward should also quarantine June 14, 2003. Four photo rows with two labels share that [failed clock check](../failed/gulf-click-clock.md) date. They cannot repair its clocks. No rows in the three projections on September 11, 2002 ([S174G](../../SOURCES.md#s174g-gulf-trio) and inferred [S300L](../../SOURCES.md#s300l-gulf-depth-series) overlap), or July 16 and 25, 2003 ([S300D](../../SOURCES.md#s300d-atlantic-archives-and-azores-tags)). Missing rows do not establish independence.

## Priority 4 · Continental slope south of Cape Cod · C

[Tran et al. 2014](https://doi.org/10.1121/1.4874601), section IV, Table II and Figures 10–11, report 75 minutes of sperm whale clicks at site B. Figure 10 runs from May 13 at 23:00 to May 14 at 00:02:30 EDT in 2013, or May 14 at 03:00–04:02:30 UTC. Nine bearing clusters resolve to **four to six possible animals**. Cluster 8 has subdivisions. Similar inter-pulse intervals, ambiguous sides of the array and kilometre-scale ranges complicate identity and audibility. Site A's dive reconstruction concerns a different case. [S1991E](../../SOURCES.md#s1991e-endeavor-array)

The 32 elements were spaced 0.75 m apart and sampled at 5 kHz, 24 bit. The likely [EN523 cruise](https://www.rvdata.us/search/cruise/EN523) fits the vessel, chief scientist and time span. The paper-to-cruise link needs confirmation. [Navigation](https://doi.org/10.7284/110765) describes the vessel. Among 6,123 manifest paths the only entry under echo is a readme. Zero match the specified sound-name screen. Generic binary files, independent storage and undocumented instruments remain possible. **Ask for the actual array identifier, clock mapping and alternative source assignments** before trying to reconstruct any path.

## Priority 5 · Mediterranean CIBRA · B for tables, C for tapes

The [earlier lead](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7948884898) concerned the acoustic archive and Teloni's later work. [CIBRA](../../SOURCES.md#s1991i-cibra-contacts) lists audio by request. We compared [1116](https://seamap.env.duke.edu/dataset/1116/html) with the separate [1078](https://obis.org/dataset/ef41a91a-b2fa-4319-81dc-6c0285583761) visual catalogue. All six sperm whale sighting dates intersect the 16 detection dates. Among 27 acoustic and nine visual rows, **two minute stamps coincide on September 15, 1996**. Both could reflect a single sighting logged twice across modalities.

In all 27 acoustic rows the time in eventDate is two hours ahead of the Z-marked eventTime modulo a day. The dictionary describes local start time. All nine visual eventTime values lack a Z suffix. This may be normal civil-time conversion. It gives no measurement of recorder drift. **Check the master log, time convention and focal IDs first.** Keep both minutes together. They predate the 2001–03 Teloni cruises. Treat any 2001 overlap separately.

## Exclusions and limits

The [inventory](../../experiments/array-recovery/inventory.csv) records the disposition of each screened product. [S1991X](../../SOURCES.md#s1991x-exclusion-checks) covers these additional exclusions.

* NEFSC Rainbow Click and Webber provide 379 and 134 species records respectively. Neither projection establishes paired movement. Thirty GoMex sightings duplicate a [known visual release](../../experiments/vertical-retrace/archives.md).
* HydroMoth's 58.3 minutes were already flagged. Inclusion depends on vocal activity. The Gulf FastLoc track archive also appeared in [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). No paired sound key emerged.
* Hatsushima illustrates reflected clicks. ENRICH tracked blue whales. IMOS provides infrastructure. None establishes a new identified sperm whale pair. These checks do not exclude incidental recordings.

The five leads involve different regions or years. Only the first, second and fourth appear to add campaigns to the project. Preserve ambiguous dates and all views within one campaign until the holder can partition them. This is a feasibility audit. No acoustic outcome was scored, no holdout was reserved and no request was sent.

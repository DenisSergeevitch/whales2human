# Sources and researcher credits

This is the ledger for the work published here. The original researchers collected or released the data. The predictions, selection rules, comparisons and mistakes in this repository belong to the reanalysis. A source credit implies no endorsement.

**Every PR updates the [use log](#use-log)**, including replications, negative findings, corrections and documentation changes. Cite the source IDs in the experiment log and link to individual entries in the report. When citing a result elsewhere, cite the original data team and paper alongside the relevant version of this project.

## Use log

| Date | Owner and PR | Work | Sources and use |
| --- | --- | --- | --- |
| 2026-12-21 | @Serouce · [PR #203](https://github.com/DenisSergeevitch/whales2human/pull/203) | [T-203](discoveries/galapagos-clan-mixture.md) | Reuse [S02](#s02-pacific-codas) GAL clan length counts and [S03](#s03-galapagos-codas) length counts. Fit a seven-clan mixture and report TV at the likelihood fit. SHA-256 checked; no new data, no source rows republished. |
| 2026-12-21 | @Serouce · [PR #229](https://github.com/DenisSergeevitch/whales2human/pull/229) | [T-229](discoveries/s03-misfit-diagnosis.md) | Reuse [S02](#s02-pacific-codas) GAL clan length counts and [S03](#s03-galapagos-codas) lengths with the automated vowel category `autovbycoda`. Fit separate mixtures to classified and unclassified subsets. SHA-256 checked; no new data, no source rows republished. |
| 2026-12-21 | @Takexito · [#435](https://github.com/DenisSergeevitch/whales2human/pull/435) | [T-435](theories/failed/overlap-tempo.md) | Reuse [S19A](#s19a-retagged-deployment) Assayag et al. (`Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `codaNUM2018`) to rebuild click times, wearer labels, coda tempo and the cross-view duplicate flags. Reuse [S01](#s01-dominica-dialogues) Sharma et al. `DominicaCodas.csv`, `Date` column only, to date each tag. Hashes in [overlap-tempo.sha256](experiments/overlap-tempo.sha256). Revision after review: post hoc missed-click screens on the same stored gaps (Codex review comment on #435). Post hoc recognition and gap-recovery checks proposed and first computed by @vezmenov in review of #435; the gap-recovery rule is reused from @vezmenov's [#388](https://github.com/DenisSergeevitch/whales2human/pull/388). Same S19A columns. Revision after @siriusfreak's independent recount of #435 (review by @siriusfreak with Claude Opus 5.5): post hoc seed-stable bootstrap, detectable effect, literal plan readings, interior-click and baseline-overlap splits, per-tag Cochran Q and file/bout counts. These use the same S19A columns plus `REC` and `Bout` (counted, not redistributed). Citation added for [S131S](#s131s-coda-matching-study) Schulz et al. 2008 and for [S01](#s01-dominica-dialogues) Sharma et al. 2024 (rubato matching, named as a rival). No new external material. No rows redistributed. |
| 2026-12-21 | @ashtukaturov · [PR #514](https://github.com/DenisSergeevitch/whales2human/pull/514) | [T-514 surface calls and departure](theories/current/surface-chorus.md) | Reuse [S19A](#s19a-retagged-deployment) at the pinned revision (SHA-256 `17b37605…9856`): `Tag`, `TsTo`, `Duration`, `Focal` for wearer and other-whale coda starts. Reuse [S06](#s06-depth-and-posture) v2 `p`, `pitch`, `fs` for the 14 files in `experiments/lead-runs/motion.tsv`, checked by SHA-256, for depth at the call, earlier motion and the next departure. [S01](#s01-dominica-dialogues) as a start-time check only. No new source. No data, traces or derived per-call tables redistributed beyond the seven no-cue cases listed by line number. |
| 2026-12-20 | @YuryFilipovich · [PR #306](https://github.com/DenisSergeevitch/whales2human/pull/306) | [W01 order-preserving sensitivity](discoveries/closing-gap-order.md) | Reuse [S01](#s01-dominica-dialogues), [S02](#s02-pacific-codas) and [S03](#s03-galapagos-codas) as pinned by W01. Preserve first eight gaps and rotate the annotated suffix for comparison; no new audio, annotations or source files redistributed. |
| 2026-12-20 | @DenisSergeevitch · launch | [W01](discoveries/closing.md), [F03](theories/failed/one-click-left.md) | [S01](#s01-dominica-dialogues)–[S05](#s05-birth-encounter) · Inter-click intervals for the ending rules |
| 2026-12-20 | @DenisSergeevitch · launch | [W02](discoveries/dive.md), [F02](theories/failed/descent-command.md) | [S01](#s01-dominica-dialogues), [S06](#s06-depth-and-posture) · Roles, onset times, depth and pitch |
| 2026-12-20 | @DenisSergeevitch · launch | [F04](theories/failed/dive-state.md) | [S01](#s01-dominica-dialogues), [S06](#s06-depth-and-posture) · Archived development and holdout comparison of coda type with dive state |
| 2026-12-20 | @DenisSergeevitch · launch | [W03](discoveries/paired-starts.md) | [S01](#s01-dominica-dialogues), [S04](#s04-may-recordings) · Paired starts, May audio reassignment |
| 2026-12-20 | @DenisSergeevitch · launch | [W04](discoveries/fourth-click.md) | [S01](#s01-dominica-dialogues)–[S05](#s05-birth-encounter), [S07](#s07-wham-clips) · Openings, lengths and an overlapping call correction |
| 2026-12-20 | @DenisSergeevitch · launch | [F01](theories/failed/rapid-invitation.md) | [S08](#s08-hawaiian-array), [S09](#s09-whalesonic), [S10](#s10-crow-study) · Field audio and methodological inspiration |
| 2026-12-20 | @DenisSergeevitch · launch | [Current theories](theories/current/) and [README](README.md) | S01–S10 as linked above, [S11](#s11-cover) for artwork |
| 2026-12-20 | @eugeneasib · [PR #225](https://github.com/DenisSergeevitch/whales2human/pull/225) | [T-225 · Count repetition after overlap](theories/current/overlap-repeat.md) | [S01](#s01-dominica-dialogues) pinned dialogue marks, role labels, onsets and intervals for matching and scoring. [S-Schulz-2008](#s-schulz-2008) for motivation. Following [review](https://github.com/DenisSergeevitch/whales2human/pull/225#pullrequestreview-6432271345), reuse [W02 release flags](experiments/dive.py#L37-L47) for both T-225 analyses, with and without a 30 s margin. No recordings or source files redistributed. |
| 2026-12-20 | @eugeneasib · [PR #225](https://github.com/DenisSergeevitch/whales2human/pull/225) | [T-225 · Matching audit](theories/current/repeat-bounds.md) | Reuse the seven [S01](#s01-dominica-dialogues) development dates for row-disjoint matching and sign bounds. Reconstruct [S19A](#s19a-retagged-deployment) sw103a from Focal, onset, interval and REC fields for a separate one-day check. No source files included. |
| 2026-12-20 | @DenisSergeevitch · direct maintainer update | [Agent instructions and cover](LOG.md#contributions) | [S11](#s11-cover) · Restored the illustration for high-density displays. [S12](#s12-autoresearch) · Adapted the research loop for agents. No new whale data. |
| 2026-12-20 | @zom-2018 · [#80](https://github.com/DenisSergeevitch/whales2human/pull/80) | [T-80](theories/failed/recipient-latency.md) | [S01](#s01-dominica-dialogues) · Reused the pinned dialogue CSV for the recipient-latency replay. No new data or external material. |
| 2026-12-20 | @zom-2018 · [#80 review update](https://github.com/DenisSergeevitch/whales2human/pull/80) | [T-80 retrospective and disputed-wearer correction](theories/failed/recipient-latency.md#post-freeze-disputed-wearer-sensitivity) | Reused the same [S01](#s01-dominica-dialogues) bytes to check cross-tag wearer duplicates and preserve the original replay beside the filtered sensitivity. No new data or external material. |
| 2026-12-20 | @zom-2018 · [PR #167](https://github.com/DenisSergeevitch/whales2human/pull/167) · T03 | Reused the seven S01 development encounters and the single S05 birth encounter for primary and independent moved-boundary sensitivity replays; S05 SegmentWhale was used only as an overlap index; no new data or external material. | [S01](#s01-dominica-dialogues), [S05](#s05-birth-encounter) · Timing, local labels/overlap indices and click intervals only; pinned SHA-256 checked. |
| 2026-12-20 | @vezmenov · [PR #1](https://github.com/DenisSergeevitch/whales2human/pull/1) | [T01 / F05](theories/failed/fast-listener.md) | Reuse [S01](#s01-dominica-dialogues) dialogue roles, starts and click gaps with [S06](#s06-depth-and-posture) v2 pressure and pitch from the [W02 inputs](experiments/README.md#dive-forecasts). [Listener replay](experiments/README.md#listener-depth) selects one tag per development date, forecasts 20 s depth changes and checks alternate tags, movement and interleaving. No new data. |
| 2026-12-20 | @Waland2 · [#169](https://github.com/DenisSergeevitch/whales2human/pull/169) | [T01 / F05 audit](theories/failed/listener-clock.md) | Reuse [S01](#s01-dominica-dialogues) dialogues, reported DTag audio rate and [S06](#s06-depth-and-posture) v2 pressure and pitch from [#1](theories/failed/fast-listener.md). Compare [S19A](#s19a-retagged-deployment) from [#19](https://github.com/DenisSergeevitch/whales2human/pull/19) on the same seven tags. Audit counts and duration residuals, rebuild fifth arrivals and histories, shift sensor lookups and refit. No new recordings. |
| 2026-12-20 | @Waland2 · [#198](https://github.com/DenisSergeevitch/whales2human/pull/198) | [T02 May audit](theories/failed/may-opening.md) | Reuse [S04](#s04-may-recordings) from [#5](theories/failed/latest-gap.md) and [#108](theories/failed/early-entry.md). Check the 27 [first sheets](experiments/inputs.sha256) and [FLACs](experiments/early-audio.sha256) for timing, overlapping wearer labels, pulse shapes and full-scale samples. Remeasure gaps and test exclusions. No new recordings. |
| 2026-12-20 | @Tmit1 · [#8](https://github.com/DenisSergeevitch/whales2human/pull/8) | [T02 quarter step](theories/failed/quarter-step.md) | Reused [S01](#s01-dominica-dialogues) dialogues and source assignment methods from Sharma et al. Seven development dates, recording IDs, local roles, onsets and first intervals for wearer forecasts, full gaps for duplicate checks. No source rows redistributed. |
| 2026-12-20 | @vezmenov · [PR #11](https://github.com/DenisSergeevitch/whales2human/pull/11) | [T-11](theories/failed/overlap.md) | Reuse [S01](#s01-dominica-dialogues) dialogues and [S04](#s04-may-recordings) worksheets from [W03](discoveries/paired-starts.md) sources for within-call timing and role assignments. Use [S05](#s05-birth-encounter) Haifa annotations from [W01](discoveries/closing.md) for a separate segment-local overlap comparison. No new data. |
| 2026-12-20 | @vicistomin · [#22](https://github.com/DenisSergeevitch/whales2human/pull/22) | [T-22](theories/failed/click-separation.md) | Reused [S01](#s01-dominica-dialogues) development onsets, roles and intervals and [S04](#s04-may-recordings) first-sheet times and roles for overlapping click forecasts and disputed credits. Used [S05](#s05-birth-encounter) onsets, intervals and overlap labels for a retrospective check of one encounter and [S06](#s06-depth-and-posture) pressure for prior descent on S01. Reconstructed full and forecast-time labels with the [#159 method](experiments/birth_labels.py). [Files and versions](experiments/README.md#overlapping-clicks). |
| 2026-12-20 | @KarimovDev · [#13](https://github.com/DenisSergeevitch/whales2human/pull/13) | [T-13](theories/failed/recipient-turn.md) | Reused [W02](discoveries/dive.md) inputs on seven development dates. [S01](#s01-dominica-dialogues) roles, arrivals and intervals supplied tempo, overlap screening and activity. [S06](#s06-depth-and-posture) v2 heading, pitch and pressure supplied body-axis changes and movement history on 11 earlier tags and sw103a. [S19A](#s19a-retagged-deployment) supplied wearer grouping and sw103a call timing and roles. No source files redistributed. |
| 2026-12-20 | @storozhukkk · [PR #16](https://github.com/DenisSergeevitch/whales2human/pull/16) | [T02 split-opening switch](theories/current/split-switch.md) · [Replay](experiments/README.md#split-switch) | [S01](#s01-dominica-dialogues) · Reused the pinned dialogue CSV on seven development dates. Local roles, onsets and gaps support attribution checks, forecasts of the next opening, within-recording shifts and a timing audit that includes [W03](discoveries/paired-starts.md) rows 1784/1785. Counted competing marks and compared the timing of clicks in 23 overlaps. [S06](#s06-depth-and-posture) · For the [separate motion sensitivity](experiments/README.md#prior-motion-and-click-order), reused seven processed v2 tags to derive pre-cue depth, vertical speed, pitch and pitch change on 102 covered returns. All source files stay external. |
| 2026-12-20 | @nickspopov · [#15](https://github.com/DenisSergeevitch/whales2human/pull/15) | [T-15](theories/failed/count-copy.md) | Reused [S01](#s01-dominica-dialogues) dialogue CSV on seven development dates: deployment, roles, onsets and intervals for prefix counts, disputed matches and local rotations. [S12](#s12-autoresearch) workflow. No new data. |
| 2026-12-20 | @GusevV1987 · [#88](https://github.com/DenisSergeevitch/whales2human/pull/88) | [T-88](theories/failed/third-click.md) | Reused [S01 dialogues](#s01-dominica-dialogues) from W03. Selected one tag per development date, built local-role triples from annotated starts and gaps, compared third-click errors, shifted cues and bounded possible gains. Tested the fixed S01 forecasts on [S19A](#s19a-retagged-deployment) sw103a (Whale labels, starts and gaps only), [S04](#s04-may-recordings) May sheets and [S05](#s05-birth-encounter) Haifa annotations. Compared short waveform windows in [13 S04 recordings](experiments/third-click-audio.sha256). No original files redistributed. |
| 2026-12-20 | @vicistomin · [#38](https://github.com/DenisSergeevitch/whales2human/pull/38) | [T-38](theories/failed/sixth-click.md) | Reused [S01](#s01-dominica-dialogues) development roles, starts and intervals and [S04](#s04-may-recordings) first-sheet roles and click times for adjacent calls, disputed prefixes and sixth-mark forecasts. [S06](#s06-depth-and-posture) pressure for earlier movement and coverage on S01. [S05](#s05-birth-encounter) local tracks, starts and intervals for one separate transfer. [Replay and input list](experiments/README.md#sixth-click). |
| 2026-12-20 | @rtalyutin · [#302](https://github.com/DenisSergeevitch/whales2human/pull/302) | [T02 / #302](theories/failed/slower-restatement.md) | Reuse [S01](#s01-dominica-dialogues) from W03 for REC order, local roles, onsets and normalized gaps on seven development dates. Other views screen disputed focal credit. Reuse [S19A](#s19a-retagged-deployment) sw103a for separate scoring and sw061b and sw078a for the post-score timing and focal audit of 11 overlapping rows. No raw data included. |
| 2026-12-20 | @vezmenov · [#29](https://github.com/DenisSergeevitch/whales2human/pull/29) | [T02](theories/current/array-pace.md) | Reuse the [S09](#s09-whalesonic) archive from F01. Select six dates, extract four-channel pulses on two buoys, match by delays and forecast gaps. |
| 2026-12-20 | @eugeneasib · [PR #281](https://github.com/DenisSergeevitch/whales2human/pull/281) | [T-281](theories/failed/partner-bits.md) | Reuse [S01](#s01-dominica-dialogues) on seven development dates for local roles, onsets, click counts, gaps, credit checks and held-out continuation scores. Use [S19A](#s19a-retagged-deployment) sw103a for transfer with focal labels. Compare sw085a001_1851 annotations in both tables for provenance only. No raw tables redistributed. Reused [W02 release flags](experiments/dive.py#L37-L47) for a [post hoc refit](theories/failed/partner-bits.md#suspected-tag-release) with 0 and 30 s margins on S01. No flag assigned to sw103a. |
| 2026-12-20 | @GusevV1987 · [#109](https://github.com/DenisSergeevitch/whales2human/pull/109) | [T-109](experiments/source-audit.md) | Compared titles and hash references in [S109P](#s109p-source-ledgers). Checked two revisions of the [same S19A file credited in #37](#s19a-retagged-deployment) for byte equality only. |
| 2026-12-20 | @Bzunami · [#36](https://github.com/DenisSergeevitch/whales2human/pull/36) | [W03 / T02](theories/current/overdue.md) | Reused [S01](#s01-dominica-dialogues) timing and roles for prior gaps, split labels and travel budgets in 13 W03 pairs and four follow-up pairs from the same recordings. No new inputs. |
| 2026-12-20 | @nickspopov · [#21](https://github.com/DenisSergeevitch/whales2human/pull/21) | [T-21](theories/failed/role-one.md) | Reused [S01](#s01-dominica-dialogues) paper and dialogue CSV: match all intervals across tags, compare start offsets and local labels on seven development dates. Checked W02, W03 and [T-15](https://github.com/DenisSergeevitch/whales2human/pull/15) line references. [S12](#s12-autoresearch) workflow. No new dataset. |
| 2026-12-20 | @vezmenov · [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) | [T-37](theories/current/entry-motion.md) | Reuse [S01](#s01-dominica-dialogues) and [S06](#s06-depth-and-posture) from W02. Add 10 Hz acceleration differences and the sw103a motion file. Match [S19A](#s19a-retagged-deployment) sw103a starts from [#19](https://github.com/DenisSergeevitch/whales2human/pull/19) to the same deployment. |
| 2026-12-20 | @Waland2 · [#232](https://github.com/DenisSergeevitch/whales2human/pull/232) | [T-232](theories/failed/matched-turn.md) | Reuse [T-37 inputs](experiments/README.md#entry-and-movement) for [matching and turning](experiments/README.md#matching-and-turning). [S19A](#s19a-retagged-deployment) provides starts, local roles, wearer labels, intervals and pulse spacing on eight dates. [S01](#s01-dominica-dialogues) checks the first four clicks and credits on seven. Check simultaneous views for dual credits only. Use [S06](#s06-depth-and-posture) v2 pressure, pitch, heading and roll to forecast five-second turns on one tag per date. [S18](#s18-tag-fields) for tag processing context. No new recordings or source rows included. |
| 2026-12-20 | @ildarshidullin-png · [#132](https://github.com/DenisSergeevitch/whales2human/pull/132) | [T-132](theories/failed/pitch-delay.md) | Reuse [S19A](#s19a-retagged-deployment) from [T-58](theories/current/spectral-entry.md) and [S06](#s06-depth-and-posture) v2 from [T-37](theories/current/entry-motion.md). Match first arrivals to 10 Hz pitch and depth on eight tags, extrapolate cycles, check nearby controls and audit source labels across tags. Synthetic waves generated here. |
| 2026-12-20 | @vezmenov · [#43](https://github.com/DenisSergeevitch/whales2human/pull/43) | [W03](theories/failed/vertical-order.md) | Use [S06](#s06-depth-and-posture) v2 deployment 1 WAVs for a separate April 2018 timing check. Compute cross-channel delays, physical bounds and train assignments. |
| 2026-12-20 | @Waland2 · [#233](https://github.com/DenisSergeevitch/whales2human/pull/233) | [W03 / T02](theories/failed/inside-opening.md) | Reuse [S01](#s01-dominica-dialogues) and [S04](#s04-may-recordings) from [W03](discoveries/paired-starts.md) and [S19A](#s19a-retagged-deployment) from [#162](https://github.com/DenisSergeevitch/whales2human/pull/162). Reconstruct opening gaps, local roles, prior beats and competing marks on seven development and three transfer dates. Check pulse spacings, alternate boundaries and two May audio files. No new encounters. |
| 2026-12-20 | @vezmenov · [#55](https://github.com/DenisSergeevitch/whales2human/pull/55) | [T02](theories/current/pacific-arrival.md) | Reuse [S08](#s08-hawaiian-array) from F01 on nine other dates. Match the survey workbook to 29 one-minute files, assign paths by delay and forecast acoustic arrivals. |
| 2026-12-20 | @eugeneasib · [PR #310](https://github.com/DenisSergeevitch/whales2human/pull/310) | [T-310](theories/current/reciprocity.md) | Reuse [S01](#s01-dominica-dialogues) across seven development dates for four-coda rhythm comparisons and [S19A](#s19a-retagged-deployment) sw103a for a separate eligibility check. Use recording keys, onsets, counts, local roles and gaps for credit screening, relative positions, rotations, exchange and reversal checks. No tables redistributed. |
| 2026-12-20 | @weals-theater · [#49](https://github.com/DenisSergeevitch/whales2human/pull/49) | [T-49](theories/current/convergence.md) | Reuse [S01](#s01-dominica-dialogues) and [S06](#s06-depth-and-posture) from [W02](discoveries/dive.md) for cross-tag openings, annotated activity, pressure, pitch and vertical separation. Reuse [S19A](#s19a-retagged-deployment) from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) on sw119a, sw119b, sw078a, sw078c, sw090a and sw090b. Check both focal flags by tag, onset and four gaps at S01 precision. Of 254 views, 250 agree and four have no match. The primary comparison is undirected. |
| 2026-12-20 | @KarimovDev · [#90](https://github.com/DenisSergeevitch/whales2human/pull/90) | [T-90](theories/failed/alignment.md) | Reuse [W02](discoveries/dive.md) sources [S01](#s01-dominica-dialogues) and [S06](#s06-depth-and-posture) for linked openings, activity, depth, heading and pitch. Reuse the [091a/b traces](experiments/recipient-pace.sha256) from [#6](https://github.com/DenisSergeevitch/whales2human/pull/6) for a separate [spent date](theories/failed/dive-state.md). [S19A](#s19a-retagged-deployment) checks focal status and pulse spacing on development dates only. [S90M](#s90m-orientation-methods) informs interpretation. |
| 2026-12-20 | @weals-theater with OpenAI Codex · [#114](https://github.com/DenisSergeevitch/whales2human/pull/114) | [T-114](theories/failed/masked.md) | Reuse [S01](#s01-dominica-dialogues), [S04](#s04-may-recordings) and [S05](#s05-birth-encounter) from [T-11](theories/failed/overlap.md) for onsets, local roles and click intervals around masked codas. [S19A](#s19a-retagged-deployment) from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) supplies sw103a on 12 April 2016 and now also checks S01 roles on the seven development dates using tag, onset and the first two intervals. No precomputed histories. Use the assignment checks in [#92](https://github.com/DenisSergeevitch/whales2human/pull/92), including disputed May sheets from [#48](https://github.com/DenisSergeevitch/whales2human/pull/48) and disputed S01 labels from [#71](https://github.com/DenisSergeevitch/whales2human/pull/71). |
| 2026-12-20 | @eugeneasib · [PR #284](https://github.com/DenisSergeevitch/whales2human/pull/284) | [T-284](theories/failed/count-order.md) | Reuse [S01](#s01-dominica-dialogues) on seven development dates and [S19A](#s19a-retagged-deployment) sw103a only for transfer. Use full recording keys, onsets, role labels, counts and intervals for focal attribution, nonoverlap and block selection. Score four count classes against local shuffles. No tables redistributed. Reused [W02 release flags](experiments/dive.py#L37-L47) for a [post hoc refit](theories/failed/count-order.md#suspected-tag-release) with 0 and 30 s margins on S01. No flag assigned to sw103a. |
| 2026-12-20 | @ildarshidullin-png · [#152](https://github.com/DenisSergeevitch/whales2human/pull/152) | [T-152](theories/failed/dialogue-history.md) | Reuse [paired opening inputs](theories/current/paired-opening.md) from [#62](https://github.com/DenisSergeevitch/whales2human/pull/62). Use [S01](#s01-dominica-dialogues) development roles with simultaneous tags for credit checks, [S19A](#s19a-retagged-deployment) sw103a focal and Whale labels, [S04](#s04-may-recordings) May sheets and [S05](#s05-birth-encounter) birth segment roles. Rebuild starts and four cumulative click counts to forecast the next opening from three earlier ones. No audio or source rows distributed. |
| 2026-12-20 | @vezmenov · [#58](https://github.com/DenisSergeevitch/whales2human/pull/58) | [T-58](theories/current/spectral-entry.md) | Reuse [S06](#s06-depth-and-posture) from W02 and [S19A](#s19a-retagged-deployment) from [#19](https://github.com/DenisSergeevitch/whales2human/pull/19). Match [S58B](#s58b-spectral-labels) labels and timing types to pressure, pitch and starts on eight dates. |
| 2026-12-20 | @eugeneasib · [PR #319](https://github.com/DenisSergeevitch/whales2human/pull/319) | [T-319](theories/current/interference.md) | Reuse [S01](#s01-dominica-dialogues) from W03 on seven development dates for local roles, credit checks, counts, onsets and intervals. Reconstruct interior clicks and rotate relative positions. Reuse [S19A](#s19a-retagged-deployment) from [T-37](theories/current/entry-motion.md) separately for sw103a and to check indexed IPI values on seven overlapping tags joined by tag, onset, count and active intervals. No tables redistributed. |
| 2026-12-20 | @ildarshidullin-png · [#215](https://github.com/DenisSergeevitch/whales2human/pull/215) | [T-215](theories/failed/spectral-change.md) | Reuse [S19A](#s19a-retagged-deployment) across tags for focal credits, gaps and pulses, [S58B](#s58b-spectral-labels) for names and duration, [S182C](#s182c-click-spectra) for within-series changes after [#182](https://github.com/DenisSergeevitch/whales2human/pull/182). Check simultaneous views on [S04](#s04-may-recordings) from [#202](https://github.com/DenisSergeevitch/whales2human/pull/202) with reversed and swapped comparisons. |
| 2026-12-20 | @DenisSamilton · [#18](https://github.com/DenisSergeevitch/whales2human/pull/18) | [T-18](theories/failed/acceleration.md) | Reuse [W02](discoveries/dive.md) sources. [S01](#s01-dominica-dialogues) roles, click times and recent starts aligned to [S06](#s06-depth-and-posture) acceleration, depth and pitch on [seven tags](experiments/README.md#recipient-acceleration). Tested the fixed +25% adjustment on 64 fast openings and fitted the effect using all 376 eligible cases. [S18](#s18-tag-fields) for field meanings. Replayed W02 on all 12 tags as a check. |
| 2026-12-20 | @vezmenov · [#62](https://github.com/DenisSergeevitch/whales2human/pull/62) | [T02](theories/current/paired-opening.md) | Use [S01](#s01-dominica-dialogues) development and [S04](#s04-may-recordings) launch sheets from W03 plus [S19A](#s19a-retagged-deployment) from [#19](https://github.com/DenisSergeevitch/whales2human/pull/19). Predict second clicks. Check anonymous starts in [S05](#s05-birth-encounter) from W01 and [S62R](#s62r-remote-codas), with a waveform check on S62R. |
| 2026-12-20 | @vezmenov · [#70](https://github.com/DenisSergeevitch/whales2human/pull/70) | [T02](theories/current/bottom-pressure.md) | Reuse [S09](#s09-whalesonic) from F01. Match pulses from ten bottom recordings by two delays. Forecast irregular gaps and check competing waveforms, timing and buoy controls. |
| 2026-12-20 | @aumkara · [PR #6](https://github.com/DenisSergeevitch/whales2human/pull/6) | [T02 · Recipient pace](theories/failed/recipient-pace.md) | Reuse of [S01](#s01-dominica-dialogues) dialogues (W03) for local roles, starts, click conflicts and four-gap spans on seven development dates. [S06](#s06-depth-and-posture) v2 (W02): trailing medians and five-second changes in pressure depth and pitch on [11 instruments](experiments/README.md#recipient-pace). Derived forecasts, rotations and hindsight bounds; no source files redistributed. |
| 2026-12-20 | @aumkara · [PR #6](https://github.com/DenisSergeevitch/whales2human/pull/6) | [T02 · Two tags and later dates](theories/failed/recipient-pace.md#can-we-check-who-made-all-three-calls) | Reuse [S01](#s01-dominica-dialogues) across 13 dates for paired timing, including the six dates used in [F04](theories/failed/dive-state.md). Reuse [S06](#s06-depth-and-posture) v2 with ten additional files for earlier movement on both tags and fixed forecasts. Use [S19A](#s19a-retagged-deployment) for `sw103a` separately. [Files and replay](experiments/README.md#two-tags-and-later-dates). |
| 2026-12-21 | @aumkara · [PR #6](https://github.com/DenisSergeevitch/whales2human/pull/6) | [T02 · May 12 clock check](theories/failed/recipient-pace.md#may-12-clock-check) | Match `sw133a` between [S01](#s01-dominica-dialogues) and [S19A](#s19a-retagged-deployment) by recording and intervals. Recompute [S06](#s06-depth-and-posture) v2 motion on S19A time after [#79](https://github.com/DenisSergeevitch/whales2human/pull/79) and [#295](https://github.com/DenisSergeevitch/whales2human/pull/295). |
| 2026-12-20 | @GusevV1987 · [#133](https://github.com/DenisSergeevitch/whales2human/pull/133) | [T-133](theories/failed/window-timing.md) | Reuse [S07](#s07-wham-clips) from W04 for exact overlaps, pulse energy, cut positions and timing matches. Reuse [S01 dialogues](#s01-dominica-dialogues) from W03 for two paired starts, prefix timing and held-back endings. No original recordings or tables included. |
| 2026-12-20 | @Waland2 · [#186](https://github.com/DenisSergeevitch/whales2human/pull/186) | [T-186](theories/failed/offbeat.md) | Reuse [S19A](#s19a-retagged-deployment) and [S06](#s06-depth-and-posture) v2 from [T-37](theories/current/entry-motion.md). Match local roles, click intervals and pulse spacing to pressure and pitch on [eight tags](experiments/README.md#offbeat-clicks). Forecast peak timing and check adjacent calls, competing credits and clocks. No recordings or tables redistributed. |
| 2026-12-20 | @ildarshidullin-png · [#202](https://github.com/DenisSergeevitch/whales2human/pull/202) | [T-202](theories/failed/sensor-shape.md) | Reuse [S04](#s04-may-recordings) from W03 and [#88](https://github.com/DenisSergeevitch/whales2human/pull/88) plus three overlapping b views. Match annotated gaps and compare normalized spectra across tags. Reuse [S09](#s09-whalesonic) and [#70](https://github.com/DenisSergeevitch/whales2human/pull/70) paths for a separate three-receiver test. Follow [#182](https://github.com/DenisSergeevitch/whales2human/pull/182) with waveform data. |
| 2026-12-20 | @vezmenov · [#82](https://github.com/DenisSergeevitch/whales2human/pull/82) | [T-82](theories/failed/later-repertoire.md) | Reuse [S01](#s01-dominica-dialogues) from W04 with [S82R](#s82r-recording-identifiers) to identify companions and forecast the next observed date, keys 1–4930. |
| 2026-12-20 | @khakhulin · [#85](https://github.com/DenisSergeevitch/whales2human/pull/85) | T-85 · [Turn forecast](theories/failed/pulse-turn-5s.md) and [two-tag check](discoveries/pulse-views.md) | Reused [S19A](#s19a-retagged-deployment) from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) for pulse contrasts, role marks and timing matches across tags. Reused [S01](#s01-dominica-dialogues) for annotation checks, [S06](#s06-depth-and-posture) for turns and a separate array test, [S07](#s07-wham-clips) for a timing search, [S09](#s09-whalesonic) from F01 for a [sound-path test](experiments/pulse-path.md) and [S12](#s12-autoresearch) for the workflow. |
| 2026-12-20 | @vezmenov · [#87](https://github.com/DenisSergeevitch/whales2human/pull/87) | [T02](theories/current/close-lead.md) | Reuse [S09](#s09-whalesonic) from F01 for synchronized peaks, station tracks and local lags. Match [S87M](#s87m-norway-annotations) WAV and human boxes to the original December file. |
| 2026-12-20 | @vezmenov · [PR #272](https://github.com/DenisSergeevitch/whales2human/pull/272) | [T02](theories/failed/duet-history.md) | [S272S](#s272s-duet-transitions), [S19A](#s19a-retagged-deployment), [S04](#s04-may-recordings), [S01](#s01-dominica-dialogues), [S02](#s02-pacific-codas) · Bound the historical duet comparison, check calendar overlap with both catalogues and score recent rhythms. Reuse S19A and S04 roles, times and pulses, plus two May FLACs. |
| 2026-12-20 | @Bzunami · [#162](https://github.com/DenisSergeevitch/whales2human/pull/162) | [T02](theories/failed/sustained-lead.md) | [S19A](#s19a-retagged-deployment) timing and sources, [S01](#s01-dominica-dialogues) alternate calls and catalogue, [S04](#s04-may-recordings) transfer and unlabelled check, [S05](#s05-birth-encounter) attribution limit, [S06](#s06-depth-and-posture) motion, [S07](#s07-wham-clips) crop links, [S-T18](#s-t18-tag-wearers) wearers, [S-B25](#s-b25-dialogue-locators) earlier dialogue, [S-LR](#s-lr-coverage-search) source search and scale. |
| 2026-12-20 | @ildarshidullin-png · [#158](https://github.com/DenisSergeevitch/whales2human/pull/158) | [T-158](theories/current/partner-switch.md) | Reuse [S19A](#s19a-retagged-deployment) and [S58B](#s58b-spectral-labels) from [T-58](theories/current/spectral-entry.md) for role, focal and pulse checks on seven development dates plus sw103a. Compare earlier matched replies and audit simultaneous tag views. Use [S05](#s05-birth-encounter) from [#62](theories/current/paired-opening.md) as one local-role stress test. Check historical time-field availability only in [S82R](#s82r-recording-identifiers) from [T-82](theories/failed/later-repertoire.md). No source data distributed. |
| 2026-12-20 | @Doma-Sapiens · [#176](https://github.com/DenisSergeevitch/whales2human/pull/176) | [T-176](theories/current/alternating-voices.md) | Reuse [S01](#s01-dominica-dialogues) from [W03](discoveries/paired-starts.md) and [S19A](#s19a-retagged-deployment) from [T-58](theories/current/spectral-entry.md). Check the grouping of four codas in [#24](https://github.com/DenisSergeevitch/whales2human/pull/24) using within-click pulse intervals. |
| 2026-12-20 | @abarsegov · [#91](https://github.com/DenisSergeevitch/whales2human/pull/91) | [T-91](theories/failed/midpoint.md) | Reused the [S01 dialogues](#s01-dominica-dialogues) from [W03](discoveries/paired-starts.md). Reconstructed click arrivals from start times and gaps, screened tag credits and compared next-click errors by date on the seven development dates. No source rows redistributed. |
| 2026-12-20 | @abarsegov · [#91](https://github.com/DenisSergeevitch/whales2human/pull/91) | [T-91 recovery](theories/failed/midpoint.md#searching-for-the-48-continuations) | Matched 48 [S01](#s01-dominica-dialogues) prefixes to [S19A](#s19a-retagged-deployment) and [S91B](#s91b-dswp-source-workbook). Checked the [S06](#s06-depth-and-posture) audio inventory and searched all 1,501 [S07](#s07-wham-clips) clips. Tested a call boundary separately. |
| 2026-12-20 | @vezmenov · [#95](https://github.com/DenisSergeevitch/whales2human/pull/95) | [T-95](theories/failed/shared-foraging.md) | Reuse [S23](#s23-norway-sonar-states) from [#89](https://github.com/DenisSergeevitch/whales2human/pull/89), fit on nine other tags, align three simultaneous tags with [S95T](#s95t-norway-deployment-clocks) and forecast terminal buzz indicators. |
| 2026-12-20 | @GusevV1987 · [#159](https://github.com/DenisSergeevitch/whales2human/pull/159) | [T-88 correction](theories/failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test) | Reuse the [#88](https://github.com/DenisSergeevitch/whales2human/pull/88) inputs [S01](#s01-dominica-dialogues), [S19A](#s19a-retagged-deployment), [S04](#s04-may-recordings) and [S05](#s05-birth-encounter). After [#104](https://github.com/DenisSergeevitch/whales2human/pull/104), rebuild S05 numbers from timing and order, check labels and repeat prior scores. No new animal observations. |
| 2026-12-20 | @vezmenov · [PR #5](https://github.com/DenisSergeevitch/whales2human/pull/5) | [T02 / #5](theories/failed/latest-gap.md) | Reuse [S01](#s01-dominica-dialogues) development dialogues and [S04](#s04-may-recordings) first worksheets from [W03](discoveries/paired-starts.md) sources. Score successive first gaps by local focal role, including alternate views and a disputed-sheet check. [Correction](theories/failed/latest-gap.md#checking-both-tags) checks complete gap vectors on both tags before choosing a view. May unchanged. No new external data. |
| 2026-12-20 | @TeaOwl [#61](https://github.com/DenisSergeevitch/whales2human/pull/61) | [T02](theories/failed/gap-change.md) | Reused [S01](#s01-dominica-dialogues) launch dialogues on March 2 and 26, 2015. Grouped local roles by recording, screened onset times and durations, compared changes between the first two gaps. On the other five development dates used all gaps to screen cross-tag matches and checked role assignments. |
| 2026-12-20 | @TeaOwl [#74](https://github.com/DenisSergeevitch/whales2human/pull/74) | [T02 Hawaii pace](theories/current/hawaii-pace.md) | Reused [S08](#s08-hawaiian-array), all three October minutes from [F01](theories/failed/rapid-invitation.md#hawaii) and three July minutes from [#55](experiments/pacific-arrival.sha256). No independent encounters added. Measured delays, assigned paths and compared periods. |
| 2026-12-20 | @Waland2 · [#183](https://github.com/DenisSergeevitch/whales2human/pull/183) | [T-11 / F03 / W01](theories/failed/overlap-audit.md) | Reuse [#11](theories/failed/overlap.md) starts, roles and intervals in [S01](#s01-dominica-dialogues), [S04](#s04-may-recordings) and [S05](#s05-birth-encounter). Compare shared marks, shifted trains and matched continuations. Check S05 against supplement 1, rebuild matches and repeat the [ending counts](discoveries/closing.md) without shared rows. |
| 2026-12-20 | @TeaOwl [#100](https://github.com/DenisSergeevitch/whales2human/pull/100) | [T01 buzz depth](theories/failed/buzz-depth.md) | [S23](#s23-norway-sonar-states) minute-level depth and buzz bins, [S95T](#s95t-norway-deployment-clocks) relative alignment of 199a/b/c. Reuse from [#95](https://github.com/DenisSergeevitch/whales2human/pull/95) for a two-minute movement forecast. |
| 2026-12-20 | @TeaOwl [#100](https://github.com/DenisSergeevitch/whales2human/pull/100) | [T01 hour check](theories/failed/buzz-depth.md#hour-labels) | Reuse S23 and S95T above. Shift all starts by -7200 s following [#148](https://github.com/DenisSergeevitch/whales2human/pull/148) and [#157](https://github.com/DenisSergeevitch/whales2human/pull/157). No additional data. |
| 2026-12-20 | @yes-i-like-pina-coladas · [#14](https://github.com/DenisSergeevitch/whales2human/pull/14) | [T01 paired descent](theories/current/paired-descent.md) | Reuse [S01](#s01-dominica-dialogues) development dialogue times, gaps and local roles for cross-tag matching and [S06](#s06-depth-and-posture) v2 pressure and pitch on 119a/b, 078a/c and 090a/b for prior movement and 30 s outcomes. Rows 1350/1501 also appear in [#2](https://github.com/DenisSergeevitch/whales2human/pull/2) and [#49](https://github.com/DenisSergeevitch/whales2human/pull/49). Compare their S01 gaps through click seven. Audit all 385 wearer openings on these six tags and scan S06 independently of annotations for possible pre-descent windows. Same [input hashes](experiments/inputs.sha256). |
| 2026-12-20 | @Waland2 · [#238](https://github.com/DenisSergeevitch/whales2human/pull/238) | [T-238](theories/failed/young-depth.md) | Reuse [S01](#s01-dominica-dialogues) dialogue onsets, roles and gaps, [S19A](#s19a-retagged-deployment) wearer names, times, roles and pulse intervals and [S06](#s06-depth-and-posture) v2 pressure and pitch for the [young recipient replay](experiments/README.md#young-recipients). Extend [S-T18](#s-t18-tag-wearers) to field age classes and two pressure and coda timing checks. |
| 2026-12-20 | @vezmenov · [PR #237](https://github.com/DenisSergeevitch/whales2human/pull/237) | [T-237](theories/failed/newborn-contact.md) | [S05](#s05-birth-encounter), [S237M](#s237m-newborn-contacts) · Pair the recorded group count in S8D with S05 fifth clicks, under approximate Figure 6 clocks from [#118](https://github.com/DenisSergeevitch/whales2human/pull/118) and shifted controls. Workbook export follows [#226](https://github.com/DenisSergeevitch/whales2human/pull/226). |
| 2026-12-20 | @vezmenov · [PR #108](https://github.com/DenisSergeevitch/whales2human/pull/108) | [T-108](theories/failed/early-entry.md) | [S01](#s01-dominica-dialogues), [S19A](#s19a-retagged-deployment), [S04](#s04-may-recordings), [S05](#s05-birth-encounter) · Reuse the [#19](https://github.com/DenisSergeevitch/whales2human/pull/19) start tables with [#7](https://github.com/DenisSergeevitch/whales2human/pull/7) audio inventory. Forecast an early return, check two waveform pairs and test timing-only allocation on [T-11](theories/failed/overlap.md) segments. |
| 2026-12-20 | @vicistomin · [#10](https://github.com/DenisSergeevitch/whales2human/pull/10) | [T02-10 · Entry timing](theories/failed/entry-density.md) | Reused [S01](#s01-dominica-dialogues) roles, gaps and onset histories for the forecast and [S06](#s06-depth-and-posture) for prior depth, speed and pitch. Screened only sw103a on 12 April 2016 in [S19A](#s19a-retagged-deployment) at [01abf1b](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/01abf1bbd6724ede58e8ae8c6710c88385349aa2/dataset/dswp-2014-2016-retagged-maor-2025.csv). Checked Whale against Focal and ignored supplied pairings and histories. [T-109](experiments/source-audit.md#examples-from-the-first-99-prs) verified this table matches the existing credit. The earlier S14 label in [#2](https://github.com/DenisSergeevitch/whales2human/pull/2), [#3](https://github.com/DenisSergeevitch/whales2human/pull/3) and [#6](https://github.com/DenisSergeevitch/whales2human/pull/6) refers to the same file. Checked [S04](#s04-may-recordings) first-sheet focal marks and arrivals separately using the same fitted models. |
| 2026-12-20 | @vezmenov · [PR #117](https://github.com/DenisSergeevitch/whales2human/pull/117) | [T-117](theories/failed/azores-turn.md) | [S01](#s01-dominica-dialogues), [S19A](#s19a-retagged-deployment), [S04](#s04-may-recordings), [S117A](#s117a-azores-audit) · Reuse the [#108](https://github.com/DenisSergeevitch/whales2human/pull/108) tagged views and screen. Score next roles on ten dates and the Azores audit. Compare peak levels on the film. |
| 2026-12-20 | @ildarshidullin-png · [#166](https://github.com/DenisSergeevitch/whales2human/pull/166) | [T-166](theories/failed/remote-voice.md) | Reuse [S19A](#s19a-retagged-deployment) timing and pulse intervals and [S58B](#s58b-spectral-labels) focal names from [T-58](theories/current/spectral-entry.md) to link recorders and test identification across dates. Check historical IPI availability and use attribution context from [S82R](#s82r-recording-identifiers) in [T-82](theories/failed/later-repertoire.md). Stress test on [S166I](#s166i-italian-photo-identification) usual clicks. |
| 2026-12-20 | @Doma-Sapiens [#192](https://github.com/DenisSergeevitch/whales2human/pull/192) | [T-192](theories/failed/pulse-repeat.md) | Reuse [S01](#s01-dominica-dialogues) from [W03](discoveries/paired-starts.md) and [S19A](#s19a-retagged-deployment) from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37). On seven development tags join REC, onsets and click gaps, contrast IPI1-2 with IPI3-4 for repeated S01 roles and audit counts and all 40 slots. Rebuild [#176](https://github.com/DenisSergeevitch/whales2human/pull/176) disagreements separately. No new recordings or redistributed tables. |
| 2026-12-20 | @vezmenov · [PR #126](https://github.com/DenisSergeevitch/whales2human/pull/126) | [T-126](theories/current/coda-sonar.md) | [S62R](#s62r-remote-codas), [S120](#s120-dominica-pulse-intervals) · Join twelve names from [#62](https://github.com/DenisSergeevitch/whales2human/pull/62) and [#120](https://github.com/DenisSergeevitch/whales2human/pull/120). Check raw forecasts, clip coverage, clocks and sample reuse. |
| 2026-12-20 | @Waland2 · [#179](https://github.com/DenisSergeevitch/whales2human/pull/179) | [T-179](theories/failed/repeated-buzz.md) | Reuse [S148M](#s148m-norwegian-minute-records) from [#148](https://github.com/DenisSergeevitch/whales2human/pull/148), [S95T](#s95t-norway-deployment-clocks) for 2005 clock context and [S101T](#s101t-paired-tag-times) for 2017 cutoffs. Train on prior movement and buzz starts. Test vertical reversals and nearby matches on the four pairs in [S160W](#s160w-norway-2019-paired-tags) from [#160](https://github.com/DenisSergeevitch/whales2human/pull/160) and [#163](https://github.com/DenisSergeevitch/whales2human/pull/163). Use mtab row names, ind, datetime, depth_first, fluken, BUZZ_pres and fitBool_baseline. We classified repeats, matched minutes and computed forecasts and controls. |
| 2026-12-20 | @vezmenov · [PR #129](https://github.com/DenisSergeevitch/whales2human/pull/129) | [T-129](theories/current/role-free.md) | [S01](#s01-dominica-dialogues), [S05](#s05-birth-encounter), [S62R](#s62r-remote-codas) · Recount [#104](https://github.com/DenisSergeevitch/whales2human/pull/104) on development views. Compare uniform starts and whole-train shifts. Use [#62](https://github.com/DenisSergeevitch/whales2human/pull/62) birth and Remote timestamps without labels. |
| 2026-12-20 | @astandrik · [PR #2](https://github.com/DenisSergeevitch/whales2human/pull/2) | [T01 · One minute](theories/current/one-minute-departure.md) · [Coverage](theories/current/dive-windows.md) · [Blind audit](theories/current/annotation-coverage.md) | Reuse [S01](#s01-dominica-dialogues) and [S06](#s06-depth-and-posture) from [W02](experiments/README.md#dive-forecasts), adding ten files for the pressure audit. Forecast depth, check [S19A](#s19a-retagged-deployment) and [S2B](#s2b-click-spectra) labels, add 103a separately and locate [S07](#s07-wham-clips) audio using timing and spectra. Check overlap with [S94](#s94-departure-keys), [S2D](#s2d-dive-eligibility) and [S2L](#s2l-listener-events). |
| 2026-12-20 | @vezmenov · [PR #151](https://github.com/DenisSergeevitch/whales2human/pull/151) | [T-151](theories/failed/duration-before-entry.md) | [S19A](#s19a-retagged-deployment), [S04](#s04-may-recordings) · Audit linked pair availability, predict duration from earlier openings and history. Reuse T-58 views and T02 sheets. |
| 2026-12-20 | @eugeneasib · [PR #271](https://github.com/DenisSergeevitch/whales2human/pull/271) | [T-271](theories/failed/partner-shape.md) | Reuse the seven [S01](#s01-dominica-dialogues) development dates for local roles, onsets, first-five shape and history. Check only [S19A](#s19a-retagged-deployment) sw103a for eligible turns using REC, onset, role, count and first four gaps. No tables redistributed. Reused [W02 release flags](experiments/dive.py#L37-L47) for a [post hoc refit](theories/failed/partner-shape.md#suspected-tag-release) with 0 and 30 s margins on S01. No flag assigned to sw103a. |
| 2026-12-20 | @vezmenov · [PR #226](https://github.com/DenisSergeevitch/whales2human/pull/226) | [T03](theories/current/birth-layers.md) | [S05](#s05-birth-encounter) · Export all rows of Supplementary Material 1 and compare to the pinned CSV. Recount W01 successor gaps on recorded and timing-only tracks including @GusevV1987’s [#159](https://github.com/DenisSergeevitch/whales2human/pull/159) rule after review. |
| 2026-12-20 | @ildarshidullin-png · [#119](https://github.com/DenisSergeevitch/whales2human/pull/119) | [T-119](theories/failed/buzz-peaks.md) | Reuse [S101B](#s101b-buzz-tables), [S101T](#s101t-paired-tag-times) and [S95T](#s95t-norway-deployment-clocks) from [#101](https://github.com/DenisSergeevitch/whales2human/pull/101) and [#95](https://github.com/DenisSergeevitch/whales2human/pull/95). Correct attachment labels using [S148M](#s148m-norwegian-minute-records) via [#148](https://github.com/DenisSergeevitch/whales2human/pull/148). Reselect earlier buzzes and retest peak counts against pitch variation, timing controls and hindsight bounds. |
| 2026-12-20 | @Waland2 · [#234](https://github.com/DenisSergeevitch/whales2human/pull/234) | [T-119 recount](theories/failed/buzz-recount.md) | Reuse [#119](https://github.com/DenisSergeevitch/whales2human/pull/119) [S101B](#s101b-buzz-tables) summaries and add half-second rates from the same ZIP to check peak counts and maxima. Refit pitch forecasts on the seven original tags with the [S95T](#s95t-norway-deployment-clocks), [S101T](#s101t-paired-tag-times) and [S148M](#s148m-norwegian-minute-records) clock constants already in #119. Check only the count formula on the remaining tags. |
| 2026-12-20 | @vezmenov · [PR #7](https://github.com/DenisSergeevitch/whales2human/pull/7) | [T03 / #7](theories/current/may-boundaries.md) | Reuse [S04](#s04-may-recordings) W01 worksheets with 27 [audio counterparts](experiments/may-audio.sha256) for suffix-blind waveform searches, marked recovery and shifted controls. No audio redistributed. |
| 2026-12-20 | @siriusfreak · [#89](https://github.com/DenisSergeevitch/whales2human/pull/89) | [Positive control](theories/failed/positive-control.md) | [S23](#s23-norway-sonar-states) · Per-minute buzz, state and exposure labels of 12 tagged whales; counts only, no rows redistributed. |
| 2026-12-20 | @vicistomin · [#54](https://github.com/DenisSergeevitch/whales2human/pull/54) | [T-54 input checks](experiments/README.md#check-input-versions) | Verified all 44 launch files from [S01](#s01-dominica-dialogues)–[S06](#s06-depth-and-posture). Replayed W01/F03 and W02, checked [S02](#s02-pacific-codas) and [S03](#s03-galapagos-codas) date fields and reran W03/W04 summaries. Documented [overlap](#which-recordings-overlap) from existing credits and reports. The launch check excludes later tags, [S19A](#s19a-retagged-deployment) and April array audio. Replayed both [call endings readers](experiments/README.md#call-endings) with S01 and S05, and [newborn contact](experiments/README.md#newborn-contact) with the same S05 CSV and [S237M](#s237m-newborn-contacts) figure to check the reader update. |
| 2026-12-20 | @raphaelorlev · [#270](https://github.com/DenisSergeevitch/whales2human/pull/270) | T02 · [Target clock](theories/failed/target-clock.md) | Reuse [S01](#s01-dominica-dialogues) seven development views and same-day competing credits, [S19A](#s19a-retagged-deployment) sw103a and seven-date reannotation, [S04](#s04-may-recordings) sw140b and sw143a first worksheets. Reconstruct local starts and fifth clicks, match target rows and compare conditional forecasts. Link only. |
| 2026-12-20 | @vezmenov · [PR #101](https://github.com/DenisSergeevitch/whales2human/pull/101) | [T-101](theories/failed/pursuit-rate.md) | [S101B](#s101b-buzz-tables), [S101T](#s101t-paired-tag-times), [S95T](#s95t-norway-deployment-clocks) · Align baseline buzzes by tag-on, derive prior rate residuals and predict log activity on separate tags. The 2005 deployment clocks overlap [#95](https://github.com/DenisSergeevitch/whales2human/pull/95). |
| 2026-12-20 | @vezmenov · [PR #101](https://github.com/DenisSergeevitch/whales2human/pull/101) | [T-101](theories/failed/pursuit-rate.md) | [S101C](#s101c-clock-comparison), [S101B](#s101b-buzz-tables), [S101T](#s101t-paired-tag-times) · Reissue the two 2017 groups with the offsets in #148 and count exposure to future cues. |
| 2026-12-20 | @vezmenov · [PR #101](https://github.com/DenisSergeevitch/whales2human/pull/101) | [T-101](theories/failed/pursuit-rate.md) | [S101C](#s101c-clock-comparison) and [S101B](#s101b-buzz-tables) · Subsequently retrieved both releases and checked recorded start minutes across seven tags. |
| 2026-12-20 | @TeaOwl [#123](https://github.com/DenisSergeevitch/whales2human/pull/123) | [T-123](theories/failed/duration.md) | Reuse from [#121](https://github.com/DenisSergeevitch/whales2human/pull/121). [S101B](#s101b-buzz-tables) start, duration and mean depth. [S101T](#s101t-paired-tag-times) tag overlap. |
| 2026-12-20 | @TeaOwl [#123](https://github.com/DenisSergeevitch/whales2human/pull/123) | [T-123 transfer](theories/failed/duration.md) | [S101B](#s101b-buzz-tables) 2005 timing, duration and depth with [S95T](#s95t-norway-deployment-clocks) July 18 attachment times and durations from Table 1 as in [#100](https://github.com/DenisSergeevitch/whales2human/pull/100). |
| 2026-12-20 | @TeaOwl [#123](https://github.com/DenisSergeevitch/whales2human/pull/123) | [T-123 motion](theories/failed/duration.md#movement-result) | Reuse the two T-123 selections above with [S101B](#s101b-buzz-tables) absolute mean vertical velocity, [S101T](#s101t-paired-tag-times) and [S95T](#s95t-norway-deployment-clocks) clocks. |
| 2026-12-20 | @TeaOwl [#123](https://github.com/DenisSergeevitch/whales2human/pull/123) | [T-123 correction](theories/failed/duration.md#recording-origin-results) | [S148M](#s148m-norwegian-minute-records) via #148. Apply four published clock differences to S101B elapsed times and audit cue order. |
| 2026-12-20 | @Takexito · [#135](https://github.com/DenisSergeevitch/whales2human/pull/135) | [T-135](theories/failed/type-switch.md) | Reuse [S01](#s01-dominica-dialogues) dialogue roles, starts and click gaps on the seven development tags and six later dates. Reuse [S05](#s05-birth-encounter) Haifa segment roles and times for one frozen transfer. Click counts and gap positions define types. After review, all S01 tags of each day (not only the scored one) are compared to flag role-1 codas duplicated on another tag (post hoc screen, as in T02). No new data or external material. |
| 2026-12-20 | @ormeilu · [#139](https://github.com/DenisSergeevitch/whales2human/pull/139) | [W03 / W02](experiments/source-replay.md) | [S01](#s01-dominica-dialogues), [S06](#s06-depth-and-posture) Reused S01 on development dates and W02 derived S06 decisions. Rebuilt W03 tagged pairs, checked double credits and removed two W02 rows for sensitivity. No sensor replay. |
| 2026-12-20 | @9yocat-rgb · [#280](https://github.com/DenisSergeevitch/whales2human/pull/280) | [T-280](theories/failed/buzz-opening.md) | Reuse [S101B](#s101b-buzz-tables) from [T-119](theories/failed/buzz-peaks.md), adding the half-second table for opening rates. Use [S148M](#s148m-norwegian-minute-records) recording origins and [S101T](#s101t-paired-tag-times) cutoffs and runs via T-119. Test the next opening against prior motion and displaced rates. No new deployments. |
| 2026-12-20 | @eugeneasib · [PR #298](https://github.com/DenisSergeevitch/whales2human/pull/298) | [T-298](theories/failed/other-count.md) | Reuse [S01](#s01-dominica-dialogues) on seven development dates and [S19A](#s19a-retagged-deployment) sw103a only for transfer. Use full recording keys, onsets, local roles, counts and intervals for credit checks, completed turns, exact-count forecasts, interior click displacement and a future comparison. No tables redistributed. Reused [W02 release flags](experiments/dive.py#L37-L47) for a [post hoc refit](theories/failed/other-count.md#suspected-tag-release) with 0 and 30 s margins on S01. No flag assigned to sw103a. |
| 2026-12-20 | @vezmenov · [PR #137](https://github.com/DenisSergeevitch/whales2human/pull/137) | [T-137](theories/failed/sparring-tempo.md) | [S130](#s130-mauritius-sparring) · Reuse the two panels of [#130](https://github.com/DenisSergeevitch/whales2human/pull/130), add S3b and S5b, check both directions, gap changes and timing uncertainty. Compare scene 8 with the [reviewer’s timestamp result](https://github.com/DenisSergeevitch/whales2human/pull/137#pullrequestreview-6431635585). |
| 2026-12-20 | @ormeilu · [#140](https://github.com/DenisSergeevitch/whales2human/pull/140) | [F05](experiments/listener-sensitivity.md) | [S01](#s01-dominica-dialogues), [S06](#s06-depth-and-posture) Reused only published F05 counts and scores from S01 and S06. All simulated observations are synthetic. |
| 2026-12-20 | @TeaOwl [#156](https://github.com/DenisSergeevitch/whales2human/pull/156) | [T-156](theories/failed/timing-risk.md) | Reused [S01](#s01-dominica-dialogues) as in [#88](https://github.com/DenisSergeevitch/whales2human/pull/88). Same seven development tags and triples. Converted gap errors to large misses and rotated risk flags within recording and role pair. No new data. |
| 2026-12-20 | @ormeilu · [#141](https://github.com/DenisSergeevitch/whales2human/pull/141) | [T02](experiments/prefix-audit.md) | [S01](#s01-dominica-dialogues) Used the S01 development table and original #62 selector to compare provisional decisions with later exclusions. |
| 2026-12-20 | @vezmenov · [PR #164](https://github.com/DenisSergeevitch/whales2human/pull/164) | [T-95 source check](theories/failed/two-tags.md) | [S160W](#s160w-norway-2019-paired-tags), [S164F](#s164f-double-deployments) · Verify double deployments and flag overlapping minute labels in both directions. |
| 2026-12-20 | @ormeilu · [#39](https://github.com/DenisSergeevitch/whales2human/pull/39) | [T-39](theories/current/fourth-turn.md) | Reuse [S19A](#s19a-retagged-deployment) from [T-37](theories/current/entry-motion.md) for non-focal openings, earlier starts and competing marks across eight dates. Match openings by REC and duration on sw103a. Align [S06](#s06-depth-and-posture) pressure, pitch and heading for turns. Check roles, timing and duplicates against [S01](#s01-dominica-dialogues) on the seven earlier dates. |
| 2026-12-20 | @vezmenov · [PR #174](https://github.com/DenisSergeevitch/whales2human/pull/174) | [T-174](theories/failed/gulf-ascent.md) | [S160W](#s160w-norway-2019-paired-tags), [S174G](#s174g-gulf-trio) · Transfer Norwegian ascent forecasts to a 2002 SWSS trio using colored curves and candidate creak symbols. |
| 2026-12-20 | @ormeilu · [#127](https://github.com/DenisSergeevitch/whales2human/pull/127) | [T-127](theories/failed/search-time.md) | Reuse [S101B](#s101b-buzz-tables) buzz times and tag motion from [#101](https://github.com/DenisSergeevitch/whales2human/pull/101). Align seven tags with [S95T](#s95t-norway-deployment-clocks) and [S101T](#s101t-paired-tag-times) clocks, exclude 2017 runs and forecast the next recorded start. |
| 2026-12-20 | @ormeilu · [#127](https://github.com/DenisSergeevitch/whales2human/pull/127) | [T-127 correction](theories/failed/search-time.md#recording-origins) | Reuse [S148M](#s148m-norwegian-minute-records) from [#148](https://github.com/DenisSergeevitch/whales2human/pull/148) and [#119](https://github.com/DenisSergeevitch/whales2human/pull/119). Verify seven recording origins and minute counts against [S101B](#s101b-buzz-tables), reselect pairs and compare with [S95T](#s95t-norway-deployment-clocks) and [S101T](#s101t-paired-tag-times) labels. |
| 2026-12-20 | @vezmenov · [PR #185](https://github.com/DenisSergeevitch/whales2human/pull/185) | [T02](theories/current/bahamas-echo.md) | [S185B](#s185b-bahamas-tracks) · Compare H1 inverted peaks to five surface delays, count reuse and test injected reflections in memory. |
| 2026-12-20 | @vezmenov · [PR #188](https://github.com/DenisSergeevitch/whales2human/pull/188) | [T02](theories/current/guadeloupe.md) | [S188G](#s188g-guadeloupe-echoes) · Measure competing delayed matches and shared histories in 25 WAV files. Inject two synthetic trains separately. |
| 2026-12-20 | @ormeilu · [#145](https://github.com/DenisSergeevitch/whales2human/pull/145) | [T-145](tools/whale-checks.md) | [S01](#s01-dominica-dialogues), [S05](#s05-birth-encounter), [S19A](#s19a-retagged-deployment), [S06](#s06-depth-and-posture) Reused source descriptions and published W03 and vertical-array examples to illustrate timing and grouping. No new analysis. |
| 2026-12-20 | @yes-i-like-pina-coladas · [#293](https://github.com/DenisSergeevitch/whales2human/pull/293) | [T-293](theories/current/paired-turns.md) | [S293P](#s293p-paired-click-spectra) centroids and paired example. Reuse [S01](#s01-dominica-dialogues), [S06](#s06-depth-and-posture), [S19A](#s19a-retagged-deployment) and [S58B](#s58b-spectral-labels) from [T-58](theories/current/spectral-entry.md) and [paired work](theories/current/paired-descent.md) for triple starts, exposure checks, postures, timing and label conflicts. |
| 2026-12-20 | @vezmenov · [PR #195](https://github.com/DenisSergeevitch/whales2human/pull/195) | [T-195](theories/failed/sparring-level.md) | [S130](#s130-mauritius-sparring) · Reuse four panels from [#137](https://github.com/DenisSergeevitch/whales2human/pull/137) for within-track level changes and a marker overlap check. |
| 2026-12-20 | @TeaOwl [#199](https://github.com/DenisSergeevitch/whales2human/pull/199) | [T-199 Trio choice](theories/failed/trio-choice.md) | Reused [S23](#s23-norway-sonar-states) and [S95T](#s95t-norway-deployment-clocks) from [#100](https://github.com/DenisSergeevitch/whales2human/pull/100) for 199a/b/c depth, buzz flags and relative starts. Read [S174G](#s174g-gulf-trio) for the Gulf comparison. Forecast two simultaneous companions per source. Reused the same rows and depth changes for a rotation audit. |
| 2026-12-20 | @TeaOwl [#213](https://github.com/DenisSergeevitch/whales2human/pull/213) | [T-213 Next marked turn](theories/failed/next-turn.md) | Reuse [S19A](#s19a-retagged-deployment) sw103a and [S04](#s04-may-recordings) launch sheets from [#108](https://github.com/DenisSergeevitch/whales2human/pull/108). Rebuild local starts and endings, reproduce @Linklow's [#138](https://github.com/DenisSergeevitch/whales2human/pull/138) peak and classify intervening onsets after each shift. |
| 2026-12-20 | @Waland2 · [#204](https://github.com/DenisSergeevitch/whales2human/pull/204) | [T-204](theories/failed/regional-rhythm.md) | Reuse [S01](#s01-dominica-dialogues) keys 1–4930 from W04 and [S02](#s02-pacific-codas) v2 from W01 for dates, counts, first four gaps and Pacific clan labels. [S82R](#s82r-recording-identifiers) Gero et al. article only for the regional premise. Reuse [T-108](theories/failed/early-entry.md) views from S01, [S19A](#s19a-retagged-deployment) and [S04](#s04-may-recordings) to predict the next marked pattern. Check retagged focal status and pulse spacing, [S06](#s06-depth-and-posture) v2 pressure and pitch from W02 and [ten May FLACs](experiments/README.md#regional-rhythm) for pulse similarity. |
| 2026-12-20 | @Waland2 · [#210](https://github.com/DenisSergeevitch/whales2human/pull/210) | [T-210](theories/current/recipient-sex.md) | Reuse [S01](#s01-dominica-dialogues), [S06](#s06-depth-and-posture) and [S19A](#s19a-retagged-deployment) from [T-49](theories/current/convergence.md) for paired openings, motion and roles. Add within-click pulse checks and the separate 091a/b comparison. Join [S196T](#s196t-tag-inventory) wearer sex and age by deployment date, ID and name. |
| 2026-12-20 | @Waland2 · [#209](https://github.com/DenisSergeevitch/whales2human/pull/209) | [T-209](theories/failed/fourth-return.md) | Reuse [W04](discoveries/fourth-click.md) [S01](#s01-dominica-dialogues) development dialogues and [S04](#s04-may-recordings) first sheets for original click gaps, counts, roles, recent starts and rotations. Check wearer status with [S19A](#s19a-retagged-deployment) on seven tags as in [#114](theories/failed/masked.md). Reuse [#88](theories/failed/third-click.md) pulse comparisons on [four S04 FLACs](experiments/README.md#fourth-click-and-the-other-voice). No new data. |
| 2026-12-20 | @Waland2 · [#211](https://github.com/DenisSergeevitch/whales2human/pull/211) | [W02 / T-211](theories/failed/long-return.md) | Reuse [W02](discoveries/dive.md) and [F05](theories/failed/fast-listener.md) inputs [S01](#s01-dominica-dialogues) and [S06](#s06-depth-and-posture) for five-click openings, recent starts, pressure, pitch, speed and 20-minute returns. Reuse [S19A](#s19a-retagged-deployment) from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) for 103a, focal checks and pulse intervals. Check overlap with W02 and score later 10 Hz records separately. |
| 2026-12-20 | @Waland2 · [#212](https://github.com/DenisSergeevitch/whales2human/pull/212) | [T-212](theories/current/stretch.md) | Reuse [#49](theories/current/convergence.md) inputs. Match [S01](#s01-dominica-dialogues) five-click prefixes on seven development dates and compare spans. Use [S06](#s06-depth-and-posture) v2 pressure, pitch and heading on 119a/b, 078a/c and 090a/b for prior motion and subsequent turns. Check [S19A](#s19a-retagged-deployment) focal credits and IPI1–5 with [S212P](#s212p-pulse-check). No new recordings. |
| 2026-12-20 | @Waland2 · [#287](https://github.com/DenisSergeevitch/whales2human/pull/287) | [T-287](theories/current/young-tilt.md) | Reuse [T-49](theories/current/convergence.md) and [T02](theories/failed/sustained-lead.md) sources. Match [S19A](#s19a-retagged-deployment) openings, roles, wearer IDs and pulse spacings against [S01](#s01-dominica-dialogues) starts, roles and intervals. Use [S06](#s06-depth-and-posture) v2 pitch, pressure and sample rates for [ten tags](experiments/young-tilt-files.txt), including both May tags. Extend [S-T18](#s-t18-tag-wearers) to five dates for field stages. Follow [#238](https://github.com/DenisSergeevitch/whales2human/pull/238) on the 133a time origin. No raw inputs included. |
| 2026-12-20 | @vezmenov · [PR #216](https://github.com/DenisSergeevitch/whales2human/pull/216) | [T-216](theories/failed/regular-time.md) | [S148M](#s148m-norwegian-minute-records), [S95T](#s95t-norway-deployment-clocks), [S101T](#s101t-paired-tag-times) · Reuse the recording clock from [#148](https://github.com/DenisSergeevitch/whales2human/pull/148), check separate deployments and forecast regular activity on another tag. |
| 2026-12-20 | @Shalimov04 [#308](https://github.com/DenisSergeevitch/whales2human/pull/308) | [T-308](theories/failed/pace-choice.md) | Reused [S01](#s01-dominica-dialogues) from [T-88](theories/failed/third-click.md). Compare two recipient gaps with the intervening role's second gap on seven dates and rotate cues. |
| 2026-12-20 | @siriusfreak · [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) | [Voice marker](theories/current/voice-marker.md), [W02 caveat](discoveries/dive.md) | [S19A](#s19a-retagged-deployment) · Per-click inter-pulse intervals, wearer names and focal flags for 3,933 codas. [S01](#s01-dominica-dialogues) · Row join for the launch locators. Counts and medians only; no rows redistributed. |
| 2026-12-20 | @weals-theater with OpenAI Codex · [#227](https://github.com/DenisSergeevitch/whales2human/pull/227) | [T-227](theories/failed/vertical-pace.md) | Reuse [S01](#s01-dominica-dialogues) onsets, intervals and local roles, [S06](#s06-depth-and-posture) pressure and pitch, and [S19A](#s19a-retagged-deployment) focal flags on [T-49](theories/current/convergence.md) pairs. Forecast B’s depth from recent motion and A’s earlier pace. Same recordings. Check contested credits from [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) separately. |
| 2026-12-20 | @Waland2 · [#243](https://github.com/DenisSergeevitch/whales2human/pull/243) | [T-243](theories/failed/quieter.md) | [S243C](#s243c-individual-buzz-clicks) individual detections and [S101B](#s101b-buzz-tables) buzz history, movement, flags and half-second maxima. Forecast changes in level with consecutive gaps across tags. Reuse [T-119](theories/failed/buzz-peaks.md) [S148M](#s148m-norwegian-minute-records) origins and [S101T](#s101t-paired-tag-times) cutoffs. |
| 2026-12-20 | @TeaOwl [#236](https://github.com/DenisSergeevitch/whales2human/pull/236) | [T-236 Mid-buzz travel](theories/failed/mid-buzz.md) | Reuse [S101B](#s101b-buzz-tables) buzzes and half-second rates and depths on seven tags with [S101T](#s101t-paired-tag-times), [S95T](#s95t-norway-deployment-clocks) and [S148M](#s148m-norwegian-minute-records) offsets via [#119](https://github.com/DenisSergeevitch/whales2human/pull/119). Match earlier rates to later vertical movement. |
| 2026-12-20 | @weals-theater · [#242](https://github.com/DenisSergeevitch/whales2human/pull/242) | [One more mark](theories/failed/next-click-mark.md) | Reuse of [S01](#s01-dominica-dialogues) Sharma et al., DSWP and CETI, [S19A](#s19a-retagged-deployment) Assayag et al. (sw103a) and [S04](#s04-may-recordings) Gubnitsky et al. for local roles, click times and row boundaries. [#217](https://github.com/DenisSergeevitch/whales2human/pull/217) offsets for a retrospective check. No new encounters. |
| 2026-12-20 | @TeaOwl [#246](https://github.com/DenisSergeevitch/whales2human/pull/246) | [T-246 Buzz endings](theories/current/buzz-ends.md) | Reuse [S101B](#s101b-buzz-tables), [S95T](#s95t-norway-deployment-clocks), [S101T](#s101t-paired-tag-times), [S148M](#s148m-norwegian-minute-records) via [#119](https://github.com/DenisSergeevitch/whales2human/pull/119). On the same seven tags use Isojunno and Miller btab start and duration for paired endings and IsojunnoMiller_2018_ltab.csv half-second rates and depths for prior-state checks (Table 2). Reuse published clock offsets only, without decoding S148M. |
| 2026-12-20 | @PureTuber [#336](https://github.com/DenisSergeevitch/whales2human/pull/336) | [T-336 Pitch motion](theories/failed/three-click-pitch.md) | Reuse [S19A](#s19a-retagged-deployment) as [SP1](#sp1-retagged-openings) · Three-click timing, focal flags, wearer grouping and pulse-spacing audit. Reuse [S01](#s01-dominica-dialogues) for a role and competing-mark check and [S06](#s06-depth-and-posture) for prior movement and ten-second pitch windows, adding 103a. [SP2](#sp2-swimming-gaits) · Motivation. [SP3](#sp3-attribution-methods) · Attribution methods. |
| 2026-12-20 | @vezmenov · [PR #136](https://github.com/DenisSergeevitch/whales2human/pull/136) | [spectral](experiments/README.md#spectral-entry-test) T-58 and [paired](experiments/README.md#paired-opening-test) T02 | [S01](#s01-dominica-dialogues), [S04](#s04-may-recordings), [S05](#s05-birth-encounter), [S06](#s06-depth-and-posture), [S19A](#s19a-retagged-deployment), [S58B](#s58b-spectral-labels), [S62R](#s62r-remote-codas) · Replay [#58](https://github.com/DenisSergeevitch/whales2human/pull/58) and [#62](https://github.com/DenisSergeevitch/whales2human/pull/62) to verify command order and outputs. No new data or external material. |
| 2026-12-20 | @vezmenov · [PR #332](https://github.com/DenisSergeevitch/whales2human/pull/332) | [T01](theories/current/calf-stay.md) | [S01](#s01-dominica-dialogues), [S06](#s06-depth-and-posture), [S19A](#s19a-retagged-deployment), [S-T18](#s-t18-tag-wearers). Recheck [#325](https://github.com/DenisSergeevitch/whales2human/pull/325) with prior posture and depth. Check arrival evidence and the May 12 2016 deployments. [17 input hashes](experiments/calf-stay.sha256). |
| 2026-12-20 | @vezmenov · [PR #157](https://github.com/DenisSergeevitch/whales2human/pull/157) | [T-95](theories/failed/shared-foraging.md) | [S23](#s23-norway-sonar-states), [S95T](#s95t-norway-deployment-clocks) · Check a common two-hour shift using [S148M](#s148m-norwegian-minute-records) and compare the two depth fields. |
| 2026-12-20 | @vezmenov · [PR #180](https://github.com/DenisSergeevitch/whales2human/pull/180) | [T-180](theories/failed/gulf-click-clock.md) | [S174G](#s174g-gulf-trio), [S180C](#s180c-gulf-clocks) · Compare Gulf deployment times, digitize echolocation periods and score an early end against bout age. |
| 2026-12-20 | @vezmenov · [PR #277](https://github.com/DenisSergeevitch/whales2human/pull/277) | [T02](theories/failed/background-tempo.md) | [S01](#s01-dominica-dialogues), [S19A](#s19a-retagged-deployment), [S04](#s04-may-recordings) · Independently replay [#269](https://github.com/DenisSergeevitch/whales2human/pull/269) and separate older nonfocal tempo from B history. Reuse S01 development roles, times and intervals including alternate credit checks, sw103a in S19A, 27 May sheets and 12 [FLACs](experiments/early-audio.sha256) for a waveform check. No raw material redistributed. |
| 2026-12-20 | @vezmenov · [#19](https://github.com/DenisSergeevitch/whales2human/pull/19) | [T02](theories/current/return-clock.md) | Reuse [S01](#s01-dominica-dialogues) development dialogues and [S04](#s04-may-recordings) launch sheets from W03. Add [S19A](#s19a-retagged-deployment) sw103a. Convert marked clicks and role labels to conditional next-start forecasts. [Correction](theories/current/return-clock.md#two-tag-correction) matches focal S01 gap vectors before selecting a view and refits with disputed histories withheld. |
| 2026-12-20 | @khakhulin · [#359](https://github.com/DenisSergeevitch/whales2human/pull/359) | [T02 · Delayed starts](theories/failed/recipient-clock.md) | Reuse [S01](#s01-dominica-dialogues) dialogues on 106a, 114b, 119a, 061b, 078a, 085a and 090a for grouped training. Reuse [S19A](#s19a-retagged-deployment) sw103a and the 27 [S04](#s04-may-recordings) launch sheets as in [T-213](theories/failed/next-turn.md). Reconstruct local starts and ends, match elapsed time, rotate streams and score quarter-second forecasts. No raw data added. |
| 2026-12-20 | @vezmenov · [PR #361](https://github.com/DenisSergeevitch/whales2human/pull/361) | [W03](theories/failed/vertical-order.md#what-speed-does-the-bound-assume) | Recheck Jacobs et al. [S06](#s06-depth-and-posture) methods and 30 deployment 1 WAVs. Correct the #43 sediment attribution and compare speed assumptions for the same matches. |
| 2026-12-20 | @vsem-azamat · [#26](https://github.com/DenisSergeevitch/whales2human/pull/26) | [T-26](theories/failed/listener-tempo.md) | Reuse [S01](#s01-dominica-dialogues) dialogue roles, starts, durations and click gaps for reply delays on the development dates, the six F04-spent dates only in a labelled secondary. New use of the 2014–2016 rows of S01 `DominicaCodas.csv` (`Date`, `nClicks`, `ICI1`–`ICI9`, `IDN`), joined only to name each tag's wearer. Cite wearer facts from [S27G](#s27g-gero-thesis), renamed from S15 and shared with [#27](https://github.com/DenisSergeevitch/whales2human/pull/27). The Project CETI coda-vowel-phonology focal metadata (the repository credited in [S58B](#s58b-spectral-labels)) were viewed only to cross-check whale names and are not used. Delays and medians are printed, not stored. No new data, no download and no rows republished. |
| 2026-12-20 | @9yocat-rgb · [#368](https://github.com/DenisSergeevitch/whales2human/pull/368) | [T-368](theories/failed/buzz-direction.md) | Reuse [S148M](#s148m-norwegian-minute-records) and [S160W](#s160w-norway-2019-paired-tags) from [T-179](theories/failed/repeated-buzz.md) for marked starts after a gap. Use [S95T](#s95t-norway-deployment-clocks), [S101T](#s101t-paired-tag-times) and [S164F](#s164f-double-deployments) for timing and separate wearers. Check swapped minutes in [#339](https://github.com/DenisSergeevitch/whales2human/pull/339) and document fields, extra tags and credit in [S368P](#s368p-buzz-direction-comparison). |
| 2026-12-20 | @ZabelinK · [PR #352](https://github.com/DenisSergeevitch/whales2human/pull/352) | [T-352 · Descent reinforcement](theories/current/descent-reinforcement.md) | [S01](#s01-dominica-dialogues) development timing and role labels, [S06](#s06-depth-and-posture) v2 pressure and pitch for control spacing, depth forecasts and simulated responses. |
| 2026-12-20 | @vezmenov · [PR #370](https://github.com/DenisSergeevitch/whales2human/pull/370) | [T01](theories/failed/deep-cadence.md) | Reuse [S01](#s01-dominica-dialogues), [S06](#s06-depth-and-posture), [S19A](#s19a-retagged-deployment) for coda endings by local role, native pressure and pitch, and within-click intervals. Extend the deep windows from [@Takexito’s #362](https://github.com/DenisSergeevitch/whales2human/pull/362) to a change in marked rate. No new recordings. |
| 2026-12-20 | @Waland2 · [#358](https://github.com/DenisSergeevitch/whales2human/pull/358) | [T-358](theories/failed/clan-depth.md) | [S28V](#s28v-caribbean-repertoires) and [S358G](#s358g-unit-labels) for the reference and group checks. Reuse [S01](#s01-dominica-dialogues) for seven dates and cross-tag timing, [S19A](#s19a-retagged-deployment) for assignments, Unit and sw103a transfer, [S06](#s06-depth-and-posture) for pressure and pitch on the eight [T-37 views](theories/current/entry-motion.md). No raw data bundled. |
| 2026-12-20 | @Waland2 · [#366](https://github.com/DenisSergeevitch/whales2human/pull/366) | [T-366](theories/failed/local-turn.md) | Reuse [S01](#s01-dominica-dialogues) catalogue for earlier openings and clan labels, dialogues for duplicate and boundary checks. [S19A](#s19a-retagged-deployment) roles, gaps and onsets for conditional next starts. [S06](#s06-depth-and-posture) pressure and pitch histories on eight tags. [S28V](#s28v-caribbean-repertoires) repertoire premise and recording audit, shared workbook with [#358](https://github.com/DenisSergeevitch/whales2human/pull/358). Add supplement Tables S2 and S3. [S02](#s02-pacific-codas) and [S03](#s03-galapagos-codas) headers only for feasibility. |
| 2026-12-20 | @vezmenov · [PR #382](https://github.com/DenisSergeevitch/whales2human/pull/382) | [T02](theories/failed/bleik-clangs.md) | [S382B](#s382b-bleik-stereo) · Screen the 2011 encounter for pulse spacing shared across channels. Forecast missed returns, enumerate competing marks and test synthetic replicas. |
| 2026-12-21 | @TeaOwl [#372](https://github.com/DenisSergeevitch/whales2human/pull/372) | [T-372 Trio activity](theories/failed/trio-effort.md) | [S23](#s23-norway-sonar-states), [S95T](#s95t-norway-deployment-clocks). Reuse [#199](https://github.com/DenisSergeevitch/whales2human/pull/199) Norwegian clocks and S23 sw05_199a/b/c keys, elapsed seconds, phase, depth, buzz flags and ODBA to rank relative activity changes in two companions. |
| 2026-12-21 | @TeaOwl [#384](https://github.com/DenisSergeevitch/whales2human/pull/384) | [T-384 Third gap](theories/failed/third-gap.md) | [S19A](#s19a-retagged-deployment). Reuse [#158](https://github.com/DenisSergeevitch/whales2human/pull/158) development tag selection. Read Tag, REC, Focal, Whale, TsTo, nClicks, ICI fields and IPI1–3 on 13 views to check prefix credits, timing, gap forecasts and pulse separation. No pairing or history columns used. |
| 2026-12-20 | @khakhulin · [#389](https://github.com/DenisSergeevitch/whales2human/pull/389) | [T02](theories/failed/level-delay.md) | Reuse [S04](#s04-may-recordings) from [#202](theories/failed/sensor-shape.md). Use all seven first sheets and mono FLACs on sw140a 2, 3, 15, 16 and sw140b 19, 21, 26 to match the two views, compare peak levels with delay changes and bound disjoint support. [Existing hashes](experiments/sensor-shape.sha256). Gubnitsky et al. (2025) provide the S04 worksheets and audio. Use their archive terms. No separate license identified for either folder. No source files included. |
| 2026-12-21 | @TeaOwl [#387](https://github.com/DenisSergeevitch/whales2human/pull/387) | [T-387 Third gap transfer](theories/current/gap-transfer.md) | [S19A](#s19a-retagged-deployment), [S04](#s04-may-recordings). Reuse [#384](https://github.com/DenisSergeevitch/whales2human/pull/384) development prefixes and [#88](https://github.com/DenisSergeevitch/whales2human/pull/88) transfer inventory. Use S19A roles, starts and gaps including sw103a and S04 first-sheet focal labels and click times on 140a/b and 143a. Check assignments and third-gap errors. |
| 2026-12-20 | @vezmenov · [PR #388](https://github.com/DenisSergeevitch/whales2human/pull/388) | [T-386](theories/failed/first-voice.md) | Reuse [S01](#s01-dominica-dialogues), [S19A](#s19a-retagged-deployment) for dates from DominicaCodas and retagged wearer roles, recording windows, onsets, gaps and pulse spacings. Recount [@Takexito’s #386](https://github.com/DenisSergeevitch/whales2human/pull/386) once per wearer history. DSWP recordings, Sharma et al. and Assayag et al. Check interval columns against the S01 dialogue CSV, including three starts for S19A line 396. No new field data. No separate dataset licenses identified, link only. |
| 2026-12-21 | @Takexito · [#426](https://github.com/DenisSergeevitch/whales2human/pull/426) | [T-426 Stroke pause](theories/current/stroke-pause.md) | Reuse [S19A](#s19a-retagged-deployment) on all 23 tag views (Tag, REC, TsTo, nClicks, ICI1–ICI40, Focal, codaNUM2018) for cue ends, wearer calling, histories and cross-view duplicate flags. IPI, `Name`, `Whale` and pair columns are not used. Reuse only the `Date` column of [S01](#s01-dominica-dialogues) `DominicaCodas.csv`, joined by codaNUM2018, to date each tag. Reuse [S06](#s06-depth-and-posture) v2 `p`, `pitch` and `fs` from 21 `prh` files (all pinned tags except the unlabelled `sw133b`; `sw103a` added after review, see next row) to derive causal 0.10–0.35 Hz pitch stroke marks, depth, depth rate and posture at ≤ t. No new external material. No tables or sensor traces redistributed, only aggregate counts and row locators. |
| 2026-12-21 | @Takexito · [#426](https://github.com/DenisSergeevitch/whales2human/pull/426), review by @vezmenov | [T-426 later dates](theories/current/stroke-pause.md#correction-adding-sw103a-to-the-later-dates) | [S06](#s06-depth-and-posture) `sw16_103aprh10.mat` (SHA-256 `5a6a8e10…171d`, same file as the [main manifest](experiments/inputs.sha256)), [S19A](#s19a-retagged-deployment) `sw103a` rows. @vezmenov identified the file as recoverable and supplied an independent recount (1/16 vs 79/1,091). Our two scripts recount the same values. Use as above, later-date secondary only. No new external material. |
| 2026-12-21 | @Takexito · [#426](https://github.com/DenisSergeevitch/whales2human/pull/426) | [T-426 coda-end rule](theories/current/stroke-pause.md#correction-coda-end-unknown-only-above-40-clicks) | Same [S19A](#s19a-retagged-deployment), [S01](#s01-dominica-dialogues) and [S06](#s06-depth-and-posture) files and hashes as the T-426 rows above. Coda ends now follow the plan (`TsTo` + ICI sum, unknown only above 40 clicks). Post hoc and descriptive only, S19A `Duration` was compared with the summed ICIs for the 14 rows of uncertain end; it does not enter any score. No new external material and no literature cited. |
| 2026-12-21 | @Takexito · [#426](https://github.com/DenisSergeevitch/whales2human/pull/426), review by @siriusfreak | [T-426 concentration diagnostics](theories/current/stroke-pause.md#post-hoc-diagnostics-after-the-second-review) | Same [S19A](#s19a-retagged-deployment), [S01](#s01-dominica-dialogues) and [S06](#s06-depth-and-posture) files and hashes as the T-426 rows above. Additionally reads the S06 v2 `Aw` (whale-frame acceleration) array from the 9 development `prh` files with retained cues, band-passed forward only, for a post hoc stroke-crossing check; S06 depth also defines dives (runs at ≥ 10 m). @siriusfreak reviewed #426 with independent code and proposed the direction, depth, matched, dive, own-coda, outcome-window and accelerometer checks; we recomputed every number with our own code under the plan rule. No new external material and no literature cited. Only aggregate counts are published. |
| 2026-12-20 | @pafs · [PR 149](https://github.com/DenisSergeevitch/whales2human/pull/149) | [T03 follow-up check](theories/current/endings.md#first-check-on-existing-annotations) | [S01](#s01-dominica-dialogues) · Same release and checksum. Call start times, gaps and local whale labels on the seven development dates, with a later descriptive interval count over all 13 dates. No settings chosen on the spent dates. |
| 2026-12-20 | @pafs · [PR 149](https://github.com/DenisSergeevitch/whales2human/pull/149) | [T03 floor check, withdrawn](theories/current/endings.md#second-check-withdrawn-birth-encounter-labels-are-not-callers) | [S01](#s01-dominica-dialogues), [S05](#s05-birth-encounter) · Same releases and checksums. Call start times, gaps and local labels in all 17 S05 recordings; aggregate counts only, per the CC BY-NC-ND notice. |
| 2026-12-20 | @pafs · [PR 149](https://github.com/DenisSergeevitch/whales2human/pull/149) | [W01 rescore on S05](theories/current/endings.md#third-check-w01-on-the-birth-encounter-without-quick-same-layer-follow-ups) | [S05](#s05-birth-encounter) · Same release and checksum. W01 replay with call ends flagged when the next same-label call starts within 0.3 s; aggregate counts only. |
| 2026-12-20 | @pafs · [PR 149](https://github.com/DenisSergeevitch/whales2human/pull/149) | [T03 correction](theories/current/endings.md#second-check-withdrawn-birth-encounter-labels-are-not-callers) | [S01](#s01-dominica-dialogues), [S05](#s05-birth-encounter) · No new data. Reran the label reconstruction from [#159](https://github.com/DenisSergeevitch/whales2human/pull/159) (@GusevV1987) on both tables with [label_order.py](experiments/label_order.py). |
| 2026-12-20 | @sgordeychuk · [PR #107](https://github.com/DenisSergeevitch/whales2human/pull/107) | [T03](theories/current/moved-boundary.md) | Reuse [S01](#s01-dominica-dialogues) roles, starts and gaps on the seven development dates and [S05](#s05-birth-encounter) recordings, overlap labels, starts and gaps from the [W01 inputs](experiments/README.md#other-recordings) to rejoin neighboring rows. Aggregates and row numbers only. No new data. |
| 2026-12-20 | @weals-theater · [#52](https://github.com/DenisSergeevitch/whales2human/pull/52) | [T-52 uneven spacing](theories/failed/regularity.md) | Reuse [W02](discoveries/dive.md) inputs [S01](#s01-dominica-dialogues) and [S06](#s06-depth-and-posture) for four-gap variation, role histories, depth and pitch. Reuse [S19A](#s19a-retagged-deployment) from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) on sw106a, sw114b, sw119a, sw061b, sw078a, sw085a and sw090a. Check the focal, non-focal and focal sequence after scoring by tag, onset and four gaps within 2 ms. No scored triple came from sw114b. All three labels matched in 74 of 78 triples. |
| 2026-12-20 | @weals-theater · [#30](https://github.com/DenisSergeevitch/whales2human/pull/30) | [T01 pitch](theories/failed/recipient-pitch.md) | Reuse [S01](#s01-dominica-dialogues) and [S06](#s06-depth-and-posture) from [W02](discoveries/dive.md) for non-wearer openings, activity, pressure and 5 s recipient pitch change. Reuse [S19A](#s19a-retagged-deployment) from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) on sw061b, sw078a, sw085a and sw090a. Check the non-focal label on 42 primary openings by tag, start and first four gaps within 2 ms. This audit does not select events. |
| 2026-12-20 | @weals-theater · [#50](https://github.com/DenisSergeevitch/whales2human/pull/50) | [T-50 overlapping endings](theories/current/offset.md) | Reused [S01](#s01-dominica-dialogues) development roles, starts and summed gaps for overlap, credit screening, endpoint forecasts and local swaps. Reused [S06](#s06-depth-and-posture) pressure for pre-onset depth and speed on seven tags. No new inputs. |
| 2026-12-20 | @weals-theater · [#51](https://github.com/DenisSergeevitch/whales2human/pull/51) | [T-51](theories/failed/thirdvoice.md) | Reused [S01](#s01-dominica-dialogues) dialogue CSV on seven development dates, one deployment per date. Summed click intervals, counted recent local roles and forecast whether the next marked start fell outside a pair. No new sources or redistributed data. |
| 2026-12-20 | @weals-theater · [#53](https://github.com/DenisSergeevitch/whales2human/pull/53) | [T-53](theories/failed/resurfacing.md) | Reuse [S01](#s01-dominica-dialogues) starts, roles and intervals and [S06](#s06-depth-and-posture) v2 pressure and pitch for three-minute shallow visits. Reuse [S19A](#s19a-retagged-deployment) from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) on sw106a, sw114b, sw119b, sw061b, sw078a, sw085a and sw090b, plus sw106b, sw119a, sw078c and sw090a in the alternate selection. Require a unique non-focal match by tag, onset and four gaps within 1 ms before the coverage, depth and spacing screens. |
| 2026-12-20 | @neurogen-dev · [#207](https://github.com/DenisSergeevitch/whales2human/pull/207) | [T-207](experiments/translator/README.md) | Reuse [S01](#s01-dominica-dialogues) for role and clock counts, [S19A](#s19a-retagged-deployment) for focal marks, timing and conflicts, [S06](#s06-depth-and-posture) for prior motion ([22 hashes](experiments/translator/sensors.sha256)). Apply the [W02 release flags](experiments/dive.py) to S19A onsets. [S207R](#s207r-artifact-audit) documents the earlier S07, S58B and model inputs. |
| 2026-12-20 | @weals-theater · [#84](https://github.com/DenisSergeevitch/whales2human/pull/84) | [T-84 · Within-coda spacing](theories/failed/syntax.md) | Reused [S01](#s01-dominica-dialogues) DominicaCodas.csv (2005–2012) for training, [S02](#s02-pacific-codas) v2 for Pacific transfer, [S03](#s03-galapagos-codas) and [S05](#s05-birth-encounter) as separate checks. Intervals, source keys and dates for forecasting and duplicate checks, S02 location for sensitivity. No dialogue tags. |
| 2026-12-21 | @DenisSergeevitch · direct maintainer update | [Translation progress bar](AGENTS.md#the-translation-progress-bar) | [S11](#s11-cover) · Replaced the cover illustration with a generated pixel-art progress bar. Its starting levels restate [W01](discoveries/closing.md), [W02](discoveries/dive.md) and the published catalogues in [S01](#s01-dominica-dialogues) and [S02](#s02-pacific-codas). No new whale data. |
| 2026-12-20 | [@weals-theater](https://github.com/weals-theater) · [#83](https://github.com/DenisSergeevitch/whales2human/pull/83) | [T-83](experiments/waveforms-report.md), Q17–20 | [S07](#s07-wham-clips) · Searched 1,501 WAVs for identical samples, grouped overlaps, measured pulse shape and level, and tested returns using stereo delays. Reused the full set for the [Q17 split check](experiments/waveforms-report.md#can-a-lookup-copy-the-next-100-ms) at 500 ms, including the W04 pair. |
| 2026-12-21 | @vezmenov · [PR #424](https://github.com/DenisSergeevitch/whales2human/pull/424) | [T02 / #424](theories/failed/martinique.md) | [S424M](#s424m-martinique) · 36 ICI blocks, IPI mean checks, printed recording keys and ten short WAVs for time alignment. |
| 2026-12-20 | @weals-theater · [#92](https://github.com/DenisSergeevitch/whales2human/pull/92) | [T-92](theories/failed/context.md) | Reuse [S01](#s01-dominica-dialogues) and [S04](#s04-may-recordings) from [W03](discoveries/paired-starts.md) for openings, start times and local roles, and [S06](#s06-depth-and-posture) from [W02](discoveries/dive.md) for five-second depth changes. [S19A](#s19a-retagged-deployment) supplies role checks and the April 2016 transfer date. Exclude disputed credits identified in [#71](https://github.com/DenisSergeevitch/whales2human/pull/71). |
| 2026-12-20 | @Takexito · [#244](https://github.com/DenisSergeevitch/whales2human/pull/244) | [T-244](theories/failed/vowel-move.md) | Reuse [S19A](#s19a-retagged-deployment) Assayag et al. (`Tag`, `TsTo`, `Focal`, `Whale`, `nClicks`, `ICI*`, `guy_coda_type`, `codaNUM2018`) on same-date tag pairs to fix clocks from codas on both tags and to flag cross-view wearer duplicates. Reuse [S58B](#s58b-spectral-labels) Beguš et al. `codamd.csv` `handv`, `focal`, `Duration` (primary) and `codasp.csv` `autovbycoda` (sensitivity). Reuse [S06](#s06-depth-and-posture) Jacobs et al. v2 depth `p` and `pitch` for 119a/b, 078a/b/c, 090a/b, and newly 091a/b, 133a and 133b (`prh13`, 12.5 Hz), with SHA-256 added to `experiments/inputs.sha256`. [S01](#s01-dominica-dialogues) `DominicaCodas.csv` `Date` only, joined on `codaNUM2018`. Pairing and history columns discarded. Sensor features use only the last sample at or before each coda's last click (corrected after review; no new source). No files redistributed. |
| 2026-12-21 | @vezmenov · [PR #425](https://github.com/DenisSergeevitch/whales2human/pull/425) | [T02 / #425](theories/failed/confirmed.md) | Reuse [S01](#s01-dominica-dialogues) dialogues for seven dates and alternate tags for assignment checks, [S19A](#s19a-retagged-deployment) sw103a, [S04](#s04-may-recordings) first sheets of 27 launch files. Series, labels, onset times, click gaps and second clicks for recognition and return forecasts following [#413](https://github.com/DenisSergeevitch/whales2human/pull/413). No waveforms or redistributed records. |
| 2026-12-20 | @gulldan · [#81](https://github.com/DenisSergeevitch/whales2human/pull/81) | [T02 timing and forecast](theories/current/two-tag-order.md) | Reused [S01](#s01-dominica-dialogues) from [W03](discoveries/paired-starts.md) for two-tag timing, the [corrected lag comparison](theories/current/two-tag-order.md#correcting-the-chance-comparison), [37 derived pairs](experiments/two-tag-starts.csv), local roles and forecast errors. [S19A](#s19a-retagged-deployment) supplies a pulse-spacing check on the same recordings and one extra date for a separate forecast. [S81O](#s81o-coda-overlap-study) motivates the timing question and [S81D](#s81d-dolphin-response-time) gives a cross-species comparison only. |
| 2026-12-21 | @gulldan · [#81](https://github.com/DenisSergeevitch/whales2human/pull/81) | [T02 first mark](theories/current/two-tag-order.md#can-we-check-the-first-click-on-audio) | Join [S81A](#s81a-april-annotations) to [S01](#s01-dominica-dialogues) and [S19A](#s19a-retagged-deployment) by coda number and timing. Reuse [S2B](#s2b-click-spectra) focal spectra for 7622, 7693 and same-tag five-click comparisons, [S06](#s06-depth-and-posture) file inventory only, [S07](#s07-wham-clips) all channels for peak search and [S04](#s04-may-recordings) seven May 20 recording/sheet pairs from [#202](https://github.com/DenisSergeevitch/whales2human/pull/202) for order, first-mark projection and peak controls. |
| 2026-12-20 | @weals-theater · [#230](https://github.com/DenisSergeevitch/whales2human/pull/230) | [T02 opening span and shape](theories/failed/approach-three.md) | Reuse [S01](#s01-dominica-dialogues) from Sharma et al. for seven development views and [S19A](#s19a-retagged-deployment) from Assayag et al. for sw103a. Reuse 17 of 27 [S04](#s04-may-recordings) first sheets from Gubnitsky et al. for two May dates. Reconstruct opening gaps, recent starts, onsets by role and competing marks for 827 conditional next-role forecasts. |
| 2026-12-21 | @vezmenov · [PR #427](https://github.com/DenisSergeevitch/whales2human/pull/427) | [T-426 / #427](theories/failed/second-sensor.md) | [S19A](#s19a-retagged-deployment) for wearer status, duplicate checks and coda end times. [S06](#s06-depth-and-posture) v2 for pressure, pitch and magnetic vectors on 21 tags to reconstruct and test cycles after [#426](https://github.com/DenisSergeevitch/whales2human/pull/426). [S427J](#s427j-tag-coordinates) for the field convention and instrument literature added after review. No sensor files included. |
| 2026-12-20 | @weals-theater · [#381](https://github.com/DenisSergeevitch/whales2human/pull/381) | [T02](theories/failed/return-deadline.md) | Reuse [S01](#s01-dominica-dialogues) from Sharma et al., Project CETI and DSWP (7228c8e, seven dates) and [S19A](#s19a-retagged-deployment) from Assayag et al., DSWP (aab40e2, sw103a only). Use excerpt, role, start, click count and first two gaps to compare windows on the same immediate targets. No new recordings or redistributed inputs. |
| 2026-12-21 | @weals-theater · [#420](https://github.com/DenisSergeevitch/whales2human/pull/420) | [Return competition](theories/failed/return-competition.md) | Reuse [S01](#s01-dominica-dialogues) Sharma et al., Project CETI and DSWP 7228c8e on seven development dates and [S19A](#s19a-retagged-deployment) Assayag et al., DSWP aab40e2 on sw103a separately. Rebuild #381 from REC, local labels, starts and intervals. Sum gaps for end times. No downloads included. |
| 2026-12-21 | @weals-theater · [#512](https://github.com/DenisSergeevitch/whales2human/pull/512) | [T-512](theories/failed/repeat-emphasis.md) | Reuse Sharma et al. [S01](#s01-dominica-dialogues) dialogues and Assayag et al. [S19A](#s19a-retagged-deployment) REC, Whale, TsTo, nClicks, ICIs and Duration on the 13 single-tag streams of PR 131. Compare relative closing length, recent activity, the next role and timing. Align shared DSWP recordings by tag and four starts. Also check S19A sw103a separately. No data redistributed. |
| 2026-12-21 | @weals-theater · [#537](https://github.com/DenisSergeevitch/whales2human/pull/537) | [T-537](theories/failed/short-return.md) | Compare last-gap ratio to both local return times on the 13 single-tag streams in Sharma et al. [S01](#s01-dominica-dialogues) and Assayag et al. [S19A](#s19a-retagged-deployment) using REC, Whale, TsTo, nClicks, ICIs and Duration. Check sw103a and 17 first sheets of Gubnitsky et al. [S04](#s04-may-recordings) using focal flags and arrival times. Trace four sw061b gap discrepancies to Gero / DSWP [S81A](#s81a-april-annotations) AllCodas rows 171, 620, 804 and 1203 by codaNUM2018, REC, TsTo, counts, ICIs and adjacent IPIs. No inputs redistributed. |
| 2026-12-21 | @weals-theater · [#545](https://github.com/DenisSergeevitch/whales2human/pull/545) | [T-545](theories/failed/pause-direction.md) | Assayag et al. / DSWP [S19A](#s19a-retagged-deployment) Tag, REC, Focal, TsTo, Duration, click counts, gaps, IPIs and codaNUM2018. Gubnitsky et al. [S04](#s04-may-recordings) 27 first sheets with sw140b 19,21,26 for duplicate screening only. Use arrival times, count, focal and IPI to compare matched outside-gap orders and forecast wearer pauses. Check sw140b_Coda_27.flac ([hash](experiments/may-audio.sha256)) against sheet lines 19–21 and 73–75 for peak timing and clipping. No recordings or tables included. |
| 2026-12-20 | @Takexito · [#161](https://github.com/DenisSergeevitch/whales2human/pull/161) | [T-161](theories/failed/turn-length.md) | Reuse [S01](#s01-dominica-dialogues) dialogue roles, starts and click gaps on the seven development dates (one tag per date) and the [S05](#s05-birth-encounter) Haifa annotations from W01. Segment codas into runs per local role, count closed runs and forecast the next run length. Also credits the research loop [S12](#s12-autoresearch). No new data or external material. Review corrections in the same PR (end-time eligibility check, date-level bootstraps, geometric-mean wording) reuse the same S01/S05 subsets and cite no new literature or external material. A post hoc label audit reuses [S19A](#s19a-retagged-deployment) from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) (Tag, REC, TsTo, click intervals, Focal and IDN only) on the seven development tags and their simultaneous tags, to find codas credited to two different wearers (found on 2014-04-29 and 2015-03-31). The same audit applies the overlap rule from [#159](https://github.com/DenisSergeevitch/whales2human/pull/159) to the same S05 annotations (`Recording`, `SegmentWhale`, `TfS`, click intervals) and credits that PR for the rule. No new data. |
| 2026-12-20 | @Takexito · [#131](https://github.com/DenisSergeevitch/whales2human/pull/131) | [T-131](theories/failed/matched-reply.md) | Reuse [S01](#s01-dominica-dialogues) dialogue roles, starts and gaps on the seven development tags and six later tags. Reuse [S05](#s05-birth-encounter) Haifa segment roles, starts and gaps for a one-time transfer. Both files are hash-checked against the launch list and not bundled. After review, the same files also give post hoc coverage bounds that treat unannotated windows as unknown. No new data. |
| 2026-12-20 | @Takexito · [#131](https://github.com/DenisSergeevitch/whales2human/pull/131) | [T-131](theories/failed/matched-reply.md) credit correction | Add the missing credit for [S131S](#s131s-coda-matching-study), the literature source cited in the frozen plan for the expected direction. Citation only; no data, figures or text reused. The plan revision is unchanged. No new data. |
| 2026-12-21 | @Takexito · [#131](https://github.com/DenisSergeevitch/whales2human/pull/131) | [T-131 S05 withdrawal](theories/failed/matched-reply.md#why-s05-was-withdrawn-correction-after-the-plan) | Reuse the same hash-checked [S05](#s05-birth-encounter) Haifa CSV (`SegmentWhale`, `Recording`, `TfS`, gaps) to tabulate the labels of A and B in the 856 selected opportunities with `experiments/continuation_s05_labels.py` (post hoc) against the overlap-order rule recorded in [#159](https://github.com/DenisSergeevitch/whales2human/pull/159). S05 is withdrawn as recipient evidence for T-131 and kept only as an annotation check. No new data or external material. |
| 2026-12-20 | @weals-theater · [#217](https://github.com/DenisSergeevitch/whales2human/pull/217) | [T02 return at click two](theories/failed/return-at-two.md) and [recorder agreement](theories/failed/next-role-agreement.md) | Reuse [S01](#s01-dominica-dialogues) from Sharma et al. for seven development views and a paired annotation check. Reuse [S19A](#s19a-retagged-deployment) from Assayag et al. to check earlier labels and score sw103a separately on 12 April 2016. Only local roles, onsets and click intervals. |
| 2026-12-20 | @weals-theater · [#294](https://github.com/DenisSergeevitch/whales2human/pull/294) | [T-294](theories/failed/fixed-starts.md) | [S01](#s01-dominica-dialogues) | Reuse the [T-129 views](theories/current/role-free.md) of Sharma et al. for recording, start, role, click count and positive intervals. Reassign durations by role and bout with fixed starts. No source rows distributed. |
| 2026-12-20 | @Takexito · [#189](https://github.com/DenisSergeevitch/whales2human/pull/189) | [T-189](theories/failed/identity-reply.md) | Reuse [S19A](#s19a-retagged-deployment) `Tag`, `REC`, `Whale`, `TsTo`, `nClicks`, intervals and `guy_coda_type` on one tag for each of the seven [S01](#s01-dominica-dialogues) development dates and six later dates. Local roles, last-click times and recipient latencies are computed by us. Reuse [S05](#s05-birth-encounter) Haifa `Recording`, `SegmentWhale`, `TfS` and intervals, with our ICI-ratio 1+1+3 label calibrated on S19A labels only. [S24G](#s24g-identity-cues) and [S02](#s02-pacific-codas) (Hersh et al.) are cited for the identity-coda premise. No S02 data used. No source rows redistributed. |
| 2026-12-20 | @Takexito · [#189](https://github.com/DenisSergeevitch/whales2human/pull/189) | [T-189 wearer split](theories/failed/identity-reply.md#what-this-cannot-exclude) | Post hoc review correction. Reuse [S19A](#s19a-retagged-deployment) `Tag`, `Whale`, `nClicks` and intervals on **all** tag views, including the alternate views 106b, 114a, 119a, 078b, 078c, 090a, 091a, 100a and 133a, only to flag role-1 rows with equal length and all gaps within 2 ms across tags on a date. The method follows [latest-gap](theories/failed/latest-gap.md#checking-both-tags) ([#21](https://github.com/DenisSergeevitch/whales2human/pull/21)). No new external material. No source rows redistributed. |
| 2026-12-20 | @Takexito · [#189](https://github.com/DenisSergeevitch/whales2human/pull/189) | [T-189 exclusion rule](theories/failed/identity-reply.md#exclusions-reconciled) | Post hoc review correction. Same [S19A](#s19a-retagged-deployment) and [S05](#s05-birth-encounter) columns and rows as the T-189 row above, rerun with the plan's step-3 exclusion rule as a sensitivity and with the extra conservative screen counted separately. No new external material. No source rows redistributed. |
| 2026-12-20 | @Takexito · [#189](https://github.com/DenisSergeevitch/whales2human/pull/189) | [T-189 time precision and S05 scope](theories/failed/identity-reply.md#time-precision-and-ties) | Post hoc review correction. Same [S19A](#s19a-retagged-deployment) and [S05](#s05-birth-encounter) columns as above. End times are recomputed with `math.fsum` and rounded to 1 ns. S05 `SegmentWhale` is used only for an annotation-consistency check, not as speaker identity, following open PR [#159](https://github.com/DenisSergeevitch/whales2human/pull/159). No new external material. No source rows redistributed. |
| 2026-12-21 | @vezmenov · [PR #436](https://github.com/DenisSergeevitch/whales2human/pull/436) | [T-429 / #436](theories/failed/paired-swing.md) | [S19A](#s19a-retagged-deployment) for clocks and dual credits on five pairs from [T-244](theories/failed/vowel-move.md). [S06](#s06-depth-and-posture) v2 for eight tags’ depth, pitch and heading on the four credited pairs. Reuse the release cutoffs from [#429](https://github.com/DenisSergeevitch/whales2human/pull/429). No raw records included. |
| 2026-12-20 | @Takexito · [#403](https://github.com/DenisSergeevitch/whales2human/pull/403) | [T-403 Size and reply](theories/failed/size-reply.md) | Reuse [S19A](#s19a-retagged-deployment) on all 23 tag views (Tag, REC, TsTo, nClicks, ICI1–ICI40, IPI1–IPI40, Focal, codaNUM2018) to rebuild cues, wearer starts, histories and cross-view duplicate flags; `Name`, `Whale` and the prepared pair columns are not used. Reuse only the `Date` column of [S01](#s01-dominica-dialogues) `DominicaCodas.csv`, joined by codaNUM2018, to date each tag. New citation of [S91G](#s91g-pulse-interval-size) for the relation between pulse interval and body length; no data from it. Revised after review: `nClicks` against the 40 stored ICI columns marks incomplete gap vectors, and IPI strings are read exactly on their 1/120 ms (1/125 ms on sw115b, sw133b, sw134a) grid; `Duration` is not used. Second review: a non-reply now needs another S19A coda (any role, same Tag and REC) starting within 30 s after the 3 s horizon, and S19A wearer rows flagged as cross-view duplicates are left out of the wearer IPI. No new data or external material in either revision. No tables redistributed; aggregate counts and row numbers only. |
| 2026-12-20 | @Oyshoboy · [#483](https://github.com/DenisSergeevitch/whales2human/pull/483) | [T-483](theories/failed/stroke-range.md) | Reuse [S160W](#s160w-norway-2019-paired-tags) as in [#179](https://github.com/DenisSergeevitch/whales2human/pull/179). Align ind and datetime on four pairs using fitBool_baseline. Use depth_first, BUZZ_pres and fluken for histories, renewed starts and three-minute stroke ranges. Only derived summaries shared. |
| 2026-12-20 | @Takexito · [#297](https://github.com/DenisSergeevitch/whales2human/pull/297) | [T-297](theories/current/pair-range.md) | Reuse [S01](#s01-dominica-dialogues) dialogue rows (REC, nClicks, ICIs, Whale, TsTo) to link codas between same-day tags and fit arrival-time differences. Reuse S01 `DominicaCodas.csv` Date via [S19A](#s19a-retagged-deployment) codaNUM2018, matched on REC, TsTo and nClicks, for recording dates only. Reuse [S06](#s06-depth-and-posture) v2 depth `p` at 10 Hz for 078a, 078c, 090a, 090b, 119a and 119b, and add 091a and 091b from the same archive (checksums in `experiments/pair-range.sha256`), for vertical separation only. No source rows, audio or sensor traces distributed. The post-review single-source fixture in `--selftest` is synthetic and uses no external material. |
| 2026-12-20 | @crimeacs · [#25](https://github.com/DenisSergeevitch/whales2human/pull/25) | [W04 extension](theories/failed/fourth-click-universal.md) | [S01](#s01-dominica-dialogues)–[S03](#s03-galapagos-codas), [S05](#s05-birth-encounter) · Reuse of launch CSV intervals for ungated continuous fourth-click ranking R; three F04-overlapping 2016 S01 dates quarantined and incomplete S02 year-only 1992 date excluded. No raw data redistributed. |
| 2026-12-20 | @vsem-azamat · [#27](https://github.com/DenisSergeevitch/whales2human/pull/27) | [T-27](theories/current/role-from-voice.md) | Reuse [S01](#s01-dominica-dialogues) `DominicaCodas.csv` at the same revision and SHA-256: `Date`, `CodaType`, `Unit` and `IDN` of the 2005–2010 and 2014–2016 rows for whale-level rarefied type counts (R20, R10), plus `nClicks` and `ICI1`–`ICI9` to flag 2014–2016 codas credited to two tag wearers. No rows republished. New [S27G](#s27g-gero-thesis) and [S27K](#s27k-konrad-thesis): age class, sex and unit facts for 22 `IDN` values, fixed before scoring and cited by page and table. New [S27C](#s27c-calf-repertoires): the published contrast this test reproduces on the same whales; no data from it used. |
| 2026-12-20 | @ilyavyukhin with Codex · [#33](https://github.com/DenisSergeevitch/whales2human/pull/33) | [T02 next role](theories/failed/next-role.md) | [S01](#s01-dominica-dialogues) · Revision `7228c8e` dialogue timings, deployments and local role labels on seven development dates; frozen forecast, backward check, date deletions, rotation control and four post hoc attribution-censoring masks without relabeling (cue 2285→2286, `sw090a005_32985`, 2014-04-29, and the recording/date union), responding to [#21](https://github.com/DenisSergeevitch/whales2human/pull/21) and [#71](https://github.com/DenisSergeevitch/whales2human/pull/71). [S04](#s04-may-recordings) · Twenty-seven hash-verified launch-inventory worksheets for the fixed-coefficient May transfer, with frozen exclusion of eight blank-role worksheets plus `sw140b_Coda_27` and `sw143a_Coda_8`, and outer-whitespace-only normalization of the five header labels. [S19A](#s19a-retagged-deployment) · Only the 134 input rows in 14 recording segments with the `REC` prefix `sw103a` on 12 April 2016, using original data-row locators, `TsTo`, positive ICIs, `nClicks`, `Whale` and `Focal`; derived pair/history columns ignored. No raw input files redistributed. |
| 2026-12-20 | @ikorfale · [#34](https://github.com/DenisSergeevitch/whales2human/pull/34) | [T-34](theories/failed/rubato-following.md) | [S01](#s01-dominica-dialogues) · Coda durations, onset times and local roles from `sperm-whale-dialogues.csv` at 7228c8e on the seven development dates. Only file line numbers and aggregate results are published. No new source. |
| 2026-12-20 | @ikorfale · [#34](https://github.com/DenisSergeevitch/whales2human/pull/34) | [T-34 lane check](theories/failed/rubato-following.md#descriptive-check-on-annotation-roles-the-2023-birth-encounter) | [S05](#s05-birth-encounter) · Onset times, gaps and `SegmentWhale` overlap lanes (not caller identity) from `Haifa_annotations.csv` (SHA-256 checked), all 17 segments. Only file line numbers and aggregate results are published. No new source. |
| 2026-12-20 | @vsem-azamat · [#46](https://github.com/DenisSergeevitch/whales2human/pull/46) | [T-46](theories/failed/clan-shared-ending.md) | [S02](#s02-pacific-codas) reused at the same version and SHA-256 · `pacific_coda_data.csv`: `ICI1`–`ICI30`, `date`, `clan_name`, `grpvar`, `within_clan_correlation`, `coda_type`, `loc`, `year`, `latitude` and `longitude` to score W01 within each clan and describe field efforts. [S01](#s01-dominica-dialogues) reused at the same revision and SHA-256 · `DominicaCodas.csv`: `Clan`, `Unit`, `Date`, `nClicks` and `ICI1`–`ICI9` for EC1/EC2 counts and a descriptive W04 split. Derived [per-date counts](experiments/clan-timing-by-date.csv) hold counts only; no source rows are republished. S28M and S28V (formerly S13 and S14) are cited only through [#28](https://github.com/DenisSergeevitch/whales2human/pull/28). No new source or download. |
| 2026-12-20 | @crimeacs · [#68](https://github.com/DenisSergeevitch/whales2human/pull/68) | [F01 · Four-buoy arrival order](theories/failed/s09-arrival-order.md) | [S09](#s09-whalesonic) · 120 s 100 kHz four-buoy excerpt from `2023-12-29--17-12-53--01-55-12.hdf5` (17:20:53–17:22:53 UTC, 16 channels, 1 Hz buoy tracks and 17:27:49 sound-speed cast; CC BY 4.0) for 16-element arrival-order, withheld-buoy sensitivity and surface-echo checks. No raw audio or geodetic positions included. |
| 2026-12-20 | @siriusfreak · [#76](https://github.com/DenisSergeevitch/whales2human/pull/76) | [T01 partner strokes](theories/current/partner-fluke.md) | [S06](#s06-depth-and-posture) · Depth and whale-frame acceleration of eight tags (sw14_119a/b, sw15_078a/c, sw15_090a/b, sw15_091a/b) for stroke onsets; no sensor traces published. [S19A](#s19a-retagged-deployment) · Links, focal labels and voices as in #71. |
| 2026-12-20 | @siriusfreak · [#77](https://github.com/DenisSergeevitch/whales2human/pull/77) | [W03 voice check](discoveries/paired-starts.md#voice-check) | [S19A](#s19a-retagged-deployment) · Click IPIs of 12 W03 rows. [S01](#s01-dominica-dialogues) · Row join. [S04](#s04-may-recordings) · Audio `sw140b_Coda_27.flac` and its worksheet IPI column for a failed waveform check; no audio redistributed. |
| 2026-12-20 | @siriusfreak · [#122](https://github.com/DenisSergeevitch/whales2human/pull/122) | [Literature map](LITERATURE.md) | Uses published literature and dataset descriptions, linked to their originals, and points to the reused records [S01](#s01-dominica-dialogues), [S04](#s04-may-recordings), [S05](#s05-birth-encounter), [S06](#s06-depth-and-posture) and [S23](#s23-norway-sonar-states). No recordings were reanalysed for the map. |
| 2026-12-20 | @siriusfreak · [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) | [Reply gap](theories/current/reply-gap.md) | [S19A](#s19a-retagged-deployment) · Coda starts, durations, focal flags and IPIs for the direction split. No new data. |
| 2026-12-20 | @siriusfreak · [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) | [Reply gap, 2018 replication](theories/current/reply-gap.md) | Reuse [S04](#s04-may-recordings) launch worksheets (27 files, checksums in the inventory): `Focal`, `IPI [ms]` and click arrival times. Counts only. |
| 2026-12-20 | @ormeilu · [#147](https://github.com/DenisSergeevitch/whales2human/pull/147) | [T01](theories/current/paired-data.md) | [S06](#s06-depth-and-posture), [S01](#s01-dominica-dialogues), [S147M](#s147m-mauritius), [S147C](#s147c-logger), [S05](#s05-birth-encounter) Reviewed archive coverage, F05, the [paired test](theories/current/paired-descent.md) and the Mauritius and CETI methods for a paired-data protocol. No new recordings or outcomes. |
| 2026-12-20 | @crimeacs · [#165](https://github.com/DenisSergeevitch/whales2human/pull/165) | [T-165](theories/current/companion-addressee.md) | Reuse [S01](#s01-dominica-dialogues) (`DominicaCodas.csv`, keys 1–4930) from W04 with [S82R](#s82r-recording-identifiers) (`Results.xlsx`, `allcodas`) from [#82](https://github.com/DenisSergeevitch/whales2human/pull/82) for a blind companion-date coverage and synthetic-form power audit (no real form distances scored). Reuse published arrival-gap fixtures from [S09](#s09-whalesonic) (F01, [#68](https://github.com/DenisSergeevitch/whales2human/pull/68)) and [S06](#s06-depth-and-posture) ([#43](https://github.com/DenisSergeevitch/whales2human/pull/43)) for the separation-floor validity gate. No new raw data redistributed. |
| 2026-12-21 | @bojlahg · [#187](https://github.com/DenisSergeevitch/whales2human/pull/187) | [T-187](theories/current/third-pulse.md) | Reuse [S04](#s04-may-recordings) from [W03](discoveries/paired-starts.md). Check Focal labels and competing arrival marks on all [27 first worksheets](experiments/inputs.sha256). Measure relative pulse energy in four- through seven-click codas on [nine FLACs](experiments/third-pulse-audio.sha256) from sw140b and sw143a. The [transfer check](experiments/third-pulse-transfer.md) reuses [S62R](#s62r-remote-codas) from [#62](theories/current/paired-opening.md), all 33 worksheets and channel one of 26 WAVs for fixed and adaptive energy ratios and background mixing. The [receiver test](experiments/third-pulse-views.md) uses the [four S04 pairs of audio and labels](experiments/third-pulse-views.sha256), both channels of CETI22-027, 219 120 kHz stereo [S07](#s07-wham-clips) clips from the W04 archive (CC BY 4.0) and [S187D](#s187d-aspect-of-coda-clicks) for context. No recordings or worksheets redistributed. |
| 2026-12-20 | @Takexito · [#214](https://github.com/DenisSergeevitch/whales2human/pull/214) | [T-214](theories/failed/pace-following.md) | Reuse [S01](#s01-dominica-dialogues) `REC`, `Whale`, `TsTo`, `nClicks` and click intervals on one tag for each of the seven development dates (106a, 114b, 119b, 061b, 078a, 085a, 090b). Rows on other tags are counted and unused for events. Role-1 rows on all same-day tags (including 106b, 114a, 119a, 078b, 078c and 090a) are read only to flag codas credited to the wearer on two tags, using equal click count and gaps within 2 ms. This post hoc screen was added at review. Reuse [S05](#s05-birth-encounter) Haifa `Recording`, `SegmentWhale`, `TfS` and click intervals as a one-time transfer. Coda ends, local-role periods and forecasts are computed by us. No new sources and no source rows redistributed. |
| 2026-12-20 | @TeaOwl [#218](https://github.com/DenisSergeevitch/whales2human/pull/218) | [T-218 Fixed starts](theories/failed/fixed-roles.md) | Reuse [S19A](#s19a-retagged-deployment) sw103a and [S04](#s04-may-recordings) from [#213](https://github.com/DenisSergeevitch/whales2human/pull/213) and [S01](#s01-dominica-dialogues) development views from [#129](https://github.com/DenisSergeevitch/whales2human/pull/129). Match adjacent delay windows on anchor role and intervening count. Compare label assignments on fixed timelines at the [#138](https://github.com/DenisSergeevitch/whales2human/pull/138) delay. |
| 2026-12-20 | @Takexito · [#219](https://github.com/DenisSergeevitch/whales2human/pull/219) | [T-219](theories/failed/reverse-pace.md) | [S01](#s01-dominica-dialogues), [S19A](#s19a-retagged-deployment), [S05](#s05-birth-encounter) · Reuse S01 `REC`, `Whale`, `TsTo`, `nClicks` and click intervals on the seven development tags (106a, 114b, 119b, 061b, 078a, 085a, 090b). Rows on 106b, 114a, 119a, 078b, 078c and 090a are read only to flag cross-view duplicate wearer codas. Other tags are unused. S19A was inspected for structure only, a focal-by-role count, before the plan was frozen. It is not used in any score. S05 is named in the plan only to explain why no transfer is possible (no tag wearer). It is not read. Coda ends, periods, duplicate flags and forecasts are our own. No new sources and no source rows redistributed. |
| 2026-12-20 | @Takexito · [#219](https://github.com/DenisSergeevitch/whales2human/pull/219) | [T-219 end check](theories/failed/reverse-pace.md#previous-coda-still-running-at-τ) | [S01](#s01-dominica-dialogues) · Same S01 use as the T-219 row above. Coda ends are recomputed as start + sum of gaps to exclude cases whose previous recipient coda had not ended by τ. Source discrepancy noted, not corrected: S01 row 3514 (header = 1, sw119b001_1020, role 2) has `Duration` 1.1542763 s but six clicks whose gaps sum to 8.1042763 s (ICI5 = 6.95 s). It is the only S01 row where the two differ by more than 10 ms. No new sources and no source rows redistributed. |
| 2026-12-20 | @weals-theater · [#231](https://github.com/DenisSergeevitch/whales2human/pull/231) | [T02 phase in a completed gap](theories/failed/within-gap-phase.md) | Reuse [S01](#s01-dominica-dialogues) from Sharma et al. for seven development tags, [S19A](#s19a-retagged-deployment) from Assayag et al. only for sw103a, and 17 selected [S04](#s04-may-recordings) sheets from Gubnitsky et al. Reconstruct click times and local roles, then compare 360 decisions and 185 observed next gaps with timing controls. |
| 2026-12-20 | @weals-theater with OpenAI Codex · [#248](https://github.com/DenisSergeevitch/whales2human/pull/248) | [T-248](theories/failed/hidden-turns.md) | Reuse the Dominica portion of [T-117](theories/failed/azores-turn.md) from [S01](#s01-dominica-dialogues), [S19A](#s19a-retagged-deployment) and [S04](#s04-may-recordings). Keep times, binary labels and forecasts fixed. Bound hidden switches, compare S01 Whale numbers and check one disputed duration across annotations. |
| 2026-12-20 | @TeaOwl [#276](https://github.com/DenisSergeevitch/whales2human/pull/276) | [T-276 Later movement](theories/failed/later-motion.md) | Reuse [S01](#s01-dominica-dialogues), [S06](#s06-depth-and-posture), [S18](#s18-tag-fields) for [#18](https://github.com/DenisSergeevitch/whales2human/pull/18) transfer. Reconstruct openings and local roles, compute log SD of acceleration magnitude and previous depth and pitch from A, p, pitch and fs in [13 S06 v2 deployments](experiments/later-motion.sha256). Seven training and six later dates. Reuse [S19A](#s19a-retagged-deployment) from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) to check Focal by REC or tag, click count, onset and intervals on six later tags. Blank values excluded from the sensitivity check. |
| 2026-12-20 | @kotlyarovsa · [#12](https://github.com/DenisSergeevitch/whales2human/pull/12) | [Heard coda](theories/current/heard-coda.md) | [S01](#s01-dominica-dialogues) · Reused `sperm-whale-dialogues.csv` at the ledger revision and checksum. Onset, duration, click count and local role of wearer and other-role codas: fitting and decision on the seven development dates, one frozen score on the six later dates. The repository adds only row locators. No new source or external material. [S19A](#s19a-retagged-deployment) · Date field of the retagged table at the ledger revision and checksum, used only to label the six reused tags (sw115b, sw133a and sw134a are 2016). [S12](#s12-autoresearch) · Research loop. |
| 2026-12-20 | @levdikpavel · [PR #31](https://github.com/DenisSergeevitch/whales2human/pull/31) | [T-31](theories/failed/recipient-roll.md) | Reused [S01](#s01-dominica-dialogues) timing, local roles and marks on seven development dates, [S06](#s06-depth-and-posture) v2 depth, pitch and roll for the [eleven tags](experiments/README.md#recipient-roll), and the [PR14](#pr14-opening-match) matching method. Measured five-second roll changes, audited paired openings and compared forecasts. No source rows or traces redistributed. |
| 2026-12-20 | @watchmesink with OpenAI Codex · [#59](https://github.com/DenisSergeevitch/whales2human/pull/59) | [T-59](theories/failed/cumulative-turn.md) · [F02 timing](theories/failed/descent-command.md#timing-check) | Reuse [S19A](#s19a-retagged-deployment) from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) on sw106a, sw114b, sw119a, sw061b, sw078a, sw085a, sw090b and separately sw103a. Compare median `IPI1`–`IPI3` changes after checking timing and roles with [S01](#s01-dominica-dialogues) on development dates. [S06](#s06-depth-and-posture) movement before and after the cue, plus pressure and pitch for S01 rows 932 and 1784. [S59C](#s59c-orientation) for orientation. |
| 2026-12-20 | @watchmesink with OpenAI Codex · [#59](https://github.com/DenisSergeevitch/whales2human/pull/59) | [T-59 measurement check](experiments/turn-measurement.md) | Add sw106b, sw114a, sw119b, sw078b, sw078c and sw090a as simultaneous [S19A](#s19a-retagged-deployment) and [S01](#s01-dominica-dialogues) views. Match on gaps, compare `IPI1`–`IPI3` and check `IPI4`–`IPI5` on discrepancies. Reuse seven [S06](#s06-depth-and-posture) dates. Check [S04](#s04-may-recordings) availability and [S07](#s07-wham-clips) timing, pulses and channel delays using [S59B](#s59b-pulse-variation) and [S59D](#s59d-stereo-timing). |
| 2026-12-20 | @vsem-azamat · [PR #64](https://github.com/DenisSergeevitch/whales2human/pull/64) | [T-64](theories/current/birth-listeners.md) (plan and evidence gap, not scored) | Reuse [S05](#s05-birth-encounter) from W01 at the same SHA-256. Use `Recording` and `TfS` only to count codas and bout onsets per recording (aggregates only), plus Table S1, Fig. 6 and the methods text on distance and synchronisation. [S64D](#s64d-birth-drone-tracks) planned: metadata and file list only, no data file downloaded. [S64C](#s64c-birth-cooperation) new: code read as text to learn the file layout and timing fields; nothing copied or run. |
| 2026-12-20 | @pereponkin · [#73](https://github.com/DenisSergeevitch/whales2human/pull/73) | [T-73](theories/failed/opening-instability.md) | Reused [S01](#s01-dominica-dialogues) dialogues only. Local roles, onsets and click intervals on seven development dates for opening changes, prior activity, ambiguous matches and overlap. No new source or redistributed data. |
| 2026-12-20 | @SeiOkami · [PR #103](https://github.com/DenisSergeevitch/whales2human/pull/103) | [T-103](theories/failed/turn-reversal.md) | Reused [S06](#s06-depth-and-posture) from [W02](discoveries/dive.md) plus sw16_103a for signed heading changes, depth, roll and pitch. Reused [S19A](#s19a-retagged-deployment) as in [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) and [#96](https://github.com/DenisSergeevitch/whales2human/pull/96) for three-click prefixes, competing arrivals, roles, activity and pulse spacing. |
| 2026-12-20 | @pereponkin · [#105](https://github.com/DenisSergeevitch/whales2human/pull/105) | [T-105](theories/current/entry-phase.md) | Reuse [S01](#s01-dominica-dialogues) starts, gaps and local roles for entry densities. Transfer to [S19A](#s19a-retagged-deployment) sw103a only, [S04](#s04-may-recordings) sw140b and sw143a, and [S05](#s05-birth-encounter) segment labels. No source tables bundled. |
| 2026-12-20 | @crimeacs · [#113](https://github.com/DenisSergeevitch/whales2human/pull/113) | [T-113 · Headbutt rapid impulses](theories/failed/gudbk.md) | [S117A](#s117a-azores-audit) · Visual and acoustic audit tables (Cases 1–3, including `ezund` v2, `98b46` v2 and `89vcp` v1) plus remote causal bandpass rapid-impulse screen of Case 1 MP4 soundtrack (`fvwcd` v1). No raw media or source tables redistributed. |
| 2026-12-20 | @SeiOkami · [#130](https://github.com/DenisSergeevitch/whales2human/pull/130) | [T-130](theories/failed/sparring.md) | [S130](#s130-mauritius-sparring) · Digitize the two named tracks in Figures 5b and 3b, verify against Tables II and III, compare peak level changes with subsequent counts. Recheck the scene 3 boundary with the [four reviewed times](https://github.com/DenisSergeevitch/whales2human/pull/130#pullrequestreview-6431604142). Same pair as [#137](https://github.com/DenisSergeevitch/whales2human/pull/137) and [#195](https://github.com/DenisSergeevitch/whales2human/pull/195). |
| 2026-12-20 | @SeiOkami · [#150](https://github.com/DenisSergeevitch/whales2human/pull/150) | [T-150](theories/current/peak-position.md) | Join [S101B](#s101b-buzz-tables) half-second rates to audited buzzes, use [S101T](#s101t-paired-tag-times) for experimental windows, check [S101C](#s101c-clock-comparison) recording origins against [S148M](#s148m-norwegian-minute-records) and score peak position. Reuse the 2017 deployments from [#101](https://github.com/DenisSergeevitch/whales2human/pull/101). |
| 2026-12-20 | @alex-karo · [#153](https://github.com/DenisSergeevitch/whales2human/pull/153) | [T-153](theories/failed/buzz-pause.md) | Reuse [S101B](#s101b-buzz-tables), [S95T](#s95t-norway-deployment-clocks) and [S101T](#s101t-paired-tag-times) from [#101](https://github.com/DenisSergeevitch/whales2human/pull/101). Align seven tags, compare changes in peak click rate with recorded pauses and check timing shifts. |
| 2026-12-21 | @alex-karo · [#153](https://github.com/DenisSergeevitch/whales2human/pull/153) | [T-153 correction](theories/failed/buzz-pause.md#why-the-verdict-changed) | Follow @Waland2 in [#148](https://github.com/DenisSergeevitch/whales2human/pull/148). Use [S148M](#s148m-norwegian-minute-records) Tag_ID, Start_UTC, sfromtot and nBUZZ to check all seven origins against [S101B](#s101b-buzz-tables) with the [T-119 audit](experiments/buzz_clock_check.py). Replace [S95T](#s95t-norway-deployment-clocks) and [S101T](#s101t-paired-tag-times) attachment labels for timing. Retain the 2017 intervals from [#127](https://github.com/DenisSergeevitch/whales2human/pull/127). Repeat selection and all comparisons. |
| 2026-12-20 | @ildarshidullin-png · [#182](https://github.com/DenisSergeevitch/whales2human/pull/182) | [T-182](theories/failed/acoustic-id.md) | Reuse [S19A](#s19a-retagged-deployment) from [#19](https://github.com/DenisSergeevitch/whales2human/pull/19) across all tags for focal credits, duplicate screening, gaps and IPI1–3. Reuse [S58B](#s58b-spectral-labels) from [#58](https://github.com/DenisSergeevitch/whales2human/pull/58) for name and duration. Add [S182C](#s182c-click-spectra) for spectral shape and count checks. Fit by date and test caller rejection, following [#166](https://github.com/DenisSergeevitch/whales2human/pull/166). |
| 2026-12-20 | @TeaOwl [#190](https://github.com/DenisSergeevitch/whales2human/pull/190) | [T-190 early renewal](theories/current/renew.md) | Reuse [S101B](#s101b-buzz-tables) and [S101T](#s101t-paired-tag-times) from [#121](https://github.com/DenisSergeevitch/whales2human/pull/121) with [S148M](#s148m-norwegian-minute-records) offsets from #148. Screen first ten seconds, align marks, forecast across dates. |
| 2026-12-20 | @weals-theater · [#283](https://github.com/DenisSergeevitch/whales2human/pull/283) | T03 · [One pulse during overlap](theories/failed/overlap-pulse.md) | Reuse [S04](#s04-may-recordings), Gubnitsky et al. Check 27 sheet hashes and search six mono clips for the first continuation on [#242](https://github.com/DenisSergeevitch/whales2human/pull/242) rows. Compare two template pairs with the [#7](https://github.com/DenisSergeevitch/whales2human/pull/7) filtering and [audio pins](experiments/may-audio.sha256). |
| 2026-12-20 | @weals-theater · [#303](https://github.com/DenisSergeevitch/whales2human/pull/303) | T02 · [Two receivers and one intervening click](theories/failed/phase-witness.md) | Reuse of [S01](#s01-dominica-dialogues) by Sharma et al., DSWP and CETI for onsets, local roles and intervals on sw119a/b, sw078a/c and sw090a/b. Use [#217](https://github.com/DenisSergeevitch/whales2human/pull/217) clocks and [#295 by @antonakulov](https://github.com/antonakulov/whales2human/blob/18f31854079c0849fc704de42e6926232c8d04a3/theories/current/ntp-rangefinder-controls.md) for three reported drift magnitudes in sensitivity checks only. |
| 2026-12-20 | @weals-theater with OpenAI Codex · [#309](https://github.com/DenisSergeevitch/whales2human/pull/309) | [T-309](theories/failed/turn-sign.md) | Reuse [T-49](theories/current/convergence.md) pairs. [S01](#s01-dominica-dialogues) from Sharma et al. supplies onsets, roles and four opening intervals. [S06](#s06-depth-and-posture) from Jacobs et al. supplies 10 Hz heading in radians, pitch and pressure coverage. [S19A](#s19a-retagged-deployment) from Assayag et al. checks the roles on both recorders. No raw files distributed. |
| 2026-12-20 | @kotinder · [#314](https://github.com/DenisSergeevitch/whales2human/pull/314) | [T-314](theories/failed/sequence-heldout.md) | Reuse [S19A](#s19a-retagged-deployment) and its public notebook at commit aab40e2 for the sequence-vector definitions and split check. Build 411 non-overlapping focal-to-nonfocal pairs; fit date-held-out ridge models and a future-sequence placebo. No source table or source code redistributed. |
| 2026-12-20 | @Waland2 · [#320](https://github.com/DenisSergeevitch/whales2human/pull/320) | [T-320](theories/failed/age-distance.md) | Reuse [T-237](theories/failed/newborn-contact.md) inputs and clock estimates. [S05](#s05-birth-encounter) field ages and five-click spans on 282, 283 and 292 against [S237M](#s237m-newborn-contacts) individual distances (4E) and sample times (S8D). |
| 2026-12-20 | @Takexito · [#286](https://github.com/DenisSergeevitch/whales2human/pull/286) | [T-286](theories/failed/sudden-move.md) | Reuse [S01](#s01-dominica-dialogues) dialogue roles, `REC`, `TsTo` and click intervals, plus the `DominicaCodas.csv` `Date` column; [S19A](#s19a-retagged-deployment) `Tag` and `codaNUM2018` only, to join tags to dates; [S06](#s06-depth-and-posture) v2 `A`, `p` and `pitch` for 13 tags, interpreted with [S18](#s18-tag-fields). Derived jerk summaries only; no sensor values or source rows redistributed. No new external material. |
| 2026-12-20 | @TeaOwl [#322](https://github.com/DenisSergeevitch/whales2human/pull/322) | [T-322 Contact clock](theories/failed/contact-clock.md) | [S05](#s05-birth-encounter), [S237M](#s237m-newborn-contacts). Reuse [#237](https://github.com/DenisSergeevitch/whales2human/pull/237) Haifa first four gaps, starts, approximate file origins and Figure S8D visibility and counts. Sweep continuous clock offsets. |
| 2026-12-20 | @Takexito · [#325](https://github.com/DenisSergeevitch/whales2human/pull/325) | [T-325](theories/failed/paired-stay.md) | Reuse [S01](#s01-dominica-dialogues) dialogue roles, `TsTo`, click counts and gaps, with the `DominicaCodas.csv` `Date` column for tag dates. Reuse [S19A](#s19a-retagged-deployment) `Tag` and `codaNUM2018` only for the date join. Reuse [S06](#s06-depth-and-posture) v2 10 Hz pressure for 106a, 106b, 119a, 119b, 078a, 078b, 078c, 090a, 090b, 091a, 091b, 100a and 100b. [S18](#s18-tag-fields) is used to interpret `fs`. Derived: cross-tag clock offsets from coda links, trailing-median depth, descent flags, 20-min stay-down outcomes and 12 recipient cases. Checksums added for 091a, 091b, 100a, 100b and the S19A table. Same recordings, no new observations, no data redistributed. |
| 2026-12-20 | @Takexito · [#325](https://github.com/DenisSergeevitch/whales2human/pull/325) | [T-325](theories/failed/paired-stay.md) review revision | Same inputs and checksums as the row above ([S01](#s01-dominica-dialogues), [S06](#s06-depth-and-posture), [S19A](#s19a-retagged-deployment), [S18](#s18-tag-fields)). The caller eligibility checks now read only clicks 1–5 of each S01 row. The duplicate block now also rejects any flagged S01 cue row. No new data or external material. |
| 2026-12-20 | @ildarshidullin-png · [#327](https://github.com/DenisSergeevitch/whales2human/pull/327) | [T-327](theories/failed/rhythm-peak-change.md) | Reuse [S19A](#s19a-retagged-deployment) for times and focal credits, [S58B](#s58b-spectral-labels) for wearer names and duration, [S182C](#s182c-click-spectra) for first and last click peaks after [#215](https://github.com/DenisSergeevitch/whales2human/pull/215), [S06](#s06-depth-and-posture) v2 for prior depth and pitch after [#132](https://github.com/DenisSergeevitch/whales2human/pull/132). Seven development dates only. Test third-click contrast and competing pulse marks. |
| 2026-12-20 | @ildarshidullin-png · [#328](https://github.com/DenisSergeevitch/whales2human/pull/328) | [T-328](theories/failed/overlap-gap-repair.md) | Reuse [S19A](#s19a-retagged-deployment) after [#213](https://github.com/DenisSergeevitch/whales2human/pull/213) for series, gaps and focal status, and [S04](#s04-may-recordings) first sheets from the 27 launch clips plus sw140b 19, 21 and 26 for reciprocal and competing roles after [#202](https://github.com/DenisSergeevitch/whales2human/pull/202). Compare near overlaps with the same and adjacent positions on the next coda. Check release flags and disputed sheets separately. |
| 2026-12-20 | @Waland2 [#329](https://github.com/DenisSergeevitch/whales2human/pull/329) | [T-329](theories/failed/dialect-turn.md) | Reuse [S01](#s01-dominica-dialogues) keys 1–4930 and [S02](#s02-pacific-codas) before 2014 for gap-order frequencies. Check on [S28V](#s28v-caribbean-codas) 2019–20 and [S03](#s03-galapagos-codas) 2023. Use S01 dialogues and [S19A](#s19a-retagged-deployment) for starts, attribution, competing marks, pulse checks and the extra date. Derive turns and motion histories from [S06](#s06-depth-and-posture). |
| 2026-12-20 | @TeaOwl [#330](https://github.com/DenisSergeevitch/whales2human/pull/330) | [T-330 Disjoint endings](theories/failed/end-decoys.md) | Reuse [S101B](#s101b-buzz-tables), [S95T](#s95t-norway-deployment-clocks), [S101T](#s101t-paired-tag-times), [S148M](#s148m-norwegian-minute-records) from [#246](https://github.com/DenisSergeevitch/whales2human/pull/246). Same seven tags, btab starts and durations, published clock corrections and joint windows. Rebuild comparisons after shifts. No new S148M decoding. |
| 2026-12-20 | @Waland2 [#337](https://github.com/DenisSergeevitch/whales2human/pull/337) | [T-337](theories/failed/stage-lull.md) | Reuse DSWP and Project CETI [S01](#s01-dominica-dialogues) non-wearer openings and prior activity, [S19A](#s19a-retagged-deployment) roles, names, pulse spacing and cross-tag checks. Derive two-second movement changes from seven [S06](#s06-depth-and-posture) tags with [S18](#s18-tag-fields) conventions. Assign life stages from [S-T18](#s-t18-tag-wearers). No new encounters. |
| 2026-12-20 | @Waland2 · [#338](https://github.com/DenisSergeevitch/whales2human/pull/338) | [T-338](theories/current/within-rhythm.md) | Reuse [S01](#s01-dominica-dialogues) historical fives, catalogue labels and development dialogues, [S02](#s02-pacific-codas) v2 gaps, dates and clans for regional context, [S19A](#s19a-retagged-deployment) starts, gaps, focal flags, coda keys and IPIs including sw103a, [S06](#s06-depth-and-posture) v2 pressure and pitch, [S04](#s04-may-recordings) 30 first sheets including T-202 alternative views and seven FLACs for timings, roles and pulse checks. [S82R](#s82r-recording-identifiers) Gero et al. (2016) for context only. [Exact files and transformations](experiments/README.md#within-a-caribbean-rhythm). [S03](#s03-galapagos-codas) and [S28V](experiments/within-rhythm-plan.md#planning-inputs-outside-the-scores) for column checks only. |
| 2026-12-20 | @ildarshidullin-png · [#341](https://github.com/DenisSergeevitch/whales2human/pull/341) | [T-341](theories/current/paired-turn-cue.md) | Reuse [S01](#s01-dominica-dialogues) timing and roles from [#14](https://github.com/DenisSergeevitch/whales2human/pull/14), [S19A](#s19a-retagged-deployment) focal flags and [S06](#s06-depth-and-posture) v2 heading, pitch and depth. Match three-click openings on six tags, check a shorter second gap and compare signed turns after steady headings. No new encounters. |
| 2026-12-20 | @lemonleks [#343](https://github.com/DenisSergeevitch/whales2human/pull/343) | [T-343 Identified listener](theories/failed/identified-floor.md) | Reuse [S19A](#s19a-retagged-deployment) for development and [S19A](#s19a-retagged-deployment) and [S04](#s04-may-recordings) for confirmation. Use focal labels and click times to test both calling directions. Use [S01](#s01-dominica-dialogues) only to rerun [T-255](https://github.com/DenisSergeevitch/whales2human/pull/255). No new data or external material. |
| 2026-12-20 | @antonakulov, [#345](https://github.com/DenisSergeevitch/whales2human/pull/345) | [T-345](theories/current/ship-noise-vowel-audit.md) | Reuse [S82R](#s82r-recording-identifiers) (`Results.xlsx` and `codasp_w_urn.csv` from the same pinned commit `3c0fe9dc...`) for `URN`, `AIS_Data`, `TagOnTime`, `TsTo`, `ICI`, and vowel labels, [S58B](#s58b-spectral-labels) (`codamd.csv`) for exact `1,375/1,375` `codanum`/`handv`/`codatype`/`Duration` parity verification, and [S06](#s06-depth-and-posture) v2 (23 matched `.mat` files, reading per-file `fs` including `12.5 Hz`) for depth and vertical velocity. No third-party data redistributed. |
| 2026-12-20 | @astandrik · [#346](https://github.com/DenisSergeevitch/whales2human/pull/346) | [T-346](theories/failed/forecast-limits.md) | Reuse [#88](theories/failed/third-click.md) [S01](#s01-dominica-dialogues) triples and [S04](#s04-may-recordings), [S19A](#s19a-retagged-deployment) transfer. Audit [S05](#s05-birth-encounter) timing labels. Compare the two [assignment rules](#s346m-forecast-limits). Reuse [#2](theories/current/one-minute-departure.md) [S06](#s06-depth-and-posture) traces for rotation controls with #1, #18 and #37. |
| 2026-12-20 | @weals-theater with OpenAI Codex · [#349](https://github.com/DenisSergeevitch/whales2human/pull/349) | [T02 pace stability](theories/failed/pace-stability.md) | Reuse [S01](#s01-dominica-dialogues) Sharma et al., CETI and DSWP, seven development dates. Screen closing times with [dive flags](experiments/dive.py) and refit [#242](theories/failed/next-click-mark.md) by excerpt. Parent readers also check [S04](#s04-may-recordings) and [S19A](#s19a-retagged-deployment), neither scored. |
| 2026-12-20 | @ildarshidullin-png · [#355](https://github.com/DenisSergeevitch/whales2human/pull/355) | [T-355](theories/current/dialogue-return.md) | Reuse [S19A](#s19a-retagged-deployment) from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) and [S05](#s05-birth-encounter) from [W01](discoveries/closing.md). Reconstruct opening spans, second-click fractions, order and local roles from starts and gaps. Compare two previous spans, the recipient’s history and rotations on one tag per date. Other tags screen credit. The birth replay uses overlap labels only, following the [T-88 correction](theories/failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test). |
| 2026-12-20 | @ildarshidullin-png · [#357](https://github.com/DenisSergeevitch/whales2human/pull/357) | [T-357](theories/current/clarification-repeat.md) | Reuse [S19A](#s19a-retagged-deployment) from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) and [S05](#s05-birth-encounter) from [W01](discoveries/closing.md). Count three- and five-turn sequences from local labels, starts and click intervals. Compare normalized gap profiles, duration and minimum gap, screen disputed credit and inspect role order under fixed pause limits. One view per date. The separate birth tests annotation order only, following the [T-88 correction](theories/failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test). |
| 2026-12-20 | @Takexito · [#362](https://github.com/DenisSergeevitch/whales2human/pull/362) | [T-362 Deep rise](theories/current/deep-rise.md) | Reuse [S01](#s01-dominica-dialogues) dialogue roles, onsets and click gaps (last-click times, wearer and non-wearer roles, cross-tag duplicate flags) and `DominicaCodas.csv` dates (the file at the pinned revision `7228c8e…` in [S01](#s01-dominica-dialogues), SHA-256 `53dd44fb…6b45`; post hoc cross-check against the S19A `Date` column after review). Reuse [S06](#s06-depth-and-posture) v2 10 Hz pressure on 13 tags for trailing depth, vertical speed and 60 s rise outcomes. Reuse [S19A](#s19a-retagged-deployment) only to join tags to S01 dates by `codaNUM2018`. Post hoc, after review: S01 first- and last-click times of each unflagged row are also used to read the wearer's S06 depth state at the coda itself. [S07](#s07-wham-clips) is named as a possible future input and was not used. No source data redistributed. |
| 2026-12-20 | @Takexito · [#362](https://github.com/DenisSergeevitch/whales2human/pull/362), replay by @vezmenov | [T-362 post hoc extension](theories/current/deep-rise.md#post-hoc-extension-three-tags-added-after-review) | Reuse [S06](#s06-depth-and-posture) v2 10 Hz pressure for `sw15_061bprh10.mat`, `sw15_085aprh10.mat` and `sw14_114bprh10.mat`, hash-checked against [`inputs.sha256`](experiments/inputs.sha256). These files are already part of the [W02 inputs](experiments/README.md#dive-forecasts). Reuse W02 release flags and the [S01](#s01-dominica-dialogues) and [S19A](#s19a-retagged-deployment) rows of these tags as above. @vezmenov's independent replay on #362 pointed to the omission and was recomputed here, not copied. No new source and no data redistributed. |
| 2026-12-20 | @Takexito · [#362](https://github.com/DenisSergeevitch/whales2human/pull/362), recount by @siriusfreak | [T-362 second post hoc extension](theories/current/deep-rise.md#second-post-hoc-extension-097a-114a-and-115b) | Reuse [S06](#s06-depth-and-posture) v2 10 Hz pressure for `sw15_097aprh10.mat` and `sw16_115bprh10.mat` (hashes as in [recipient-pace.sha256](experiments/recipient-pace.sha256), [PR #6](https://github.com/DenisSergeevitch/whales2human/pull/6) inputs) and `sw14_114aprh10.mat` (new pin in [inputs.sha256](experiments/inputs.sha256)), downloaded from the same v2 Mendeley record. Reuse the [S01](#s01-dominica-dialogues) and [S19A](#s19a-retagged-deployment) rows of these tags as above. Also reread the S01/S06 inputs for the coverage-end sensitivity. @siriusfreak's independent recount on #362 pointed to the omission and the coverage wording; the numbers were recomputed here, not copied. No new source and no data redistributed. |
| 2026-12-20 | @gusnalame · [#364](https://github.com/DenisSergeevitch/whales2human/pull/364) | [T02 opening contour](theories/failed/opening-contour.md) | Reuse [S01](#s01-dominica-dialogues) seven development days and [S19A](#s19a-retagged-deployment) sw103a as in [#152](https://github.com/DenisSergeevitch/whales2human/pull/152). Recompute signed opening contours from tagged annotations, fit date-held-out forecasts and run new selection and sign controls. No raw source or new encounters. |
| 2026-12-20 | @Takexito · [#369](https://github.com/DenisSergeevitch/whales2human/pull/369) | [T-369](theories/failed/rare-turn.md) | [S01](#s01-dominica-dialogues) · `sperm-whale-dialogues.csv` roles, click counts and tag-clock times. `DominicaCodas.csv` `Date` for each tag. [S19A](#s19a-retagged-deployment) · `REC`, `TsTo` and `codaNUM2018` to join dialogue rows to dates; in a labelled post hoc sensitivity only, its `Date` column dates 133a. [S06](#s06-depth-and-posture) · v2 `prh` heading, pitch and pressure for all 22 annotated tags (15 at first; after review also 061b, 085a, 097a, 114a, 114b, 115b and 134a). Checksums are in the existing manifests. The 114a checksum is reused from its [S2D](#s2d-dive-eligibility) record and pinned in `experiments/rare-turn.sha256`. We derived 20 s turning, depth, speed and pitch summaries. No source rows or sensor traces are redistributed. The rarity, collision, sensor-file and 133a-date corrections follow the independent recount by @siriusfreak in the #369 review. No new external source and no cited literature. |
| 2026-12-21 | @TeaOwl [#377](https://github.com/DenisSergeevitch/whales2human/pull/377) | [T-377 Rate direction](theories/failed/rate-direction.md) | [S101B](#s101b-buzz-tables), [S101C](#s101c-clock-comparison), [S95T](#s95t-norway-deployment-clocks), [S101T](#s101t-paired-tag-times). Reuse [#119](https://github.com/DenisSergeevitch/whales2human/pull/119) eligibility, motion and timing on seven 2005 and 2017 tags. Add btab head_var and ltab full half-second rates, times, durations and filter flags. Table 2 definitions. Published clock offsets only. |
| 2026-12-21 | @TeaOwl [#379](https://github.com/DenisSergeevitch/whales2human/pull/379) | [T-379 Vertical speed](theories/failed/buzz-bend.md) | [S101B](#s101b-buzz-tables), [S101C](#s101c-clock-comparison), [S95T](#s95t-norway-deployment-clocks), [S101T](#s101t-paired-tag-times). Reuse [#236](https://github.com/DenisSergeevitch/whales2human/pull/236) clocks, bounds and seven tags. Align S101B btab intervals with ltab half-second depths and click rates around other-tag starts. Use Table 2 definitions. |
| 2026-12-20 | @Takexito · [#386](https://github.com/DenisSergeevitch/whales2human/pull/386) | [T-386](theories/failed/voice-reply.md) | Reuse [S19A](#s19a-retagged-deployment) Assayag, Gero, Paradise and Diamant (DSWP recordings), same pinned table and checksum: `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `IPI1`–`IPI40`, `Focal` and `codaNUM2018` for all 23 tag views. Per-coda median IPIs, wearer-start outcomes and timing features were derived. `Name`, `Whale` and the prepared pair or history columns were not used. Reuse [S01](#s01-dominica-dialogues) Sharma et al. `DominicaCodas.csv` `Date` only, joined by `codaNUM2018`, to date each tag. No new external source. No source rows redistributed. |
| 2026-12-20 | @Takexito · [#386](https://github.com/DenisSergeevitch/whales2human/pull/386) (review revision) | [T-386](theories/failed/voice-reply.md) | Same pinned [S19A](#s19a-retagged-deployment) table and [S01](#s01-dominica-dialogues) `Date` join as the row above. Added uses: `nClicks` against the stored `ICI1`–`ICI40` count marks incomplete rows (row 396, sw061b, 54 clicks, 40 gap columns, as already recorded by [T-58](experiments/spectral-entry-plan.md)); the S19A `Whale` column is read **only** for a post hoc diagnostic (label agreement of cue and answered coda), never to build or score a case. Review findings by @siriusfreak (independent recount) and the Codex automated review on #386 are credited on the [result page](theories/failed/voice-reply.md#revisions-after-review); they are reviews, not data sources. No new external source. No source rows redistributed. |
| 2026-12-20 | @Takexito · [#386](https://github.com/DenisSergeevitch/whales2human/pull/386) (second review revision) | [T-386](theories/failed/voice-reply.md) | Same pinned [S19A](#s19a-retagged-deployment) table and [S01](#s01-dominica-dialogues) `Date` join as the rows above. Added use: the stored `IPI1`–`IPI40` decimal strings are read as exact fractions for the band test and for a per-tag tick-grid search (integer ticks/ms, 1–200). Review by @vezmenov in [#388](https://github.com/DenisSergeevitch/whales2human/pull/388) (independent recount, grid test and exact-arithmetic band edges) is credited on the [result page](theories/failed/voice-reply.md#band-edges-decide-failed-versus-evidence-gap) and in [LOG](LOG.md). It is a review, not a data source. No new external source or literature. No source rows redistributed. |
| 2026-12-20 | @Takexito · [#386](https://github.com/DenisSergeevitch/whales2human/pull/386) (third review revision) | [T-386](theories/failed/voice-reply.md) | Same pinned [S19A](#s19a-retagged-deployment) table and [S01](#s01-dominica-dialogues) `Date` join as the rows above. Changed use: a stored `ICI1`–`ICI40` value of exactly 0 within the first `nClicks` − 1 gaps is read as missing (14 rows, row 396 included), so that coda's end is unknown (post hoc, contributor self-review after the sibling result #403). No new external source or literature. No source rows redistributed. |
| 2026-12-20 | @Takexito · [#386](https://github.com/DenisSergeevitch/whales2human/pull/386) (fourth review revision) | [T-386](theories/failed/voice-reply.md) | Same pinned [S19A](#s19a-retagged-deployment) table and [S01](#s01-dominica-dialogues) `Date` join as the rows above. Changed use: a non-reply (y = 0) now needs another annotated S19A coda (any `Focal` value) on the same `Tag` and `REC` whose `TsTo` lies within 30 s after the 3 s horizon; otherwise the outcome is unknown (post hoc, contributor self-review after the sibling result #403). One development outcome changes (row 1176). No new external source or literature. No source rows redistributed. |
| 2026-12-21 | @TeaOwl [#390](https://github.com/DenisSergeevitch/whales2human/pull/390) | [T-390 Timely assignments](theories/failed/timely.md) | [S19A](#s19a-retagged-deployment). Reuse [#384](https://github.com/DenisSergeevitch/whales2human/pull/384) development views and reader. Use Tag, REC, Focal, Whale, TsTo, nClicks and ICI fields to reconstruct deadlines, swap constraints and third-gap errors. No new external material. |
| 2026-12-21 | @9yocat-rgb [#391](https://github.com/DenisSergeevitch/whales2human/pull/391) | [T-391 Delayed movement](theories/failed/delayed-motion.md) | [S391P](#s391p-delayed-movement-comparison) timing profile. Reuse [T-37](theories/current/entry-motion.md) and [T-132](theories/failed/pitch-delay.md) sources. Align [S01](#s01-dominica-dialogues) roles, starts and click gaps and [S19A](#s19a-retagged-deployment) focal flags, gaps and pulse intervals with [S06](#s06-depth-and-posture) v2 acceleration, depth and pitch. Use [S18](#s18-tag-fields) for fields. Recount four windows and forecast spikes on separate dates. |
| 2026-12-21 | @9yocat-rgb with OpenAI Codex · [#392](https://github.com/DenisSergeevitch/whales2human/pull/392) | [T-392](theories/current/extra-click.md) | Reuse [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) and [recipient pace](experiments/recipient_pace.py) inputs. Reconstruct [S01](#s01-dominica-dialogues) pairing and check ornament flags against prior counts on all views. Use roles, onsets and gaps for a return forecast. Add prior [S06](#s06-depth-and-posture) pressure, pitch and acceleration on 14 tags per [S18](#s18-tag-fields). Check [S19A](#s19a-retagged-deployment) labels and intervals, inspect pulse spacing on ambiguous calls and replay 103a. No originals redistributed. |
| 2026-12-21 | @TeaOwl [#393](https://github.com/DenisSergeevitch/whales2human/pull/393) | [T-393 Rhythm at re-entry](theories/failed/bridge.md) | [S19A](#s19a-retagged-deployment). Reuse [#384](https://github.com/DenisSergeevitch/whales2human/pull/384) development views and reader. Tag, REC, Whale, Focal, TsTo, nClicks, ICI fields and IPI1–3 for alternating starts, shape forecasts and pulse checks. No new external material. |
| 2026-12-20 | @weals-theater · [#394](https://github.com/DenisSergeevitch/whales2human/pull/394) | [T02](theories/failed/overdue-return.md) | Reuse starts, opening intervals and local roles from [S01](#s01-dominica-dialogues) (Sharma et al., CETI and DSWP, 7228c8e), [S19A](#s19a-retagged-deployment) (Assayag et al., DSWP, aab40e2, sw103a) and [S04](#s04-may-recordings) (Gubnitsky et al., 27-sheet inventory) to compare projected returns with a revision on the same next starts as #230. No new recordings. |
| 2026-12-21 | @gulldan · [#395](https://github.com/DenisSergeevitch/whales2human/pull/395) | [T-395 Roles and arrival difference](theories/current/role-arrival.md) | Reused [S01](#s01-dominica-dialogues) as in [#81](https://github.com/DenisSergeevitch/whales2human/pull/81): `REC`, `TsTo`, the click gaps and the `Whale` role of the 319 calls found on two tags on five dates. Compared role contrast with the difference in arrival time between tags. Published counts per recording and source row numbers only. No new source and no source rows. |
| 2026-12-20 | @yes-i-like-pina-coladas · [#398](https://github.com/DenisSergeevitch/whales2human/pull/398) | [T02 · Starts before click two](theories/current/first-beat.md) | Reuse [S19A](#s19a-retagged-deployment) for marked starts, local roles, pulse intervals and cross-tag timing, [S182C](#s182c-click-spectra) for first-pulse spectra, [S04](#s04-may-recordings) for nine May worksheet and audio pairs and [S07](#s07-wham-clips) for three stereo overlap checks on six excerpts. [Versions and transformations](experiments/first-beat-replay.md#inputs). No source files included. |
| 2026-12-21 | @TeaOwl [#399](https://github.com/DenisSergeevitch/whales2human/pull/399) | [T-399 Return shape](theories/failed/return-shape.md) | [S19A](#s19a-retagged-deployment), [S04](#s04-may-recordings). Reuse [#387](https://github.com/DenisSergeevitch/whales2human/pull/387) reader, S19A development prefixes and sw103a roles, starts and gaps, S04 first-sheet focal labels and click times on 140a/b and 143a. Score consecutive triples and bound shape savings. |
| 2026-12-21 | @lemonleks · [#404](https://github.com/DenisSergeevitch/whales2human/pull/404) | [T-404 Missing wearer quick replies](theories/failed/reply-gap-marks.md) | Reuse [S04](#s04-may-recordings) first worksheets and the 19 FLAC files with focal labels (sw140a 2, 3, 15, 16; sw140b 11–14, 25, 27; sw143a 1–9), checked against [may-audio.sha256](experiments/may-audio.sha256). Use band-passed amplitude peaks and annotated click times to find unmarked wearer codas. The post hoc `--injection` mixes copies of annotated wearer-coda audio from the same recording into the band-passed signal, in memory only. T-124's code from [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) at `8cfb5a9`, fetched and not copied. |
| 2026-12-20 | @weals-theater · [#405](https://github.com/DenisSergeevitch/whales2human/pull/405) | [T02](theories/current/warning-expiry.md) | Reuse [S19A](#s19a-retagged-deployment) by Assayag et al., DSWP, aab40e2. Rebuild the [#398](https://github.com/DenisSergeevitch/whales2human/pull/398) warning from starts, focal and role labels and intervals, then split by expiry. After [review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/405#pullrequestreview-6433133175), use the same table for wearer triples and check annotated coda types of endpoint disagreements. Inherit [W02 release flags](experiments/dive.py#L37-L40) from [S06](#s06-depth-and-posture), Jacobs et al. v2. No sensor files or spectra read. |
| 2026-12-21 | @9yocat-rgb · [#408](https://github.com/DenisSergeevitch/whales2human/pull/408) | [T-408 Pitch timing](theories/failed/pitch-phase.md) | Reuse [S19A](#s19a-retagged-deployment) at aab40e2 and [S06](#s06-depth-and-posture) v2 from [T-132](theories/failed/pitch-delay.md) and [T02](theories/failed/recipient-pace.md). Align nonfocal starts with pitch and pressure on one tag per date for 14 dates. Reconstruct marks, audit REC, pulse intervals and partner credits, match earlier movement and summarize phase forecast errors. [Inputs and transformations](experiments/pitch-phase/README.md#inputs). Synthetic waves generated here. |
| 2026-12-20 | @Takexito · [#416](https://github.com/DenisSergeevitch/whales2human/pull/416) | [T-416 Chorus join](theories/current/chorus-join.md) | Reuse [S19A](#s19a-retagged-deployment) Assayag et al. (`Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `IPI1`–`IPI40`, `Focal`, `codaNUM2018`) for coda times, overlaps, wearer flags, pulse-interval screens and cross-tag duplicate flags. Reuse [S01](#s01-dominica-dialogues) Sharma et al. `DominicaCodas.csv` `Date` only, joined by `codaNUM2018`, to date each tag. Post hoc review revision: `nClicks` beyond the 40 stored ICIs, or a stored 0 among the needed ICIs, marks an unknown coda end (`Duration` compared with the summed ICIs to check that reading; its maximum, 3.453 s, justifies the post hoc 10 s bound on an unknown end, and a labelled sensitivity takes a zero-gap coda's end from `Duration`); IPI strings read as exact fractions; `REC` and `TsTo` of any role also bound annotation coverage (a non-reply needs a coda within 30 s after the horizon); S19A `Whale` labels used only in a reported, unscored IPI-scatter diagnostic. A post hoc `--positive-gaps` sensitivity reads the first nClicks − 1 positive values of `ICI1`–`ICI40` and checks them against `Duration`. The column-shift reading and the cross-check of sw061b row 465 against S01 `sperm-whale-dialogues.csv` line 471 are credited to @vezmenov (PR #416 review comment). We re-verified both locally. The dialogue file is used only for that one-row check and is not read by the scripts. No new data or external material; no new literature cited; no source rows redistributed. Post hoc fix 7 (the support gate requires a shuffle that was actually run) changed code only and involves no external material. |
| 2026-12-20 | @Takexito · [#417](https://github.com/DenisSergeevitch/whales2human/pull/417) | [T-417 Quiet-wearer recruitment](theories/current/quiet-recruit.md) | Reuse [S19A](#s19a-retagged-deployment) Assayag et al. (`Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `codaNUM2018`; `IPI1`–`IPI40` only in the post-hoc mislabelling check) for coda times, quiet-wearer grids, wearer flags and cross-tag duplicate flags. Reuse [S01](#s01-dominica-dialogues) Sharma et al. `DominicaCodas.csv` `Date` only, joined by `codaNUM2018`, to date each tag. No new data or external material. No source rows redistributed. |
| 2026-12-21 | @Takexito · [#417](https://github.com/DenisSergeevitch/whales2human/pull/417), checks proposed by @vezmenov | [T-417 coverage checks](theories/current/quiet-recruit.md#coverage-checks-after-review-post-hoc-descriptive) | Post hoc, descriptive, sw061b only. Reuse [S01](#s01-dominica-dialogues) `sperm-whale-dialogues.csv` (`REC`, `TsTo` for sw061b labels) to map S19A `sw061b00` rows to S01 labels by exact decimal time. Reuse [S19A](#s19a-retagged-deployment) as in the row above. Reuse [S06](#s06-depth-and-posture) v2 `sw15_061bprh10.mat` pressure `p` at floor(10 t) on the nominal tag clock to count grid points deeper than 500 m. No new data or external material. No source rows or sensor samples are redistributed. |
| 2026-12-21 | @Takexito · [#417](https://github.com/DenisSergeevitch/whales2human/pull/417) | [T-417 section correction](theories/current/quiet-recruit.md#correction-sw061b00-split-into-its-s01-sections-post-hoc) | Post hoc correction after review. The primary scorer, checker and post-hoc scripts now reuse [S01](#s01-dominica-dialogues) `sperm-whale-dialogues.csv` (`REC`, `TsTo`; SHA-256 `1856c8bf…15da2`). They relabel each S19A `sw061b00` row with the single S01 section on the same tag with an exactly equal `TsTo`, as in the earlier local-turn record correction. [S19A](#s19a-retagged-deployment) and S01 `DominicaCodas.csv` are used as in the 2026-12-20 row. No new data or external material, and no literature beyond these ledger entries. No source rows redistributed. |
| 2026-12-21 | @siriusfreak · [#419](https://github.com/DenisSergeevitch/whales2human/pull/419) | [T-71](theories/current/voice-marker.md) | Wording correction to the [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) replay paragraph and source note. No new source was read. No new data or external material. |
| 2026-12-21 | @Takexito · [#428](https://github.com/DenisSergeevitch/whales2human/pull/428) | [T-428](theories/current/dive-depth.md) | Reuse [S19A](#s19a-retagged-deployment) Assayag et al. (`Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `codaNUM2018`) for coda ends, wearer labels and the cross-view duplicate flags. Reuse [S01](#s01-dominica-dialogues) Sharma et al. `DominicaCodas.csv`, `Date` column only, to date each tag. Reuse [S06](#s06-depth-and-posture) Jacobs et al. v2 `p` and `fs` from 23 `prh` files to find dives, their maximum depths and descent speeds. `sw16_103aprh10.mat` was added after review by [@vezmenov](https://github.com/vezmenov) for the later-date secondary (same file and hash as in [inputs.sha256](experiments/inputs.sha256)). `sw14_114aprh10.mat` (SHA-256 `f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51`, the file already credited for [#155](https://github.com/DenisSergeevitch/whales2human/pull/155) under S06) was added after maintainer review. It had been wrongly reported missing. Hashes in [dive-depth.sha256](experiments/dive-depth.sha256). Post hoc sensitivity also suggested by @vezmenov in review: S19A `Duration` and all of `ICI1`–`ICI40` are used to recover unknown coda ends. Post hoc diagnostics after the independent recount by [@siriusfreak](https://github.com/siriusfreak) on #428 (paired target-blocked dive, G3 breakdown, coda count, time of day, power): S19A `TagOnTime` is read for a local-hour estimate, and the duplicate pairs of 090a/090b give the coda-derived clock offset. Prior-work link to [#358](https://github.com/DenisSergeevitch/whales2human/pull/358) is an in-repository result, not external material. No new external material. No traces or rows redistributed. |
| 2026-12-21 | @GusevV1987 · [#437](https://github.com/DenisSergeevitch/whales2human/pull/437) | [T-114 · Masked overlap](experiments/masked-overlap.md) | [S05](#s05-birth-encounter) · Reproduced [T-114](theories/failed/masked.md) selection and [T-88’s correction](theories/failed/third-click.md), tested duration bounds with and without renumbering. [@vezmenov’s count rule](https://github.com/DenisSergeevitch/whales2human/pull/437#issuecomment-7899224015) checked separately. [S01](#s01-dominica-dialogues) and [S19A](#s19a-retagged-deployment) supplied the seven-date training transforms and, after [independent review](https://github.com/DenisSergeevitch/whales2human/pull/437#pullrequestreview-6434550668), the training data for the two birth-model replays. |
| 2026-12-21 | @weals-theater · [#438](https://github.com/DenisSergeevitch/whales2human/pull/438) | [T-13](theories/failed/recipient-turn.md) and [T-336](theories/failed/three-click-pitch.md) | Replayed [#13](https://github.com/DenisSergeevitch/whales2human/pull/13) and [#336](https://github.com/DenisSergeevitch/whales2human/pull/336) with Sharma et al. [S01](#s01-dominica-dialogues) dialogue marks, Jacobs et al. [S06](#s06-depth-and-posture) v2 movement files and both local names of the Assayag et al. [S19A](#s19a-retagged-deployment) / [SP1](#sp1-retagged-openings) annotation table. Copied the original 103a and table hashes to the [movement inventory](experiments/motion-transfer.sha256). |
| 2026-12-21 | @vezmenov · [PR #439](https://github.com/DenisSergeevitch/whales2human/pull/439) | [T-435 / #439](theories/failed/lone-arrival.md) | Follow [#435](https://github.com/DenisSergeevitch/whales2human/pull/435) with Assayag et al. [S19A](#s19a-retagged-deployment) on 14 dates and Gubnitsky et al. [S04](#s04-may-recordings) on two. Read role, timing, IPI and duplicate information for first intervals and the post-review pace controls. Check waveform peaks in sw140a clips 2 and 15, sw140b 11, 12, 13 and 25, sw143a 7 using [these pins](experiments/may-audio.sha256). No source files included. |
| 2026-12-21 | @alex-karo · [#440](https://github.com/DenisSergeevitch/whales2human/pull/440) | [T-440 Click rate recovery](theories/failed/buzz-rebound.md) | Reuse [S101B](#s101b-buzz-tables) Data Sheet 1 btab and ltab for 199a/b/c, 182a/b and 186a/b. Use Table 2 for field definitions. Predict early rate recovery from prior movement, timing and detected rates. Use [S95T](#s95t-norway-deployment-clocks), [S101T](#s101t-paired-tag-times) and [S148M](#s148m-norwegian-minute-records) for deployment windows, runs and corrected origins via [T-119](theories/failed/buzz-peaks.md) and [T-236](theories/failed/mid-buzz.md). Use [S299R](#s299r-regular-search-trains) to check both travel times after scoring. No source files included. |
| 2026-12-21 | @vezmenov · [PR #441](https://github.com/DenisSergeevitch/whales2human/pull/441) | [T-397 / #441](theories/failed/adrift-hours.md) | [S441A](#s441a-adrift-encounters) for ADRIFT slow and regular encounter order, masks, effort, hourly scores and interval-based reconstruction after [#397](https://github.com/DenisSergeevitch/whales2human/pull/397). |
| 2026-12-21 | @gulldan · [#442](https://github.com/DenisSergeevitch/whales2human/pull/442) | [T-442](theories/failed/buzz-layer.md) | Reuse [S160W](#s160w-norway-2019-paired-tags) and [S148M](#s148m-norwegian-minute-records) after [T-368](theories/failed/buzz-direction.md). Align paired minutes, interpolate depth gaps and predict a new buzz. [Review checks](experiments/buzz-layer/README.md#review-checks) split the gain by mark and test the full cue interval and smaller models on the same rows. [S164F](#s164f-double-deployments), [S95T](#s95t-norway-deployment-clocks) and [S101T](#s101t-paired-tag-times) for separate wearers and clock context. [Exact fields and subsets](#t-442-paired-minutes). |
| 2026-12-21 | @Takexito · [#446](https://github.com/DenisSergeevitch/whales2human/pull/446) | [T-446](theories/current/audience-identity.md) | Reuse [S19A](#s19a-retagged-deployment) Assayag et al. (`Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `Whale`, `guy_coda_type`, `codaNUM2018`) for coda ends, wearer and local voice labels, coda types and the cross-view duplicate flags. Reuse [S01](#s01-dominica-dialogues) `DominicaCodas.csv` (`Date` and `Clan` only) to date each tag and keep EC1 tags. Cite [S24G](#s24g-identity-cues) Gero, Whitehead and Rendell (2016) for the premise that 1+1+3 is the EC1 identity coda, and [S-BQ11](#s-bq11-quorum-calls) Bousquet et al. (2011) as context for the quorum idea in the plan; no data from either paper. Hashes in [audience-identity.sha256](experiments/audience-identity.sha256). No new external material. No rows redistributed. The review revision reads S19A `Duration` and reuses the REACH = 10 s bound on unknown ends from [#403](https://github.com/DenisSergeevitch/whales2human/pull/403). A post hoc check reads S01 `sperm-whale-dialogues.csv` (`REC`, `TsTo` only, same SHA-256 as [#297](https://github.com/DenisSergeevitch/whales2human/pull/297)) to map S19A's truncated `sw061b00` label to sections 002/003/004. A post hoc sensitivity uses S19A `Duration` to recover zero stored gaps (the first nClicks − 1 positive gaps when they sum to Duration; 11 of 14 rows). A post hoc diagnostic, suggested in a third-party review comment on #446 by @vezmenov (credited for the stratification and overlap checks, which we recomputed independently), reuses the same S19A rows (`Whale`, `TsTo`, coda ends, `guy_coda_type`) to count exactly matched strata and overlapping other-voice codas. Review 5 (third-party recount by @siriusfreak, credited for the coverage, Mantel–Haenszel, IPI-label, cluster-robust and power-replicate checks, all recomputed with our own code) reuses S19A `REC` (section prefix), `Bout` and `IPI1`–`IPI40` from the same file, and cites [S131S](#s131s-coda-matching-study) (separate row below). No new external material. |
| 2026-12-21 | @Takexito · [#446](https://github.com/DenisSergeevitch/whales2human/pull/446) | [T-446](theories/current/audience-identity.md) review 5 | Cite [S131S](#s131s-coda-matching-study) Schulz, Whitehead, Gero and Rendell (2008) as background for the copying and bout-context rival (coda overlap and type matching in exchanges), at the request of a third-party review by @siriusfreak. Citation only; no data, figures or text reused. Earlier record: [T-131 credit correction](theories/failed/matched-reply.md). |
| 2026-12-21 | @vezmenov · [PR #448](https://github.com/DenisSergeevitch/whales2human/pull/448) | [T02 / #448](theories/failed/interleaved-start.md) | [S19A](#s19a-retagged-deployment), [S01](#s01-dominica-dialogues), [S04](#s04-may-recordings), [S62R](#s62r-remote-codas), [S05](#s05-birth-encounter). Assayag et al. role and opening times on 14 dates, including #439 overlap and resampling checks, Sharma et al. sw061b record boundaries, Gubnitsky et al. 27 May sheets and [seven FLACs](experiments/README.md#interleaved-starts) for pulse checks. Anonymous controls on 33 remote sheets and 17 segments of Aluma et al. via CETI, DSWP and Haifa. No source files included. |
| 2026-12-21 | @Takexito · [#451](https://github.com/DenisSergeevitch/whales2human/pull/451) | [T-451 Click avoidance](theories/current/click-avoidance.md) | Reuse [S19A](#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant 2026; DSWP recordings) on all 23 tag views: `Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal` and `codaNUM2018`. We reconstruct click times as exact fractions, project each voice's next click, and build cross-view duplicate and same-tag echo flags. `Whale`, `Name`, IPIs and the prepared pair columns are not used. Reuse only the `Date` column of [S01](#s01-dominica-dialogues) `DominicaCodas.csv` (Sharma et al. 2024), joined on `codaNUM2018`, to date each tag. Hashes in [click-avoid.sha256](experiments/click-avoid.sha256), the same bytes as the shared inventory. No source rows are redistributed; only derived counts and means are published. Post hoc leverage checks added at review (P5–P6) use the same columns. They drop S19A line 2605 and rows with a stored gap ≤ 1 ms. The check was proposed by @vezmenov in a review comment on #451, and we recomputed it. The post hoc prefix-only rerun of rule 5 (P7, after the automated review) uses the same columns. No new external material and no literature cited. |
| 2026-12-21 | @vezmenov · [PR #452](https://github.com/DenisSergeevitch/whales2human/pull/452) | [T-451 / #452](theories/current/approach-click.md) | [S19A](#s19a-retagged-deployment), [S04](#s04-may-recordings), [S62R](#s62r-remote-codas), [S05](#s05-birth-encounter). Train on Assayag et al. 14 dates as in [#451](https://github.com/DenisSergeevitch/whales2human/pull/451), check Gubnitsky et al. 27 May sheets and [five FLACs](experiments/README.md#approaching-clicks) for arrivals. Anonymous checks on 33 remote sheets and 17 segments of Aluma et al. via CETI, DSWP and Haifa. No inputs redistributed. |
| 2026-12-21 | @weals-theater · [#453](https://github.com/DenisSergeevitch/whales2human/pull/453) | [T-429 Turn path](theories/current/turn-path.md) | Reused [S19A](#s19a-retagged-deployment) starts, credits, intervals and wearer names. From [S06 v2](#s06-depth-and-posture) used pressure, posture, Aw and Mw for 12 [listed tags](experiments/turn-path-plan.md) with [#207 hashes](experiments/translator/sensors.sha256). Compared sampled angular paths, endpoints and sensor conventions. The [paired check](experiments/turn-path-screen.md) also used S19A Whale, #244 clock offsets and S06 history coverage on 119b, 078c, 090b and 091b. The [credit check](experiments/turn-credit-plan.md) uses S19A IPI1–40 and Focal with the [T-71 reference](theories/current/voice-marker.md) and [@siriusfreak’s proximity rule](https://github.com/DenisSergeevitch/whales2human/pull/465#pullrequestreview-6435447504). [Clock sensitivity](experiments/turn-clock-plan.md) reuses the same starts and 091a trace at the two offsets implied by [#429](https://github.com/DenisSergeevitch/whales2human/pull/429). The [history check](experiments/turn-history-plan.md) reuses S19A activity, S06 pressure and angles on seven earlier dates for calibration and four later dates for controls and scoring. |
| 2026-12-21 | @vezmenov · [PR #454](https://github.com/DenisSergeevitch/whales2human/pull/454) | [T-429 / #454](theories/failed/turn-window.md) | [S19A](#s19a-retagged-deployment), [S06](#s06-depth-and-posture). Match DSWP series retagged by Assayag et al. to Jacobs et al. v2 depth and posture on 119a/b, 078a/c, 090a/b and 091a/b using the [four clock offsets](theories/failed/vowel-move.md). Compute paired turn rates, earlier matches and post-review forecast bias. Recheck the 41 April pairs at the two [#488 shifts](https://github.com/DenisSergeevitch/whales2human/pull/488) and retain original coda times following [#429](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7917633514). No input files included. |
| 2026-12-21 | @vezmenov · [PR #458](https://github.com/DenisSergeevitch/whales2human/pull/458) | [T02 / #458](theories/current/twin-start.md) | [S19A](#s19a-retagged-deployment), [S06](#s06-depth-and-posture). Match DSWP wearer starts retagged by Assayag et al. on 119a/b, 078a/c, 090a/b and 091a/b with prior depth from Jacobs et al. v2. Check 078b for conflicting credit. Rebuild the [four clocks](theories/failed/vowel-move.md) from marked intervals. No source files included. |
| 2026-12-21 | @vezmenov · [PR #460](https://github.com/DenisSergeevitch/whales2human/pull/460) | [T02 / #460](theories/failed/shared-error.md) | [S01](#s01-dominica-dialogues), [S19A](#s19a-retagged-deployment), [S04](#s04-may-recordings). Estimate continuations from Sharma et al. dialogue openings, compare prior errors on DSWP recordings retagged by Assayag et al. and Gubnitsky et al. May worksheets. Check pulse fields and exclude 65535. Audit the S19A guy_coda_type and gap ranges for all fifteen sw103a calls used on 12 April. No source files included. |
| 2026-12-21 | @vezmenov · [PR #464](https://github.com/DenisSergeevitch/whales2human/pull/464) | [T02 / #464](theories/failed/matched-returns.md) | [S19A](#s19a-retagged-deployment), [S01](#s01-dominica-dialogues), [S04](#s04-may-recordings). Use Assayag et al. retagged wearer starts on 14 dates, recover three sections by matching Sharma et al. starts and check 27 Gubnitsky et al. May sheets. Compare second-click timing across intervals at the same age. Reuse those sets to check weighting and expected gain after review. No original data bundled. |
| 2026-12-21 | @Takexito · [#465](https://github.com/DenisSergeevitch/whales2human/pull/465) | [T-465 Own-cycle shortage](theories/current/own-cycle.md) | Reuse [S19A](#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant 2026; DSWP recordings) on all 23 tag views: `Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal` and `codaNUM2018`. Click times are rebuilt as exact integers (1e-22 s). We build cross-view duplicate flags, activity clusters and wearer silence intervals, and fit a stratified hazard model with a within-cluster rotation null. `Whale`, `Name`, IPIs, `Bout` and the prepared pair columns are not used. Reuse only the `Date` column of [S01](#s01-dominica-dialogues) `DominicaCodas.csv` (Sharma et al. 2024), joined on `codaNUM2018`, to date each tag. Hashes in [own-cycle.sha256](experiments/own-cycle.sha256), the same bytes as the shared inventory. No source rows are redistributed; only derived counts are published. No new external material. |
| 2026-12-21 | @Takexito · [#465](https://github.com/DenisSergeevitch/whales2human/pull/465) | [T-465 Own-cycle shortage](theories/current/own-cycle.md#post-hoc-control-after-review-same-cluster-risk-sets) | Post hoc revision after review by @vezmenov, who suggested the control and reported the numbers that both scripts now reproduce. Same [S19A](#s19a-retagged-deployment) columns and [S01](#s01-dominica-dialogues) `Date` join as the row above. The new same-cluster risk-set control reuses the frozen intervals and changes only the comparison sets. The post hoc `--posthoc-censor` path no longer excludes an interval because its next wearer row, beyond follow-up, is flagged; flagged rows in follow-up censor it. No new data or external material. No source rows redistributed. |
| 2026-12-21 | @Takexito · [#465](https://github.com/DenisSergeevitch/whales2human/pull/465) | [T-465 Own-cycle shortage](theories/current/own-cycle.md#post-hoc-diagnostics-after-the-second-review) | Post hoc diagnostics after the second review by @siriusfreak, who requested them and reported an independent recount (we recomputed every number with our own code). Same [S19A](#s19a-retagged-deployment) columns and [S01](#s01-dominica-dialogues) `Date` join as above. New in this revision: S19A `IPI1`–`IPI40` (65535 missing) give a coda IPI and a per-tag wearer signature, following the 0.10 ms rule of [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) (@siriusfreak, method credit in [SP3](#sp3-attribution-methods)). They are used only to split other codas as near or far from the wearer. T-124 ([#124](https://github.com/DenisSergeevitch/whales2human/pull/124), @siriusfreak) is cited for its overlap excess and same-voice near codas, as the reviewer reports them. No new data or external material. No source rows redistributed; only aggregate counts. |
| 2026-12-21 | @Takexito · [#465](https://github.com/DenisSergeevitch/whales2human/pull/465) | [T-465 Own-cycle shortage](theories/current/own-cycle.md#third-party-checks-not-recomputed-here) | Lists third-party checks by @abarsegov (date deletions with both controls; an audio check of 4 cue/return pairs in S07). They are reported by the author and not recomputed here. No new data or external material. |
| 2026-12-21 | @Takexito · [#465](https://github.com/DenisSergeevitch/whales2human/pull/465) | [T-465 Own-cycle shortage](theories/current/own-cycle.md#rotation-null-correction-after-review) | Implementation correction after review by @RenatBogdanov. The scorer and checker rotation nulls now keep duplicate-flagged non-wearer rows at their observed ends, following the fix made after review of T-516 ([#516](https://github.com/DenisSergeevitch/whales2human/pull/516)). It uses the same [S19A](#s19a-retagged-deployment) columns and [S01](#s01-dominica-dialogues) `Date` join as the rows above. No new data or external material, no literature cited, no source rows redistributed. |
| 2026-12-21 | @vezmenov · [PR #466](https://github.com/DenisSergeevitch/whales2human/pull/466) | [T02 / #466](theories/current/end-warning.md) | [S04](#s04-may-recordings), [S19A](#s19a-retagged-deployment), [S01](#s01-dominica-dialogues). Check Gubnitsky et al. 27 first sheets and FLAC lengths on 13 retained clips. Score conditional returns after pauses. Use fixed constants from my [#465 recount](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7902471181) of Assayag et al. retagged calls and S01 catalogue dates. No source material bundled. |
| 2026-12-21 | @Waland2 · [#467](https://github.com/DenisSergeevitch/whales2human/pull/467) | [T-244 pitch follow-up](theories/failed/pitch-labels.md) | Reuse [#244](theories/failed/vowel-move.md) pins. [S01](#s01-dominica-dialogues) dates, [S19A](#s19a-retagged-deployment) roles, counts, rhythm and click times for clocks, histories and competing marks, [S58B](#s58b-spectral-labels) focal flags, duration and hand and automatic categories for eligibility, disagreements and refits, [S06 v2](#s06-depth-and-posture) pressure, pitch and rate for 119a/b, 078a/c, 090a/b, 091a/b and screened 133a/b. Derived errors and locators only. |
| 2026-12-21 | @vezmenov · [PR #469](https://github.com/DenisSergeevitch/whales2human/pull/469) | [T02 / #469](theories/current/two-tag-pause.md) | [S19A](#s19a-retagged-deployment), [S06](#s06-depth-and-posture). DSWP calls retagged by Assayag et al., wearer and nonwearer timing for 119a/b, 078a/c, 090a/b and 091a/b. Jacobs et al. v2 depth histories. Compare label and clock conflicts using [T-244 offsets](theories/failed/vowel-move.md). No source files included. |
| 2026-12-21 | @embriodead · [#471](https://github.com/DenisSergeevitch/whales2human/pull/471) | [T-471](theories/failed/buzz-history.md) | Reuse [S101B](#s101b-buzz-tables), [S95T](#s95t-norway-deployment-clocks), [S101T](#s101t-paired-tag-times), [S148M](#s148m-norwegian-minute-records) as in [#246](https://github.com/DenisSergeevitch/whales2human/pull/246). Isojunno and Miller’s Data Sheet 1, seven tags. Use btab audited bounds and ltab half-second rates and depths to predict endings across deployments. Reuse #119 clock offsets and joint bounds via T-246 only. No new source or raw material redistributed. |
| 2026-12-21 | @gulldan · [#476](https://github.com/DenisSergeevitch/whales2human/pull/476) | [T-476 · Reply sensitivity](experiments/reply-sensitivity.md) | Reuse [S01](#s01-dominica-dialogues) dialogue rows (REC, Whale, TsTo, Duration) on 13 tags, one per date. We rotated one label within each recording, moved its codas to follow the other label at a set rate and scored date-held-out forecasts of the next start. Synthetic time lines stay in memory. No new data and no source files redistributed. |
| 2026-12-21 | @gulldan · [#478](https://github.com/DenisSergeevitch/whales2human/pull/478) | [T-478 · Sonar rate control](theories/failed/sonar-rate.md) | Reuse [S160W](#s160w-norway-2019-paired-tags) `datetime`, `ind`, `BUZZ_pres`, `state`, `TS`, `NS`, `SEL_max_incr` and both fit masks on 15 tags. Reuse [S164F](#s164f-double-deployments) to drop the second devices 248a and 250b. The scoring rules are those of @siriusfreak's open [#449](https://github.com/DenisSergeevitch/whales2human/pull/449), reimplemented from our plan. We labelled sessions, formed pre-exposure references and placebo windows and compared buzz minutes. No source rows or supplied code redistributed or run. |
| 2026-12-21 | @weals-theater · [#479](https://github.com/DenisSergeevitch/whales2human/pull/479) | [T-479](theories/failed/two-view-pulses.md) | Reuse [T-297](theories/current/pair-range.md) links from [S01](#s01-dominica-dialogues) (Sharma et al., recording, onsets, roles, counts and gaps). Match both views to [S19A](#s19a-retagged-deployment) (Assayag et al.) for [T-176](theories/current/alternating-voices.md) pulse medians. Compare credited directions and refit two-way delays on supported links. No sensor traces or source tables redistributed. |
| 2026-12-21 | @storozhukkk · [#481](https://github.com/DenisSergeevitch/whales2human/pull/481) | [T-481](theories/current/layer-stay.md) | Reuse [#179](theories/failed/repeated-buzz.md) inputs. Wensveen et al. [S160W](#s160w-norway-2019-paired-tags) 241a/b, 244a/245a, 255b/c and 259a/b, mtab rows, ind, datetime, depth_first, fluken, BUZZ_pres and fitBool_baseline. Isojunno [S148M](#s148m-norwegian-minute-records) definitions and 199a/b/c, 182a/b, 186a/b rows, Tag_ID, Start_UTC, depth_first, fl_rate, nBUZZ and Session. Fit stay and buzz probabilities, reflect depth bands and shift marks and clocks. Use earlier [#216](theories/failed/regular-time.md) timing and wearer notes for [S95T](#s95t-norway-deployment-clocks) and [S101T](#s101t-paired-tag-times), [#164](theories/failed/two-tags.md) exclusions for [S164F](#s164f-double-deployments). Follow-up adds S160W 255d with b and c, same fields. Use Table 1 note 2 for pressure failure and S164F CEE09 itinerary, tag table and Figure 3.12 for three wearers. Compare truncated records, shifted clocks and shared boundaries. See [#333](https://github.com/DenisSergeevitch/whales2human/pull/333) for the 30 min cut and [#401](https://github.com/DenisSergeevitch/whales2human/pull/401) for pair screening. Reuse those S160W minutes to trace the [255b ascent](theories/current/layer-stay.md#one-ascent-three-forecasts) and weight consecutive forecasts by episode for both extra pairs. No source tables redistributed. |
| 2026-12-21 | @yes-i-like-pina-coladas · [#482](https://github.com/DenisSergeevitch/whales2human/pull/482) | [T02 · Skipped turns](theories/current/skipped-turns.md) | Reuse [S19A](#s19a-retagged-deployment), [S04](#s04-may-recordings), [S01](#s01-dominica-dialogues), [S06](#s06-depth-and-posture). Reconstruct local series starts on the first tag by date and 27 nonduplicate May sheets. Compare ordinary and missing windows, check legacy roles and depth changes, and search two May FLACs for possible hidden pulses. |
| 2026-12-21 | @yes-i-like-pina-coladas · [#485](https://github.com/DenisSergeevitch/whales2human/pull/485) | [T-485 · Competing sound paths](theories/current/echo-assignments.md) | Reuse [S04](#s04-may-recordings). Check 27 original May sheets for close repeats. Use paired 140a 15/16 and 140b 19/21 worksheets and FLACs for arrival timing, waveform fits and conditional path bounds. Treat the second views as dependent. Recount B19 signal levels following [#517](https://github.com/weals-theater/whales2human/blob/6ce2229da49e7a73f93d076de7cbbf7a1c01471c/theories/failed/fifth-spectrum.md#a-nearby-pulse-counted-as-background) using the [two fixed centers](experiments/receiver-wave-review.md#background-depends-on-the-candidate). [Methods](experiments/arrival-review.md). |
| 2026-12-21 | @yes-i-like-pina-coladas · [#486](https://github.com/DenisSergeevitch/whales2human/pull/486) | [T-486 · Borrowed rhythm](theories/current/borrowed-rhythm.md) | Reuse [S01](#s01-dominica-dialogues), [S19A](#s19a-retagged-deployment), [S06](#s06-depth-and-posture), [S58B](#s58b-spectral-labels), [S07](#s07-wham-clips), [S82R](#s82r-recording-identifiers), [S05](#s05-birth-encounter). Compare normalized inter-click gaps, prior activity, timing and depth on paired tags. Check 11 historical files with a derived timing index, 20 WhAM clips and aggregate checks of birth annotations. [Post hoc check](experiments/borrow-replay.md#check-the-historical-links) of all 594 linked WAV headers and catalogue IDs against [@egbred’s #1011 locator map at 16f3ea48](https://github.com/egbred/whales2human/blob/16f3ea48e2a1b22dea932173d39d810f1af41107/experiments/s07-join-audit/clip-rows.csv) (2026, external input only). [Caller study](theories/current/contact-calls.md) and [input versions and alignment credit](experiments/borrow-replay.md). |
| 2026-12-21 | @weals-theater · [#488](https://github.com/DenisSergeevitch/whales2human/pull/488) | [T-429 · April coda clock](theories/current/coda-clock.md) | Compare [S01](#s01-dominica-dialogues) starts and opening gaps with [S429C](#s429c-click-times-of-tagged-sperm-whales) detections on six tags. Reuse S01 local credits and full gaps for [#297](theories/current/pair-range.md) links and [S06](#s06-depth-and-posture) v2 pressure on 091a/b for shifted depth comparisons. No source files redistributed. The [geometry sensitivity](experiments/coda-depth-plan.md) reuses both depth traces and S01 lag differences and credit order. The [local pressure comparison](experiments/click-pressure-plan.md) uses S429C sss, tag and z and S06 v2 p and fs on 090a/b, 091a/b and 119a/b, pinned in pair-range.sha256. Rebuild [#454](https://github.com/DenisSergeevitch/whales2human/pull/454) on 091a/b from [S19A](#s19a-retagged-deployment) times, gaps, counts and role marks and S06 v2 pressure, heading, pitch and roll. Vary the join to motion on the same 41 pairs. [Revised #429](https://github.com/lazarevtill/whales2human/commit/4bc282693c5733bff0049f198d68748dbe4ec3aa) changes the interpretation of the shifts. No new data. |
| 2026-12-21 | @weals-theater · [#489](https://github.com/DenisSergeevitch/whales2human/pull/489) | [T-297](theories/failed/receiver-bound.md) | Reuse [S01](#s01-dominica-dialogues) as in [#297](https://github.com/DenisSergeevitch/whales2human/pull/297). Match REC, click counts, intervals and starts across tags. Bound peak path difference under clock drift. After review, check local roles, neighbors, clock slopes and alternate omissions. Use the same link times for synthetic path checks. |
| 2026-12-21 | @yes-i-like-pina-coladas · [#490](https://github.com/DenisSergeevitch/whales2human/pull/490) | [T02 · Three-role order](theories/current/three-role-order.md) | Reuse [S19A](#s19a-retagged-deployment), [S01](#s01-dominica-dialogues), [S82R](#s82r-recording-identifiers). Reorder intervals within role and recording, remove one mark at a time and test barriers across the longest runs. Compare adjacency and REC keys across releases, assess March 19 coverage and [check pulse stability, type and pace sensitivity](experiments/three-order/README.md#checks-after-review) following [review](https://github.com/DenisSergeevitch/whales2human/pull/490#pullrequestreview-6436984601). [Versions and checks](experiments/three-order/README.md). |
| 2026-12-21 | @zelibobi4 · [#495](https://github.com/DenisSergeevitch/whales2human/pull/495) | [T-495 · Stroke highs](theories/current/stroke-high.md) | Reuse [S160W](#s160w-norway-2019-paired-tags) as in [#179](https://github.com/DenisSergeevitch/whales2human/pull/179). Wensveen et al. and 3S field and annotation teams, 2019 pairs 241, 244/245, 255 and 259. Use ind, datetime, depth_first, fluken, BUZZ_pres and fitBool_baseline for stroke highs, histories and rotations. Consulted the R field map only. Exclude double deployments per [S164F](#s164f-double-deployments) and [#164](https://github.com/DenisSergeevitch/whales2human/pull/164). Refit after [@siriusfreak’s review](https://github.com/DenisSergeevitch/whales2human/pull/495#pullrequestreview-6436539815). [Transfer](theories/failed/stroke-transfer.md) uses all 1,494 S160W rows for training and reuses [S148M](#s148m-norwegian-minute-records) from [#179](https://github.com/DenisSergeevitch/whales2human/pull/179). Isojunno and 3S crews, CC BY 4.0, pinned mtab and field definitions, 199a/b/c, 182a/b and 186a/b. Tag_ID, row names, Start_UTC, depth_first, fl_rate and nBUZZ for histories, cue flags, endpoints and shifts. [S95T](#s95t-norway-deployment-clocks) and [S101T](#s101t-paired-tag-times) assignments and cutoffs via #179. No original rows redistributed. |
| 2026-12-21 | @weals-theater · [#497](https://github.com/DenisSergeevitch/whales2human/pull/497) | [T-497](theories/current/switch-flag.md) | Reuse Sharma et al. [S01](#s01-dominica-dialogues) dialogue REC, TsTo, count, gaps and roles on all dates, and Assayag et al. [S19A](#s19a-retagged-deployment) matching fields and IPI1–40 for signed changes, field omissions and within-coda checks. Reuse these fields for the [review checks](theories/current/switch-flag.md#what-changes-after-the-review) on per-coda medians, cutoffs, join precision, arrival lags and group omissions. Shared Dominica recordings. Inspect S01 methods, [S04](#s04-may-recordings), [S06](#s06-depth-and-posture), [S08](#s08-hawaiian-array) and [S-LR](#s-lr-coverage-search) for an independent reference only. No raw data redistributed. |
| 2026-12-21 | @GusevV1987 · [#499](https://github.com/DenisSergeevitch/whales2human/pull/499) | [T02 · Third-click response curves](theories/failed/third-shape.md) | Reused [S01](#s01-dominica-dialogues), [S19A](#s19a-retagged-deployment) and [S04](#s04-may-recordings) from [#88](https://github.com/DenisSergeevitch/whales2human/pull/88) for seven development and three later dates. Rebuilt 509 and 106 fixed cases, fit monotone adjustments away from each date and bounded gains with the answers visible. Excluded the birth per [#159](https://github.com/DenisSergeevitch/whales2human/pull/159). [astandrik’s #346](https://github.com/DenisSergeevitch/whales2human/pull/346) motivated the different test of keeping assignments and changing shape, and the 0.5 ms stress check. No new observations. |
| 2026-12-21 | @AlexVolkov31 · [#500](https://github.com/DenisSergeevitch/whales2human/pull/500) | [T02 · phase-entry](theories/failed/phase-entry.md) | [S01](#s01-dominica-dialogues) · [S04](#s04-may-recordings) · Identify wearer pauses and other onsets in development and spent REC blocks and in 17 usable May worksheets. Pair by past silence and duration. Recount returns and time shifts. |
| 2026-12-21 | @SergeyRolich · [#508](https://github.com/DenisSergeevitch/whales2human/pull/508) | [T-508 Backtracking](theories/failed/backtrack.md) | Rerun of [#484](https://github.com/DenisSergeevitch/whales2human/pull/484). Reuse [T-179](theories/failed/repeated-buzz.md) test pairs from [S160W](#s160w-norway-2019-paired-tags). Use mtab row names, ind, datetime, depth_first, fluken, BUZZ_pres and fitBool_baseline for histories, repeat flags and three-minute movement. Follow the [S164F](#s164f-double-deployments) [device audit](theories/failed/two-tags.md) for exclusions. Derived summaries and locators only. |
| 2026-12-21 | @weals-theater · [#513](https://github.com/DenisSergeevitch/whales2human/pull/513) | [T-513](theories/current/fifth-arrival.md) | Reuse [S01 dialogues](#s01-dominica-dialogues) from [T-297](theories/current/pair-range.md), Sharma et al., DSWP and Project CETI. Link first four marks by tag, TsTo and ICI1–3. Test ICI4, inspect ICI5 on misses and drop exact REC groups. Pinned CSV hash in pair-range.sha256. No redistribution. |
| 2026-12-21 | @SergeyRolich · [#515](https://github.com/DenisSergeevitch/whales2human/pull/515) | [T-515 Stroke and depth changes](theories/failed/effort-shift.md) | Reuse [T-179](theories/failed/repeated-buzz.md) pairs from [S160W](#s160w-norway-2019-paired-tags) with [S164F](#s164f-double-deployments) [exclusions](theories/failed/two-tags.md). Use mtab row names, ind, datetime, depth_first, fluken, BUZZ_pres and fitBool_baseline for timing, histories, repeats and two-minute stroke and depth changes. Adapt [#508](https://github.com/DenisSergeevitch/whales2human/pull/508) scoring and recount. Derived summaries only. |
| 2026-12-21 | @Takexito · [#516](https://github.com/DenisSergeevitch/whales2human/pull/516) | [T-516 May own-cycle shortage](theories/current/may-own-cycle.md) | Reuse [S04](#s04-may-recordings): the first sheets of the 27 launch worksheets ([inputs.sha256](experiments/inputs.sha256)). Review correction 1: sw140b 19, 21 and 26 are also read (hashes in [sensor-shape.sha256](experiments/sensor-shape.sha256), as used by [T-215](theories/failed/spectral-change.md)), for the cross-view duplicate screen only; they supply no case or covariate. A post hoc sensitivity also leaves sw140b/27 and sw143a/8 out of cases and covariates. A second post hoc sensitivity also reads the S04 `IPI [ms]` column to mark non-wearer codas within 0.10 ms of the wearer's recent median IPI, the band of @siriusfreak's [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) (credited above). No new data or external material; review corrections 4 and 5 (rotation null holds duplicate-flagged rows in place; post hoc wrap of rotated last clicks) reuse the same inputs and cite no new literature. We use `Coda size`, `Focal` and the click arrival times to build wearer silence intervals and fit a stratified Cox model on time since the wearer's own last coda, with an exact within-cluster rotation. Reuse [S01](#s01-dominica-dialogues) `DominicaCodas.csv` `Date` and [S19A](#s19a-retagged-deployment) `Tag` and `codaNUM2018` only, to check the day-of-year date convention for sw140 and sw143. Gubnitsky et al. (2025) provide the worksheets; their archive terms apply, and we found no separate license. No worksheet rows, audio or source files are included. We report only aggregate and per-tag counts. |
| 2026-12-21 | @weals-theater · [#517](https://github.com/DenisSergeevitch/whales2human/pull/517) | [T-517](theories/failed/fifth-spectrum.md) | Reuse [S04](#s04-may-recordings) from [T-202](theories/failed/sensor-shape.md) and [T-215](theories/failed/spectral-change.md), seven May 20 worksheets and paired FLAC files pinned in sensor-shape.sha256. Match four marks and rank fifth-click spectral changes. Test the disputed B19 center and preceding row 10 pulse from [#485](https://github.com/DenisSergeevitch/whales2human/pull/485). Also reuse the other 23 [launch clips](experiments/README.md#other-recordings) and matching sheets from #7 for marked neighbors, fixed peaks and background deletions. Gubnitsky et al. and DSWP. Link only. |
| 2026-12-21 | @SergeyRolich · [#518](https://github.com/DenisSergeevitch/whales2human/pull/518) | [T-518 Matching vertical speed](theories/failed/buzz-velocity.md) | Reuse [S160W](#s160w-norway-2019-paired-tags) as in [#179](https://github.com/DenisSergeevitch/whales2human/pull/179), excluding double tags per [S164F](#s164f-double-deployments). Use mtab row names, ind, datetime, depth_first, fluken, BUZZ_pres and fitBool_baseline for signed minute changes, repeat forecasts, rotations and independent refits. No source files redistributed. |
| 2026-12-21 | @eugeneasib · [PR #519](https://github.com/DenisSergeevitch/whales2human/pull/519) | [T02 overdue beat](theories/failed/overdue-beat.md) | Reuse [S01](#s01-dominica-dialogues) from [W03](discoveries/paired-starts.md) on seven development dates (one view per date, other tags for credit checks) and [S19A](#s19a-retagged-deployment) from [T-37](theories/current/entry-motion.md) on sw103a only (previously studied). Reconstruct within-REC clicks from starts and gaps, check local roles, timing, boundaries and artificial omissions. Reuse the [release flags](experiments/dive.py) without sensor files. No data redistributed. |
| 2026-12-21 | @Oyshoboy · [#520](https://github.com/DenisSergeevitch/whales2human/pull/520) | [T-520](theories/failed/steady-target.md) | Reuse [S160W](#s160w-norway-2019-paired-tags) from [#179](https://github.com/DenisSergeevitch/whales2human/pull/179). Align four 2019 pairs using mtab row names, ind, datetime and fitBool_baseline. Use depth_first, fluken and BUZZ_pres for convergence forecasts, rotations and recount. |
| 2026-12-21 | @Oyshoboy · [#521](https://github.com/DenisSergeevitch/whales2human/pull/521) | [T-521](theories/failed/stroke-stop.md) | Reuse [S148M](#s148m-norwegian-minute-records) T-216 fields, definitions and seven tags for regular time drops, buzz exclusion, movement and stroke stops. [S95T](#s95t-norway-deployment-clocks) and [S101T](#s101t-paired-tag-times) for wearer grouping via T-216. [S160W](#s160w-norway-2019-paired-tags) mtab column names only. [S12](#s12-autoresearch) workflow. |
| 2026-12-21 | @Oyshoboy · [#522](https://github.com/DenisSergeevitch/whales2human/pull/522) | [T-522](theories/failed/buzz-step.md) | Reuse [S160W](#s160w-norway-2019-paired-tags) via [T-179](experiments/repeated_buzz.py) for four baseline tag pairs. Align minute clocks, depth and wearer buzz flags to score successive depth directions and shifted depth controls. |
| 2026-12-21 | @Oyshoboy · [#523](https://github.com/DenisSergeevitch/whales2human/pull/523) | [T-523](theories/failed/buzz-surprise.md) | Reuse [S101B](#s101b-buzz-tables) btab starts, durations, prior depth and speed for seven tags via T-246 reader (ltab parsed and discarded). Shared spans and corrected origins via [S95T](#s95t-norway-deployment-clocks), [S101T](#s101t-paired-tag-times) and [S148M](#s148m-norwegian-minute-records). |
| 2026-12-21 | @Oyshoboy · [#524](https://github.com/DenisSergeevitch/whales2human/pull/524) | [T-524](theories/failed/gap-position.md) | Reused [S01](#s01-dominica-dialogues) as in [T-271](theories/failed/partner-shape.md). Development REC, roles, starts, counts and gaps for attribution checks and longest-gap forecasts. Reused Jacobs et al. [S06](#s06-depth-and-posture) v2 as in [W02](experiments/README.md#dive-forecasts) for pre-cue depth, pitch and changes on seven tags. No files redistributed. |
| 2026-12-21 | @Oyshoboy · [#525](https://github.com/DenisSergeevitch/whales2human/pull/525) | [T-525](theories/current/side-roll.md) | Reuse [T-336](theories/failed/three-click-pitch.md) inputs. [SP1](#sp1-retagged-openings) timing, roles, pulses and cross-tag audit, [S01](#s01-dominica-dialogues) agreement, [S06](#s06-depth-and-posture) posture, motion history and bank runs. Derived scores only. |
| 2026-12-21 | @Oyshoboy · [#526](https://github.com/DenisSergeevitch/whales2human/pull/526) | [T-526](theories/current/spacing-change.md) | Reuse [S01](#s01-dominica-dialogues) dialogues as in [T-52](theories/failed/regularity.md). Seven development dates, roles, REC, onsets and gaps for credit checks, three-gap CV changes, histories and local rotations. Reuse [S06 v2](#s06-depth-and-posture) from T-52 for prior pressure and pitch changes on 106a, 119a, 061b, 078a, 085a and 090a in a post hoc check. No source rows distributed. |
| 2026-12-21 | @Oyshoboy · [#528](https://github.com/DenisSergeevitch/whales2human/pull/528) | [T-528](theories/current/doublets.md) | Reuse [S101B](#s101b-buzz-tables) audited starts and overlap durations and [S148M](#s148m-norwegian-minute-records) UTC origins, counts, depth and fluke rates for 199a/b/c and 182a/b, 186a/b. Compare 30 s repeat probabilities. No original rows shared. |
| 2026-12-21 | @SergeyRolich · [#530](https://github.com/DenisSergeevitch/whales2human/pull/530) | [T02 Arrival clarity](theories/current/arrival-level.md) | Reuse [S04](#s04-may-recordings) from [#7](https://github.com/DenisSergeevitch/whales2human/pull/7) and [#202](theories/failed/sensor-shape.md). Use first-sheet focal flags and times and 60 kHz FLAC windows for local RMS, opening forecasts and rotations on the 27 launch clips. Use three additional overlapping views only for source and timing checks. No originals redistributed. |
| 2026-12-21 | @Takexito · [#532](https://github.com/DenisSergeevitch/whales2human/pull/532) | [T-532 Prolonging an entered coda](theories/current/prolong.md) | Reuse [S19A](#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant 2026; DSWP recordings) on all 23 tag views: `Tag`, `REC`, `Whale`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal` and `codaNUM2018`. Click times are rebuilt as exact integers (1e-22 s). `REC` and `Whale` only define local other-voice rows; no identity is inferred. We build cross-view duplicate flags, click-level stop steps of wearer codas, the entry cue and a within-cluster rotation of the other voices, and fit a ridge logistic model. `Name`, IPIs, `Bout`, `Duration`, coda types and the prepared pair columns are not used. Reuse only the `Date` column of [S01](#s01-dominica-dialogues) `DominicaCodas.csv` (Sharma et al. 2024), joined on `codaNUM2018`, to date each tag. Hashes in [prolong.sha256](experiments/prolong.sha256), the same bytes as the shared inventory. No source rows are redistributed; only derived counts are published. No new external material. Revised after review (post hoc, `experiments/prolong_review.py`): the same S19A file now also supplies `IPI1`–`IPI40`, read only to apply the [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) pulse-interval rule to first entries (same voice vs other), and `guy_coda_type`, read only for a coda-type × click diagnostic. No identity is inferred from either. No new data or external material. |
| 2026-12-21 | @Waland2 · [#533](https://github.com/DenisSergeevitch/whales2human/pull/533) | [T-533](theories/failed/overhang.md) | Reuse [S19A](#s19a-retagged-deployment) from T-403 for starts, tag, REC, roles, counts, gaps and pulse intervals, including alternate views for disputed credits. Reuse [S04](#s04-may-recordings) first sheets, focal flags, marked times and IPI on the 27 launch workbooks plus three alternate views for conflicts. Check local pulse energy and full-scale samples on 13 FLACs. Reuse [S06](#s06-depth-and-posture) v2 `p`, `pitch` and `fs` from T-336 for prior movement on seven development tags. [Files and hashes](experiments/README.md#overlapping-codas-and-the-next-start). [SP3](#sp3-attribution-methods) and [T-403](theories/failed/size-reply.md) informed pulse checks. Only original code and derived summaries shared. |
| 2026-12-21 | @weals-theater · [#534](https://github.com/DenisSergeevitch/whales2human/pull/534) | [T-534](theories/current/switch-transfer.md) | Gubnitsky et al. [S04](#s04-may-recordings), 30 worksheets from May 2018 (marks, size, Focal, IPI) and seven #202 FLACs for timing, clipping and lag checks. Assayag et al. [S19A](#s19a-retagged-deployment) sw103a marks, Focal and IPI1–40. Check sw103a IDs and an extra mark in Gero and DSWP [S81A](#s81a-april-annotations). Historical #497 replay of Sharma et al. [S01](#s01-dominica-dialogues) with S19A. No raw data included. |
| 2026-12-21 | @SergeyRolich · [#538](https://github.com/DenisSergeevitch/whales2human/pull/538) | [T02 Paired tempo](theories/current/paired-pull.md) | Reuse [S04](#s04-may-recordings) from [#202](theories/failed/sensor-shape.md) and [#7](https://github.com/DenisSergeevitch/whales2human/pull/7). Match sw140a/b first sheets and verify peaks, compare spectral ratios and forecast third clicks on seven clips. Use remaining May 20 sheets only to challenge uniqueness. No originals redistributed. |
| 2026-12-21 | @kolascoco · [#540](https://github.com/DenisSergeevitch/whales2human/pull/540) | [T-540](theories/current/coda-order.md) | Reuse [S82R](#s82r-recording-identifiers) and [S01](#s01-dominica-dialogues) from [T-82](theories/failed/later-repertoire.md). S82R allcodas supplied focal assignments, dates, bouts, noise eligibility, onsets, durations and gap orders. S01 resolved abbreviated recording names only. No source rows included. |
| 2026-12-21 | @weals-theater · [#541](https://github.com/DenisSergeevitch/whales2human/pull/541) | [T-541](theories/current/companion-links.md) | Reuse Sharma et al. [S01](#s01-dominica-dialogues) timing, counts, roles and catalogue dates, Jacobs et al. [S06](#s06-depth-and-posture) v2 depth and pitch on 20 tags and Assayag et al. [S19A](#s19a-retagged-deployment) onset, count, REC and catalogue keys. Audit alignment at [#539](https://github.com/AnvarBakiyev/whales2human/tree/f298f3959ff75671011f234d63d9197052c7bce9), reuse #297 links, reproduce #513 prefixes and check the recording-scoped time key and date contrasts. No data redistributed. |
| 2026-12-21 | @weals-theater · [#542](https://github.com/DenisSergeevitch/whales2human/pull/542) | [T-542](theories/failed/level-duration.md) | Reuse Gubnitsky, Mevorach, Gero, Gruber and Diamant [S04](#s04-may-recordings) roles, voltage and click marks in 27 launch sheets plus three alternate views. Check 27 primary mono recordings and derive peak-to-peak ranges around earlier marks in the 11 with eligible forecasts. [Files and hashes](experiments/README.md#received-level-and-coda-duration). Original folder terms apply. No recordings or worksheets included. |
| 2026-12-21 | @hikkamisama [#543](https://github.com/DenisSergeevitch/whales2human/pull/543) | [T02 · Onset timing](theories/failed/onset.md) | Reuse [#19](https://github.com/DenisSergeevitch/whales2human/pull/19) and [#108](https://github.com/DenisSergeevitch/whales2human/pull/108) inputs. Screen duplicate wearer credits on seven [S01](#s01-dominica-dialogues) dates. Reconstruct starts and click histories from local roles and gaps, score returns on those dates and [S19A](#s19a-retagged-deployment) sw103a plus two [S04](#s04-may-recordings) dates. Follow-up uses all nine views on the six [F04](theories/failed/dive-state.md) dates for credit screening, S19A focal IDs to check repeated wearers, [S81A](#s81a-april-annotations) REC prefixes for inventory and [S05](#s05-birth-encounter) onset, interval and role fields for a timing-only control following [#159](theories/failed/third-click.md). [Scoring inputs and hashes](experiments/onset-sources.tsv). |
| 2026-12-21 | @Waland2 · [#546](https://github.com/DenisSergeevitch/whales2human/pull/546) | [T-546](theories/current/variety-next.md) | Reuse [S01](#s01-dominica-dialogues) catalogue types, recording sections and disputed credits, [S19A](#s19a-retagged-deployment) local roles, times, gaps and type check, and [S06](#s06-depth-and-posture) v2 depth and pitch on [15 tags](experiments/README.md#variety-in-four-calls) for a switch forecast. [S27G](#s27g-gero-thesis) via [#26](theories/failed/listener-tempo.md) identifies Tweak for a coverage check only. Adapt [#27](https://github.com/DenisSergeevitch/whales2human/pull/27)'s variety measure. No source files included. |
| 2026-12-21 | @Waland2 · [#547](https://github.com/DenisSergeevitch/whales2human/pull/547) | [T-547](theories/current/buzz-within.md) | Reuse [S148M](#s148m-norwegian-minute-records) and [S160W](#s160w-norway-2019-paired-tags) via [T-368](theories/failed/buzz-direction.md) for [minute histories and baseline masks](experiments/README.md#where-forecasts-were-excluded). Split the [S368P](#s368p-buzz-direction-comparison) forward comparison by depth stretches. [S95T](#s95t-norway-deployment-clocks), [S101T](#s101t-paired-tag-times) and [S164F](#s164f-double-deployments) for wearer assignments and exclusions. [S547P](#s547p-pair-selection) motivated the focus on 241. No raw records redistributed. |
| 2026-12-21 | @zelibobi4 · [#549](https://github.com/DenisSergeevitch/whales2human/pull/549) | [T-549](theories/current/search-pitch.md) | Reuse [S148M](#s148m-norwegian-minute-records) as in [T-216](theories/failed/regular-time.md). Same seven tags and fields, align baseline minutes by Start_UTC, derive pitch magnitudes and histories, predict search duration and posture. Reuse [S95T](#s95t-norway-deployment-clocks) and [S101T](#s101t-paired-tag-times) for distinct animals and timing via T-216. No raw records redistributed. |
| 2026-12-21 | @Waland2 · [#550](https://github.com/DenisSergeevitch/whales2human/pull/550) | [T-550](theories/current/contact-split.md) | Reuse [T-237](theories/failed/newborn-contact.md) inputs. [S05](#s05-birth-encounter) Fig. 2 for sex and kinship, Fig. 6 for approximate origins, workbook and CSV for CETI23-282/283 timings, five-click shapes and competing marks. [S237M](#s237m-newborn-contacts) Figs. S8B/D and 4E for individual contacts, times and distance checks. [S24G](#s24g-identity-cues) for rhythm context only. |
| 2026-12-21 | @KarimovDev · [#551](https://github.com/DenisSergeevitch/whales2human/pull/551) | [T-551](theories/failed/turn-timing.md) | Reuse [T-13](theories/failed/recipient-turn.md) development data on seven dates. [S01](#s01-dominica-dialogues) supplied clicks, local roles and activity. [S19A](#s19a-retagged-deployment) supplied onset, REC, intervals, focal and IDN checks across deployments. [S06 v2](#s06-depth-and-posture) supplied 10 Hz heading, pitch, roll and pressure for net rotation and forecast history on seven tags. [S90M](#s90m-orientation-methods) gives orientation caveats. Timing and angle convention follow [@lazarevtill's #429](https://github.com/DenisSergeevitch/whales2human/pull/429). [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/551#pullrequestreview-6438652301) independently recounted the results and identified shared openings. No new dataset. [Inputs](experiments/inputs.sha256) unchanged. No traces or source tables included. |
| 2026-12-21 | @weals-theater · [#552](https://github.com/DenisSergeevitch/whales2human/pull/552) | [T-552](theories/failed/before-joining.md) | Reused [Assayag et al. S19A](#s19a-retagged-deployment) marks, pulse spacing and roles with [Sharma et al. S01](#s01-dominica-dialogues) dates for the [#548](https://github.com/DenisSergeevitch/whales2human/pull/548) intervals, matched returns, same-voice comparisons and prefix audit. After [review](https://github.com/DenisSergeevitch/whales2human/pull/552#pullrequestreview-6438825768), tabulated cued and uncued transitions by prior overlap and checked mixed date formats on the same S01 and S19A files. Applied [#2 placements](experiments/recipient/wham.csv) and [the #465 delay method](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7904556802) to 47 sw061b [DSWP / Paradise et al. S07](#s07-wham-clips) files at a2e5d6d ([hashes](experiments/lead-runs/clips.sha256)), then compared phase for one pair. Reused recordings, no source files copied. |
| 2026-12-21 | @weals-theater · [#553](https://github.com/DenisSergeevitch/whales2human/pull/553) | [T-553](theories/failed/surface-budget.md) | Isojunno, 2005 and 3S teams [S148M](#s148m-norwegian-minute-records) for training. Lam et al. [S101T](#s101t-paired-tag-times) Table 3.8 via T-179 for 2017 cutoffs. Wensveen et al. [S160W](#s160w-norway-2019-paired-tags) for four test groups. Use minute starts, depth, stroke counts, buzz flags and study masks to forecast shallow samples after ascent. Kvadsheim et al. [S164F](#s164f-double-deployments) for duplicate exclusions per [#164](https://github.com/DenisSergeevitch/whales2human/pull/164) and proximity context via [#401](https://github.com/DenisSergeevitch/whales2human/pull/401). [Replay](experiments/README.md#one-forecast-per-ascent). No raw data. |
| 2026-12-21 | @weals-theater · [#554](https://github.com/DenisSergeevitch/whales2human/pull/554) | [T-554](theories/failed/two-depth.md) | Wensveen et al. and the 3S team [S160W](#s160w-norway-2019-paired-tags) released UTC minute starts, first depth and mask counts on 248a/b and 250a/b. Compare paired crossing intervals and shallow counts in all phases. Kvadsheim et al. [S164F](#s164f-double-deployments), Table 3.1 note 1 and Figures 3.8–9 for device assignment following [#164](https://github.com/DenisSergeevitch/whales2human/pull/164). [Replay](experiments/README.md#two-depth-records-on-one-whale). No tracks or report pages included. |

For a new entry use the date, owner, linked PR number, experiment ID, linked source IDs and exact use. Record new inputs, reuse and corrected credit explicitly. For a change that uses no research source, state what changed and write “No new data or external material.” A proposal distinguishes planned sources from those already used.

## Which recordings overlap

Use the [version checks](experiments/README.md#check-input-versions) to identify files. Use the field encounter, timestamps and source history to decide which observations belong together. The [launch list](experiments/launch-files.txt) selects 44 paths from the [shared checksums](experiments/inputs.sha256). The shared file also covers later releases, including two paths for the same retagged table. A **44/44** result verifies only those files. The [use log](#use-log) also covers later analyses with their own inputs.

| Sources | Launch files in the manifest | What to keep together |
| --- | ---: | --- |
| [S01](#s01-dominica-dialogues) and [S06](#s06-depth-and-posture) | 2 CSVs and 12 tag files | Aligned dialogue and sensor measurements describe the same events. Keep all views of a date together. The 12 W02 tag files cover the [seven development dates](experiments/README.md#which-recordings-count). The six later dates were already scored in [F04](theories/failed/dive-state.md). |
| [S06](#s06-depth-and-posture) and [S19A](#s19a-retagged-deployment) in [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) | Outside launch | The extra tag file `sw16_103aprh10.mat` and the sw103a reannotation cover one deployment on 12 April 2016. Other S19A tracks reuse S01 recordings. The [movement replay](experiments/README.md#entry-and-movement) checks both additional files separately. |
| [S06](#s06-depth-and-posture) in [#43](https://github.com/DenisSergeevitch/whales2human/pull/43) | Outside launch | The [30 multichannel WAV files](experiments/vertical.sha256) come from deployment 1 of the separate vertical array on 13 April 2018. Keep channels and files from this deployment together. See the [array replay](experiments/README.md#vertical-array). |
| [S02](#s02-pacific-codas) and [S03](#s03-galapagos-codas) | 1 CSV each | Both include Galápagos recordings. Their recorded years are disjoint in these releases (1978–2017 vs 2023). This does not establish different individuals. See the date exceptions below. |
| [S04](#s04-may-recordings) | 27 workbooks | Two dates, 20 and 23 May 2018. Keep tags and excerpts from each date together. The [worksheet list](experiments/README.md#other-recordings) omits three overlapping views. The [W03](discoveries/paired-starts.md) reassignment of sw140b 27 uses the same recording. The [audio files for #7](experiments/may-audio.sha256) are outside the launch check. |
| [S05](#s05-birth-encounter) | 1 CSV | All 17 segments on 8 July 2023 represent one encounter. [Newborn contact](experiments/README.md#newborn-contact) pairs the same annotations with [S237M](#s237m-newborn-contacts). The manuscript is outside the launch set. |
| [S07](#s07-wham-clips) | No audio | [W04](discoveries/fourth-click.md#how-the-conclusion-could-change) used clip `1301.wav` to reconstruct S01 dialogue row 110. Keep both versions of this call in the same split. |
| [S08](#s08-hawaiian-array) and [S09](#s09-whalesonic) | No audio | Group S08 channels and minutes by field encounter. Multiple S09 buoys received the same event in the [Norway example](theories/failed/rapid-invitation.md#norway). |

[S10](#s10-crow-study), [S11](#s11-cover) and [S12](#s12-autoresearch) credit the inspiration, illustration and workflow. They supply no whale observations.

**Pacific date exceptions.** Counting the header as row 1 in [S02 version 2](#s02-pacific-codas), rows 21927–21962 have only `1992` in `date`. Row 19264 has `date=1986-06-03` and `year=1987`. None of these 37 rows met the [W01 opening rule](discoveries/closing.md#try-it-by-ear-or-by-hand). Preserve the source values. For new date-based splits, explain how you handle these uncertainties before scoring.

## S01 Dominica dialogues

**Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas**, with Project CETI and the Dominica Sperm Whale Project. [Contextual and combinatorial structure in sperm whale vocalisations](https://doi.org/10.1038/s41467-024-47221-8), *Nature Communications* (2024). [Versioned repository](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e).

The paper's contribution statement credits Shane Gero and the Dominica Sperm Whale Project team with data collection and original annotation, and Sharma, Gero and the team with data curation. Its methods say photo-identification, angle of arrival, channel delay, centroid frequency and inter-pulse interval supported speaker assignment and duplicate screening. Those labels remain retrospective annotations, not independent proof of identity or hearing in this reanalysis.

- [sperm-whale-dialogues.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) supplies timing, deployment and local role labels. SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
- [T-392](theories/current/extra-click.md) reads Sharma et al.’s [ornaments.p](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/ornaments.p) as 3,840 literal flags in dialogue row order, SHA-256 `8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d`. We inspected [5-ornament.ipynb](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/code/5-ornament.ipynb) at that revision as text and independently implemented the change count. Related reproduction by @vdor in [#115](https://github.com/DenisSergeevitch/whales2human/pull/115). Separate permission to redistribute flags or code is unclear. Link only.
- [DominicaCodas.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv) supplies the older 2005–2012 subset in W04. SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
- The article carries [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). At the pinned revision the repository contains no LICENSE file or standalone dataset license, so separate table and code terms are not explicit. We link to its files and do not bundle them. The replay scripts use the seven development dates in [the methods](experiments/README.md#which-recordings-count). F04 preserves the original one-time score on six later dates.

- [T01](theories/current/one-minute-departure.md) reuses the spent F04 dates. The [Zenodo copy](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0 and has the same dialogue CSV checksum.

[T-428](theories/current/dive-depth.md) reads only `codaNUM2018` and `Date` from `DominicaCodas.csv` to date each S19A tag by the most common date of its codas.

[T-435](theories/failed/overlap-tempo.md) reads only `codaNUM2018` and `Date` from `DominicaCodas.csv` to date each S19A tag by the most common date of its codas. Its [prior-work section](theories/failed/overlap-tempo.md#prior-work) also cites the Sharma et al. paper for "rubato" and its matching between whales in exchanges. That section names it as a rival the test does not address (citation only, added after review by @siriusfreak; no further data used).
[T-446](theories/current/audience-identity.md) reads only `codaNUM2018`, `Date` and `Clan` from `DominicaCodas.csv`. It dates each S19A tag and assigns its clan by the most common value among the tag's joined codas. Its post hoc section check reads only `REC` and `TsTo` from `sperm-whale-dialogues.csv`, for the sw061b002/003/004 rows, to show that S19A's truncated `sw061b00` label does not affect the analysis.

## S02 Pacific codas

**Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues**, including the Pacific field and archive teams credited in [Evidence from sperm whale clans of symbolic marking in non-human cultures](https://doi.org/10.1073/pnas.2201692119), *PNAS* (2022). See the [complete author and contributor list](https://pmc.ncbi.nlm.nih.gov/articles/PMC9478646/).

[OSF project](https://osf.io/ae6pd/) · [Pacific table, version 2](https://osf.io/download/9hwmj/?version=2) · [Data dictionary and correction](https://osf.io/download/2jhd4/). We use the intervals for all eligible rows in `pacific_coda_data.csv`, including longer sequences outside the paper's main classification. SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. The archive's November 2022 correction concerns duration. We sum the intervals ourselves. No separate dataset license was apparent in the project metadata. Retrieve from OSF.

## S03 Galapagos codas

**Gašper Beguš**, depositor of [Spectral properties of sperm whale coda vowels off Galápagos Islands, Ecuador](https://osf.io/xbaur/) (2026). [CSV](https://osf.io/download/tgn2u/) named `codasp.galapagos.20260423.csv`. We use dates and intervals only, independently of the vowel categories. SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`. No separate dataset license was apparent in the project metadata. Retrieve from OSF. The archive is separate from S02, which itself contains some Galápagos recordings.

## S04 May recordings

**Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant**. [Automatic detection and annotation of eastern Caribbean sperm whale codas](https://doi.org/10.1038/s41598-025-97009-z), *Scientific Reports* (2025), article [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). [Annotation worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K) and [audio](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE).

The paper credits Gubnitsky and Diamant with detector and annotator conception, Gubnitsky with data processing, Mevorach with CETI data collection and manual annotation, and Gero with DSWP fieldwork plus collection, annotation and curation of the DSWP dataset. It also credits the crews of R/V Balaena and the DSWP team for data collection, curation and annotation across 15 years. In the authors' schema `Focal` marks the tagged whale; here it is only an annotation role, not independent proof of identity or hearing.

May 20 and 23, 2018. The public annotation folder lists 30 `.xls` worksheets; the [launch inventory](experiments/README.md#other-recordings) selects 27 and omits overlapping views `sw140b_Coda_19`, `_21` and `_26`. The selected file SHA-256 values are recorded in [inputs.sha256](experiments/inputs.sha256). W03 uses an acoustic reassessment of `sw140b_Coda_27`. We preserve the distinction between the recording and its original labels. The fixed May transfer in [#33](https://github.com/DenisSergeevitch/whales2human/pull/33) reads only `Sheet1`, excludes the entirely blank-role worksheets `sw140b_Coda_7`, `_8`, `_28`, `_30`, `_31`, `_33`, `_36` and `_38` plus source-uncertain `sw140b_Coda_27` and `sw143a_Coda_8`, and, in the documented post-pilot correction made before batch scoring, strips only leading and trailing whitespace from the first five header cells before exact comparison. The plan records that no outcome informed a threshold or panel change. No audio or spreadsheets are included here.

The public listings are titled `Haifa_Annotations` and `recs` and expose matching worksheet and audio stems. The unauthenticated folder pages checked on 2026-12-20 did not display an owner statement, versioned release note, separate license or dataset-specific reuse terms. Do not treat the article license as a blanket license for those external files; retrieve originals from the linked folders and keep them outside the public tree.

[T-202](theories/failed/sensor-shape.md) uses the 20 May 2018 Dominica tags, sw140a clips 2, 3, 15, 16 and sw140b 19, 21, 26. The b clips are deliberately excluded in the launch sample. [Fourteen input hashes](experiments/sensor-shape.sha256) cover the first-sheet workbooks and 60 kHz mono FLACs. We matched marked click intervals and focal flags and calculated spectral distances on paired recordings. No separate dataset license identified in the folders. Obtain originals from the research team’s links above. No recordings or worksheets included.

[PR #7](https://github.com/DenisSergeevitch/whales2human/pull/7) uses the corresponding 27 mono 60 kHz FLAC files from the same team's [audio archive](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE). The [audio hashes](experiments/may-audio.sha256) supplement the launch worksheet manifest. The analysis searches filtered waveforms for similar pulses. We found no separate license for the folder and provide only code and derived measurements.

The [May audit](theories/failed/may-opening.md) credits the Dominica Sperm Whale Project for field recordings and Gubnitsky and colleagues for the released annotations. It uses coda sizes, focal flags, inter-pulse intervals and click times with mono 60 kHz audio. Separate file terms were unclear. We link to the original folders and include our analysis only.

[T-215](theories/failed/spectral-change.md) repeats the [#202](https://github.com/DenisSergeevitch/whales2human/pull/202) timing links on the 20 May 2018 tag clips (sw140a 2, 3, 15, 16 and sw140b 19, 21, 26). [Input hashes](experiments/spectral-change.sha256) cover seven workbooks and seven mono FLAC files. We compare spectral changes across the first three marked clicks in each view. No separate dataset license identified in the public folders. Retrieve originals from the links above. No audio or workbooks included.

[W03 follow-up](theories/failed/inside-opening.md) in [#233](https://github.com/DenisSergeevitch/whales2human/pull/233) uses the
Dominica Sperm Whale Project recordings and Gubnitsky et al. annotations.
The [table manifest](experiments/lead-runs/inputs.tsv) pins the 27 launch
sheets, the S01 dialogue CSV and full S19A CSV. Use S19A for the seven
development views to check assignments and for sw103a on 12 April 2016
to score later calls. The [audio manifest](experiments/lead-runs/may-mono.tsv)
pins `sw140b_Coda_25.flac` (opening peaks) and `sw140b_Coda_27.flac`
(peak search, timing and shape comparisons). The separation by received
level and candidate timings are our own reconstruction. No separate
S04 dataset license identified. Link only. No recordings or original
tables redistributed.

[T-343](theories/failed/identified-floor.md) reuses the first worksheets of sw140b 11, 12, 13, 14 and 25 and sw143a 1–9 for confirmation on two May 2018 dates. Use focal labels and click times to test both calling directions. Skip sw140b 7, 8, 28, 30, 31, 33, 36 and 38 because Focal is empty on every row. The plan excludes 19, 21, 26 and 27. See the [input hashes](experiments/inputs.sha256). No workbooks included.

[T-404](theories/failed/reply-gap-marks.md) checks the audio for codas missing from the worksheets. It reads the first worksheets and the 19 FLAC files with focal labels (sw140a 2, 3, 15, 16; sw140b 11, 12, 13, 14, 25, 27; sw143a 1–9), byte-identical to [may-audio.sha256](experiments/may-audio.sha256). We band-pass 2–24 kHz and use amplitude peaks only. The description of the annotation detector (7 s buffers, at most 20 transients) comes from the paper's Methods. No audio or workbooks included.
[T-516](theories/current/may-own-cycle.md) in [#516](https://github.com/DenisSergeevitch/whales2human/pull/516) reads the first sheet of the 27 launch worksheets (same hashes as [inputs.sha256](experiments/inputs.sha256)) and, for the cross-view duplicate screen only, sw140b 19, 21 and 26 (hashes in [sensor-shape.sha256](experiments/sensor-shape.sha256)). It uses `Coda size`, `Focal` and the click arrival times. The sheets carry no date. We take 20 and 23 May 2018 from the source record above and the tag names (day of year 140 and 143), and check that convention against [S01](#s01-dominica-dialogues) `Date` joined through [S19A](#s19a-retagged-deployment) `codaNUM2018`. No worksheets or rows are included.

## S05 Birth encounter

**Yaniv Aluma, Zethra Baron, Ricardo Barrett, Courtney Baumgartner, Gašper Beguš and colleagues**, Project CETI, the Dominica Sperm Whale Project and the University of Haifa annotation team. [Description of a collaborative sperm whale birth and shifts in coda vocal styles during key events](https://doi.org/10.1038/s41598-025-27438-3), *Scientific Reports* (2026). [Full credits and supplements](https://pmc.ncbi.nlm.nih.gov/articles/PMC13022504/).

The [Haifa annotation CSV](https://drive.google.com/file/d/15y5Yt0IKtH9wzFNWkyzNdDUnhp-a62Kn/view) corresponds to the first supplementary workbook. The 17 segments represent one encounter on 8 July 2023. SHA-256 `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7`. The paper has a CC BY-NC-ND 4.0 notice. We link to the source files and report aggregate calculations.

The [T-11 audit](theories/failed/overlap-audit.md) checked all 5,731 rows against
[supplement 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM1_ESM.xlsx),
SHA-256 `b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625`.
Segment, local number and reconstructed times agree. The two formats
contain the same automated annotations. No separate workbook license
assumed. No source rows or audio redistributed.

[T-88 correction](theories/failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test) · We compared the recording, number, start and interval fields with the [original supplementary workbook](https://media.springernature.com/full/springer-static/esm/art%3A10.1038%2Fs41598-025-27438-3/MediaObjects/41598_2025_27438_MOESM1_ESM.xlsx), SHA-256 `b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625`. The [S04 detector paper](#s04-may-recordings) provides context. We found no evidence that a repeated number links one caller across separate calls. The check uses the same annotations in two formats.

[T-237](theories/failed/newborn-contact.md) uses the S05 CSV and
Aluma et al. Figure 6 for approximate recording origins. The
[workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM1_ESM.xlsx)
in PMC13022504.1 has SHA-256 `b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625`.
Export the active sheet after the title. Same file as
[#226](https://github.com/DenisSergeevitch/whales2human/pull/226).

[T03](theories/current/birth-layers.md) checks an exact CSV export
from row two onward and compares gaps using TfS, SegmentWhale,
Recording and 39 interval fields. Same annotations and terms.

[T-320](theories/failed/age-distance.md) reuses Aluma et al. (2026),
[family history, Figure 2 and post-birth timeline](https://pmc.ncbi.nlm.nih.gov/articles/PMC13022504/#Fig2)
for age classes, birth time and pilot-whale context. Use Figure 6 via
[T-237](experiments/newborn-contact-plan.md) for approximate origins.
Use the same workbook and CSV above, Recording, TfS and up to 39 gaps in
CETI23-282, 283 and 292 to reconstruct prefixes and flag competing
marks. No separate workbook license assumed. No source rows included.
The fractional clock check follows @TeaOwl’s
[T-322](https://github.com/DenisSergeevitch/whales2human/pull/322)
timing question with a separate implementation for relative distance.

[T-550](theories/current/contact-split.md) also uses the family history
and synchronization methods from [Aluma et al. 2026, PMC13022504.1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/PMC13022504.1.pdf),
SHA-256 `3885f619b8f3d084bed29b8b6d3d0c1abf8f3e3619941f39a1756eb15040b0d8`.
Use the same workbook and annotation export as T-237. Credits and
terms above. The rhythm test and clock comparisons are ours.

## S06 Depth and posture

**Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen**. [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), *Journal of Experimental Biology* (2024). [Mendeley Data, version 2](https://doi.org/10.17632/msvscjgtfp.2), 6 February 2024, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

We aligned 10 Hz pressure and orientation measurements with S01. We filtered depth, estimated earlier descent speed and coded future shallow visits. [Dive decisions](experiments/dive-events.csv) are our derived classifications. No original sensor traces are included. The [replay instructions](experiments/README.md#dive-forecasts) identify the files and processing.

[T-37](theories/current/entry-motion.md) uses tag-frame acceleration A, pitch and pressure for the seven selected S01 wearers and adds `sw16_103aprh10.mat` from the same v2 archive, SHA-256 `5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d`. We computed short-window movement summaries, aligned by file seconds, without redistributing measurements.

The [W03 array test](theories/failed/vertical-order.md) uses the same team's separate vertical array in the v2 release, all 30 deployment 1 multichannel WAV files from 13 April 2018. [Input names and SHA-256](experiments/vertical.sha256). The [published methods, pp. 3–4](https://marinebioacoustics.wordpress.com/wp-content/uploads/2024/02/jacobsetal2024.pdf#page=4) describe five hydrophones spaced at 20 m. The BELLHOP model uses a World Ocean Atlas water profile. Its 1,536 m/s value applies to **seafloor sediment**. We borrowed the number as a fixed benchmark for [our timing comparison](theories/failed/vertical-order.md#what-speed-does-the-bound-assume). The array water speed remains unverified here. Filtering, pulse matching, timing bounds and exclusions are ours. No source audio included.

[T-297](theories/current/pair-range.md) uses depth `p` only, at the first and last link of each calling bout, from the W02 files for 078a, 078c, 090a, 090b, 119a and 119b plus `sw15_091aprh10.mat` (SHA-256 `f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e`) and `sw15_091bprh10.mat` (SHA-256 `b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853`) from the same v2 archive. Indexes are floored to the last sample at or before each tag-clock time.
[T-362](theories/current/deep-rise.md) uses 10 Hz pressure from 13 S06 v2 tags for trailing depth, vertical speed and rise outcomes. A post hoc extension adds 061b, 085a and 114b with W02 release flags, and a second one adds `sw15_097aprh10.mat`, `sw16_115bprh10.mat` (SHA-256 as pinned in [recipient-pace.sha256](experiments/recipient-pace.sha256)) and `sw14_114aprh10.mat` (SHA-256 `f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51`, first pinned in [inputs.sha256](experiments/inputs.sha256) by #362), same v2 archive. No traces included.

[T-58](theories/current/spectral-entry.md) uses pressure and pitch at 10 Hz for seven W02 development tags and `sw16_103aprh10.mat` from the same v2 archive, SHA-256 `5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d`. We computed levels and two-second changes, aligned by file time.

The [pitch-motion replay](experiments/README.md#pitch-motion) uses pressure, pitch, roll and heading on seven of those tags and [`sw16_103aprh10.mat`](https://data.mendeley.com/datasets/msvscjgtfp/2/files/7afdebfe-4510-4aac-b3ce-c891c653445e) from the same version. [Checksums](experiments/inputs.sha256) cover all eight. We calculated the movement summaries and forecasts.

[Prior depth and a long stay](theories/current/calf-stay.md) uses 15 of
the same team's v2 records for 2014–16, including 12.5 Hz pressure
on 133b. [Files and hashes](experiments/calf-stay.sha256). Read p,
fs and pitch where available. We estimate excursions, vertical motion,
pitch summaries and time scales using the published nominal sound speed.
S01 provides coda times and roles, S19A checks corrected starts on 133a/b.
[T-417](theories/current/quiet-recruit.md#coverage-checks-after-review-post-hoc-descriptive) reads only 10 Hz pressure `p` from `sw15_061bprh10.mat` (v2, SHA-256 `3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861`) in a post-hoc check proposed by @vezmenov. It takes the sample at floor(10 t) on the nominal tag clock, with no offset check, and counts grid points deeper than 500 m.

T-85 uses twelve 10 Hz orientation and depth files for the [original and
paired forecasts](experiments/README.md#pulse-spacing-and-turns), including
the same [2016 tag](experiments/pulse_turn_5s.sha256) used in
[T-37](theories/current/entry-motion.md). In a separate
[measurement check](experiments/README.md#pulse-lag-in-synchronized-audio)
we filtered channels 3–5 of all 30 [W03 array files](experiments/vertical.sha256) from 13 April
2018, matched leading sounds and compared autocorrelation peaks. Each
file matched its v2 SHA-256. [Grouped digests](experiments/pulse_array.py)
pin the two subsets. No recorder samples are redistributed.

The [134 review windows](experiments/recipient/windows.csv) in [PR #2](https://github.com/DenisSergeevitch/whales2human/pull/2) are file-time intervals derived from S06 v2 pressure (10 or 12.5 Hz) with a finite pitch coverage check. We applied the release buffers where known, filtered depth, marked exits and merged overlapping or touching intervals. Credit Jacobs et al. (2024), [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No sound or raw traces included.
[T-244](theories/failed/vowel-move.md) reads depth `p`, `pitch` and `fs` from the v2 files for 119a, 119b, 078a, 078b, 078c, 090a, 090b, 091a, 091b, 133a and 133b. `sw15_091aprh10.mat` SHA-256 `f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e`, `sw15_091bprh10.mat` `b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853`, `sw16_133aprh10.mat` `06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261` and `sw16_133bprh13.mat` (12.5 Hz) `83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3`. These match the hashes listed by the Mendeley API. It aligns them to S19A tag seconds and computes 10 s depth changes and 5 s pitch changes after each coda. No sensor values are redistributed.
[T-325](theories/failed/paired-stay.md) uses `p` and `fs` from the 13 pair-date 10 Hz files listed in the use log. It adds SHA-256 values for `sw15_091aprh10.mat`, `sw15_091bprh10.mat`, `sw15_100aprh10.mat` and `sw15_100bprh10.mat` to [inputs.sha256](experiments/inputs.sha256). The 2016 files `sw16_133aprh10.mat` and `sw16_133bprh13.mat` (12.5 Hz) were excluded before scoring. No sensor traces are included.

For [T-103](theories/failed/turn-reversal.md) we used seven launch files and one additional deployment from the same release. The [replay](experiments/README.md#turn-reversal) lists them. SHA-256 for `sw16_103aprh10.mat` is `5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d`.

[T-211](theories/failed/long-return.md) uses the twelve [W02 files](experiments/inputs.sha256)
for the caller replay, eleven of those for listener selections and six
[additional 10 Hz files](experiments/long-return.sha256) from the same v2
release. 103a overlaps T-37. We used 091b, 097a, 100b, 115b and 133a for
the descriptive [F04](theories/failed/dive-state.md) date check. No sensor
traces redistributed.

[T-329](theories/failed/dialect-turn.md) uses pressure, pitch, heading
and sample rates for [14 views](experiments/README.md#t-329-regional-rhythm-and-turning).
We computed angles between successive one-second orientations.
See [launch hashes](experiments/inputs.sha256) and [additional files](experiments/lead-runs/motion.tsv).
The remaining file is `sw16_115bprh10.mat`, SHA-256
`e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274`.

[T-426](theories/current/stroke-pause.md) ([#426](https://github.com/DenisSergeevitch/whales2human/pull/426)) reads depth, pitch and the sample rate from 21 of the v2 `prh` files, including `sw16_103aprh10.mat` (`5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d`), added after @vezmenov's review for the later dates only ([hashes](experiments/stroke-pause.sha256)). Two of these record at 12.5 Hz. We filtered pitch forward only (0.10–0.35 Hz) to mark tail strokes, and read depth and posture at or before each coda end. Credit Jacobs et al. (2024), [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No raw traces included.

[T-428](theories/current/dive-depth.md) reads `p` and `fs` from the 23 v2 `prh` files pinned in [dive-depth.sha256](experiments/dive-depth.sha256) (10 Hz, 12.5 Hz for 133b and 134a). These include `sw16_103aprh10.mat`, SHA-256 `5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d`, and `sw14_114aprh10.mat`, SHA-256 `f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51`. Both were added after review. It finds descents past 100 m that start shallower than 10 m and records each dive's maximum depth and duration and the descent speed over the 30 s before the 100 m crossing.

## S07 WhAM clips

**Orr Paradise, Pranav Muralikrishnan, Liangyuan Chen, Hugo Flores García, Bryan Pardo, Roee Diamant, David F. Gruber, Shane Gero and Shafi Goldwasser**. [WhAM](https://arxiv.org/abs/2512.02206), NeurIPS 2025. Audio collected by the [Dominica Sperm Whale Project](https://www.thespermwhaleproject.org/). [DSWP dataset](https://huggingface.co/datasets/orrp/DSWP), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). W04 uses our reassignment of a quieter, overlapping series in stereo clip `1301.wav`. No sound is redistributed.

T-85 searched stereo clips 1204–1422 in [version a2e5d6d](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
for the timing of two [S19A](#s19a-retagged-deployment) openings after
filtering and peak detection. The [search](experiments/README.md#pulse-lag-in-synchronized-audio)
identified neither. The clips may overlap, as discussed in
[#83](https://github.com/DenisSergeevitch/whales2human/pull/83).

[T-133](theories/failed/window-timing.md) uses [all 1,501 numbered WAVs](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be) from the public release, including 219 stereo 120 kHz files for the format-specific check. SHA-256 of the concatenated binary SHA-256 digests in numeric file order 1–1501 is `69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea`. The [dataset card](https://huggingface.co/datasets/orrp/DSWP/blob/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/README.md) describes mixed recording systems and missing per-file metadata. Candidate links to the seven S01 development dates are our calculations, not supplied labels.

[PR #2](https://github.com/DenisSergeevitch/whales2human/pull/2) uses [revision a2e5d6dd](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be). We [verify the same inventory digest](experiments/recipient/clips.py) as T-133 above for the 1,501 WAVs. The [47-clip index](experiments/recipient/wham.csv) contains inferred positions and links to annotation rows. The release provides no deployment clock for a clip. Credit the prior [timing check in #59](https://github.com/watchmesink/whales2human/blob/48e7418ba4b1d5e93c050947059ac14a04f62063/experiments/turn-measurement.md), [PCM overlap in #83](https://github.com/weals-theater/whales2human/blob/604bffa345b1aabcc714caed87cda1c2fa77d482/experiments/waveforms-report.md), [audio search in #85](https://github.com/khakhulin/whales2human/blob/12bda57e75bb51d79bc79e2a4324aee0909d3454/experiments/pulse-audio-plan.md) and [crop bias check in #133](https://github.com/GusevV1987/whales2human/blob/6e276c978f24bec27a796c7b6fd1a892332ccbf7/theories/failed/window-timing.md) (2026). We used their reported methods and counterexamples, with our own implementation. No audio or third-party code included.

[T-83](experiments/waveforms-report.md) reuses 1301 and adds the remaining 1,500 files from the [pinned DSWP release](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be). The [replay](experiments/waveforms-report.md#reproduction-and-credit) verifies checksums and generates overlap groups. We excluded the shared 1301/1326 group from the three follow-up analyses. File dates and identities are unavailable.

[T-59](experiments/turn-measurement.md) screened file sizes and WAV
headers at [revision a2e5d6d](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be).
We matched clips 1204–1422 using duration and click times, excluding 1301
from measurement. We calculated envelope peaks and stereo delays on 22
openings. [Checksums](experiments/turn_clips.py) cover the block and the
two-clip example. Links to the annotation rows are our inferences. The
archive supplies no deployment IDs per clip. No audio redistributed.

## S08 Hawaiian array

**NOAA Pacific Islands Fisheries Science Center**. [Hawaiian Islands Cetacean and Ecosystem Assessment Survey 2017, towed array data](https://doi.org/10.25921/e12p-gj65), edited and annotated for the 2022 DCLDE workshop in Oʻahu. [Dataset, citation and detection records](https://www.soest.hawaii.edu/ore/dclde/dataset/). F01 uses six-channel recordings from field encounters 121, 196, 264 and 266. [Sample times](theories/failed/rapid-invitation.md#hawaii). Follow the archive's attribution and reuse guidance. We report counts only.

[T02](theories/current/pacific-arrival.md) uses the [survey workbook](https://storage.googleapis.com/noaa-pifsc-bioacoustic/metadata/DCLDE2020%20DetectionData.xlsx) and six-channel audio on nine other dates. [Detection and sighting identifiers, dates and workbook hash](experiments/pacific-arrival-plan.md) · [Original FLAC names and SHA-256](experiments/pacific-arrival.sha256). We filtered samples, matched waveforms by relative arrival and compared predicted gaps. These assignments and timing summaries are ours. Link to the archive for the recordings and metadata.

[Hawaii pace](theories/current/hawaii-pace.md) uses the same NOAA release
(accessed 2026-12-20), [six FLAC hashes](experiments/hawaii-pace.sha256)
and [DCLDE2020 DetectionData.xlsx](https://storage.googleapis.com/noaa-pifsc-bioacoustic/metadata/DCLDE2020%20DetectionData.xlsx)
(SHA-256 `ab8d868a0ba0c9f9485bf46f5d6c12d98cfba4ef405680c3b5ecbb4c6e43895c`).
Used the 1705 and 1706 Array sheets for spacing and odontocete detection
sheets for encounter and species codes. No audio or survey tracks bundled.
October 28 20:40 through 20:42 UTC overlaps both F01 sets (266).
July 16 03:50 through 03:52 UTC matches three #55 hashes (53).

## S09 WhaleSonic

**Jörg Rychen, Arvid Berg, Jerome Cohen, Isabel Driscoll, Alexander Eckerle, Valeria Falletta, Olga Filatova, Lena Gies, Pascale Hatt, Adrian Hiss, Franziska Krimmer, Corinna Lorenz, Joseph Mine, Charlotte Mommsen, Florian Schmidt, Rik Ubaghs, Kaja Wierucka and Richard Hahnloser**. [WhaleSonic, hydrophone array recordings of cetaceans in northern Norway, 2023–2024](https://doi.org/10.3929/ethz-b-000722140), ETH Zurich (2026), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). F01 compares relative arrivals measured from the 2 January 2024 18:18:30 UTC excerpt. The time differences and interpretation are ours.

[T-85](experiments/pulse-path.md) uses the same archive and overview
as T02. We used the [archive guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md),
the overview identified below, HDF5 timing, nominal geometry and
the first 180 seconds of four channels on 40 buoy recordings across
21 dates. [First test](experiments/pulse_path.sha256), [direction
test](experiments/pulse_direction.sha256) and [early forecast](experiments/pulse_early.sha256)
list the file, recorder and decoded sample hash. We filtered pressure,
matched pulses, estimated an effective length and predicted arrival
times and polarity. Some files overlap [array pace](theories/current/array-pace.md)
and [close leads](theories/current/close-lead.md). We reuse the latter's
range reader. Recording descriptions guided selection only. No S87M
annotations, source assignments, audio or coordinates included.

For [T02](theories/current/array-pace.md) we used the archive’s recording overview and the first minute on 15 December 2023, first three minutes on December 1, 7 and 24, January 1 and 11 (2024). [Sample hashes](experiments/array-pace.sha256) identify the exact recording names, buoys and slices. Rec-B and Rec-D except Rec-A replaces D on December 1. We filtered the pressure samples, estimated relative delays and scored local paths. All assignments are ours. No audio, coordinates or third-party code included. The dated F01 example is separate. Its other Norway windows are unspecified.

[T02](theories/current/bottom-pressure.md) uses [ten bottom FLAC files](experiments/bottom-pressure.sha256) from nine dates and the simultaneous 19 December 2023 buoy file `2023-12-19--21-55-13--01-42-19.hdf5` (SHA-256 `7b5d85bd830bd8f319fc897bfac1aa5ef3e458f15f73628a507adff4d34ce254`). [Buoy slices and channel layout hashes](experiments/bottom_buoys.py). We selected the original periods with `Recordings/recording_overview.xlsx` (SHA-256 `813576277097ad2489b29be07b93de081e599902fb86f7b4f4fd67e232e7726d`) and used archive timing documentation. The [plan](experiments/bottom-pressure-plan.md) lists excerpt times. Filtered peaks, path assignments, levels relative to recent history, timing and forecast comparisons are our calculations. No coordinates or recordings included.

[T-202](theories/failed/sensor-shape.md) takes A1–A3 in the same [bottom files](experiments/bottom-pressure.sha256) starting at 22:00 UTC on 19 and 21 December 2023, from seconds 300 and 0 respectively. We reuse the [#70 detector](experiments/bottom_pressure.py) for timing and remeasure spectral shape from raw 200 kHz samples, counting each pair once. No waveform or location data included.

## S10 Crow study

**Maddie Cusimano, Benjamin Hoffman, Carlos Guzón-García and colleagues**. [Repertoire-behavior mapping reveals signal functions in cooperatively breeding crows](https://sciety.org/articles/activity/10.64898/2026.04.02.715916), [preprint](https://doi.org/10.64898/2026.04.02.715916) (2026). The inspiration for F01 was pairing a vocal signal with an independently measured action. We designed the whale-specific rhythm test. No crow data, figures or code were used.

## S11 Cover

The [cover](assets/translation-progress.png) is a pixel-art progress bar. [progress_bar.py](assets/progress_bar.py) draws it from [progress.json](assets/progress.json), including the whale and the lettering. It is original project work under the MIT license and uses no external artwork, font or whale data. Its stage levels summarize findings credited elsewhere in this ledger. The picture is a status display and plays no role in the analysis.

Until 2026-12-21 the cover was an illustration supplied by the maintainer at 2688 × 1376. We used OpenAI image generation to redraw its lettering and instrument display. That file, `assets/sperm-whale-coda-2x.webp`, remains in the repository history.

## S12 Autoresearch

Udit Goenka, [Autoresearch v2.2.2](https://github.com/uditgoenka/autoresearch/tree/050e30dc4ba0974b03f2873111b9901ec3211390/.agents/skills/autoresearch) (2026), [MIT license and copyright notice](.agents/skills/autoresearch/LICENSE). The [bundled skill](.agents/skills/autoresearch/SKILL.md) adapts the [Classic loop](https://github.com/uditgoenka/autoresearch/blob/050e30dc4ba0974b03f2873111b9901ec3211390/.agents/skills/autoresearch/autoresearch.md) for whale communication research. It derives the study design from the repository, records failed predictions, checks independent encounters and prepares a single contribution. Only the research workflow is included. This is a method credit.

## S109P Source ledgers

**whales2human contributors**, [PRs 1–99](https://github.com/DenisSergeevitch/whales2human/pulls?q=is%3Apr+sort%3Acreated-asc) (2026). [Snapshot index](experiments/source-heads.tsv) gives the contributor fork, exact head and SHA-256 of `SOURCES.md` for each PR observed on 20 December. T-109 compares headings, citations and declared file hashes. The project's [MIT license](LICENSE) covers original work. The audit links the public records without republishing ledgers or extending rights to external material.

The file comparison reuses [S19A](#s19a-retagged-deployment), **Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant**, [Exploring statistical relations between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665) (2026), from Dominica Sperm Whale Project recordings. We checked `dswp-2014-2016-retagged-maor-2025.csv` at [01abf1b](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/01abf1bbd6724ede58e8ae8c6710c88385349aa2) and [aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93). Both give the [reported hash](experiments/source-audit.md#reproduce-the-snapshot). The repository's license file says Apache 2.0 while the README says MIT. Separate CSV terms are unclear. No whale data are bundled or scored here.

[T-286](theories/failed/sudden-move.md) ([#286](https://github.com/DenisSergeevitch/whales2human/pull/286)) uses tag-frame acceleration `A`, pressure and pitch at 10 Hz for 106a, 106b, 119a, 119b, 078a, 078b, 078c, 090a and 090b, and for 091a, 091b, 100a and 100b from the same v2 archive. SHA-256 values for those last four files are added to [inputs.sha256](experiments/inputs.sha256). We computed the norm of successive differences (jerk) and short-window summaries, aligned by file seconds with `floor`, without redistributing measurements.

## S18 Tag fields

**Mark Johnson**, Sea Mammal Research Unit, University of St Andrews.
[Calibrating DTAG-3 sensor data](https://soundtags.wp.st-andrews.ac.uk/files/2013/03/d3tag2whale.pdf)
(February 2013, steps 5–7 and 11). Used to interpret the three columns of
`A` and the sampling rate `fs` in the processed [S06](#s06-depth-and-posture)
files. The document describes the toolbox license. Separate reuse terms for
the guide are unclear. We link to it and use no toolbox code.

## S90M Orientation methods

**Biologging Tools Project**. Technical explanations
[Animal Orientation](https://animaltags.org/biologging-tools-project/metrics-computation/technicals/technical-explanation-animal-orientation/)
(2022, revised 2024-09-07) and
[From tag to animal frame](https://animaltags.org/biologging-tools-project/metrics-computation/technicals/technical-explanation-from-tag-to-animal-frame/)
(2022, revised 2026-08-11). Method background for interpreting heading,
pitch and possible changes in tag position in T-90. Page reuse terms
unclear. No code, figures or data copied.

## S2B Click spectra

**Gašper Beguš, Ronald L. Sprouse, Andrej Leban, Miles Silva and Shane Gero**, [Vowel- and Diphthong-Like Spectral Patterns in Sperm Whale Codas](https://doi.org/10.1162/OPMI.a.252), *Open Mind* (2025). Dominica Sperm Whale Project recordings. [OSF deposit](https://doi.org/10.17605/OSF.IO/A32KE) by Gašper Beguš and Ronald Sprouse (2024). [Checksums](experiments/recipient/inputs.sha256) under the original folder name `S13`. We used the focal flags and durations in [codamd.csv](https://osf.io/download/8jmp7/) and counted rows in [clickspec.csv](https://osf.io/download/eqvt5/) for the role check. The audio follow-up compares 7,168 spectral profiles from that second file to peaks in [S07](#s07-wham-clips). The same `codamd.csv` bytes also occur in [S58B](#s58b-spectral-labels). The spectra here come from A32KE. The article is CC BY 4.0. We found no separate dataset license on OSF. Retrieve from the authors.

## S2D Dive eligibility

**@siriusfreak**, [PR #155](https://github.com/DenisSergeevitch/whales2human/pull/155), [Are more voices heard just before a whale dives?](https://github.com/siriusfreak/whales2human/blob/39e5befe986ef3d02cd2cff0dbbf55792816819b/experiments/dive-anchored-plan.md) (2026). We reconstructed its surface, pressure, quality and reference-count filters from the [pinned definitions](https://github.com/siriusfreak/whales2human/blob/39e5befe986ef3d02cd2cff0dbbf55792816819b/experiments/dive_anchored.py) and [tag list](https://github.com/siriusfreak/whales2human/blob/39e5befe986ef3d02cd2cff0dbbf55792816819b/experiments/voice_quorum.py), including the [usable record](https://github.com/siriusfreak/whales2human/blob/39e5befe986ef3d02cd2cff0dbbf55792816819b/experiments/partner_fluke.py). We used [S06](#s06-depth-and-posture) locally, including one additional 10 Hz deployment, `sw14_114aprh10.mat` (SHA-256 `f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51`). We did not run that branch or use its predicted voice counts. Project MIT terms for original work.

## S2L Listener events

**@Introvert7x**, [PR #172](https://github.com/DenisSergeevitch/whales2human/pull/172), [A listener test of the five-click opening](https://github.com/Introvert7x/whales2human/blob/b035137dfec9df7a4180c7254ee8700cae44588d/discoveries/t01-listener.md) (2026). We matched [the 475-row manifest](https://github.com/Introvert7x/whales2human/blob/b035137dfec9df7a4180c7254ee8700cae44588d/experiments/t01-listener-events.csv) (SHA-256 `ae7ab44c0364e30ad1638c253ef9f81486bacaed2999dc1a867b41c36a8a3b3a`) by segment, role, tempo, outcome and rounded speed to [S01](#s01-dominica-dialogues) and [S06](#s06-depth-and-posture), checking positive keys individually. Project MIT terms for original work. Link only, no outside manifest redistributed.

## S19A Retagged deployment

**Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant**. [Exploring statistical relations between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665), *Bioacoustics* (2026). Field recordings by the Dominica Sperm Whale Project. We use the authors’ [retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. For [#37](https://github.com/DenisSergeevitch/whales2human/pull/37) we use only sw103a, 12 April 2016, with their focal assignment, REC, start times and click intervals. [T-114](theories/failed/masked.md) reuses sw103a and checks role assignments on the seven S01 development dates against this same table. These checks add no independent observations. We reconstruct click times and discard pairing and derived history fields. Other tags overlap earlier material. The [repository license](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/LICENSE) is Apache 2.0. No separate dataset license identified. Link only.

[T-105](theories/current/entry-phase.md) reuses only sw103a on 12 April 2016, as in [#19](https://github.com/DenisSergeevitch/whales2human/pull/19). Group by REC and use local Whale labels, start times and click intervals. Role 1 agrees with Focal on all 134 rows. Other deployments may overlap S01. Separate dataset terms remain unclear. Link only.

[T-39](theories/current/fourth-turn.md) reuses sw103a and extends the subset to sw106a, sw114b and sw119a in 2014 and sw061b, sw078a, sw085a and sw090a in 2015. We use Assayag and colleagues’ retagged annotations (REC, TsTo, click counts and intervals, Focal, Whale and IDN) to reconstruct openings and check local roles. We use sw106b, sw114a, sw119b, sw078b, sw078c and sw090b only to screen for duplicate views.

The seven earlier dates overlap [Sharma et al. (S01)](#s01-dominica-dialogues). [Jacobs et al. (S06)](#s06-depth-and-posture) supply the matching sensor records, including [sw16_103aprh10.mat](https://data.mendeley.com/datasets/msvscjgtfp/2/files/7afdebfe-4510-4aac-b3ce-c891c653445e). The 2016 date is separate from T-39 training but shared with the earlier studies. Reusing these observations cannot independently replicate a biological result.

[T-13](theories/failed/recipient-turn.md) uses the same seven development tags
as [T-39](theories/current/fourth-turn.md). For those dates we use only
`Tag`, `Focal` and `IDN` to group recordings by wearer.
On sw103a (12 April 2016) we reconstruct
arrivals from `TsTo`, `nClicks` and the inter-click intervals, check
`Whale` against `Focal` and `IDN`, and use `REC` for the deletion check.
None of the 21 usable openings on that deployment was fast, so it
cannot test the tempo contrast.

The [shared inventory](experiments/inputs.sha256) lists the sw103a trace
and `retag.csv`. The CSV's SHA-256 matches the files labeled S14 in
[#2](experiments/recipient/inputs.sha256),
[#3](https://github.com/BlckLvls/whales2human/blob/b8c8a8018242ccad2be99ed44a4434a831954b75/experiments/next-opening.sha256)
and [#6](experiments/recipient-pace.sha256). These are overlapping
observations. See the [source audit](experiments/source-audit.md).

[#81](https://github.com/DenisSergeevitch/whales2human/pull/81) reuses this same file from [#37](https://github.com/DenisSergeevitch/whales2human/pull/37). We join REC, TsTo and nClicks to [S01](#s01-dominica-dialogues) for the 37 close pairs and the development forecast audit. We compare within-click pulse separations from IPI1–40, including the opening marks. The separate transfer uses all 134 sw103a rows on 12 April 2016, their local roles, REC, TsTo, Duration and ICI1. These overlap other studies of this deployment. We credit [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) and [#77](https://github.com/DenisSergeevitch/whales2human/pull/77) for the voice comparison.

[T-132](theories/failed/pitch-delay.md) uses Assayag et al.'s focal
labels, REC, start times, click counts and intervals, and within-click
pulse spacing on 106a, 114b, 119b, 061b, 078a, 085a, 090b and 103a.
Only the assignment audit adds 106b, 119a, 078b, 078c and 090a.
The repository README mentions MIT while LICENSE gives Apache 2.0.
No source table redistributed. The same [S06](#s06-depth-and-posture)
sensor files and checksums as T-37 supply 10 Hz pitch and pressure.
We derived timing scores and controls. No raw tracks included.
[T-189](theories/failed/identity-reply.md) uses `Whale` (local role), REC, start times, click intervals and `guy_coda_type` for 106a, 114b, 119b, 061b, 078a, 085a, 090b, 091b, 097a, 100b, 115b, 133b, 134a and sw103a (counted, unscorable). The post hoc wearer screen also reads `Whale`, `nClicks` and intervals on the alternate views of those dates. Zero-based data index 394 (CSV row 396, header = 1) lists 54 clicks but has only 40 interval columns. We use the 40 present, whose sum matches its `Duration`.

[T02 · Recipient pace](theories/failed/recipient-pace.md) reuses the table at
`aab40e2` ([checksum](experiments/recipient-pace.sha256)). On `sw103a`
(2016-04-12) we reconstructed arrivals and histories from `TsTo`, click
counts, gaps, `REC` and local roles, checking the focal flag. We used no
prepared pairs or models. The [clock check](theories/failed/recipient-pace.md#may-12-clock-check)
uses `sw133a` starts to locate S06 movement samples and keeps S01 roles.
Both tags overlap [#2](https://github.com/DenisSergeevitch/whales2human/pull/2).
The [frozen plan](experiments/recipient-pace-transfer.md), replay paths
and output labels call this same table `S14`. The paper is
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The
[README at this revision](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/README.md#license)
mentions MIT. Separate table terms remain unclear. We link to the original.
T-161 uses Tag, REC, TsTo, click intervals, Focal and IDN to flag development codas that two simultaneous tags credit to different wearers. No scoring use.

[T-186](theories/failed/offbeat.md) uses focal assignment, REC, start times and click intervals for 106a, 114b, 119b, 061b, 078a, 085a, 090b and 103a, plus IPI1–3, declared counts and duration for partial marks. Check complete gap patterns and TagOnTime on simultaneous tags for disputed credits and possible matches. No published pair labels used.

For [#33](https://github.com/DenisSergeevitch/whales2human/pull/33), `S22` is a PR-local alias for this same S19A table, not a separate source. The frozen April plan uses download directory `$D/S22` and expects the pinned CSV at `$D/S22/dswp-2014-2016-retagged-maor-2025.csv`.

The article is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The article credits the DSWP team and crews of R/V Balaena with data collection, curation and annotation across 15 years, and Gero with data curation and resources. It describes focal and non-focal coda labels as manual categories, with the focal label meaning production by the tagged whale confirmed by high-intensity RMS amplitude, and coda types classified through graph-based clustering after Gubnitsky et al. At the pinned revision the repository [`README`](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/README.md) says the project is MIT-licensed and points back to the Apache 2.0 [`LICENSE`](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/LICENSE), so those license statements conflict; with no separate dataset-specific license identified, table reuse terms remain unclear. Retrieve the CSV from the pinned repository, link to it, and do not redistribute the raw table or notebook.

T-58 uses focal assignment, local roles, REC, start times and click intervals for 106a, 114b, 119b, 061b, 078a, 085a, 090a and sw103a, plus simultaneous tags only to flag duplicate credits.

[T-176](theories/current/alternating-voices.md) uses the same Assayag et al. table for sw106a, sw114a, sw119a, sw061b, sw078a, sw085a and sw090a. Match to S01 by REC, start, count and all inter-click intervals, then compare within-click IPI1-40 medians. No individual names, source audio or data files are redistributed. The two tables reuse recordings and may share attribution evidence.

[T-91](theories/failed/midpoint.md#searching-for-the-48-continuations) reuses
the table from [#19](https://github.com/DenisSergeevitch/whales2human/pull/19)
for 48 [S01](#s01-dominica-dialogues) calls with no marked continuation.
The six tags are `sw106a`, `sw114b`, `sw061b`, `sw078a`, `sw085a` and
`sw090a`. We matched `Tag` and `TsTo` (within 2 ms), then compared
`nClicks` and the `ICI` columns through the end of each call with S01
and the [S91B workbook](#s91b-dswp-source-workbook). These annotations
share recordings and cannot independently establish a call boundary.

[T-49](https://github.com/DenisSergeevitch/whales2human/pull/49) also uses sw119a, sw119b, sw078a, sw078c, sw090a and sw090b. Check both focal flags by tag, onset and four gaps at S01 precision. Of 254 views, 250 agree and four have no match. The primary comparison is undirected. These labels describe the same S01 recordings and add no independent encounters. The repository README mentions MIT, its LICENSE specifies Apache 2.0 and separate terms for the CSV are unclear. No source data are redistributed.
[T-248](theories/failed/hidden-turns.md) uses sw103a REC, Focal, onset, click count and gaps as in T-117. For a separate duration check compare sw119b line 3608 to S01 line 3514 by recording, onset, Duration, nClicks and first five intervals. Both tables cover that same observation. No relabeling or new sample.


[T-59](theories/failed/cumulative-turn.md) reuses the same table at
`aab40e2` for sw106a, sw114b, sw119a, sw061b, sw078a, sw085a and sw090b,
with sw103a (12 April 2016) scored separately. We reconstruct click times
from `Tag`, `REC`, `TsTo`, `nClicks` and the `ICI` fields. `Focal` and
`Whale` define incoming calls. Focal `IDN` groups repeat wearers in a
sensitivity check. `IPI1`, `IPI2` and `IPI3` give within-click pulse spacing
in milliseconds. We use their range and the absolute change in median
between two incoming openings. No prepared pair or history labels enter
the forecast.

The [measurement check](experiments/turn-measurement.md) adds sw106b,
sw114a, sw119b, sw078b, sw078c and sw090a on those development dates.
We match four opening gaps across recorders, then use `IPI4` and `IPI5`
to recheck discrepancies with all five readings. `Duration` and consecutive
gaps link [S07](#s07-wham-clips) clips retrospectively.
[Sharma et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/#Sec12)
describe using pulse spacing alongside other cues to assign callers.
[S01](#s01-dominica-dialogues) shares these recordings. Neither overlapping
annotations nor the second tags add independent encounters.

The [replay](experiments/README.md#cumulative-turning) links the selected
[Jacobs et al. v2](#s06-depth-and-posture) 10 Hz files. We converted pitch and
heading to forward directions and estimated turns, depth and vertical speed.
See [launch hashes](experiments/inputs.sha256) for S01 and seven S06 files,
and [additional hashes](experiments/cumulative-turn.sha256) for S19A and the
eighth S06 file, `sw16_103aprh10.mat`.


For [T-103](theories/failed/turn-reversal.md) we selected sw106a, sw114b and sw119b in 2014, sw061b, sw078a, sw085a and sw090b in 2015, and sw103a in 2016. We used `Tag`, `Focal` and `Whale` for local roles, `TsTo`, `nClicks` and up to 40 ICI fields for arrivals, and IPI1–IPI3 to screen pulse spacing. The 12 April 2016 recording (`sw103a`) also appears in [#37](https://github.com/DenisSergeevitch/whales2human/pull/37), [#39](https://github.com/DenisSergeevitch/whales2human/pull/39) and [#114](https://github.com/DenisSergeevitch/whales2human/pull/114). Reusing it adds no independent encounter. The seven earlier dates overlap [S01](#s01-dominica-dialogues). The pinned repository’s [README](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/README.md) says MIT while its license file says Apache 2.0. No separate data terms assumed.

[T-446](theories/current/audience-identity.md) uses `Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `Whale`, `guy_coda_type` and `codaNUM2018` on every tag. It sums stored intervals in exact arithmetic for coda ends and abstains where a row has more than 40 clicks or a non-positive gap. It counts distinct non-wearer `Whale` labels among codas that ended in the 60 s before the wearer's next coda and scores whether that coda is `1+1+3`. It flags a wearer coda together with any same-date row on another tag with the same click count and every gap within 2 ms, and it blocks any case whose target or 120 s history contains a flagged row. These tags overlap S01 and earlier S19A studies. A post hoc sensitivity added after review reads `Duration` only to check that every stored coda is shorter than the 10 s REACH bound on unknown ends. That convention is reused from [#403](https://github.com/DenisSergeevitch/whales2human/pull/403). A second post hoc sensitivity uses `Duration` to recover rows with a stored zero gap. It takes the first nClicks − 1 positive stored gaps when their sum equals `Duration` (11 of 14 rows). Post hoc review-5 diagnostics (third-party review by @siriusfreak) also read `REC` (prefix before `_`, as the recording section for annotation coverage), `Bout` (to group the 3-voice cases) and `IPI1`–`IPI40` (per-coda median IPI, to compare labels). The duplicate rule compares the first nClicks − 1 gaps.

## S24G Identity cues

**Shane Gero, Hal Whitehead and Luke Rendell**. [Individual, unit and vocal clan level identity cues in sperm whale codas](https://doi.org/10.1098/rsos.150372), *Royal Society Open Science* 3: 150372 (2016), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Field recordings by the Dominica Sperm Whale Project. [T-189](theories/failed/identity-reply.md) cites the paper's identification of 1+1+3 as the EC1 clan identity coda as the premise of the test. No data, figures or code from the paper are used. It is also cited for context under [S82R](#s82r-recording-identifiers).

[T-90](theories/failed/alignment.md) audits roles on the same six tags as
[T-49](theories/current/convergence.md). These are sw119a/b (29 April 2014),
sw078a/c (19 March 2015) and sw090a/b (31 March 2015). Reuse the
[checksum](experiments/paired-opening.sha256) from the [paired opening test](theories/current/paired-opening.md).
For rows with `nClicks` ≥ 5, match `Tag`, `TsTo` and `ICI1`–`ICI4` to
[S01](#s01-dominica-dialogues) and check `Focal` against the local role.
Compare median pulse spacing from `IPI1`–`IPI5` with other focal openings
on each tag. These shared observations do not independently identify
the caller or enter the forecast.

[T-85](https://github.com/DenisSergeevitch/whales2human/pull/85) reuses
this same table at `aab40e2` as [`retagged/codas.csv`](experiments/pulse_turn_5s.sha256).
The [turn forecast](theories/failed/pulse-turn-5s.md) uses sw106a, sw114b,
sw119a, sw061b, sw078a, sw085a and sw090a on the seven S01 development
dates, then sw103a on 12 April 2016. We use `Tag`, `REC`, `TsTo`, `Whale`,
`Focal` and `IDN` for timing and local roles, `ICI1`–`ICI40` to reconstruct
clicks and check competing marks, and `IPI1`–`IPI3` for pulse contrasts.
The [two-tag comparison](discoveries/pulse-views.md) matches the first
four gaps on sw106a/b, sw114a/b, sw119a/b, sw078a/b/c and sw090a/b.
We also use `IPI4` and `IPI5` in the worked example. The paired movement
check adds sw119b, sw078b, sw078c and sw090b for evaluation only.
These recordings overlap [S01](#s01-dominica-dialogues), [T-37](theories/current/entry-motion.md)
and [T-49](theories/current/convergence.md). They add no independent encounters.

[PR #2](https://github.com/DenisSergeevitch/whales2human/pull/2) matches 133a clocks, checks coding on shared deployments, uses 103a as the extra date and revisits the paired dive seconds. The [version pinned in #2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/01abf1bbd6724ede58e8ae8c6710c88385349aa2/dataset/dswp-2014-2016-retagged-maor-2025.csv) has the same checksum as the table above and [the one called S22 in #94](https://github.com/sliday/whales2human/blob/bde65b8804d73c7b022271f80384abaf8b9737cd/experiments/inputs.sha256). The earlier name `S14` survives only in the replay paths and output labels. As noted in [#109](experiments/source-audit.md), these are multiple names for one table. The older [license file](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/01abf1bbd6724ede58e8ae8c6710c88385349aa2/LICENSE) and [README](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/01abf1bbd6724ede58e8ae8c6710c88385349aa2/README.md#license) disagree. We link to the original.
T-151 uses those same eight views, including the four pair indexes and presence of past codas for a separate diagnostic inspired by [@RenatBogdanov](https://github.com/DenisSergeevitch/whales2human/pull/117#issuecomment-7889797599). The main comparison reconstructs durations and histories from local roles and click times only.
[T-71](theories/current/voice-marker.md) ([#71](https://github.com/DenisSergeevitch/whales2human/pull/71)) uses the same file (same SHA-256) for all 23 tags. It reads `Tag`, `TsTo`, `REC`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `Whale`, `Name`, `IDN`, `Date` and the per-click inter-pulse intervals `IPI1`–`IPI40`. `65535` is treated as missing, and Hebrew month names in `Date` as March and May. Counts and medians only. Earlier drafts of #71 called this file S22; it is the same source and the same observations as the T-58 subset, so they are not independent samples.

T-158 uses the same eight tags and the six other development views
106b, 114a, 119a, 078b, 078c and 090b for cross-tag checks. It also
uses IDN, Name, codaNUM2018, Bout for case inspection and the first
three within-click pulse intervals. S58B codamd.csv supplies the
focal name check. The tables share field observations. A name match
does not independently validate the source. The Assayag repository
[README](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/README.md)
states MIT and the linked license file specifies Apache 2.0, as
flagged in [#71](https://github.com/DenisSergeevitch/whales2human/pull/71).
We report aggregate results and row locators only.

For the T02 lead-runs audit reuse the same full 3,933-row file. Check assignments across all 23 tag streams and select one per date. The historical local filename reflects the earlier subset. [Exact inputs and uses](experiments/lead-runs/README.md#reproduce) list the reuse of [S01](#s01-dominica-dialogues), [S04](#s04-may-recordings), [S06](#s06-depth-and-posture) and [S07](#s07-wham-clips) including the additional 14 tag series, 8 May FLACs and the full S07 inventory. The T02 branch ships no input recordings or original tables.

T-314 uses the same full 3,933-row file and the authors' public
[notebook](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/codaspred.ipynb)
at commit aab40e2 to inspect the vector definitions and split style.
It keeps 411 non-overlapping forward pairs, uses the published focal,
local-role and pair fields, and tests held-out-date next-coda
predictions. The notebook's shuffled row-level splits and inclusion of
reverse pairs are noted in the [report](theories/failed/sequence-heldout.md).
No source data or code are redistributed.

[T-211](theories/failed/long-return.md) uses the same pinned table for
103a starts, click times and focal status, and to check non-focal status
by tag, start and four intervals on the [other selected views](experiments/long-return-plan.md).
We compare IPI1–5 medians with focal medians on the same tag, following
the cautions about assignment and 65535 in [#71](https://github.com/DenisSergeevitch/whales2human/pull/71).
Only our [decisions and row locators](experiments/long-return.csv) are included.

The [F05 audit](theories/failed/listener-clock.md) uses the same S19A release on
106a, 114b, 119b, 061b, 078a, 085a and 090b. Use Tag and REC for
deployment, then check TsTo, Focal, click count, duration and the
40 interval columns against their S01 counterparts where available.
The tables describe overlapping observations.

T-166 uses all 22 S19A tag views on 14 dates, including spent
dates solely as historical replay. It uses tag, date, focal status,
coda number, IDN, name, click count, onset, gaps and the first three
IPIs. The linked license file states Apache 2.0 while the
[README](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/README.md)
says MIT. No separate data permission assumed. From S58B we use only
[codamd.csv](https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/codamd.csv),
SHA-256 `e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899`,
for coda number, focal flag and wearer name. No tables redistributed.
[T-244](theories/failed/vowel-move.md) uses `Tag`, `TsTo`, `Focal`, `Whale`, `nClicks`, click intervals, `guy_coda_type` and `codaNUM2018` on every same-date tag pair. It derives clock offsets from codas on both tags and blocks any case whose cue or 30 s history includes a wearer coda that also appears as a wearer coda on another same-day tag.
[T-286](theories/failed/sudden-move.md) uses only `Tag` and `codaNUM2018` from the full table, SHA-256 as above, to look up each tag's date in S01 `DominicaCodas.csv`. Every analysed tag has one date. No labels or derived fields are used.

[T-428](theories/current/dive-depth.md) uses `Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal` and `codaNUM2018` on every tag. It sums the stored intervals in exact decimal arithmetic for coda ends and abstains where a row has more than 40 clicks or a non-positive stored gap. A post hoc sensitivity also reads `Duration` and recovers an end from the first n − 1 positive `ICI` values when their sum equals `Duration` within 1e−12 s. It flags a wearer coda together with any same-date row on another tag with the same click count and every gap within 2 ms, and it blocks any dive whose surface interval or dive window contains a flagged row. Post hoc diagnostics added after review also read `TagOnTime` (local-hour estimate as `TagOnTime` + t0, clock uncertain).

[T-227](theories/failed/vertical-pace.md) reuses those six tag views and the T-49 joins (Tag, TsTo, nClicks, ICI1–4 and Focal). Keep 53 spaced links with one corroborated focal view and one corroborated non-focal view. No new sample or independent identity check.

[T-52](https://github.com/DenisSergeevitch/whales2human/pull/52) also uses sw106a, sw114b, sw119a, sw061b, sw078a, sw085a and sw090a. Check the focal, non-focal and focal sequence after scoring by tag, onset and four gaps within 2 ms. No scored triple came from sw114b. All three labels matched in 74 of 78 triples. This check adds no independent observations.

[T01 pitch](https://github.com/DenisSergeevitch/whales2human/pull/30) also uses sw061b, sw078a, sw085a and sw090a. Check the non-focal label on 42 primary openings by tag, start and first four gaps within 2 ms. This audit does not select events. This check adds no independent observations.
[T-325](theories/failed/paired-stay.md) uses only `Tag` and `codaNUM2018` from this table. It joins them to the S01 `DominicaCodas.csv` `Date` column to date each tag. Roles and times come from S01.

[T-53](https://github.com/DenisSergeevitch/whales2human/pull/53) also uses sw106a, sw114b, sw119b, sw061b, sw078a, sw085a and sw090b, plus sw106b, sw119a, sw078c and sw090a in the alternate selection. Require a unique non-focal match by tag, onset and four gaps within 1 ms before the coverage, depth and spacing screens. This check adds no independent observations.
[T01 partner strokes](theories/current/partner-fluke.md) ([#76](https://github.com/DenisSergeevitch/whales2human/pull/76)) uses the same file (same SHA-256) for sw078a/c, sw090a/b, sw091a/b and sw119a/b: `Tag`, `TsTo`, `Duration`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `Date` and per-click `IPI1`–`IPI40` to link calls across tags and compare pulse intervals. `65535` is treated as missing. Counts only.
[W03 voice check](discoveries/paired-starts.md#voice-check) ([#77](https://github.com/DenisSergeevitch/whales2human/pull/77)) uses the same file (same SHA-256) to read `REC`, `TsTo`, `Focal`, `Whale` and the per-click `IPI1`–`IPI40` of the 12 W03 rows it can join. `65535` is treated as missing. Counts and medians only.

[T-92](theories/failed/context.md) checks S01 assignments on 106a, 114b, 119a, 061b, 078a, 085a and 090a using Tag, REC, TsTo, Whale, Focal, nClicks and the first two inter-click intervals. These are the same recordings as S01. Additional same-day tag views screen for duplicate credits. For the 12 April 2016 transfer, sw103a supplies the starts, roles and full interval sequences within each REC. The scripts ignore supplied pairs and histories and use the same pinned CSV as T-58. The repository README mentions MIT, while the linked license gives Apache 2.0. Separate data terms remain unclear. No table is redistributed.
[T-426](theories/current/stroke-pause.md) uses the same table (same SHA-256) for all 23 tag views: `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal` and `codaNUM2018`. These supply coda ends as cues, wearer calling, histories and cross-view duplicate flags. TsTo is read as tag-file seconds against the S06 sensors. These recordings overlap every earlier S19A use and add no independent encounters.

[T-343](theories/failed/identified-floor.md) reuses the same Assayag et al. table (`17b37605…`). Use Tag, TsTo, Focal, REC, nClicks, ICI1–ICI40 and Whale on sw106a, sw114b, sw119a, sw061b, sw078a, sw085a and sw090a for development; sw091b, sw097a, sw100b, sw103a, sw115b, sw133a and sw134a for confirmation; and sw106b, sw119b, sw090b and sw078c for sensitivity. REC `sw061b00` pools 838 rows that S01 labels `sw061b002`/`003`/`004` with identical TsTo. The clock is shared, but windows may cross unrecorded gaps. No source table redistributed.
[T-435](theories/failed/overlap-tempo.md) uses `Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal` and `codaNUM2018` on every tag. After review it also counts `REC` and `Bout` to report how many recording files and bouts the cases span. It rebuilds click times in exact decimal arithmetic, stops at the first non-positive gap and treats rows with more than 40 clicks as having an unknown end. It compares each wearer coda's mean gap with the wearer's latest same-count coda. A wearer coda is flagged together with any same-date row on another tag with the same click count and every gap within 2 ms. Any case whose target or history contains a flagged row is blocked.

[T-446](theories/current/audience-identity.md) cites the paper's identification of 1+1+3 as the EC1 clan identity coda as the premise of an audience test. The same authors' Dominica catalogue supplies the `Clan` field read from [S01](#s01-dominica-dialogues). No data, figures or code from the paper are used.

## S-BQ11 Quorum calls

**Christophe A. H. Bousquet, David J. T. Sumpter and Marta B. Manser**. [Moving calls: a vocal mechanism underlying quorum decisions in cohesive groups](https://doi.org/10.1098/rspb.2010.1739), *Proceedings of the Royal Society B* 278: 1482–1488 (2011). Meerkat field study. [T-446](theories/current/audience-identity.md) mentions it only in its plan's prior-work list, as the origin of the voice-quorum idea tested on whales in [#128](https://github.com/DenisSergeevitch/whales2human/pull/128). This is a context credit only. No data, figures or code from the paper are used. Publisher terms apply to the article.

## S58B Spectral labels

**Gašper Beguš, Maksymilian Dąbkowski, Ronald L. Sprouse, David F. Gruber and Shane Gero**. [The phonology of sperm whale coda vowels](https://doi.org/10.1098/rspb.2025.2994), *Proceedings of the Royal Society B* (2026). Recordings by the Dominica Sperm Whale Project. [OSF deposit](https://osf.io/9t6qu/) and [field definitions at the pinned Project CETI revision](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/README.9t6qu.md). [T-58](theories/current/spectral-entry.md) joins the eight S19A tags by coda number, checking wearer status and duration. We take timing type and human category from `codamd.csv` and automated category from `codasp.csv`. [SHA-256 and analysis](experiments/spectral_entry.py). No standalone dataset terms identified in the pinned repository or its metadata. Link only, no source tables redistributed.

## S182C Click spectra

**Gašper Beguš and Ronald L. Sprouse**, [Vowels and diphthongs in sperm whales](https://doi.org/10.17605/OSF.IO/A32KE) (OSF, 2024).
[clickspec.csv](https://osf.io/download/eqvt5/), 2 April 2025
revision, 7,168 click spectra, SHA-256
`f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60`.
Field recording by the Dominica Sperm Whale Project. Spectral
analysis by **Gašper Beguš, Ronald L. Sprouse, Andrej Leban, Miles
Silva and Shane Gero**, [Vowel- and Diphthong-Like Spectral Patterns in Sperm Whale Codas](https://doi.org/10.1162/OPMI.a.252),
*Open Mind* (2025). No standalone dataset license identified in
the OSF project metadata. Retrieve from the original archive.

Both [T-182](https://github.com/DenisSergeevitch/whales2human/pull/182)
and [T-215](https://github.com/DenisSergeevitch/whales2human/pull/215)
join the first three spectra to [S58B](#s58b-spectral-labels)
`codamd.csv` (same SHA-256 as [the OSF copy](https://osf.io/download/8jmp7/),
`e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899`)
and [S19A](#s19a-retagged-deployment) by coda number. Both check spectral
indices against series length and remove mean log power in the band
from 1 to below 10 kHz. T-182 uses spectral shape for caller
classification. T-215 requires complete index coverage and compares
two signed changes with mean spectra. No phase, waveforms, trained
models or source rows redistributed.
[T-244](theories/failed/vowel-move.md) uses `handv` (primary) and `autovbycoda` (sensitivity) as the cue for a caller's coda. It joins them by coda number and requires `focal` True and a duration within 1 ms.

## S62R Remote codas

**Project CETI, Dominica Sperm Whale Project and the University of Haifa annotation team**. [SpermWhales collection](https://drive.google.com/drive/folders/1HkGZcpYbrft3pGtqdt45bUZXVcrJVrdm), Remote, CETI22 and CETI23. Shared through Guy Gubnitsky and Roee Diamant, [Detecting the presence of sperm whales’ echolocation clicks in noisy environments](https://arxiv.org/abs/2401.00900) (2024). See also Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, [Automatic detection and annotation of eastern Caribbean sperm whale codas](https://doi.org/10.1038/s41598-025-97009-z) (2025). Mudit Sinha and Sanika Chavan's [Rhythm of the Deep](https://arxiv.org/abs/2606.16084) (2026) helped locate the 33 remote files.

[T02](theories/current/paired-opening.md) uses all 33 matching [WAVs](https://drive.google.com/drive/folders/1RIA6S_0DYRkJsUUiu6bs8XOVEV4TL_Ha) and [Haifa XLS sheets](https://drive.google.com/drive/folders/1NJU28rnhKiCd9mpvk9QwfXN3_TN_geH9) in the [input manifest](experiments/paired-opening.sha256). We ordered the first-sheet rows by time and checked channel-one pulse shapes around annotated openings. No persistent role inferred. No separate dataset license identified in these folders. Link only. Audio and annotation files remain with the source.

[T-126](theories/current/coda-sonar.md) takes the twelve matching names in the IPI table from the [WAVs](https://drive.google.com/drive/folders/1RIA6S_0DYRkJsUUiu6bs8XOVEV4TL_Ha) and [Haifa XLS sheets](https://drive.google.com/drive/folders/1NJU28rnhKiCd9mpvk9QwfXN3_TN_geH9) in the [input manifest](experiments/coda-sonar.sha256). We use first-sheet click times and mono peak positions. No separate dataset license identified in the folders. Link only.

## S120 Dominica pulse intervals

**Yaly Mevorach, Alaa Maalouf, Guy Gubnitsky, Pernille Tønnesen, David F. Gruber, Daniela Rus, Dan Tchernov and Shane Gero**. [Predicting mesoscale movement of sperm whale units in the Caribbean based on social dynamics](https://doi.org/10.1038/s41598-025-23733-1), *Scientific Reports* 15, 39150 (2025). Gero and Mevorach collected observations. Mevorach and colleagues used the CETI detector, first-click filtering and manual detections where necessary.

[Project CETI workbook](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx), SHA-256 `8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e`. [T-126](theories/current/coda-sonar.md) takes dates, recording names, first-click TOA and phase IPI from sheets A, R and F&U on eight March 2023 dates. We sort marks and compare timing and peak positions with S62R. Same ID as [#120](https://github.com/DenisSergeevitch/whales2human/pull/120). The [article terms](https://creativecommons.org/licenses/by-nc-nd/4.0/) do not establish a separate license for the workbook. No workbook terms identified in the pinned repository. Link only.

## S196T Tag inventory

**Pernille Tønnesen, Shane Gero, Michael Ladegaard, Mark Johnson and Peter T. Madsen**.
[First-year sperm whale calves echolocate and perform long, deep dives](https://doi.org/10.1007/s00265-018-2570-y),
*Behavioral Ecology and Sociobiology* 72, 165 (2018).
[Published Table 1](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf#page=5).
Source ID follows [#196](https://github.com/DenisSergeevitch/whales2human/pull/196).
Springer copyright. Use field facts only. No table reproduced.

[T-210](theories/current/recipient-sex.md) matches sex and age class to
[these eight deployments](experiments/recipient-sex-plan.md#before-scoring)
of six whales. Fieldwork and attribution by the Dominica Sperm Whale
Project and collaborating teams. Use [S19A](#s19a-retagged-deployment)
for tag, name, ID, date, tag-on time, starts, intervals, focal flags
and pulse spacing. Use [S01](#s01-dominica-dialogues) dialogue rows
and [S06](#s06-depth-and-posture) v2 pressure and pitch, including
`sw15_091aprh10.mat` and `sw15_091bprh10.mat` on the separate comparison
date. The [script](experiments/recipient_sex.py) and
[manifest](experiments/inputs.sha256) pin SHA-256 values.
See [#71](https://github.com/DenisSergeevitch/whales2human/pull/71)
and [#76](https://github.com/DenisSergeevitch/whales2human/pull/76)
for the pulse check precedent. We calculated the pairings, forecasts
and diagnostic comparisons. No source files included.

## S82R Recording identifiers

**Roee Diamant, David F. Gruber, Shane Gero and Gašper Beguš**,
[Evidence for the influence of shipping underwater radiated noise on sperm whale coda structure](https://doi.org/10.1016/j.ecoinf.2026.103881)
(2026). Project CETI [Results.xlsx](https://github.com/Project-CETI/Database-for-ship-noise/blob/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx),
SHA-256 `eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29`.
Use the recording identifiers in `allcodas` for historical
[S01](#s01-dominica-dialogues) codas and check the keys, units,
dates, individual codes, click counts and first gaps. The independent
calculation uses the workbook intervals. No noise estimates used.
No separate license found in this repository at the linked revision.
Use original links only. Neither dataset is redistributed.

Credit the Dominica Sperm Whale Project for field collection and
attribution. For methods and limitations see **Shane Gero, Hal
Whitehead and Luke Rendell**, [Individual, unit and vocal clan level identity cues in sperm whale codas](https://doi.org/10.1098/rsos.150372)
(2016). Used for attribution context only. Sharma et al. and
Diamant et al. provide the two linked releases. The cross-day
comparison is our reanalysis.
## S131S Coda matching study

**Tyler M. Schulz, Hal Whitehead, Shane Gero and Luke Rendell**. [Overlapping and matching of codas in vocal interactions between sperm whales: insights into communication function](https://doi.org/10.1016/j.anbehav.2008.07.032), *Animal Behaviour* 76(6): 1977–1988 (2008). Published journal version; no file was downloaded, so there is no checksum. Field recordings off Dominica by the authors' team. [T-131](theories/failed/matched-reply.md) cites the paper only to motivate the expected direction in its [frozen plan](experiments/continuation-plan.md): that a reply copying the previous coda might sustain an exchange. That direction is our hypothesis, not the authors' claim. None of their data, figures or text are reused. [T-446](theories/current/audience-identity.md) cites the paper as background for its copying and bout-context rival ("chorusing" is the reviewer's and our framing, not the authors' claim); citation only. Publisher copyright applies; link only. DOI, authors, volume and pages checked against Crossref on 2026-12-20.

[T-435](theories/failed/overlap-tempo.md) cites the paper in its [prior-work section](theories/failed/overlap-tempo.md#prior-work) as the published study of coda overlapping in Dominica exchanges. The citation was added after review by @siriusfreak. That section credits it as context only. The "repair" slowdown tested in T-435 is our hypothesis, not the authors' claim. None of their data, figures or text are reused. Publisher copyright applies; link only.

For [T-204](theories/failed/regional-rhythm.md) we used the published
2016 Gero, Whitehead and Rendell article above for the 1+1+3 comparison
([CC BY 4.0](https://research-portal.st-andrews.ac.uk/en/publications/individual-unit-and-vocal-clan-level-identity-cues-in-sperm-whale/)).
The timing rule is ours. No workbook data used in this test.

In [T-345](theories/current/ship-noise-vowel-audit.md) ([#345](https://github.com/DenisSergeevitch/whales2human/pull/345)), we also use [codasp_w_urn.csv](https://github.com/Project-CETI/Database-for-ship-noise/blob/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/codasp_w_urn.csv) from the same pinned revision (`3c0fe9dc...`), SHA-256 `7da160c79c1ce76984fddc12e499163bdbf60920612a7372ff4cb4943219f55a` (`1,375` focal codas matching `1,375/1,375` rows of [S58B](#s58b-spectral-labels) `codamd.csv`), together with `Results.xlsx` `TagOnTime`, `TsTo`, `ICI`, and `URN` fields for depth/speed confounding, cross-tag agreement, and clock audits. Link only; no third-party rows redistributed.

## S87M Norway annotations

**Joseph Giacomo Mine, Pascale Hatt, Sumit Kumar Ram, Maris Basha,
Alon Cohen, Nianlong Gu, Leo Perrier, Quentin Gallot and Richard
Hahnloser**, [Annotating vocal activity segments of wild killer whales, humpback whales, sperm whales and fin whales from Norway](https://doi.org/10.5281/zenodo.24194869),
Zenodo release 13 November 2026, CC BY 4.0. Use the annotated
19 December WAV for clock checks, both annotation CSVs for species
marks, and Table 1 and methods from the guide (PDF SHA-256
`4505ad251ebd803aa0ac585e0c2cdc92d30efd99433131bdb91a49cb78913771`).
The [S09](#s09-whalesonic) team collected the underlying recordings.
These are overlapping views. [Input hashes](experiments/close-lead.sha256)
cover the WAV, CSVs and decoded S09 samples. Use the S09
`Recordings/recording_overview.xlsx` (SHA-256
`813576277097ad2489b29be07b93de081e599902fb86f7b4f4fd67e232e7726d`)
for selection and the [HDF5 windows](experiments/lead_download.py)
for buoy tracks and pressure. Timing alignment, filtering, path
matching and comparisons are our reanalysis. No positions, audio
or annotation tables included.
## S23 Norway sonar states

**Saana Isojunno, Charlotte Curé, Petter H. Kvadsheim, Frans-Peter
A. Lam, Peter L. Tyack, Paul J. Wensveen and Patrick J. O. Miller**.
[Sperm whales reduce foraging effort during exposure to 1–2 kHz sonar and killer whale sounds](https://doi.org/10.1890/15-0040),
*Ecological Applications* (2016). [Dryad release](https://doi.org/10.5061/dryad.241m4),
[CC0](https://creativecommons.org/publicdomain/zero/1.0/),
[Zenodo copy](https://zenodo.org/records/5014421).
`spermwhale_sonar_state_series.csv` SHA-256
`a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`.
ID follows [#89](https://github.com/DenisSergeevitch/whales2human/pull/89).
T-95 uses tag ID, seconds since attachment, depth, ODBA, exposure
phase, RL and the team's binary buzz annotations. Hold out all
three sw05_199 deployments. No estimated behavior states used.

[T-89](theories/failed/positive-control.md) ([#89](https://github.com/DenisSergeevitch/whales2human/pull/89)) uses `tagid`, `sfromtot`, `buzz`, `state` and `experiment` from the same file as a positive control for the repository's listener-response design. Counts only, no rows redistributed. No sperm whale coda data are involved.

## S91B DSWP source workbook

This is the same workbook as [S81A](#s81a-april-annotations). T-91 uses the six tags listed under [S19A](#s19a-retagged-deployment).

**Shane Gero and the Dominica Sperm Whale Project**, 2014–16 tag
annotations in the [public DSWP folder](https://drive.google.com/drive/folders/1eEm_6zgBSoBSdwH_q1H4RH_prN5t6eAp)
of the [SpermWhales archive](https://drive.google.com/drive/folders/1HkGZcpYbrft3pGtqdt45bUZXVcrJVrdm).
See [Gubnitsky et al. (2025)](#s04-may-recordings) for the annotation
project. [Shane_Annotations.xlsx](https://drive.google.com/file/d/1inSyh4nKBb7OMDxmoIfLDGprkYoWH37f/view),
sheet `AllCodas`, SHA-256 `88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d`.
Used tag, start, count and gaps to check the two CSVs. No separate
workbook license identified. Retrieve from the original archive.

## S95T Norway deployment clocks

**Valeria Teloni, Mark P. Johnson, Patrick J. O. Miller and Peter
T. Madsen**, [Shallow food for deep divers. Dynamic foraging behavior of male sperm whales in a high latitude habitat](https://doi.org/10.1016/j.jembe.2007.10.010),
*Journal of Experimental Marine Biology and Ecology* (2008).
[Author-hosted article](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/04/teloni_et_al_2008a.pdf)
SHA-256 `2ff54b9186b8a87b1600a0ccba0c48468d2ebc3167c266f7e14f37c262860d5f`.
Credit the 2005 field and click annotation team. Use the UTC
attachment times for 199a, b and c in Table 1, the description
of focal click detection and the visual observation limits. No
separate open article license assumed. Only derived summaries
and original timing and forecast code are included.

Table 1 labels its times UTC. The [T-101 timing check](https://github.com/vezmenov/whales2human/blob/a6a3c5b2a82abeee8936721cea48c3012c65f351/SOURCES.md#s101c-clock-comparison)
verifies the discrepancy found in [#148](https://github.com/DenisSergeevitch/whales2human/pull/148).
These are relative clock labels for T-95.

## S101B Buzz tables

Saana Isojunno and Patrick J. O. Miller,
[Movement and Biosonar Behavior During Prey Encounters Indicate That Male Sperm Whales Switch Foraging Strategy With Depth](https://doi.org/10.3389/fevo.2018.00200),
*Frontiers in Ecology and Evolution* (2018). Fieldwork and data access
by Mark Johnson, Peter Madsen, the 3S crews and research teams. Credit
the authors for acoustic audits, detection, filtering, classifications
and movement measurements. The article is CC BY. No separate supplement
license assumed. We report derived scores and row locators only.

- [Data Sheet 1](https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1),
  SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`.
  T-119 uses only `IsojunnoMiller_2018_btab.csv` for sw05_199a/b/c, sw17_182a/b
  and sw17_186a/b. Reconstruct chronology using starts and durations.
  Use the presence of a class for study inclusion, earlier movement,
  depth, peak counts, rates and quality for prediction, and pitch variance
  for scoring. No R objects or raw click data used.
- [Supplementary Table 2](https://public-pages-files-2025.frontiersin.org/articles/417124/file/Table_2.DOCX/417124_supplementary-materials_tables_2_docx/1),
  SHA-256 `2e9516dfbd40c5e72aff419fd97e84b04e7912011ead343e02e344986551b0c1`,
  for field definitions and filtering. Same archive and IDs as
  [#101](https://github.com/DenisSergeevitch/whales2human/pull/101).

[T-123](theories/failed/duration.md) uses coarse-filtered
sw05_199a/b/c, sw17_182a/b and sw17_186a/b series in IsojunnoMiller_2018_btab.csv.
No R objects loaded.
Used timing, duration, depth and filtering definitions.

[T-119 recount](https://github.com/DenisSergeevitch/whales2human/pull/234) also uses
`IsojunnoMiller_2018_ltab.csv` from the same Data Sheet 1 release.
Match tag and elapsed time to `btab`. Use bin widths, detection rates
and quality flags on the seven tags above. For a separate measurement
check use the other 21 tags' times, rates and summary counts only.
Credit [#150](https://github.com/DenisSergeevitch/whales2human/pull/150)
for the 10 ms end offset. The peak definitions, comparisons and errors
are our own. The forecast uses the same encounters. No source rows
or audio redistributed.

[T-236](theories/failed/mid-buzz.md) uses the seven tags above.
Take audited bounds from IsojunnoMiller_2018_btab.csv and detected
rates and mean depths from IsojunnoMiller_2018_ltab.csv. Credit
Isojunno and Miller for half-second binning. Use Table 2 field
definitions. Only the published offsets from #119 were needed from
the S148M audit. No independent decoding of that archive here.

[Early renewal](theories/current/renew.md) uses coarse-filtered
sw17_182a/b and sw17_186a/b series in IsojunnoMiller_2018_btab.csv
and IsojunnoMiller_2018_ltab.csv for buzz marks and local rates.
No R objects loaded.
Used timing, rate, movement and filtering definitions.

The [activity forecast](theories/failed/pursuit-rate.md) uses the same definitions for ODBA, quality and peak rate, and the same CSV for all available starts.

[T-150](theories/current/peak-position.md) pairs sw17_182a/b and sw17_186a/b. We joined the following members of Data Sheet 1 by tag and time, using the definitions in Supplementary Table 2.

- `IsojunnoMiller_2018_btab.csv` · audited boundaries, tag IDs, quality and prior mean depths. SHA-256 `23bf8dd42abd08d3535e000504d25b77a7b0f4cd8f226d878baa098356c44c57`.
- `IsojunnoMiller_2018_ltab.csv` · time, duration, quality and click rate by bin, added here to locate the first fastest qualifying half-second and check tied maxima. SHA-256 `623afc548c5e3ae0bfad6b2129717fbb5e7b89437df3d12d94f52f9d0352572d`.

## S243C Individual buzz clicks

**Saana Isojunno and Patrick J. O. Miller**,
[Movement and Biosonar Behavior During Prey Encounters Indicate That Male Sperm Whales Switch Foraging Strategy With Depth](https://doi.org/10.3389/fevo.2018.00200),
*Frontiers in Ecology and Evolution* (2018). Credit the field and
data access teams in [S101B](#s101b-buzz-tables), including Mark
Johnson, Peter Madsen and the 3S crews, and the authors for acoustic
audits, individual detections and level measurements. Article CC BY.
No separate license assumed for the supplements. Link only.

- [Data Sheet 2](https://public-pages-files-2025.frontiersin.org/articles/417124/file/data_sheet_2.zip/417124_supplementary-materials_datasheets_2_zip/1),
  SHA-256 `8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476`.
  Training tags sw05_199a/b/c.
- [Data Sheet 3](https://public-pages-files-2025.frontiersin.org/articles/417124/file/data_sheet_3.zip/417124_supplementary-materials_datasheets_3_zip/1),
  SHA-256 `dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4`.
  Test tags sw17_182a/b and sw17_186a/b.

Use `C_table_<tag>.mat` fields `sfromtot`, `ppeak` and `clipped`
to compare changes between gaps and levels. Reuse [Data Sheet 1
and Table 2](#s101b-buzz-tables) for the same seven deployments,
including unclassified marks. Align the btab summaries and check ltab
half-second maxima against the individual detections. Use the corrected
clocks [as reported in T-119](theories/failed/buzz-peaks.md#which-buzzes-were-actually-in-the-past)
and S148M field definitions. No independent clock fit or new encounters.

[T-280](theories/failed/buzz-opening.md) uses both `IsojunnoMiller_2018_btab.csv` and
`IsojunnoMiller_2018_ltab.csv` in the same Data Sheet 1 on those seven
tags. Join the audited times and durations to full opening bins by tag
and elapsed time. Use depth, vertical speed, acceleration, pitch variance,
bin quality and click rate. The article's acoustic processing section
informs the delay check. Reuse the clock constants in [T-119](experiments/buzz_peaks.py)
without reading the R objects. No original files redistributed.

## S101T Paired tag times

Frans-Peter Lam, Petter H. Kvadsheim, Saana Isojunno, Sander van
IJsselmuide, Paul J. Wensveen, Rune Roland Hansen, Lise D. Sivle,
Lars Kleivane, Lucía Martina Martín López, Benjamin Benti, René Dekeling
and Patrick J. O. Miller, [The 3S-2017 cruise report](https://publications.tno.nl/publication/34627071/pohdo8/TNO-2018-R10958.pdf),
TNO 2018 R10958 (2018), SHA-256
`1a3e36322a4ab6c0104925e7a4bc829a7347bf060e8b95fb05a7310462c50889`.
Tables 3.7–8 give tag attachment, detachment and experimental runs
for the July 1 and 5 pairs. Read compact UTC times as HH:MMSS.
Appendix C describes the magnetometer concern that informed our choice
of pitch. © TNO, all rights reserved. No reports or positions included.
Same 2017 report as [#101](https://github.com/DenisSergeevitch/whales2human/pull/101).

For the [activity forecast](theories/failed/pursuit-rate.md) use section 3.6 and the attachment column in the 2017 tables. The same team also documents the 2016 comparison.

- [The 3S-2016-CAS cruise report, TNO 2018 R10802](https://publications.tno.nl/publication/34627070/Q3bPWP/TNO-2018-R10802.pdf)
  Table 3.8, check non-overlap on May 13. SHA-256
  `3bdc5813d3acf8e6e907866726f946e846aae0122bded9b66e79c6f92e606c72`.

[T-179](theories/failed/repeated-buzz.md) uses the 182 and 186 pairs
and the first no-sonar session start for each pair in Table 3.8 as
training cutoffs. See the [clock comparison in #148](https://github.com/DenisSergeevitch/whales2human/pull/148)
for the distinction between attachment and recording times.

[T-150](theories/current/peak-position.md) uses Tables 3.7–8 for the experimental windows and the original attachment-clock replay. The corrected run uses [S148M](#s148m-norwegian-minute-records) recording origins checked against [S101C](#s101c-clock-comparison). We recomputed `Start_UTC − sfromtot` and matched S101B buzz starts to known minute counts on all four 2017 tags. Credit [#148](https://github.com/DenisSergeevitch/whales2human/pull/148) for the clock correction.

## S166I Italian photo identification

**D. S. Pace, A. Miragliuolo, R. Dernowski, C. Vivaldi and B. Mussi**,
Sapienza University of Rome and Oceanomare Delphis Onlus.
[Acoustically derived growth rates of sperm whales around Ischia and Ventotene Islands, preliminary results](https://agenda.infn.it/event/5931/contributions/60699/attachments/43656/51804/poster_erice.pdf),
Erice 2013 [workshop abstract](https://agenda.infn.it/event/5931/attachments/43639/51783/ERICE2013Abstracts.pdf#page=48).
Credit the field, photo identification and acoustic measurement team.
T-166 uses Tables 1 and 2, the selected usual clicks of Norma and
Brunone from 2004–06. We take year, name, click number and IPI.
The posted PDF text was indexed. A direct download returned HTML,
so the initial file digest in the [check plan](experiments/remote-voice-check.md)
was withdrawn. SHA-256 of the normalized 90 rows is
`914bc368068df9d3e132236bd933dcb1d7edd6360bb47ee5dd1a145b688e6a88`.
Sort numerically by year, then name, then numeric click ID. Join the
four fields by commas with IPI in integer hundredths of a millisecond
and LF after each row. No separate reuse license identified. Only
our analysis and aggregate results are distributed.

## S237M Newborn contacts

**Alaa Maalouf, Joseph DelPreto, Maxime Lucas, Simone Poetto, Jacob Andreas, Antonio Torralba, Shane Gero, Giovanni Petri, Daniela Rus and David F. Gruber** (2026).
[Cooperation by non-kin during birth underpins sperm whale social complexity](https://doi.org/10.1126/science.ady9280),
*Science*. Credit Project CETI, the Dominica Sperm Whale Project
and the authors for the field observations, image processing,
identifications and contact definition. [Accepted manuscript](https://nul.repository.guildhe.ac.uk/id/eprint/2887/)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
SHA-256 `8362ef3aa5ee34d59798df95f318f57b873a36b1113f38ebe309c3f3eccd8df0`.
[T-237](theories/failed/newborn-contact.md) extracts the smoothed
counts and missing observations in Figure S8D, page 30 of the PDF.
See Methods for the 20-pixel rule. Same 8 July 2023 birth as S05.
No raw tracks, photographs or recordings included.

[T-320](theories/failed/age-distance.md) reads filled markers
from Figure 4E (page 16) for the projected distance of each named
whale to the newborn and Figure S8D (page 30) for the video time
scale. [Calibration and independent check](experiments/README.md#age-and-distance-to-a-newborn).
Same accepted version and encounter as T-237. Only derived errors
and selected examples are reported.

## S117A Azores audit

**Alec Burslem, Marga Cerdà, Txema Brotons, Luke Rendell, Mónica A. Silva and Rui Prieto**. [Headbutting Behavior Between Sperm Whales Documented Using Unoccupied Aerial Vehicles](https://doi.org/10.1111/mms.70153), *Marine Mammal Science* (2026). Field observations, acoustic and visual annotations and synchronized film by the original team. [Supplementary deposit](https://doi.org/10.17605/OSF.IO/GUDBK), Case 1, 12 August 2020, version 1. [T-117](theories/failed/azores-turn.md) orders CODA(S) blocks from [Aco_audit_case1.csv](https://osf.io/download/y3htf/?version=1) and computes channel-zero peak ranks from [Case1.mp4](https://osf.io/download/fvwcd/?version=1). Both SHA-256 values are in the [analysis](experiments/azores_turn.py). The [visual audit](https://osf.io/download/56b7j/?version=1), SHA-256 `fdbebdd5783435a92a66c69b2ad4a3f0e144d52d6d441ff7c020679cc95a8ef6`, was inspected for context only. Located via [#113](https://github.com/DenisSergeevitch/whales2human/pull/113). No separate data license identified in the deposit metadata. Link only. No original files redistributed.

[T-113](theories/failed/gudbk.md) uses those same Case 1 files (`Aco_audit_case1.csv` `y3htf` v1, `Vis_audit_case1.csv` `56b7j` v1, and `Case1.mp4` `fvwcd` v1) together with three additional files from the same GUDBK deposit: the Case 2 visual audit [Vis_audit_case2.xlsx](https://osf.io/download/ezund/?version=2) (`ezund` v2, 19 August 2022, SHA-256 `8bc5aeed55b96a9df8c4cb46800a4d3e896a6e3a1dcaa46281a29b39920591b3`), the Case 3 visual audit [Vis_audit_case3.xlsx](https://osf.io/download/98b46/?version=2) (`98b46` v2, 28 July 2022, SHA-256 `7258265c32fbe14df70592e6ac39894d51797c942da47c8be6e029e9d261fc1f`), and the older Case 1 acoustic audit [component-aj48p/Aco_audit_case1.xlsx](https://osf.io/download/89vcp/?version=1) (`89vcp` v1, SHA-256 `733e4ffc0615ab766f3a7f07c64c470a5a2763a957ef24eac0ce5ca27c8942da`). All five table checksums are verified in [gudbk.py](experiments/gudbk.py) and `Case1.mp4` in [gudbk_audio.py](experiments/gudbk_audio.py). No original files redistributed.

## S94 Departure keys

**@sliday with Codex**, [T01 · Fast openings preceded 1 of 87 departures and followed 16](https://github.com/DenisSergeevitch/whales2human/pull/94) (2026), revision [`bde65b88`](https://github.com/sliday/whales2human/blob/bde65b8804d73c7b022271f80384abaf8b9737cd/theories/failed/fast-departure.md). [Pressure selection plan](https://github.com/sliday/whales2human/blob/bde65b8804d73c7b022271f80384abaf8b9737cd/experiments/departure-plan.md) and [87-row event table](https://github.com/sliday/whales2human/blob/bde65b8804d73c7b022271f80384abaf8b9737cd/experiments/departure-events.csv), SHA-256 `d351e0a23fc39c2761058f2fd000b4d56c92b973af639eeab09df66ce32d279e`. The underlying observations are credited to [S01](#s01-dominica-dialogues), [S06](#s06-depth-and-posture) and [Assayag et al.](#s19a-retagged-deployment). We reconstructed eligibility, compared zero-based sample keys and fast flags and counted overlap with #2. Project MIT terms cover original work. We link to the comparison table and do not redistribute it or run code from the other branch.

## S-T18 Tag wearers

**Pernille Tønnesen, Shane Gero, Michael Ladegaard, Mark Johnson and Peter T. Madsen**. [First-year sperm whale calves echolocate and perform long, deep dives](https://doi.org/10.1007/s00265-018-2570-y), Behavioral Ecology and Sociobiology (2018), [Table 1](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf#page=5). Deployment metadata for 1 April 2015. Copyright Springer-Verlag GmbH Germany. Cite only. The table establishes who carried tags without establishing who emitted a given coda.

[T01](theories/current/calf-stay.md) also uses Table 1 for the May 12
2016 adult and calf assignments, as in
[#305](https://github.com/DenisSergeevitch/whales2human/pull/305).

[T-287](theories/current/young-tilt.md) also uses Table 1 for
29 April 2014, 19 and 31 March 2015, and 12 May 2016, alongside
1 April 2015. [Author-hosted article](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf)
SHA-256 `01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf`.
Credit the Dominica Sperm Whale Project field team. We matched stages
by date and wearer to [S19A](#s19a-retagged-deployment). Calf J is
a conditional match following [#238](https://github.com/DenisSergeevitch/whales2human/pull/238).
No paper or original tables redistributed.

[T-337](theories/failed/stage-lull.md) uses the same Table 1 and the
results on Calf J's identity, presumed age and coda pulse intervals.
[Replay and checksums](experiments/README.md#fourth-click-and-age) for
the seven wearers. Calf sensor limits follow [#238](https://github.com/Waland2/whales2human/blob/8a11ee3c4427cdb29c7debe67d5ebe773105e47a/theories/failed/young-depth.md#whose-clicks-whose-clock),
@Waland2 (2026), project MIT terms for original analysis. No figures or
source tables included.

## S-Schulz-2008

Tyler M. Schulz, Hal Whitehead, Shane Gero and Luke Rendell.
[Overlapping and matching of codas in vocal interactions between sperm whales: insights into communication function](https://doi.org/10.1016/j.anbehav.2008.07.032),
*Animal Behaviour* 76 (2008), 1977–1988. Background for considering common
coda types as an alternative explanation. Publisher terms apply. No data,
code or figures were taken from this article.

[T-238](theories/failed/young-depth.md) also uses Table 1 and pp. 7–10 for
deployment dates, identities, age classes and pulse-spacing checks. Credit
the DSWP field team and the authors for acoustic and dive annotations.
In [Fig. 1a,d](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf#page=4)
we compared the plotted profiles and coda periods with the 12 May 2016
[S06](#s06-depth-and-posture) pressure files and [S01](#s01-dominica-dialogues)
and [S19A](#s19a-retagged-deployment) starts. PDF SHA-256
`01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf`.
Reuse the [#162 inputs](experiments/lead-runs/README.md#reproduce) and
[W02 sensors](experiments/inputs.sha256). The additional sw16_133a
sensor for the [clock audit](experiments/young_clock.py) is also in
[#79](https://github.com/DenisSergeevitch/whales2human/pull/79).
[Download pins](experiments/young_inputs.py). No figures, curves or
source tables redistributed.

## S-B25 Dialogue locators

**Gašper Beguš, Ronald Sprouse, Andrej Leban, Miles Silva and Shane Gero**. [Vowel- and Diphthong-Like Spectral Patterns in Sperm Whale Codas](https://doi.org/10.1162/OPMI.a.252), Open Mind (2025), [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594577/#T3). Compare IDs of Pinchy's published dialogue against S19A on 31 March 2015. No figures or annotations copied. No separate data rights assumed.

## S-LR Coverage search

The [manual source search](experiments/lead-runs/search.md) identifies the papers, authors and relevant figures or releases for Mauritius, Tyler Schulz's dissertation and instrumentation leads. Inspected for availability of attributable consecutive social codas only, no material republished and no observations scored. Reuse [S08](#s08-hawaiian-array) and [S09](#s09-whalesonic) as archive leads. The [NOAA Ocean Service](https://oceanservice.noaa.gov/facts/sound.html) approximate speed of sound in water is used only to express a path difference at 1,500 m/s. Accessed 20 December 2026.

For [T-497](theories/current/switch-flag.md), see **Salomé Viethen**,
[Étude comparée du répertoire de codas de deux groupes de cachalots récemment séparés (Île Maurice)](https://cian.lis-lab.fr/pub/S-VIETHEN_Maurice2023_Rapport_Stage-2024.pdf#page=24),
Université de Toulon, 2024, pp. 20–24, Figure 18 (GX011654).
La Voix des Cachalots, Longitude 181 and Indian Ocean Marine Life
Foundation. The report used pulse intervals to assign speaker order.
Methods only, accessed 21 December 2026. No separate reuse terms
identified. No figures or observations copied.

## S148M Norwegian minute records

Saana Isojunno, [Sperm whale response to continous vs pulsed sonar (dataset)](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b),
University of St Andrews, 17 February 2020, CC BY 4.0.
Credit the 2005 and 3S field teams and [Isojunno et al. (2020)](https://doi.org/10.1242/jeb.219741)
for the observations, annotations and minute summaries. We used
`mtab` for seven recording origins and a check of starts against
known counts in UTC minutes. No positions or original rows redistributed.
Credit @Waland2 in [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
and @vezmenov in [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
for the recording-time correction and checks.

The [2005 field team](#s95t-norway-deployment-clocks), 3S crews and
**Saana Isojunno, Paul J. Wensveen, Frans-Peter A. Lam, Petter H.
Kvadsheim, Alexander M. von Benda-Beckmann, Lucía M. Martín López,
Lars Kleivane, Eilidh M. Siegal and Patrick J. O. Miller** collected
the data, audited the recordings and processed the movement and
exposure measurements. See [When the noise goes on](https://doi.org/10.1242/jeb.219741),
*Journal of Experimental Biology* (2020). [Dataset license](https://creativecommons.org/licenses/by/4.0/).

- [Manuscript_mtab_etab.Rd](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd),
  SHA-256 `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
- [Field definitions](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434259/README.txt),
  SHA-256 `8606fbf638d88f5d49b99e3ed9c5ddeda60530c1aabe3a26ef2734bbcf49b1bd`.

Use mtab columns Tag_ID, Start_UTC, sfromtot, depth_first, depth_mean
and availability of nBUZZ for sw05_199a/b/c. Reconstruct origins
and compare S23 depths under two joins. No source data redistributed.

[T-216](theories/failed/regular-time.md) uses mtab row names,
Tag_ID, Start_UTC, sfromtot, Session, depth_first, depth_mean,
pitch_mean, fl_rate, nBUZZ, BUZZ_prop and RC_prop. Seven tags,
sw05_199a/b/c, sw17_182a/b and sw17_186a/b. Derive time histories
and forecast marked regular activity. The same minutes informed
clock checks in [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
and [#157](https://github.com/DenisSergeevitch/whales2human/pull/157).
No source tables redistributed.
Use S101T section 3.6 and Tables 3.7–8 to identify separate whales.
The minute data supply timing for both 2017 pairs.

For [#123](https://github.com/DenisSergeevitch/whales2human/pull/123), only the four derived 2017 recording offsets from
[@Waland2 in #148](https://github.com/Waland2/whales2human/blob/ab7287907f9caadc40b7b5cbaecb8e9687e6e2b1/theories/failed/buzz-strokes.md#why-the-clock-matters) were used. No independent decoding of the minute archive for this test.

For [#190](https://github.com/DenisSergeevitch/whales2human/pull/190), only the four derived 2017 recording offsets from
[@Waland2 in #148](https://github.com/Waland2/whales2human/blob/ab7287907f9caadc40b7b5cbaecb8e9687e6e2b1/theories/failed/buzz-strokes.md#why-the-clock-matters) were used. No independent decoding of the minute archive for this test.

Also used for the activity forecast in [#101](https://github.com/DenisSergeevitch/whales2human/pull/101), as detailed in S101C.

[T-179](theories/failed/repeated-buzz.md) reuses the `mtab` row names,
tag ID, Start_UTC, first depth, fl_rate and nBUZZ for sw05_199a/b/c
and sw17_182a/b and 186a/b. We aligned minutes, coded buzz starts as
present or absent, derived histories and reversals and fitted the three
training models.

## S101C Clock comparison

[@Waland2, T-148 clock audit](https://github.com/Waland2/whales2human/blob/7fbcc94450efcad3034e0a428fc84ae49cfcaf40/experiments/buzz-strokes-plan.md),
20 December 2026. Reuse the reported elapsed-time offsets as a
sensitivity check on S101B, no external code run. The audit compares
S101T and S95T against Saana Isojunno (2020),
[Sperm whale response to continous vs. pulsed sonar](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b),
University of St Andrews, CC BY. Credit the 3S field teams and Isojunno
for the minute summaries. The audit identifies Manuscript_mtab_etab.Rd
by SHA-256 `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
The first correction used only the reported offsets. We subsequently
retrieved and verified the [archive](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd)
using the direct link in [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
(S148M there). We take Tag_ID, Start_UTC, sfromtot and nBUZZ from
mtab for 199a/b/c, 182a/b and 186a/b. Follow the
[variable definitions](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434259/README.txt),
SHA-256 `8606fbf638d88f5d49b99e3ed9c5ddeda60530c1aabe3a26ef2734bbcf49b1bd`.
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Compare
one-minute counts to S101B, preserving multiple starts in a minute.
No external data or code redistributed.

## S130 Mauritius sparring

**Lara Berkenbaum, Hervé Glotin, François Sarano, Walter M. X. Zimmer, Véronique Sarano, Olivier Adam and Pascale Giraudet**. [Audiovisual diarization of overlapping click trains in sperm whale (Physeter macrocephalus) vocal sparring using a three-hydrophone array](https://arxiv.org/abs/2609.12593v1), 11 September 2026, preprint. The team credits Longitude 181, Un Océan De Vie and Label Bleu Productions for fieldwork and video in La Voix des Cachalots. The authors validated detections, assembled tracks and compared acoustic directions with photo-identified individuals on video.

[T-137](theories/failed/sparring-tempo.md) uses [v1](https://arxiv.org/pdf/2609.12593v1), SHA-256 `7488d49345b84da6364e8e38933ccd4db3ac206b452c4ff6d4b494ed068e38aa`. We infer times from four energy panels (3b, 5b, S3b and S5b), with names and counts from Tables II and III. Recordings 081356 and 085452, Mauritius, 4 May 2023. [#130](https://github.com/DenisSergeevitch/whales2human/pull/130) by @SeiOkami supplied the source lead, ID, first two panels' calibration, stem detection parameters and track quality criteria. New implementation and tempo test. [CIANSCAPE](https://sabiod.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/) timed out and the [deposit DOI](https://doi.org/10.5281/zenodo.21891186) did not resolve during this work. No raw tracks used locally. @DenisSergeevitch [reported](https://github.com/DenisSergeevitch/whales2human/pull/137#pullrequestreview-6431635585) a separate measurement using the authors’ [validated table](https://sabiod.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data/20230504_085452_validated_clicks.csv), scene 8, tracks 8 and 9, T_H0. Timing results from the review only. The table request timed out here and its version and terms remain unverified. The [arXiv distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/) grants no general reuse right here. No images, tracks or source recordings redistributed.

For context only, we inspected the text of [Berkenbaum et al.'s 2025 conference poster](https://www.longitude181.org/pdf/cachalots/Poster_Analysis_of_Sperm_whale_dialogues_clicks_by_clicks_an_ethological_approach_OOSC-2025.pdf), *Analysis of sperm whale (Physeter macrocephalus) dialogues, click by click: an ethoacoustic approach*, hosted by Longitude 181, SHA-256 `17f7a29aa4577ca416f1f806bc70d16bf90a6ee694d3888778e5475a3735a782`. No separate license identified. No poster measurements used.

[T-195](theories/failed/sparring-level.md) uses [v1](https://arxiv.org/pdf/2609.12593v1), SHA-256 `7488d49345b84da6364e8e38933ccd4db3ac206b452c4ff6d4b494ed068e38aa`. We infer times and relative levels from four energy panels (3b, 5b, S3b and S5b), with names and counts from Tables II and III. Recordings 081356 and 085452, Mauritius, 4 May 2023. [#130](https://github.com/DenisSergeevitch/whales2human/pull/130) by @SeiOkami supplied the source lead, ID, first two panels' calibration, stem detection parameters and track quality criteria. Reuse the stem processing from [#137](https://github.com/DenisSergeevitch/whales2human/pull/137). Compare top and bottom marker edges and test relative received level in both directions. [CIANSCAPE](https://sabiod.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/) timed out and the [deposit DOI](https://doi.org/10.5281/zenodo.21891186) did not resolve during this work. No raw tracks used. The [arXiv distribution license](https://arxiv.org/licenses/nonexclusive-distrib/1.0/) grants no general reuse right here. No images, tracks or source recordings redistributed.

[T-130](theories/failed/sparring.md) reads the v1 PDF above, Figures 5b and 3b and Tables II and III. We measure half-second count changes and peak-level differences for Ali and Daren on 4 May 2023. For a post-review check we used [four times reported by @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/130#pullrequestreview-6431604142) from [the authors’ scene 3 file](https://sabiod.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data/20230504_081356_validated_clicks.csv), track 4, indices 152, 154, 156 and 159. Matched them to the plotted stems by time. The file timed out and the cited Zenodo record returned 404 on 21 December 2026. Full CSV version, hash and terms remain unverified. No recordings, tables or panels are bundled.

## S160W Norway 2019 paired tags

**Paul J. Wensveen, Saana Isojunno, Petter H. Kvadsheim, Frans-Peter
A. Lam, Charlotte Curé, Alexander M. von Benda-Beckmann and Patrick
J. O. Miller** (2025), [Distance matters to sperm whales. Behavioural
disturbance in response to both sonar received level and source distance](https://doi.org/10.1016/j.marpolbul.2025.117742),
*Marine Pollution Bulletin* 214, 117742. Credit the 3S-2019-OPS field
crews for deploying mixed DTAGs and identifying animals. The study
team annotated the wearer's click trains and buzz starts by listening
and inspecting spectrograms. They also processed pressure, pitch and
exposure records. See [methods and Tables 1–2](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/31812/Wensveen_2025_MPB_Distance-matters-to-sperm-whales_CC.pdf?sequence=1).
Article [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
No separate license identified for the
[study repository](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904).
Link only. No raw tracks, code or tables redistributed.

- [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata)
  SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
  Reuse [#160](https://github.com/DenisSergeevitch/whales2human/pull/160)
  with the two extra devices for a measurement check. Use datetime, ind,
  depth_first, BUZZ_pres and both analysis masks for 241a/b, 244a and
  245a, 248a/b, 250a/b, 255b/c and 259a/b. Compare the nearest and
  completed minutes, keeping each paired deployment together.

  Reuse [#160](https://github.com/DenisSergeevitch/whales2human/pull/160)
  for [T-174](theories/failed/gulf-ascent.md). Use datetime, ind,
  depth_first, BUZZ_pres and both analysis masks on 241a/b, 244a and
  245a, 255b/c and 259a/b to train and check ascent predictions.

  Reuse for the [sonar rate control](theories/failed/sonar-rate.md). Use
  datetime, ind, BUZZ_pres, state, TS, NS, SEL_max_incr and both fit masks
  on the 15 tags inside the masks. A session is a run of positive
  SEL_max_incr or of NS. The reference is the same tag's record before its
  first session. Read with the `rdata` parser. No supplied R code executed.

- [Supplementary_code.R](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_code.R)
  SHA-256 `7efd135b7988da9f5cefd0d56b668ff2feb0027a632e03b51668dde9fd87f9be`.
  Consulted for the field names. No supplied R code executed.

### T-442 paired minutes

[T-442](theories/failed/buzz-layer.md) · [#442](https://github.com/DenisSergeevitch/whales2human/pull/442). Reuse the versions, terms and field-team credits
listed above. We used the following fields for the comparison.

- [Wensveen et al., S160W](#s160w-norway-2019-paired-tags), methods §2.3
  and Tables 1–3. Use `mtab` row names, ind, datetime, depth_first,
  fluken, BUZZ_pres and fitBool_baseline for 241a/b, 244a/245a, 255b/c
  and 259a/b. Use the [3S-2019-OPS report, S164F](#s164f-double-deployments)
  Tables 3.1 and 3.8 for double deployments and the 241 dive notes.
- [Isojunno and the field teams, S148M](#s148m-norwegian-minute-records),
  including the field definitions. Use `mtab` row names, Tag_ID, Start_UTC,
  Session, depth_first, fl_rate, nBUZZ and BUZZ_prop on 199a/b, 182a/b
  and 186a/b. Convert counts to start indicators. Check preceding buzz
  time separately. See [Teloni et al., S95T](#s95t-norway-deployment-clocks)
  for the 2005 sighting and [Lam et al., S101T](#s101t-paired-tag-times)
  Tables 3.7–8 for 2017 deployments. Use the recording clocks as in
  [T-127](theories/failed/search-time.md#recording-origins).

We credit the original teams for collection, wearer attribution and
minute summaries. [@vezmenov](https://github.com/DenisSergeevitch/whales2human/pull/442#issuecomment-7899847400)
proposed splitting the saving and checking the full minute.
[@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/442#pullrequestreview-6434487889)
independently recounted both panels and suggested simpler comparisons.
We recomputed those checks from S160W and S148M. The [forecasts, time shifts and bound](experiments/buzz-layer/README.md)
are our reanalysis. No input rows, locations or third-party code included.

## S368P Buzz direction comparison

@ildarshidullin-png with Claude Code, 2026, [A feeding buzz forecast
another whale's next minute no better forward than backward, with
copying capped at 7.5%](https://github.com/DenisSergeevitch/whales2human/pull/339).
[Comparison at 51e08e8e](https://github.com/ildarshidullin-png/whales2human/blob/51e08e8e8be8237243dc6226d267ce27fbf9efc9/experiments/buzz_copy.py),
[project MIT license](LICENSE). For [T-368](theories/failed/buzz-direction.md) we read the matching
and adjustment rules and independently reconstructed the two risk
differences. We checked physical minute pairs after swapping roles.
No PR code run or copied. The separate copying bound was not retested.

- [S148M](#s148m-norwegian-minute-records) and [S160W](#s160w-norway-2019-paired-tags) supply the observations and expert
  annotations, reused after [T-216](theories/failed/regular-time.md)
  and [T-179](theories/failed/repeated-buzz.md). Use the pinned
  `mtab` row names, `depth_first`, wearer IDs, minute starts, stroke
  counts, baseline selections and buzz indicators. S148M uses
  `Tag_ID`, `Start_UTC`, `fl_rate`, `Session`, `nBUZZ` and
  `BUZZ_prop` on 199a/b/c, 182a/b and 186a/b. S160W uses `ind`,
  `datetime`, `fluken`, `fitBool_baseline` and `BUZZ_pres` on 241a/b,
  244a/245a, 255b/c and 259a/b. Use 254a and donor-only 255d for
  the comparison audit alone. Consult the S148M field definitions
  and S160W paper and supplementary script for variable meanings.
- [S95T](#s95t-norway-deployment-clocks), [S101T](#s101t-paired-tag-times), [S160W](#s160w-norway-2019-paired-tags) and [S164F](#s164f-double-deployments) inform the
  [deployment groups](experiments/buzz-direction/README.md).
  Exclude double deployments 248a/b and 250a/b and the 253b/c retag.
  Align completed minutes, estimate movement histories and predict new
  starts. Terms and checksums remain with each original entry. Only
  original analysis, example locators and derived summaries shared.

## S382B Bleik stereo

- **Whalesafari Andenes** (2025), [Audio of orcas harassing sperm whales in Bleik Canyon, northern Norway, on 23-07-2011](https://doi.org/10.17632/98j23jpzfn.2),
  Mendeley Data v2, 25 March 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Field recording by Whalesafari from M/S Reine. Stereo PCM16,
  44.1 kHz, `MMSCI-5575_SuppMatA_2011underwateraudio.wav`,
  SHA-256 `f05fe09a0aaa4d04685f986d94d3483f4cf9e1aa6ed902e1d59ae6ff5fa7f8c4`.
  Derive timing, relative level and within-click lags on file seconds
  4320–4800. Add artificial pulses locally. No audio redistributed.
- **Mel Cosentino, Emily T. Griffiths, Jade A. van Dam and Ceres H.
  van Dongen** (2025), [Skittish Males in High Latitudes](https://doi.org/10.1111/mms.70057),
  *Marine Mammal Science* 41, e70057. Use their 2011 narrative,
  Figures 2 and 3 captions, autocorrelation method and approximate
  size estimates to set clock, windows and candidate spacing bands.
  No author event table used.
- **Bjarke Klit Nielsen and Bertel Møhl** (2006),
  [Hull-mounted hydrophones for passive acoustic detection and tracking of sperm whales](https://doi.org/10.1016/j.apacoust.2006.05.008),
  *Applied Acoustics* 67, 1175–1186. [Author PDF](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/04/nielsen_and_mohl_2006.pdf),
  SHA-256 `8ea2a3d05a85d8c017b97dd34ac8a6beeb3ca0f990acb53bfa4d11a245224eea`.
  Figure 7 for the vessel's two-receiver context. No transfer of
  a geometry calibration to 2011. Both articles linked only.

## S174G Gulf trio

- **Ann E. Jochens and Douglas C. Biggs** (eds., 2003), [Sperm Whale
  Seismic Study in the Gulf of Mexico, Annual Report, Year 1](https://espis.boem.gov/final%20reports/3041.pdf),
  OCS Study MMS 2003-069. Credit the SWSS field teams and **Peter
  Tyack, Mark Johnson and Patrick Miller** at WHOI for the tagged
  observations and analysis in §5.7. Table 3.2.2, text on pp. 115–116
  and Figure 5.7.6 on p. 119 (PDF page 128). SHA-256
  `d63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3`.
  [T-174](theories/failed/gulf-ascent.md) reads three depth traces
  and candidate creak symbols on 11 September 2002 from Im12, SHA-256
  `9502e0911167d043dd2e4a719bbc9123f0108d2c0b50a43028877f582d7ba528`.
- **Patrick J. O. Miller et al.** (2009), [Using at-sea experiments to
  study the effects of airguns on the foraging behavior of sperm whales
  in the Gulf of Mexico](https://doi.org/10.1016/j.dsr.2009.02.008).
  [Author PDF](https://www.marinebioacoustics.com/files/2009/Miller_et_al_2009.pdf)
  SHA-256 `3a0621d8abd590db467b40229a243eba8f4c9ee70bb5c5c414ccc4322e15b016`.
  Table 1, experiment 2, for simultaneous devices and shared exposure
  interval. Use local time. No track coordinates used.
- **John Hildebrand et al.** (2012), [Passive acoustic monitoring of
  cetaceans in the northern Gulf of Mexico during 2010–2011](https://www.cetus.ucsd.edu/docs/reports/HildebrandNRDA-July2012.pdf),
  Scripps, WhaleAcoustics and St Andrews, July report #20105138.
  SHA-256 `2ac583b3daf12801f219753bdebdc572f39524a7354894a5c5e0f49c2aa64669`.
  Figure 8 and p. 11 reuse earlier SWSS records. Check simultaneous
  assignment of 254a/b/c. Do not equate the report title with recording
  dates or transfer time boundaries between plots.
- [T-180](theories/failed/gulf-click-clock.md) reuses the reports.
  Read Hildebrand Figure 8 green coverage and black periods on all
  32 nonempty rows. Test 254a/b/c and 165a/b with Miller Table 1,
  experiments 2 and 4, and check Figures 1 and 4 on 165b and 165a.
  Use Year 1 Table 3.2.2 to verify the 254 devices.
- Publicly readable reports and author copy. Separate figure and data
  reuse rights unclear. Link only. No PDFs, images or digitized series
  included.

For [#199](https://github.com/DenisSergeevitch/whales2human/pull/199) use the GovInfo copy of
[Sperm Whale Seismic Study in the Gulf of Mexico, Annual Report, Year 1](https://www.govinfo.gov/content/pkg/GOVPUB-I-655edc11032789b4b456bbb93b8fd9d6/pdf/GOVPUB-I-655edc11032789b4b456bbb93b8fd9d6.pdf#page=128),
OCS Study MMS 2003-069. Credit SWSS field teams and Peter Tyack,
Mark Johnson and Patrick Miller at WHOI for tag observations and
analysis in section 5.7. Used only Figure 5.7.6 on p. 119 (PDF 128),
11 September 2002. GovInfo Im12 SHA-256
`9502e0911167d043dd2e4a719bbc9123f0108d2c0b50a43028877f582d7ba528`.
The image matches the digest in [#174](https://github.com/DenisSergeevitch/whales2human/pull/174).
Credit @vezmenov for finding the figure, panel calibration and symbol
screen. Independently implemented template extraction, depth sampling
and paired forecasts. Public report, separate reuse terms unclear.
No figure or digitized tracks included.

## S164F Double deployments

**Petter H. Kvadsheim, Frans-Peter A. Lam and the 3S-2019-OPS cruise
report team** (2020). [Studying the effect of source proximity in sperm whales and continous sonar in pilot whales using operational sonars](https://www.ffi.no/en/publications-archive/studying-the-effect-of-source-proximity-in-sperm-whales-and-continous-sonar-in-pilot-whales-using-operational-sonars-the-3s-2019-ops-cruise-report),
Norwegian Defence Research Establishment, FFI report 20/01749,
13 July 2020. [Full report](https://kudos.dfo.no/dokument/b6ca79ed-c868-4904-9a63-f446ad01e882/filer/6d368b7c-e3ed-4b8b-a33a-9aa1ecc8b27a.pdf)
SHA-256 `204ab773f3a29f212563e7c801afc54b4640a433c03f39f147d762a3b3a0ec07`.
Use Table 3.1 note 1 and Figures 3.8 and 3.9 for device-to-whale
assignment in experiments 4 and 5. Credit the field team for deployment
records. No separate reuse license assumed. Link only.

## S293P Paired click spectra

**Gašper Beguš, Ronald L. Sprouse, Andrej Leban, Miles Silva and Shane Gero**. [Vowel- and Diphthong-Like Spectral Patterns in Sperm Whale Codas](https://doi.org/10.1162/OPMI.a.252), *Open Mind* (2025). Field recordings by the Dominica Sperm Whale Project. [OSF deposit](https://doi.org/10.17605/OSF.IO/A32KE), [clickspec.csv](https://osf.io/download/eqvt5/), SHA-256 `f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60`. [Figure S10, supplement p. 7](https://pmc-oa-opendata.s3.amazonaws.com/PMC12594577.1/opmi-09-1849-s001.pdf#page=7), SHA-256 `e5a4f5e094280f0a0d87edbc5c77c909dd2be62757c5d070232389cb9258dd5a`. [T-293](theories/current/paired-turns.md) uses first-pulse spectra to compare ordinal clicks on 119 and 090, checks missing coverage on 078, and uses the authors' TBB/Sally example as a candidate subset. Separate data redistribution terms unclear. Link only. No raw spectra or figures included.

The same track uses [S58B](#s58b-spectral-labels) [codasp.csv](https://osf.io/download/3nkf8/) (SHA-256 `770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b`), both category fields and timing type. Reused [S19A](#s19a-retagged-deployment) for times, local roles, wearer labels and ID crosswalks, [S01](#s01-dominica-dialogues) for competing marks and triple starts, and [S06](#s06-depth-and-posture) for heading, pitch and wearer-frame vectors. No new encounters.

## S185B Bahamas tracks

**AUTEC and the US Naval Undersea Warfare Center** recorded and
distributed the Bahamas benchmark for the 2005 Monaco workshop.
**Hervé Glotin, Frédéric Caudal and Pascale Giraudet**, [Whale
cocktail party, real-time multiple tracking and signal analyses](https://glotin.univ-tln.fr/oncet/GLOTIN_etal_Whale_Cocktail_Party_Int_JOURN_CANADIAN_ACOUSTICS_spring2008.pdf),
*Canadian Acoustics* 36 (2008), D1, Figures 6–7. SHA-256
`577a5434a95607b575a3d55d0cb0f02ae4d62e4f89cded0922116656d6a5daad`.
The paper dates the recordings to March 2002. Credit the Toulon
[ONCET team](https://glotin.univ-tln.fr/oncet/) for the demonstrations
and estimated tracks.

[T02](theories/current/bahamas-echo.md) reads only the first audio
channel of [B2](https://glotin.univ-tln.fr/PIMC/DEMO/VIDEO/PIMCTRACK_V30_Bahamas_demo_NORMAL_hydro1.mp4)
after a stereo similarity check. Compare the short H1 WAV and use
relative H1 geometry and all five position tables from the
[B3 data directory](https://glotin.univ-tln.fr/PIMC/DEMO/demo_3d/data/)
to predict direct versus reflected delays. Exact SHA-256 values for
all eight inputs are in the [scorer](experiments/bahamas_echo.py).
No demo software executed. The page describes the data as public.
No separate license identified. Link only. No audio, coordinates
or trajectories redistributed.

## S188G Guadeloupe echoes

**Yves Le Gall, Marie Ponchart and Eric Menut (IFREMER)**, 2025,
[Acoustic dataset recorded during a technical trials campaign on the R/V
L'Atalante, including numerous marine mammal sound emissions](https://doi.org/10.17882/107662).
SEANOE [record](https://www.seanoe.org/data/00965/107662/), ZIP 121020,
7,865,129,049 bytes, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
One 40 m recorder, 256 kHz, 9 March 2025 UTC. Use every tenth WAV from
12:30 through 16:30 inclusive. [25 SHA-256 values](experiments/guadeloupe.sha256).
[T02](theories/current/guadeloupe.md) filters the sound, tests delayed
copies and adds known synthetic pulses in memory for a separate control.
No acoustic labels assumed. Publish only methods and measurements.

## SP1 Retagged openings

Same release as [S19A](#s19a-retagged-deployment). The label SP1 identifies its use in this replay.

**Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant**, [Exploring statistical relations between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665), *Bioacoustics* (2026). Field recordings by the Dominica Sperm Whale Project. [2025 retagged annotations](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. The paper is CC BY 4.0. The repository's [license](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/LICENSE) says Apache 2.0 and its README says MIT. Separate data terms are unclear. Retrieve the file from the authors.

We used deployment, wearer and role fields, focal labels, start times and intervals between clicks and between pulses within clicks on the [eight dates](experiments/README.md#pitch-motion). We reconstructed the timing and checked simultaneous views without using the table's pairing or outcome fields. The same release appears in [#19](https://github.com/DenisSergeevitch/whales2human/pull/19) as S19A and [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) as S22. No source rows or notebooks bundled.

## SP2 Swimming gaits

**Patrick J. O. Miller, Mark P. Johnson, Peter L. Tyack and Eugene A. Terray**, [Swimming gaits, passive drag and buoyancy of diving sperm whales](https://doi.org/10.1242/jeb.00993), *Journal of Experimental Biology* (2004), version of record. The reported difference between steady stroking and gliding motivated the question. We chose the pitch measure and frequency band ourselves. Citation only under the publisher's terms.

## SP3 Attribution methods

These are method credits to contributors to this project (2026). We read their reports or plans and implemented our own checks. No external analysis code or derived tables were copied.

- **@yes-i-like-pina-coladas**, [T01 · The descent was visible ten seconds before the clicks](https://github.com/yes-i-like-pina-coladas/whales2human/blob/78bdb4847d9a1ed25706bf888ff733191114e9ba/theories/current/paired-descent.md), [#14](https://github.com/DenisSergeevitch/whales2human/pull/14). Four-gap matching, a modal clock offset and displaced bins. Our audit uses SP1 and requires both five-click prefixes by one second.
- **@siriusfreak**, [voice marker plan](https://github.com/siriusfreak/whales2human/blob/ea8c3950f307bab4dff36d5f316ab4a79a23c40c/experiments/ipi-roles-plan.md) and [partner-call plan](https://github.com/siriusfreak/whales2human/blob/2a340957254c7efda38d66cf02344f58f6086c7b/experiments/partner-fluke-plan.md), [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) and [#76](https://github.com/DenisSergeevitch/whales2human/pull/76). Within-click pulse timing, missing code and 0.10 ms tolerance. Our retrospective check compares opening triples with prior wearer triples on that recorder. [T-465](theories/current/own-cycle.md#post-hoc-diagnostics-after-the-second-review) ([#465](https://github.com/DenisSergeevitch/whales2human/pull/465)) reuses the coda-IPI median, 65535-as-missing and 0.10 ms tolerance to split other codas near the wearer signature (post hoc diagnostic).

## S27G Gero thesis

**Shane Gero**. *On the dynamics of social relationships and vocal communication between individuals and social units of sperm whales*. PhD thesis, Department of Biology, Dalhousie University, Halifax (December 2012). [DalSpace handle 10222/15852](https://dal.scholaris.ca/handle/10222/15852). Field data from the [Dominica Sperm Whale Project](https://www.thespermwhaleproject.org/). Copyright Shane Gero, distributed under the DalSpace non-exclusive distribution licence, with no open licence. We cite facts by page and do not reproduce its tables, figures or text. [#27](https://github.com/DenisSergeevitch/whales2human/pull/27) owns this ID, first written as S15; [#26](https://github.com/DenisSergeevitch/whales2human/pull/26) carries the same entry.

T-27 in [#27](https://github.com/DenisSergeevitch/whales2human/pull/27) uses facts from the unit accounts on pp. 23–28 and 79–86: the name, social unit, sex and age class of identified whales in units A, F, J, S and U, including which whales were calves or juveniles in 2005–2010 and when calves were born. These facts form the `LABELS` table in `experiments/role_from_voice.py`: 22 whale numbers with name, unit and an immature or adult label, fixed before scoring.

T-26 in [#26](https://github.com/DenisSergeevitch/whales2human/pull/26) uses facts from the unit accounts to describe the tag wearers it names: Fork (5151) is an adult female of unit U, and Tweak (6070) is a male born in late 2007, the son of Pinchy (5560) of unit F. These facts only describe the listeners and enter no score.

## S28V Caribbean repertoires

**Felicia Vachon, Taylor A. Hersh, Luke Rendell, Shane Gero and Hal
Whitehead** (2022). [Ocean nomads or island specialists? Culturally
driven habitat partitioning contrasts in scale between geographically
isolated sperm whale populations](https://doi.org/10.1098/rsos.211737),
Royal Society Open Science 9, 211737. Credit the Dominica Sperm Whale
Project and the 2019–20 survey teams for the observations and the
authors for the coda catalogue and group analysis. Retain the source
ID used by @vsem-azamat in [#28](https://github.com/DenisSergeevitch/whales2human/pull/28).

- [Acoustic data v1](https://doi.org/10.6084/m9.figshare.19732274.v1),
  [rsos211737_si_002.xlsx](https://ndownloader.figshare.com/files/35056751),
  SHA-256 `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8`.
  [T-358](theories/failed/clan-depth.md) uses FULL dates, NumClicks
  and ICI1–4 by SGUnit in 2005–12 and FVUnit in 2019–20. Average
  opening similarities by unit. On 12 April 2016 only, compare
  sw103a REC, count and gaps with S19A and read SGUnit, FVUnit and
  FVgrp for context after transfer. No new encounter from this link.
- [Figure 1, page 5](https://pmc-oa-opendata.s3.amazonaws.com/PMC9114939.1/PMC9114939.1.pdf#page=5),
  PDF SHA-256 `7302aa2850af703984137b7011a943380df90266a4a942ea883cebcfb7d6b9be`.
  Read the colour above EE in the repertoire dendrogram. Article
  and workbook [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  No worksheet, figure or recordings included.

[T-366](theories/failed/local-turn.md) uses section 3.1 for the acoustic premise.
After scoring, we checked recording IDs, dates and unit labels on FULL.
On 12 April 2016, 135 sw103a rows plus 104 others give 239 for EE,
as in Table S2. Figure 1 puts EE in the EC2 cluster. Table S3 has no
EE photo-ID entry. These records overlap [S01](#s01-dominica-dialogues)
and [S19A](#s19a-retagged-deployment).

- [Figures and tables v2](https://doi.org/10.6084/m9.figshare.19732271.v2),
  [rsos211737_si_001.docx](https://ndownloader.figshare.com/files/35110074),
  SHA-256 `a88ea7e59f682472efe14892d858a30d293a53fcc6bdb17561eafcccaed83408`.
  Vachon et al., [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  No source tables or figures redistributed.

### S28V Caribbean codas

The Royal Society, figshare v1, 9 May 2022.
Credit the authors and Caribbean field and annotation teams including
the Dominica Sperm Whale Project. Thanks to @vsem-azamat for identifying
this archive in [#28](https://github.com/DenisSergeevitch/whales2human/pull/28).
[T-329](theories/failed/dialect-turn.md) takes all 6,181 rows of
`FULL` with calendar year 2019 or 2020, excluding the older years
that overlap S01. This selection uses year regardless of survey.
We used dates, click counts and the first four intervals to compute
daily scores. We did not assign clans or redistribute the workbook.

## S358G Unit labels

**Shane Gero, Hal Whitehead and Luke Rendell**, [Individual, unit and
vocal clan level identity cues in sperm whale codas](https://doi.org/10.1098/rsos.150372),
Royal Society Open Science 3, 150372 (2016), results and Figure 1
for the nine common unit names. See also [S82R](#s82r-recording-identifiers).
**Shane Gero, Anne Bøttcher, Hal Whitehead and Peter Teglberg Madsen**,
[Socially segregated, sympatric sperm whale clans in the Atlantic
Ocean](https://doi.org/10.1098/rsos.160061), Royal Society Open
Science 3, 160061 (2016), results and Figure 1 for K and P in EC2
and the EC1 comparison. Published versions, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Credit the original Dominica teams for field and acoustic attribution.
Use only the group names and historical contrast for T-358. All scored
intervals come from S28V, S01 or S19A.

## S207R Artifact audit

[@neurogen-dev and contributors, historical model snapshot](https://github.com/neurogen-dev/whale-coda-translator/tree/0c1c280222247b5990402f307c3c80031ee819ff) (2026). [T-207](experiments/translator/README.md) retires the tool claims in [the submitted version](https://github.com/neurogen-dev/whales2human/blob/7e48678ff08351c99a5d9787260fdf9df35a1dcc/experiments/translator/README.md). The following inventory documents prior use. None of these artifacts is included or required by the replay.

| Artifact at that revision | Origin and reuse limits |
| --- | --- |
| `metadata/join.csv` | [Zer0dot, sperm-whale-coda-labels, 2026](https://github.com/Zer0dot/sperm-whale-coda-labels/blob/f5f7a5ba19589efa341e7a33c80b3a32bff3042c/out/join.csv), 1,382 inferred links between [S07](#s07-wham-clips) clips and [S01](#s01-dominica-dialogues) DominicaCodas. Byte-identical SHA-256 `abf903380d936b85da7b545c46bcfa2246c1930f82b6f052824e67248e2de011`. The upstream README names MIT for code and CC BY 4.0 for audio. No separate grant verified for the mapping. |
| `metadata/phon_behav.csv` | Coda-number join of [Beguš et al., S58B](#s58b-spectral-labels) hand and automatic labels (`codamd.csv`, `codasp.csv`), [S19A](#s19a-retagged-deployment) tag times and [S06](#s06-depth-and-posture) derived depth, speed, posture and follow-up fields. S06 is CC BY 4.0. Separate S19A and S58B table rights remain unclear. Use the original deposits. |
| `metadata/whale_meta.csv` | [Dominica field profiles, e.g. ATWOOD](https://spermwhalesdominica.com/whales/atwood/) as recorded in the 2026 snapshot. Public sex, unit and birth information with derived age bounds. No separate reuse permission established. |
| `embeddings/ast_emb.npy`, `ast_emb_ids.npy`, `audio_cnn_emb_all.npy` | S07 audio (DSWP, CC BY 4.0), joined clip IDs, pooled AST features and features of a supervised type CNN. The AST model is [Gong, Chung and Glass, 2021](https://arxiv.org/abs/2104.01778), [AudioSet checkpoint card, BSD-3-Clause](https://huggingface.co/MIT/ast-finetuned-audioset-10-10-0.4593/tree/f826b80d28226b62986cc218e5cec390b1096902). The old extraction did not record its resolved upstream commit. The pinned card documents the reference checkpoint only. |
| `audio_cnn_final.pt`, `cnn_probe.joblib`, `ast_aux_probes.joblib` | Locally fitted type CNN and type classifier on joined S07 labels, plus auxiliary estimators on AST features and derived labels. The CNN encoder saw the evaluation clips. [Shuffled folds](https://github.com/neurogen-dev/whale-coda-translator/blob/0c1c280222247b5990402f307c3c80031ee819ff/evaluate_cv.py#L28-L45) on 94 ATWOOD clips for direction retain file duration, padding and session information. No independent day or animal test of those probes. |

The snapshot's [MIT file](https://github.com/neurogen-dev/whale-coda-translator/blob/0c1c280222247b5990402f307c3c80031ee819ff/LICENSE) covers contributor software. We found no separate, verified clearance for redistribution of derived tables, embeddings or fitted weights incorporating these inputs. Preserve source-specific attribution and terms and seek clarification from the relevant stewards before sharing. The new calculation uses only S01 for the count and clock audit, S19A marks and S06 pressure.

## S81A April annotations

**Shane Gero and the Dominica Sperm Whale Project**. [Shane_Annotations.xlsx](https://drive.google.com/file/d/1inSyh4nKBb7OMDxmoIfLDGprkYoWH37f/view), 2014–2016 tag annotations, workbook dated December 2023. Distributed through the [2014–2016 tag folder](https://drive.google.com/drive/folders/1eEm_6zgBSoBSdwH_q1H4RH_prN5t6eAp) of [Gubnitsky et al.](#s04-may-recordings). SHA-256 `88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d`. [T02](theories/current/two-tag-order.md#what-survives-without-a-waveform) reads AllCodas rows 2693, 2705, 2764 and 2775, header included. Compare codaNUM2018, REC, TsTo, nClicks, ICI1–4 and IPI1–5 to the same April recordings in [S01](#s01-dominica-dialogues) and [S19A](#s19a-retagged-deployment). No separate workbook license identified. Link only. [S01 authors report restricted raw audio access](https://www.nature.com/articles/s41467-024-47221-8#data-availability).

## S81O Coda overlap study

**Tyler M. Schulz, Hal Whitehead, Shane Gero and Luke Rendell**. [Overlapping and matching of codas in vocal interactions between sperm whales: insights into communication function](https://doi.org/10.1016/j.anbehav.2008.07.032), *Animal Behaviour* (2008). Background for the expected direction in the [two-tag check](theories/current/two-tag-order.md). We designed the arrival-order test. No data, figures or code were reused.

## S81D Dolphin response time

**Sam H. Ridgway**. [Neural time and movement time in choice of whistle or pulse burst responses to different auditory stimuli by dolphins](https://doi.org/10.1121/1.3523431), *Journal of the Acoustical Society of America* 129, 1073–1080 (2011). The [two-tag check](theories/current/two-tag-order.md) cites the [published abstract](https://pubmed.ncbi.nlm.nih.gov/21361463/) for the range of mean tone-response times of the fastest of three trained bottlenose dolphins. No threshold for sperm whales was taken from this work. No data, figures or code were reused.
## S91G Pulse interval size

**Jonathan C. D. Gordon**. Evaluation of a method for determining the length of sperm whales (*Physeter catodon*) from their vocalizations. *Journal of Zoology* 224(2): 301–314 (1991). [doi:10.1111/j.1469-7998.1991.tb04807.x](https://doi.org/10.1111/j.1469-7998.1991.tb04807.x). Publisher copyright; metadata checked through Crossref. No data, figures or text reused.

[T-403](theories/failed/size-reply.md) in [#403](https://github.com/DenisSergeevitch/whales2human/pull/403) cites the paper only for the premise that the interval between pulses within one click grows with head and body length, so that a larger IPI on the same tag is read as a larger animal. The size thresholds and every number in the test come from the S19A IPI columns, not from this paper.

## S27K Konrad thesis

**Christine M. Konrad**. *Kinship in sperm whale society: effects on association, alloparental care and vocalizations*. MSc thesis, Dalhousie University, Halifax (December 2017). [DalSpace handle 10222/73515](https://dal.scholaris.ca/handle/10222/73515). Copyright Christine M. Konrad, distributed under the DalSpace non-exclusive distribution licence, with no open licence. We cite facts by table and do not reproduce the tables. First written as S16 in [#27](https://github.com/DenisSergeevitch/whales2human/pull/27).

[T-27](theories/current/role-from-voice.md) uses facts that confirm the life stage and sex of Scar (5727) and Canopener (6058) and the mother–calf pairs of unit F: Table 3.1 (calves and their genetically determined mothers, p. 58), the section 3.4 discussion of allocare (about p. 70), which calls Canopener a juvenile female and Scar a juvenile male, and Table 4.5 (p. 89), which lists Scar as a male with mother Pinchy.

## S27C Calf repertoires

**Shane Gero, Hal Whitehead and Luke Rendell**. [Individual, unit and vocal clan level identity cues in sperm whale codas](https://doi.org/10.1098/rsos.150372), *Royal Society Open Science* 3(1): 150372 (2016). Open access under CC BY 4.0. [S82R](#s82r-recording-identifiers) cites the same paper for attribution context. First written as S17 in [#27](https://github.com/DenisSergeevitch/whales2human/pull/27).

[T-27](theories/current/role-from-voice.md) reproduces this paper's reported contrast on the same 2005–2010 Dominica whales: calves and juveniles used more coda types than adults (mean 8.6 against 4.9) and all calves used `4R1`. We used only the published direction, means and wording to frame the test and compare results. No data or figures from the paper were used. Our coda attributions come from [S01](#s01-dominica-dialogues), which may differ from the classification used in 2016.

## S147M Mauritius

**Olivier Adam, Adrien Yernaux, Marie Sauvêtre, Justine Ngosso Macky, Gregory Nuel and colleagues**, [Study of behaviours and emitted codas during sperm whales social interactions](https://doi.org/10.48465/fa.2020.1088), Forum Acusticum 2020, pp. 3225–3227, [HAL-03230838, submitted 26 May 2021](https://www.unoceandevie.com/wp-content/uploads/2025/04/6-Studyofbehavioursandemittedcodasduringsperm.pdf). Collection by MMCO, Longitude 181 and Label Bleu, behavioral coding by the study team. Methods only for the 2017–18 inventory question. Recording and annotation terms unverified. No redistribution.

## S147C Logger

**D. M. Vogt, J. DelPreto, M. Salino-Hugg and colleagues**, [An open-source bio-logger for studying cetacean behavior and communication](https://doi.org/10.1371/journal.pone.0337093), PLOS ONE 20, e0337093 (2025), published article, CC BY. Cited for audio and motion synchronization capabilities only. No claim about public access to paired deployments or reuse rights for any field data.

## S180C Gulf clocks

- **Ann E. Jochens and Douglas C. Biggs** (2004), [Sperm Whale Seismic
  Study in the Gulf of Mexico, Annual Report, Year 2](https://espis.boem.gov/final%20reports/3005.pdf),
  OCS Study MMS 2004-067. Credit SWSS 2003 D-tag and visual teams.
  Tables 3.2.6 and 3.2.8 with §3.2 text for the 14 June pair, release
  notes and initial association. SHA-256
  `e83acec155f7d1a2d080ae07022168100d26d3f245fa28a5d46cee2b23008c11`.
- **Jessica Ward et al.** (2012), [Passive acoustic density estimation
  of sperm whales in the Tongue of the Ocean, Bahamas](https://doi.org/10.1111/j.1748-7692.2011.00560.x),
  *Marine Mammal Science* 28, [Table 1, p. E451](https://www.academia.edu/22760087/Passive_acoustic_density_estimation_of_sperm_whales_in_the_Tongue_of_the_Ocean_Bahamas).
  Compare tag-on times for the Gulf reference records 254a/b/c and
  165a. No Bahamas hydrophone records used.
- [T-180](theories/failed/gulf-click-clock.md) uses published times
  only. Researcher and publisher terms apply. No separate license
  identified. No figures or tag series included.

## S187D Aspect of coda clicks

**Tyler M. Schulz, Hal Whitehead and Luke Rendell**. [Off-axis effects on
the multi-pulse structure of sperm whale coda clicks](https://doi.org/10.1121/1.3075598),
*Journal of the Acoustical Society of America* 125, 1768–1773 (2009).
[Indexed abstract](https://pubmed.ncbi.nlm.nih.gov/19275333/), version of
record. Context for the orientation hypothesis only. Publisher terms
apply. No figures, measurements or recordings reused.

## S212P Pulse check

**@KarimovDev with OpenAI Codex**, [T-90 paired alignment checks](https://github.com/KarimovDev/whales2human/blob/e8a561010713ce82a4bc7895291bb21c83cc9108/experiments/alignment-checks.md)
(2026), [MIT](https://github.com/KarimovDev/whales2human/blob/e8a561010713ce82a4bc7895291bb21c83cc9108/LICENSE).
Method credit only. [T-212](theories/current/stretch.md) applies
the pulse-spacing screen to exact prefix matches in the same
[S19A](#s19a-retagged-deployment) release. Use the median of at
least three of the first five pulse intervals in 1–7 ms per view.
Require at least ten other valid focal openings per reference,
reference medians >0.20 ms apart and both views within 0.10 ms of
the presumed caller's reference. These annotations do not establish
an independent source identity. No third-party data or code bundled.

## S272S Duet transitions

**Tyler Michael Schulz** (2007), [The Production and Exchange of Sperm
Whale Coda Vocalizations](https://dalspace.library.dal.ca/bitstreams/561cd314-253f-446a-ae6e-74026c43ed13/download),
PhD thesis, Dalhousie University. © Tyler Michael Schulz.
Credit Schulz for the acoustic analysis, his field collaborators,
Shane Gero for Group of Seven photo-identification, and Luke Rendell
for the Unit T recordings. PDF SHA-256
`9e52443864dee156527c97d5809a03172f48a2a585340fbf90f48d3acd40e031`.
Following [S-LR](#s-lr-coverage-search), inspected Table 8.2
and used Chapter 5 methods and Tables 5.4 and 5.6 (printed pages
111 and 113). [Duet history](theories/failed/duet-history.md)
derives binary agreement counts and bounds. No tables or original
recordings included. Use the repository copy under the original terms.

The dates in S01 DominicaCodas and S02 include the same regions
and seasons. We checked dates for possible reuse only. Modern tests
use S19A on seven development tags plus sw103a (including alternate
views for attribution), all 27 S04 worksheets under the [input
rules](experiments/README.md#other-recordings) and
`sw140b_Coda_11.flac` and `sw140b_Coda_25.flac` from the
[existing audio inventory](experiments/early-audio.sha256).
See the [plan](experiments/duet-history-plan.md) for role, timing,
pulse and waveform checks. No redistribution.

## PR14 Opening match

**@yes-i-like-pina-coladas with Codex**, [T01 · Is there time for a second whale to start down?](https://github.com/yes-i-like-pina-coladas/whales2human/blob/78bdb4847d9a1ed25706bf888ff733191114e9ba/experiments/paired-descent-plan.md), 2026, [PR #14](https://github.com/DenisSergeevitch/whales2human/pull/14). The [paired descent study](theories/current/paired-descent.md) introduced matching four gaps across tags, checking modal time offsets and using displaced bins. T-31 independently implemented those comparisons with a different conflict screen and recipient outcome. Original repository work is under [MIT](LICENSE). No PR code or tables copied.

## S59B Pulse variation

**Anne Bøttcher, Shane Gero, Kristian Beedholm, Hal Whitehead and Peter T. Madsen**,
[Variability of the inter-pulse interval in sperm whale clicks with implications for size estimation and individual identification](https://doi.org/10.1121/1.5047657),
*Journal of the Acoustical Society of America* 144, 365–374 (2018).
Published abstract, [PMID 30075661](https://pubmed.ncbi.nlm.nih.gov/30075661/).
Background on variation within an individual. T-59 adapts the envelope
and signal-to-noise calculations in [Methods, section II.C](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/07/bottcher_etal_2018.pdf#page=3).
The 1–8 ms search and 0.20 ms screen are our working choices. We reuse
no data, text or figures. Publisher terms apply.

## S59C Orientation

**Biologging Tools Project**, [Technical Explanation – Animal Orientation](https://animaltags.org/biologging-tools-project/metrics-computation/technicals/technical-explanation-animal-orientation/)
(2022, revision 7 September 2024). We used the pitch and heading conventions,
radian units and discussion of acceleration effects to interpret the sensor
fields. Page reuse terms unclear. No code, data or illustrations copied.

## S59D Stereo timing

**Cláudia Oliveira, Magnus Wahlberg, Mónica A. Silva, Mark Johnson,
Ricardo Antunes, Danuta M. Wisniewska, Andrea Fais, João Gonçalves and
Peter T. Madsen**. [Sperm whale codas may encode individuality as well as clan identity](https://doi.org/10.1121/1.4949478),
*Journal of the Acoustical Society of America* 139 (2016).
[Methods and Figure 1](https://www.marinebioacoustics.com/files/2016/Oliveira_etal_2016.pdf#page=3)
motivate the T-59 lag check. The study could compare with nearby usual
clicks. We lack that calibration and do not infer bearings or ownership.
Publisher terms apply. No text, data or figures reused.

## S64D Birth drone tracks

**Joseph DelPreto, Alaa Maalouf, Maxime Lucas, Simone Poetto, Jacob Andreas, Antonio Torralba, Giovanni Petri, Shane Gero, Daniela Rus and David Gruber**, Project CETI. *Project CETI Sperm Whale Birth Videos with Segmentations and Annotations*, Harvard Dataverse, version 1.0, released 23 December 2025. [doi:10.7910/DVN/SWIHAN](https://doi.org/10.7910/DVN/SWIHAN). Drone footage of the same 8 July 2023 Dominica birth as [S05](#s05-birth-encounter). Dataset contact: David Gruber. [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/).

T-64 plans to use the 17 `*_segmentations.hdf5` files (per-frame centroids, orientations with confidence, presence flags, and per-whale names, ID numbers and species) and `droneVideoFrames_timestamps_telemetry_cameraSettings.hdf5` (per-frame timestamps, drone GPS, altitude). No video. Every file download requires a Dataverse guestbook entry. So far only the public dataset metadata and file list have been read; **no data file has been downloaded or opened**. Under the no-derivatives terms we would publish only our own code and aggregate statistics, never frames, masks or per-frame derived tables. Renamed from S21 in the first draft of #64.

## S64C Birth cooperation

**Alaa Maalouf, Joseph DelPreto, Maxime Lucas, Simone Poetto, Jacob Andreas, Antonio Torralba, Shane Gero, Giovanni Petri, Daniela Rus and David Gruber**. [Cooperation by non-kin during birth underpins sperm whale social complexity](https://doi.org/10.1126/science.ady9280), *Science* 391(6792): 1355–1360 (2026). This is the paper the S64D dataset accompanies.

Code, read as text only and never run: [Project-CETI/whale-birth-data-and-analysis-suite at `440ccab6c877b757a44e358330eaecb01fa42494`](https://github.com/Project-CETI/whale-birth-data-and-analysis-suite/tree/440ccab6c877b757a44e358330eaecb01fa42494) ([Zenodo archive](https://doi.org/10.5281/zenodo.18016792); no licence file at that revision) and [Project-CETI/segmentations_infrastructure at `22772d5ba39ee99f527462ff0612ebc79cd76c24`](https://github.com/Project-CETI/segmentations_infrastructure/tree/22772d5ba39ee99f527462ff0612ebc79cd76c24) (MIT, copyright 2026 Joseph DelPreto and MIT CSAIL / Project CETI). T-64 used them to learn the HDF5 layout, that orientations are in image coordinates, that the loader reads no drone yaw, and that the analysis refers to internal coda tables with absolute `coda_start_times_s` that are not public. We found no boat-to-whale distance in this code or the S64D metadata. No code, figures or data from the paper or repositories are included here. Renamed from S22 in the first draft of #64. The same paper is credited separately as [S237M](#s237m-newborn-contacts) for T-237's use of Figure S8D.

## S346M Forecast limits

**T-346 methods and comparison inputs (2026).** Reuse the
[S01](#s01-dominica-dialogues), [S04](#s04-may-recordings),
[S05](#s05-birth-encounter), [S06](#s06-depth-and-posture) and
[S19A](#s19a-retagged-deployment) versions and terms above. No raw
files or generated proof tables are included. Keep the original credits
for field work, annotation and reuse.

- **@GusevV1987**, [#88](theories/failed/third-click.md), the row
  definitions, neighbours and transfer, and
  [#159, timing-only labels](https://github.com/GusevV1987/whales2human/blob/24847fda80ec5415fbfd5b21f28602d592f7ea6a/theories/failed/third-click.md)
  after [@vdor's #104](https://github.com/DenisSergeevitch/whales2human/pull/104).
  Independently recompute the overlap chains and treat S05 as a table check.
- **@Shalimov04**, [#308, choosing between rhythms](https://github.com/Shalimov04/whales2human/blob/621739b6390587723e0ebe64d7460ecf4ddf9c81/experiments/pace_choice.py).
  Reimplement the tie rule and compare all 509 cases. These project
  code revisions carry the [MIT license](LICENSE). The new bounds and
  their interpretation belong to this submission.
- **H. W. Kuhn**, [The Hungarian method for the assignment problem](https://doi.org/10.1002/nav.3800020109)
  (1955), minimum cost via sign reversal. **G. Peyré and M. Cuturi**,
  [Computational Optimal Transport](https://arxiv.org/abs/1803.00567v4)
  (2020 revision), Remark 2.28, sorted matching. **E. Seneta**,
  [The weighted median and multiple regression](https://doi.org/10.1111/j.1467-842X.1983.tb00390.x)
  (1983), absolute loss.
- **R. E. Tarone**, [A modified Bonferroni method for discrete data](https://pubmed.ncbi.nlm.nih.gov/2364136/)
  (1990), attainable levels. **J. Hemerik and J. Goeman**,
  [Exact testing with random permutations](https://doi.org/10.1007/s11749-017-0571-1)
  (2018), Section 2 on group tests. **A. E. Yuan and W. Shou**,
  [time-shift tests](https://doi.org/10.1371/journal.pbio.3002758)
  (2024), Figure 2B on calibration. Method citations only. No article
  text, figures or code from those papers are bundled.

## S391P Delayed movement comparison

**@Takexito with Claude Opus 5.5**, 2026.
[A listener made no sudden movement locked to the end of another whale's coda](https://github.com/DenisSergeevitch/whales2human/pull/286).
[Method at dc8bb202](https://github.com/Takexito/whales2human/blob/dc8bb202eb689d9435f0f69fae44dd5284de63bf/experiments/sudden_move.py),
[project MIT license](LICENSE) for original project work.
For [T-391](theories/failed/delayed-motion.md) we read the
four-window profile and the spike, coverage, duplicate and spacing
rules. We reconstructed the counts from the original observations.
We did not run the PR code or reuse its fitted forecasts.

Field and annotation credits remain with the teams in
[S01](#s01-dominica-dialogues), [S06](#s06-depth-and-posture) and
[S19A](#s19a-retagged-deployment). Use 12 S06 development views and
103a for the recount, one view per date for forecasting, and same-day
wearer labels to check credits. Retain the source terms above.
[Input versions and transformations](experiments/README.md#delayed-movement).
No source tables or traces included.

## S424M Martinique

**Séréna Laurent, Marion Poupard, Célia Ortolé, Céline Valin
and Benjamin de Montgolfier** (2025). [Intraspecific and spatial
variation in habitat use by sperm whales (Physeter macrocephalus)
along the west coast of Martinique](https://doi.org/10.7717/peerj.19614).
PeerJ 13 e19614, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Credit the Aquasearch field team and manual click annotators.
[Workbook, supplement 11](https://doi.org/10.7717/peerj.19614/supp-11),
[PMC12269786 version 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC12269786/),
SHA-256 `c9c05d45a5942838c5317c60002eb5a9da7392ccb6b1b793a41e412d2c286fd2`.
[Martinique](theories/failed/martinique.md) uses the 2024 ICI sheet
for labeled blocks and interval forecasts and the IPI sheet to
check assignments. [Supplements 1–10](experiments/martinique.sha256)
from that version, short WAVs for a separate time alignment
check. See [download and replay](experiments/README.md#martinique).
No separate recording license assumed. Only derived summaries
and original analysis code included.

## S427J Tag coordinates

**Mark Johnson**, Sea Mammal Research Unit, University of St Andrews
(2013). [Calibrating DTAG-3 sensor data](https://soundtags.wp.st-andrews.ac.uk/files/2013/03/d3tag2whale.pdf).
February 2013, pages 2–3, SHA-256
`c427e54437189935fc6d89f4798a94782ebc38a514901791320a5d5f7f9217fe`.
[Second sensor](theories/failed/second-sensor.md) follows the
M and Mw naming convention for tag and animal coordinates.
This describes conventions, without certifying the calibration
of any particular device. Public manual, no reuse license assumed.
No manual or software included.

Additional references after [review](https://github.com/DenisSergeevitch/whales2human/pull/427#pullrequestreview-6434217861)
for instrument design and interpretation, with no data or figures reused.

- Mark P. Johnson and Peter L. Tyack (2003).
  [A digital acoustic recording tag for measuring the response of wild marine mammals to sound](https://doi.org/10.1109/JOE.2002.808212).
  IEEE Journal of Oceanic Engineering 28(1), 3–12.
- Lucía Martina Martín López, Natacha Aguilar de Soto, Patrick Miller and Mark Johnson (2016).
  [Tracking the kinematics of caudal-oscillatory swimming: a comparison of two on-animal sensing methods](https://doi.org/10.1242/jeb.136242).
  Journal of Experimental Biology 219(14), 2103–2109. This provides
  context on magnetometers and acceleration. The pitch-fitted
  projection here is a separate procedure.

## S299R Regular search trains

Saana Isojunno, Alexander von Benda-Beckmann, Paul J. Wensveen,
Petter H. Kvadsheim, Frans-Peter A. Lam, Kalliopi C. Gkikopoulou,
Viivi Pöyhönen, Peter L. Tyack, Benjamin Benti, Ilias Foskolos,
Jacqueline Bort, Miguel Neves, Nicoletta Biassoni and Patrick J. O.
Miller (2021), [Sperm whales exhibit variation in echolocation tactics with depth and sea state but not naval sonar exposures](https://doi.org/10.1111/mms.12890),
*Marine Mammal Science*. The 3S crews collected the data. The authors
reviewed the sound records and processed movement and position data.

[MaskingIndicators, Supplement_data.csv](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv),
SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`.
No separate data license identified. No source rows or positions included.

Reuse the source ID from [#299](https://github.com/DenisSergeevitch/whales2human/pull/299).
For [T-440](theories/failed/buzz-rebound.md#could-the-cue-have-arrived-in-time)
match BUZZ rows on sw17_182a/b and sw17_186a/b by ind and sfromtot.
Use Lat_whale and Lon_whale only to estimate travel time after scoring.
Credit [@vezmenov](https://github.com/DenisSergeevitch/whales2human/pull/440#issuecomment-7899422409)
for the two timing checks and [#401](https://github.com/DenisSergeevitch/whales2human/pull/401#issuecomment-7896272000)
for the limits of the estimated positions.

## S441A ADRIFT encounters

**S. Rankin, K. Burger, C. Hom-Weaver, K. Palmer, T. Sakai and
A. Simonis**, NOAA Southwest Fisheries Science Center (2024).
[Final Report for Adrift in the California Current Survey](https://github.com/SAEL-SWFSC/Adrift/blob/b2a26508f8e19e3606fb503770e9b51c05ca07d9/README.md),
OCS Study BOEM 2024-047 per the compendium citation.
[CC0 1.0](https://github.com/SAEL-SWFSC/Adrift/blob/b2a26508f8e19e3606fb503770e9b51c05ca07d9/LICENSE).
The [SWFSC acoustic team’s methods](https://github.com/SAEL-SWFSC/adrift-analysis-methods/blob/20289ec09eab77460df9c8684fe8fb927c549181/content/ToothedWhales/SpermWhales-Detection.qmd)
(2024, [CC0](https://github.com/SAEL-SWFSC/adrift-analysis-methods/tree/20289ec09eab77460df9c8684fe8fb927c549181))
describe analyst review and opportunistic slow detections.

For [#441](https://github.com/DenisSergeevitch/whales2human/pull/441)
read UTC, effort, click type, interval ends and drifter from
[three Pm tables](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9/data/Pm)
for ADRIFT 2021–23. Use [pinned releases](experiments/adrift_hours.py)
of pmBin_adrift.rdata for hourly outcomes, ADRIFT_pmLogs.rds
for chronology and PmMasking.rds for exclusions. Check against
[AllDetections_wGPS.csv](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9/data)
SHA-256 `4722f87af5fb01470adfab5a3a988a8ac84a95f44df38029fee2d720b0698386`.
This is the same compendium as [#279](https://github.com/DenisSergeevitch/whales2human/pull/279)
and [#285](https://github.com/DenisSergeevitch/whales2human/pull/285),
using other deployments and annotation products. No raw audio used.
No locations, original tables or source code redistributed.

## S429C Click times of tagged sperm whales

**Tiago A. Marques** is the named author of the [analysis supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd) for *Estimating sperm whale cue rates to inform passive acoustic density estimation via cue counting*, revision `f35af43` (25 October 2024). Credit the original multi-site tag teams, including the Dominica Sperm Whale Project for these deployments. The [repository](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377) describes a submitted manuscript by Marques et al. Its full author list and final publication are unverified here.

Following [#429's source record](https://github.com/lazarevtill/whales2human/blob/bf7fda791578f0b717482478ec27681b58f63890/SOURCES.md#s429c-click-times-of-tagged-sperm-whales), use `clall.txt` linked under “Related Files” in the supplement. SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. No separate license identified for the file or repository. Local analysis only. No detection records redistributed.

[April coda clock](theories/current/coda-clock.md) sorts unique `sss` times by `tag` on sw14_119a/b, sw15_090a/b and sw15_091a/b. The four-click search ignores `z`. A later pressure comparison uses the listed `z` values on the same six tags. These dates overlap S01 and S06. The list provides no assurance of complete coda coverage.

## S547P Pair selection

@antonakulov, [Audit physical separation across Norwegian paired-tag sperm whale archives](https://github.com/DenisSergeevitch/whales2human/pull/401)
(2026), [report at 07b7cbfb](https://github.com/antonakulov/whales2human/blob/07b7cbfb246c3c9dc4442b4b76a17c1be2871460/theories/failed/norway-pair-separation.md),
project MIT license. The discussion of 241a/b and [S164F](#s164f-double-deployments)
Figure 3.5 motivated the choice of one pair for [T-547](theories/current/buzz-within.md).
No PR code, tracks or positions used in scoring. No assumption of continuous
proximity. The prior excess comes from [S368P](#s368p-buzz-direction-comparison)
and was reconstructed with [T-368](experiments/buzz-direction/score.py).

## Adding credit

Keep source IDs stable. Add the researchers or data stewards, title, year, persistent link, recording or table identifiers, revision or checksum, license or unresolved terms, and what you changed or measured. Link to the full author list when shortening it. Give separate credit for field collection, annotation, code and later reuse where appropriate. Log a correction in a new PR if attribution changes. The [project MIT license](LICENSE) applies to original project work and grants no new permission over third-party material.

2026-12-20 · @Grisha-Pochuev · [#323](https://github.com/DenisSergeevitch/whales2human/pull/323) · T-58/T-168 selection audit reuses [S19A](#s19a-retagged-deployment) and [S58B](#s58b-spectral-labels) for wearer marks, aligned times, labels, missingness and duplicate deployment evidence. Additional file: [CETI/Beguš et al. within-whale coarticulation metadata](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/focal-coarticulation-metadata.csv), SHA-256 `2033d4a9eb7a008ce369b613d637b365f704a9b4295db989204623f019d90f22`; ID/date/time-of-day provenance only. [Audit](theories/current/spectral-selection.md). Separate CSV redistribution terms not established. Derived counts only.

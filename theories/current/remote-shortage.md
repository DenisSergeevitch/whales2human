# T-1056 · Does the post-coda shortage transfer to the CETI 2022–23 remote recordings?

@lemonleks with omp (Claude Opus 5.5) · [#1056](https://github.com/DenisSergeevitch/whales2human/pull/1056) · 21 December 2026 · Model from [T-465](https://github.com/DenisSergeevitch/whales2human/pull/465); tag results in [T-516](https://github.com/DenisSergeevitch/whales2human/pull/516) and [T-738](https://github.com/DenisSergeevitch/whales2human/pull/738) (open PRs) · [Plan, frozen before scoring](../../experiments/remote-shortage-plan.md) · [Gate, scored output and post hoc checks](../../experiments/remote-shortage-checks.md) · [Post hoc plan](../../experiments/remote-shortage-posthoc-plan.md) · [Replay](../../experiments/README.md#remote-shortage)

*The whole question on one page: [The pause after another whale's coda](pause-summary.md).*

**Supported under the frozen rule, but fragile (post hoc), and whether it matches the tags is open.** The recordings are 33 from 2022–23, made with remote hydrophones by Project CETI and annotated by the University of Haifa team. They come from the same Dominica population as the tag recordings: [S120](../../SOURCES.md#s120-dominica-pulse-intervals) places the dated ones in units A, R and F&U. Whales were told apart by the pulse interval of their clicks. Each started a coda less often in the 2 s after another whale's coda ended than at other moments at the same time since its own last coda: **20 starts against 33.0 expected, hazard ratio 0.44**. The encounter jackknife interval is 0.23–0.83, and none of 499 rotations gave a coefficient as low (p 0.002). An independent recount, written from this plan and T-465's and T-738's plans without the scorer, matched every scored count and coefficient and every per-coda pulse interval. It does not compute the reported-only rows or the post hoc checks.

**How this compares with the tags depends on how callers are assigned** (corrected on 22 December). Cues here are at least 0.10 ms from the listener's pulse interval by construction. Earlier versions of this page compared the result with the tags' 0.78 and 0.68, which count every other coda.
- **2014–2016 tags, wearer labelled, comparable cues: no shortage.** With the codas within 0.10 ms of the wearer's interval removed: 110 starts against 110.97 expected, **HR 0.946** (date jackknife 0.777–1.152). The tag shortage sits in the removed codas, HR 0.546 ([T-465, lines 268–270](https://github.com/Takexito/whales2human/blob/bebefe4f98ee55f575b7c3131d7fd8d6f4689a49/theories/current/own-cycle.md#L268-L270); not recomputed).
- **2018 tags, wearer labelled.** The same cut gives HR 0.937 (clip jackknife 0.635–1.381) with intervals measured from the audio and 0.644 (0.510–0.814) with the worksheets' intervals ([T-1059, lines 40–41](https://github.com/lemonleks/whales2human/blob/03328b0680b2426287472bfb140d4bf00855de77/theories/failed/audio-caller-check.md#L40-L41)).
- **2014–2016 tags, whales told apart by this page's rule.** HR 0.73 (0.59–0.90) for listeners that are mostly the wearer and **0.57 (0.35–0.93)** for listeners that are mostly other whales, the closest match to the whales here ([T-1081](https://github.com/lemonleks/whales2human/blob/50523fe0e5f6c315941e93820cbbc8c449eed257/theories/current/listener-rule.md), post hoc). This page's result differs detectably from neither (p 0.13 and 0.52).
- **Some cues here may be the listener's own codas; T-1081 could not tell.** 848 of the 1,392 have an interval that belongs to no other identified listener. On the tags, for listeners that are mostly other whales, about half of such cues carry the listener's own label. But those intervals are worksheet values ([#748](https://github.com/DenisSergeevitch/whales2human/pull/748)), and taking callers from the labels did not remove those whales' shortage. Here the HR is 0.41 (0.31–0.53) after such cues and 0.70 (0.30–1.64) after cues in another identified voice, not detectably different. Starts after such cues begin are not rare (1.03, 0.27–3.94).

Checks added after an internal review show that the result depends on three things:
- **Possibly missed quick codas that carry the listener's interval.** Adding the 25 unannotated click groups whose pulse interval matches a listener, as that listener's codas, gives HR 0.61 (0.30–1.25), and the frozen rule would read inconclusive. Leaving out 2 possible tails or echoes gives 0.60 (0.29–1.24). Inserting only the 13 groups that two independent click searches support gives 0.53 (0.30–0.94; @abarsegov's check, see below).
- **Listeners with overlapping own codas.** Without the 11 listeners with at least 2 overlaps, HR is 0.59 (0.32–1.08). Exact duplicate worksheet rows account for many overlaps; without them the result holds (0.448, 0.238–0.841, @abarsegov's check; see below).
- **One recording day.** S120 dates only 6 of the 16 recordings with a listener. If the undated CETI23-213 and 222–224 share 13 March with their file-number neighbours, 13 March holds 93 of 192 events and 18 of the 20 starts in the window. Without it, 2 starts against 7.4 expected remain.

The listeners are inferred, and on labelled tag recordings the same rule mixes wearer and non-wearer codas in 10 of 12 listeners (@abarsegov; see below). Against one form of that error, the listener's own codas misread as another whale's, raising the cue separation from 0.10 to 0.50 ms keeps HR at 0.44–0.52 (Addendum F). They are 27 tight clusters of pulse intervals measured from the audio, in 16 recordings and 15 encounters, with no ground truth for who is who. This is not a discovery, and timing alone cannot show who adjusts.

## Why this test

Every earlier test of this shortage used tag recordings of the Dominica Sperm Whale Project: [S19A](../../SOURCES.md#s19a-retagged-deployment) (2014–2016) and [S04](../../SOURCES.md#s04-may-recordings) (2018). There the listener is the tag wearer, whose codas are annotated from the tag it carries. A shortage seen only on such recordings could come from how tag annotations are made. A second collection tests that: another platform, other years and another annotation team. The question is whether T-465's model, unchanged, still finds the shortage there.

## The test

- **Data.** [S62R](../../SOURCES.md#s62r-remote-codas): 33 Haifa worksheets with click times and their WAV files, 1,184 codas. One recording is from 2022 (CETI22-027; its header says `TAPE=220709`, read as 9 July 2022) and 32 are from 2023. They are checked against [paired-opening.sha256](../../experiments/paired-opening.sha256).
- **Dates.** [S120](../../SOURCES.md#s120-dominica-pulse-intervals)'s `IPI_dataset.xlsx` lists 12 of the 33 recordings by exact name, with a date and a unit sheet. Of the 16 recordings with a listener it dates 6: CETI23-109, 157 and 184 (unit A; 4, 7 and 10 March 2023), 205 and 225 (unit R, 13 March) and 232 (F&U, 15 March). CETI22-027's header dates a seventh. The other 9 (CETI23-037, 164, 203, 203b, 213, 222, 223, 224 and 239) are undated. The plan, written without S120, grouped by recording number.
- **Instrument.** A pulse interval (IPI) per coda from the annotated clicks, as fixed in the plan.
  - 877 codas are reliable (at least 4 clicks and click agreement of at least 0.6).
  - Split-half precision: odd against even clicks differ by a median of 0.0055 ms (186 codas). The plan's limit was 0.02 ms.
- **Listeners.** Per recording, reliable IPIs are grouped into voices. A voice is a listener if it is tight (width ≤ 0.035 ms), at least 0.10 ms from every other voice and has at least 8 own codas. Codas at least 0.10 ms away count as another whale's (cues). The rest are unknown, may be the listener's own, and censor its silence. This gives 27 listeners in 16 recordings and 15 encounters, with 400 own, 1,392 cue and 696 unknown codas.
- **Model.** T-465's full model, imported unchanged:
  - one free baseline per listener on time since its own last coda;
  - the cue: another coda ended in the last 2 s;
  - other-voice activity and the listener's own recent calling.
  Encounters (recording numbers, with letter suffixes merged) take the place of dates. 321 silences give 192 events; 124 of the 129 censorings fall at unknown codas. E_rot is 53.78, so the evidence floor of T-738's rule (100 events, E_rot 30) is met.

## Results

| | Starts in the window (O) | Expected at equal own time (E_own) | Hazard ratio (encounter jackknife) |
| --- | ---: | ---: | --- |
| **Primary: cue in the last 2 s** | **20** | **33.03** | **0.437 (0.230–0.832)** |
| Window 0.25–2 s (reported only) | 18 | 29.07 | 0.459 (0.207–1.014) |
| Strict identity: 5 listeners, 4 encounters (reported only) | 4 | 9.29 | 0.381 (0.244–0.594) |
| Unknown codas as cues instead of censoring (reported only) | 38 | 58.15 | 0.463 (0.322–0.666) |

The hazard ratios come from the full model, so they are not O / E_own.

- **Rotations.** p_lower 0.002 (median rotated β +0.008), and p_upper 1.000.
- **Held-out gain** +0.0203 nats per event. It is positive on 5 of the 6 encounters with at least 10 events.
- **Without CETI23-203**, the encounter with most events, β is −0.718.
- **Encounters merged when their numbers are at most 5 apart** (11 groups; reported only): the same hazard ratio, with jackknife 0.283–0.675. The verdict is unchanged.
- **By encounter, O against E_own:**
  - 2022-027: 1 against 2.91
  - 203: 1 against 3.91
  - 222: 9 against 12.86
  - 223: 6 against 5.12, the one encounter above expectation
  - 224: 1 against 3.51
  - 225: 2 against 4.14
- **Verdict under the frozen rule: supported.**

## Post hoc checks

[Criteria](../../experiments/remote-shortage-posthoc-plan.md) were pushed before the checks ran. [`remote_shortage_posthoc.py`](../../experiments/remote_shortage_posthoc.py) imports the scorer unchanged. For C2 and C3 only the criteria were pushed first; their code was committed together with their outputs. The script was edited after its first run, for C2 and C3 and again for the checks after the internal review. Its current version reproduces every recorded output line for line.

- **A. Is a quick start more often unreliable, and so censored?** No. 72 of 304 codas starting 0.25–2 s after another coda's end lack a reliable IPI (0.237), against 147 of 607 at 2–10 s (0.242).
- **B1. Unknown codas within 0.10 ms of the listener counted as its own.** HR 0.444 (0.318–0.620), p_lower 0.002, with 328 events.
- **B2. Every unknown coda counted as the listener's own.** This is an extreme bound, since it hands listeners codas that are surely other whales'. HR 0.604 (0.474–0.769), p_lower 0.002.
- **C. Unannotated click groups,** found by the plan's detector, as a sign of missed codas. Groups starting 0.25–2 s after an annotated end appear at 0.020 per second, against 0.035 at 2–4 s and 0.044 at 4–10 s. Missed codas are not concentrated where the shortage is. C cannot see a missed coda within 0.7 s of an annotated one, because the two merge into one group. C2, written after this run and before it was run, removes that blind spot with T-404's click-by-click rule. It finds 101 unannotated groups 0.25–2 s after an end, at 1.26 times the rate at 2–4 s. That is below the 1.5 times that would count against the result, but the surplus of about 21 groups exceeds the deficit of 13 starts.
- **C3. Do those groups look like a listener?** Also written before it was run. Only 6 of the groups in 0.25–2 s carry a reliable pulse interval within 0.05 ms of a listener in their recording, against the 13 needed to fill the deficit. Their rate there is lower than at 2–4 s: 0.0061 against 0.0082 per second.
  - **That threshold assumed the detector finds every coda, and it does not.** @abarsegov hid known codas one at a time, and it recovered 71 of 361, or 68 of the 192 that no other annotated coda masks ([results](https://github.com/abarsegov/whales2human/blob/c42cde8d82ab12128f1cb061e7e8791fedf7fb2a/experiments/remote-picks.md), not recomputed).
  - The groups it did find are not confirmed either. Two independent audio searches, as published, report none of the 25 as a matching coda; 13 have support when clicks are compared before grouping (below). He finds no basis for scaling the count by the recovery rate.
  - So C3 neither bounds the missed codas nor confirms the ones it found. Only blind annotation can.
- **The first 0.25 s** after an end holds far more unannotated groups: 101, of which 13 are listener-like, mostly in CETI23-222 and 223. An earlier version of this page said they lie outside the cue windows that count here. That was wrong: the primary cue is "another coda ended in (t − 2, t]", so (0, 0.25] is inside it. Our post hoc criteria for C and C3 looked only at (0.25, 2], which was a flaw in our post hoc plan. The insertion check below tests all 25 listener-like groups, these 13 included.
- **D. Possible merged rows.** 41 of 1,184 rows have a gap over 1 s or over three times their median gap. 14 of them are a listener's own codas, and 5 of those end a silence as events, all in CETI23-232.

No frozen post hoc criterion counted against the result, but they did not test the first 0.25 s of the cue window.

## Checks added after an internal review (post hoc)

An internal review before merging found the gap above and three more weak points. These checks were added afterwards, and the reviewer's figures came first. They have no criterion and leave the frozen verdict as recorded. Each mode of [`remote_shortage_posthoc.py`](../../experiments/remote_shortage_posthoc.py) was run once and its output is [recorded verbatim](../../experiments/remote-shortage-checks.md#added-after-an-internal-review-before-merging-21-december-2026).

| Variant (reported only) | Events | O | E_own | HR (encounter jackknife) | p_lower | Held-out gain | Frozen rule would read |
| --- | ---: | ---: | ---: | --- | ---: | ---: | --- |
| Scored run | 192 | 20 | 33.03 | 0.437 (0.230–0.832) | 0.002 | +0.0203 | supported |
| C3's 25 listener-like groups added as codas | 212 | 32 | 42.56 | 0.611 (0.299–1.249) | 0.008 | −0.0004 | inconclusive |
| The same, without 2 possible tails | 210 | 31 | 41.66 | 0.599 (0.290–1.239) | 0.008 | +0.0005 | supported |
| Without the 11 listeners with ≥ 2 own overlaps | 138 | 16 | 22.58 | 0.592 (0.323–1.085) | 0.012 | +0.0028 | supported |
| Without the 2 listeners at the lag-window edges | 181 | 16 | 27.27 | 0.449 (0.247–0.818) | 0.002 | +0.0186 | supported |

- **Missed quick codas (`--insert`).** Each listener-like group becomes a coda through the scorer's own functions, in every bin, the first 0.25 s included. Of the 20 events added, 12 are starts in the window, against 20 of 192 in the scored data. The groups are detector picks, so this bounds the sensitivity rather than measuring it. Leaving out the 2 groups that start within 0.3 s after an annotated coda of the same voice, the frozen rule would read supported only because the held-out gain is +0.0005. Addendum E (rule pushed before it ran) found that only 1 of the 19 groups in the cue window repeats an earlier coda's gaps (an echo). Without that one group the insertion gives HR 0.545 (0.299–0.993). A single detector group moves the interval across 1, so this sensitivity is itself unstable.
- **Own overlaps (`--overlap`).** The 69 overlaps cluster in few listeners. The four CETI23-224 listeners hold 33, and its listener at 3.417 ms has 13 in 22 own codas.
- **Lag-window edges.** Two listener centres, 1.825 ms in CETI23-222 and 4.962 ms in CETI23-223, lie within 0.05 ms of an edge of the 1.8–5.0 ms lag window. Without them the result holds (last row of the table).
- **Recording dates (`--dates`).** Grouping by documented date, with each undated recording as its own encounter, gives 13 groups and the same result: jackknife 0.230–0.831, held-out gain +0.0203, documented 13 March (CETI23-205 and 225) 2 starts against 4.14. The reviewer also dated CETI23-037, 164, 203, 213, 222–224 and 239 by neighbouring file numbers; S120 does not document those dates. Under that mapping 13 March holds 93 of 192 events, 18 of the 20 starts and 25.6 of 33.0 expected. Its date jackknife is 0.288–0.664, and without 13 March 2 starts against 7.39 expected remain (HR 0.358, 99 events). The reported file-number group CETI23-203..205 joins the undated 203 with 205 (unit R, 13 March); S120's neighbours of 203 (202 and 204) are unit A on 11 March.
- **Per-coda IPI (`--ipi-agree`).** The recount's estimator and the scorer's agree on all 1,184 codas: maximum difference 8.9 × 10⁻¹⁶ ms, none over the plan's 0.001 ms, and the same reliable flag on every coda.
- **Cue separation (`--sep`, Addendum F, rule pushed before it ran).** If the listener's own codas were misread as another whale's, the shortage would sit in cues just past 0.10 ms from its interval. Raising the cue separation, so that closer cues become unknown and censor, gives HR 0.475 (0.259–0.870) at 0.15 ms, 0.440 (0.240–0.808) at 0.20 ms, 0.443 (0.242–0.811) at 0.30 ms and 0.524 (0.294–0.935) at 0.50 ms, with p_lower 0.002–0.004. HR stays below 0.70 at 0.30 and 0.50 ms, so by the addendum's reading cue codas close to the listener's interval do not carry the result.
- **Insertion with the (0.25, 2] window (`--insert-late`, Addendum G, rule pushed before it ran).** 13 of the 19 listener-like groups in the cue window start in the first 0.25 s after an end, which on tags behaves differently (T-465). Scoring the insertion with the cue window (0.25, 2], whose scored-run row is HR 0.459 (0.207–1.014), gives the following. All 25 groups: O 28 against E_own 37.95, HR 0.605 (0.308–1.189), p_lower 0.006, held-out gain +0.0017. Without the 2 possible tails: O 28 against 37.18, HR 0.624 (0.311–1.249), p_lower 0.012, gain −0.0001. HR stays below 0.70 but the interval includes 1, so by the addendum's reading the insertion sensitivity is not confined to the first 0.25 s; it extends into (0.25, 2].
- **The remote pipeline run blind on tag audio (`--tags`, Addendum H, rule pushed before it ran).** On T-738's 19 S04 clips (515 codas, each clip its own encounter), the identity rule finds 12 listeners in 12 clips, with own 227, cue 14 and unknown 68 codas. Blind, all listeners: 158 events, O 3 against E_own 4.73, HR 0.636 (clip jackknife 0.209–1.938). The `Focal` labels, read only afterwards, show the mixing: the share of a listener's own codas labelled 1 ranges from 0.357 to 1.000. 9 listeners are wearer-like (share above 0.5): 123 events, O 3 against 4.73, HR 0.620 (0.263–1.463). The other 3 have no start in the window (O 0 against E_own 0; their HR of 1.000 carries no information). The wearer-like HR lies inside T-738's labelled interval (0.676, 0.430–1.064) and below 1, so by the addendum's reading the pipeline recovers the labelled tag result despite the mixing. That reading rests on the point estimate alone: with 14 cue codas and E_own 4.7 the interval is wide, so this check has little power to show that the pipeline fails.

## Related evidence from review

These are other reviewers' numbers, from their own code; we did not recompute them.

- **Repeated worksheet rows** ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7926996645), [results](https://github.com/abarsegov/whales2human/blob/283b052a076e4aa42b976b73e314888abc907155/experiments/remote-overlap.md)).
  - CETI23-037 and CETI23-224 hold 78 rows that repeat another row's complete click sequence (38 and 40). This was first reported in open PRs #579 and #1033, which we had not read.
  - 39 of the 74 overlapping pairs among own codas are such exact copies.
  - With the 1,106 distinct rows: 20 starts against 32.36 expected, HR 0.448 (0.238–0.841). Dropping both files gives 0.486 (0.248–0.952). Both clear the frozen rule (p_lower 0.002).
  - Removing every group with an overlapping own coda leaves 11 against 13.86, HR 0.719 (0.362–1.428), with 72 events, below the evidence floor.
  - Resolving the overlaps within each listener by omitting the fewest own rows keeps the raw shortfall E_own − O between 11.5 and 13.7 ([check](https://github.com/abarsegov/whales2human/blob/c7d327d28523f3be1d759a14ac86fac26b1cc5aa/experiments/disjoint.md)).
- **The identity rule on tag recordings with labels** ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7926445405), [results](https://github.com/abarsegov/whales2human/blob/f00f7e8fdacb2f8da5e0fd5e297b36ec4bd9d444/experiments/pulse-listeners.md)).
  - Applied to the 19 S04 clips, 10 of 12 inferred listeners mix wearer and non-wearer marks in their own codas. At least 69 of 241 assigned marks conflict with the worksheet labels, which may themselves be wrong.
  - On those tags the rule does not reproduce the annotated caller.
- **Which unannotated groups to insert** ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7927779290), [results](https://github.com/abarsegov/whales2human/blob/b5a2c7fc91daeb29f43031a9655b5ef70af8cbaa/experiments/remote-peaks.md)).
  - Inserting only the 13 groups that two independent click searches also support gives 26 starts against 37.94, HR 0.529 (0.299–0.937). Either search alone gives HR 0.547 (0.298–1.006).
  - From all 25, any of nine single omissions turns the held-out gain positive.
  - His waveform check of the one Addendum E replica fails a simple fixed-delay echo.
- **T-929's later bands on these listeners** ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/929#issuecomment-7928821161), [results](https://github.com/abarsegov/whales2human/blob/7a8759a6b66c8d68ceb828e8dea40b0a73d3a20c/experiments/remote-catch-up.md); exploratory). The 0.25–2 s shortage appears (HR 0.469). The 2–4 s excess T-929 found on the tags does not (HR 0.710, 0.505–1.000; C −0.30). The exposure floor fails at 2–4 s, so there is no verdict.
- **Two whales merged into one listener** ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7929019523), [results](https://github.com/abarsegov/whales2human/blob/513a2008a328b05b66e75ee7224105157e0eb184/experiments/hidden-listeners.md); counts, not adjusted HR). He split each of the 24 distinct-row listener groups at every possible pulse-interval threshold. Requiring at least 8 own codas per half, no combination of splits brings the raw shortfall E_own − O below 6.1 (from 12.4). At 4 per half it can vanish, but only when 11–12 groups are split in the most unfavourable way. His follow-up lets intervals interleave ([comment](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7929019523), [results](https://github.com/abarsegov/whales2human/blob/e54562d00f0218cbaa787ed003e3cc2d969b3409/experiments/interleaved.md)). With splits chosen to resolve the overlapping own codas, at 4 codas per half the minimum shortfall can be negative (−5.35 to −0.69 by role); at 8 per half it stays positive (2.61–5.16). The splits that erase the shortfall were chosen using the outcomes, so they do not show caller identities. With overlaps resolved, the most internally consistent splits give 18 starts against 26.75 expected (HR 0.519).
- **Rotation seam** ([@RenatBogdanov](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7927005704), [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7927236331)). Wrapping rotated codas by their last click instead of their first changes 3,778 of 694,608 end placements but no cue exposure at an event. E_rot stays 53.777555 and p_lower 0.002.

## Checks

- **Before outcomes.**
  - The plan was pushed at 20:39:27 UTC on 21 December ([a08bccc](https://github.com/lemonleks/whales2human/blob/a08bccc1/experiments/remote-shortage-plan.md)).
  - At 20:52:58 one push carried the scorer, its self-tests and gate, the independent recount and its gate ([febfb20](https://github.com/lemonleks/whales2human/commit/febfb205)).
  - The scored output was pushed at 20:54:08 ([40a8efe](https://github.com/lemonleks/whales2human/commit/40a8efeb)).
  - The post hoc criteria followed at 20:54:45 ([31a4a76](https://github.com/lemonleks/whales2human/commit/31a4a762)), before those checks ran. Push times are from the fork's activity log.
- **Independent recount.** [`remote_shortage_check.py`](../../experiments/remote_shortage_check.py) was written by a separate agent from the plan, T-465's plan and result page and T-738's plan, without reading the scorer. It has its own parser, IPI estimator, identity rule and censoring, and uses T-465's code only for the model fit. It matches the scorer on:
  - every gate count, and E_rot to six decimals;
  - O, E_own, β, the interval and both rotation p-values;
  - the held-out gain, the β without CETI23-203 and the verdict;
  - every per-coda IPI, within 8.9 × 10⁻¹⁶ ms (checked after the internal review with `--ipi-agree`).
  It does not compute the reported-only rows or the post hoc checks.
- **Self-tests.** The IPI estimator recovers synthetic intervals of 2.1234, 3.2468 and 4.4321 ms within 0.005 ms. In a synthetic world where the listener withholds for 2 s after other codas, β is −4.99; where it ignores them, β is +0.05.
- **Instrument on S04 (reported only).** On the 19 S04 tag clips, the same estimator agrees with the worksheets' `IPI [ms]` within 0.10 ms for 79% of wearer codas and 52% of other codas. Its own split-half precision there is 0.0037 and 0.0044 ms. The estimator is precise, but why the worksheet IPIs differ for other whales' codas is not established here.

## What this does and does not show

- **It shows:** in these recordings, whales told apart by pulse interval start fewer codas just after a clearly different caller's coda ends, under T-465's frozen model. The listeners are identified by pulse interval rather than by wearing a tag, and the checks after the internal review show the result is fragile.
- **It does not show that the tag shortage transfers, or that it fails to.** Labelled tags with comparable cues give HR 0.946 (0.777–1.152), which excludes 0.44. The same tags put through this page's listener rule give 0.57 to 0.73, and those do not differ detectably from it (T-1081, post hoc).
- **It does not show who adjusts.** A caller that times its codas to the listener's quiet spells fits the same timing ([#901](https://github.com/DenisSergeevitch/whales2human/pull/901)).
- **It does not show that the listeners are single whales.**
  - 69 of 400 own codas overlap the next own coda. That is a sign of two whales with close intervals, or of rows annotated twice. On the 2018 tags, where the wearer is labelled, 1 of 274 candidate wearer codas does ([T-738's counts](https://github.com/lemonleks/whales2human/blob/0d886bbe/experiments/own-cycle-2018-checks.md#L7)). Even after removing exact duplicate rows, 35 of 74 overlapping pairs remain ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7926996645), not recomputed). So many remote listeners are probably more than one whale. They cluster in a few listeners, and without those listeners the interval includes 1.
  - No caller identity here has been checked against an independent source.
- **It does not show complete annotation.** Missed codas are checked only by C, C2 and C3, which use a simple detector. Added as codas, the listener-like groups among them move the interval to include 1.
- **It does not give a real-time forecast.** The cue uses annotated coda ends.
- **Limits.**
  - S120 dates only 7 of the 16 recordings with a listener, counting CETI22-027's header. Most events may come from one day of unit R, which no source documents.
  - Most recordings last under 2 minutes, so the 15 encounters contribute very unequally.
  - CETI23-232's possibly merged rows carry 5 events.

**Already seen before the plan** (also listed in it):
- outcome-free IPI histograms, precision and listener counts for these recordings;
- the S04 IPI comparison;
- open PR T02 paired openings' unlabelled reply timing on the same files;
- every tag result named above.

**Earlier timing results on the same files, not seen before the plan:**
- T-129 ([role-free](role-free.md), on main) counted overlapping starts on 32 CETI23 files without identities: 241 against 303.38 expected (ratio .794).
- Open PR [#1033](https://github.com/DenisSergeevitch/whales2human/pull/1033) joins onsets on S62R. It was opened at 19:20 UTC on 21 December, before our plan.

## Next test

- **Ground truth for the identity rule.** Find encounters with a tagged whale and a remote recording at the same time, and check that the tagged whale's codas form one voice.
- **New recordings.** Freeze this whole pipeline and score remote recordings not yet released or annotated.
- **Who adjusts.** Paired tags with the other whale's own rhythm (#901) remain the route.

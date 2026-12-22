# Plan: does the post-coda shortage transfer to the CETI 2022–23 remote recordings?

Frozen before any timing between whales is computed on these recordings. @lemonleks with omp (Claude Opus 5.5), 21 December 2026.

## Question

On tag recordings, a tag wearer starts a coda less often in the 2 s after another whale's coda ends than at other moments at the same time since its own last coda ended. This was found on the 2014–2016 S19A tags ([T-465](https://github.com/DenisSergeevitch/whales2human/pull/465), hazard ratio 0.78) and held on the 2018 S04 tags ([T-516](https://github.com/DenisSergeevitch/whales2human/pull/516), [T-738](https://github.com/DenisSergeevitch/whales2human/pull/738), 0.68, interval including 1). Every test so far uses DSWP tag recordings of 2014–2018, where the listener is the tag wearer.

Does the same model, unchanged, find the shortage in an independent collection: the 33 Project CETI remote recordings of 2022–23 annotated by the University of Haifa team ([S62R](../SOURCES.md#s62r-remote-codas))? These recordings have no tag wearer, so a listener must be told apart by its pulse interval (IPI), measured from the audio.

## Data

- The 33 Haifa worksheets (`Remote/*.xls`, one coda per row, click times in seconds) and the 33 matching WAV files. Both are checked against [paired-opening.sha256](paired-opening.sha256), which already lists all 66 files. Nothing is redistributed.
- T-465's `own_cycle.py` from #465 at `82356744`, SHA-256 `d73c77da…`, imported unchanged, as in T-738 and its follow-ups.
- A coda is a worksheet row with at least 2 click times, ordered by its first click. Its end is its last click. All rows are complete (no row holds more than 40 clicks).

## Instrument: pulse interval per coda

Fixed before any timing between whales is looked at.

- **Signal.** The channel mean, band-passed 2–24 kHz (4th-order Butterworth, zero phase).
- **Per click.** The direct pulse is the largest |x| within −2 to +4 ms of the annotated click time. Take its Hilbert envelope from −0.5 to +8 ms around that pulse, subtract the median and compute the autocorrelation, normalised to 1 at lag 0.
- **Per coda.**
  - Average the click autocorrelations.
  - The IPI is the highest local maximum in 1.8–5.0 ms, refined by a parabola through the peak and its two neighbours.
  - Click agreement is the share of clicks whose own highest point in 1.8–5.0 ms lies within 0.05 ms of the coda's IPI.
- **Reliable** codas have at least 4 clicks and click agreement of at least 0.6.

## Identity rule

Applied per recording.

- **Voices.** Sort the reliable IPIs. Start a new group wherever two neighbours differ by more than 0.04 ms. A group with at least 8 codas is a voice. Its centre is its median and its width is its median absolute deviation.
- **Listeners.** A voice is a listener if:
  - its width is at most 0.035 ms;
  - every other voice's centre is at least 0.10 ms from its own;
  - at least 8 reliable codas lie within 0.05 ms of its centre.
- **For each listener L:**
  - Its own codas are the reliable codas within 0.05 ms of its centre.
  - Cue codas (another whale) are reliable codas at least 0.10 ms from its centre.
  - Every other coda is unknown: an unreliable IPI, or 0.05–0.10 ms from the centre. An unknown coda may be L's own, so it never serves as a cue. A listener's silence that reaches the start of an unknown coda is censored there.

## Units and model

T-465's own-cycle model, unchanged, on each listener's timeline. Each listener counts as one "tag". Its rows are its own codas (`Focal` 1) and its cue codas (`Focal` 0). Unknown codas are not rows of its timeline, so they enter neither the activity clusters nor any covariate.

- **Silences.** A silence runs from the end of one of L's own codas to L's next start. It follows T-465's rules:
  - follow-up capped at 60 s;
  - censoring at the end of the 30 s activity cluster;
  - T-465's exclusions (own overlap, no follow-up).
- **Unknown codas.** After T-465's rules, a retained silence from E to its stop is censored at the start s of the first unknown coda with E < s < stop: the follow-up becomes s − E, with no event.
- **No duplicate rule.** T-465's cross-tag duplicate rule does not apply: there is one recording per encounter, so no flags.
- **Encounter.** The recording's number; letter suffixes join their base (`CETI23-203`, `203b` and `203c` are one encounter). Encounters take the place of T-465's dates in every date-based step: risk-set strata stay per listener, while the held-out gain and the jackknife are by encounter.
- **Cue and model.** The cue is T-465's: another coda ended in (t − 2, t]. The model is T-465's full model (`FULL`): free baseline per listener on time since its own last coda end, other-voice activity and the listener's own recent calling, ridge λ = 1.
- **Primary statistic.** β for the cue, with HR = exp(β). Rotation null: T-465's 499 seeded within-cluster rotations of the cue codas, giving p_lower and p_upper.
- **Implementation.** The scorer follows T-738's `run()` (`own_cycle_2018.py` at `b9d73c0a`) step by step: listeners take the place of tags and encounters the place of dates. That covers the jackknife (delete one encounter), the held-out gain, per-encounter β and the verdict inputs.

## Decision rule (T-738's, with encounters for dates)

- **Evidence gap** if fewer than 100 events or E_rot < 30.
- **Supported**, all of:
  - β < 0;
  - p_lower ≤ 0.05;
  - leave-one-encounter-out held-out gain > 0;
  - gain > 0 on at least half of the encounters with ≥ 10 events;
  - β < 0 without the encounter with the most events.
- **Refuted**, either:
  - β ≥ 0, every per-encounter β ≥ 0 and the encounter-jackknife lower bound of the HR above 0.70; or
  - β > 0 and p_upper ≤ 0.05.
- **Inconclusive** otherwise.

## Gate, run and recorded before scoring

Outcome-free. The scorer's `--gate` prints:

1. **Instrument precision.** On reliable codas with at least 6 clicks, the IPI from odd clicks against the IPI from even clicks. The median absolute difference must be at most 0.02 ms.
2. **Coverage.** Listeners, own, cue and unknown codas per recording. At least 3 encounters must have a listener.
3. **Volume.** Silences, events and censorings (cluster end, unknown coda, other), plus E_rot and the evidence floor.
4. **Instrument check on S04, reported and not a gate.** The same IPI estimator on the 19 S04 FLAC clips, against the worksheets' `IPI [ms]` column. Median |difference| and the share within 0.05 and 0.10 ms, for wearer and other codas, and split-half precision.

If gate 1 or 2 fails, the verdict is **failed instrument** and nothing is scored.

## Reported, never in the verdict

- **Window.** The (0.25, 2] s window instead of (0, 2] (T-465's first-0.25 s excess; see [#901](https://github.com/DenisSergeevitch/whales2human/pull/901)).
- **Strict identity.** Width ≤ 0.02 ms, ≥ 15 own codas, own within 0.03 ms.
- **Encounter grouping.** Encounters merged when their numbers differ by at most 5 (for example 221–225).
- **Unknown codas as cues.** Unknown codas at least 0.10 ms from the centre, or with no IPI, enter as cues instead of censoring. This shows what the conservative rule costs.
- **Per encounter.** O, E_own and β.

## Already seen before this plan

- **Outcome-free facts from these recordings.** The 33 sheets hold 1,184 rows with at least two clicks. Scratch IPI histograms per recording, split-half precision on eight recordings (median 0.003–0.055 ms on the seven with at least 5 testable codas; 0.97 ms on CETI22-027, with 3), and listener counts under three settings of the identity rule. Those counts were 5 listeners with 105 own codas under the strict rule and 16–29 listeners with 259–446 own codas under looser ones. They are why the primary rule is the looser one above. No timing between codas of different whales was computed.
- **The S04 IPI check above**, from the same scratch scripts. Annotated and audio IPIs agreed within 0.10 ms for 78% of wearer codas and 53% of other codas. The estimator's split-half differences were small on S04.
- **Others' use of these recordings.** Open PR [T02 paired openings](../theories/current/paired-opening.md) used them without identities: B's quick replies after late A (4/22 CETI22, 28/138 CETI23), and a pulse-shape audit that found most series too similar to separate. That is reply timing between unlabelled series, not this model.
- **Every result on the tag recordings named above.**

## What would change our minds

- **Supported.** The tag-recording shortage would transfer to a different collection, years, platform and annotation team. It would still not show who adjusts or why.
- **Refuted, or inconclusive at adequate volume.** The tag result would not generalise to this collection, or the remote instrument cannot see it.
- **Evidence gap or failed instrument.** These public recordings cannot host the test with this instrument. That is a negative result about the data, not about the whales.

## Limits stated in advance

- **No ground truth for identity.** The rule may merge two whales with close IPIs or split one whale.
- **Annotation coverage is unknown.** Codas missed by the annotators, especially overlapping ones, would bias towards a shortage. No audio audit of missed codas is planned.
- **Recording dates are not documented** except CETI22-027 (`TAPE=220709` in its header). The encounter grouping is therefore by file number.
- **Small sample.** Remote recordings are short (most under 2 min), so the evidence floor may not be met.

## Independent recount

A separate agent receives this plan, T-465's frozen plan and result page and T-738's plan, but no scorer. It writes `remote_shortage_check.py` with its own parser, IPI estimator, identity rule and risk sets. It may import T-465's `own_cycle.py` for the model fit, as T-738's recount did. Counts must match exactly; IPIs within 0.001 ms; β and E within 1e-6.

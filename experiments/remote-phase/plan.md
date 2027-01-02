# Can missing short codas predict the apparent pause?

27 December 2026 · @ormeilu with Codex · exploratory audit, before scoring.
[Pause guide](../../theories/current/pause-summary.md) · [Joining guide](../../theories/current/joining-summary.md)

Closest is [T-1056](../../theories/current/remote-shortage.md) on the same 16 [S62R](../../SOURCES.md#s62r-remote-codas) listener files as [T-1068](../../theories/current/remote-join.md) and [the disputed starts](../../theories/failed/remote-reply-gap.md). If losses alone can mimic the two-second shortage, an identical short call planted at competing return times should be harder to recover after another voice finishes, enough that the measured detection ratio predicts the **real marked returns** as well as a fitted ending cue.

I saw the published 20 vs 33.03 at equal own time (adjusted HR 0.437), joining HR 1.11, C3 and J1 insertions and split failures. [T-579](../../theories/failed/quiet-overlap.md) tested quiet pairs and mixtures, [#1033](https://github.com/DenisSergeevitch/whales2human/pull/1033) single pulses, [T-3276](../../theories/failed/overlap-split.md) split marked pairs, [#3479](https://github.com/DenisSergeevitch/whales2human/pull/3479) used other recordings (S19A). None supplies a recovery offset for the actual competing pauses. Checked LOG, 531 open PR titles, S62R search and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No verified independent channel here. This measures a detector rival, never human annotation sensitivity or a biological null.

## Source and clock

Project CETI and DSWP recordings with Haifa first sheets. Use only the 16 files with listeners listed by T-1056, both extensions checked against [SHA-256](../paired-opening.sha256), link only. No new S120 clock join (225 warning in [known faults](../../tools/known-faults.md)). No reserved views or launch dates. Bind the following [blocks](../remote-reply-gap/plan.md#held-out-blocks), all CETI23 except B01. Dates inherited, never fit across views within a block.

| Block | suffixes | known dates |
|---|---|---|
| B01 | CETI22-027 | 2022-07-09 |
| B02 | 037 | unknown |
| B06 | 109 | 2023-03-04 |
| B08 | 157 164 | March 7 for 157 |
| B09 | 184 | March 10 |
| B10 | 203 203b 205 213 222 223 224 225 | March 13 for 205,225 |
| B11 | 232 239 | March 15 for 232 |

Others undated. Merge all 2023 as a stress check. No claim these are independent. First reproduce 27 voices, 192 returns, 20 vs 33.03 with repeats. For all new work drop any row matching an earlier one among these files in lexical name then original sheet order, equal count and all successive gaps within 2 ms inclusive, including earlier dropped rows ([fault](../../theories/current/fourth-remote.md)). Rebuild voices. Do not mix clocks or count stereo as replication.

Copy [T-1056](../remote-shortage-plan.md) at bac1ad04c8. First sheet nonempty cells, at least two increasing seconds, order by start then row. Times rounded to 12 decimals for histories. WAV channel mean on its sample clock from zero, round nearest sample, fourth order Butterworth 2–24 kHz forward/back. At each mark take largest absolute pulse in [−2,+4] ms, median-centre its Hilbert envelope [−0.5,+8] ms, normalize autocorrelation by lag zero. Skip incomplete windows (require the entire −2.5 to +12 ms inside). Mean correlations, highest local maximum within 1.8–5 ms, parabolic interpolation. Reliable if ≥4 listed clicks and ≥60% of usable individual maxima within 0.05 ms. Group sorted reliable pulse intervals per file at gaps >0.04 ms, keep groups of ≥8. B is a median with median absolute deviation ≤0.035 ms, ≥0.10 ms from every other kept median and ≥8 reliable rows within 0.05 ms. These are B, reliable rows ≥0.10 ms away are A, rest unknown. No direct-path, caller or distinct-whale guarantee. Echoes and merges can pass. Whole-file assignment, filtering and marked endings are retrospective.

## Real returns and competing seconds

Use [own_cycle.py](../own_cycle.py) and [remote_shortage.py](../remote_shortage.py) as in T-1056. Cluster A and B spans in start order, joining starts ≤30 s past current latest end. From each B last click E follow to earlier of cluster end and E+60 s, stopping at next B start if in this cluster and within horizon. Exclude next B already started by E and zero follow-up. Censor at first unknown onset strictly between E and stop. Each observed next B start contributes one risk set at elapsed e. Compare every pause of that B in that file lasting ≥e at t=E+e, including ties. No claim of silence. Baseline uses log(1+count) of B ends in (s−60,s] and A ends in (s−60,s−2], full adds z = any A end in (s−2,s]. s=t−0.020 s leaves room for the 12 ms pulse window, assuming marks supplied. Also report parent s=t and delayed s=t−0.7 s (group gap in J1) as timing checks. This cannot tell when a whale heard the last click. Check that later ends or a start added at t cannot change fixed-label primary features. No motion measured.

## Blind insertion on actual risk sets

One donor per B. From its own marked four- or five-click rows with successive gaps ≥40 ms, total duration ≤1 s and every [−4,+12] ms waveform complete, choose the lower median by median absolute peak (maximum in [−2,+4] ms per mark), ties by worksheet row. Keep its exact sample gaps and amplitude. Use only alternatives with pause length strictly greater than e to avoid planting on the known return. Require complete [−0.1,+1.1) s at t, no overlap of this crop with the donor span expanded by 20 ms. In each risk set with both z values among these alternatives use the earliest t of each class. One pair, same donor and elapsed, actual backgrounds. Keep subsequent competing clicks. Report exclusions, overlaps (t within any marked A span including endpoints) and early (most recent A end 20–250 ms before t inclusive) separately. Also count recovery on original short marked event rows with the same crop and duration/gap rules, including those without an insertion pair, no donor exclusion.

Add each donor's filtered waveform [−4,+12) ms about each mark into the filtered crop with linear 1 ms fades at both edges (zero at boundary, unity 1 ms inward), float without clipping. No donor gaps filled with extra noise. Keep a plain copy for false matches. As a second control plant at half amplitude. The search sees only samples and rate. Adapt [J1](../remote_join_posthoc.py) to an unlabelled crop. Absolute local peaks via scipy find_peaks at least 30 ms apart, height ≥6 times median absolute sample (fixed to reject background). Scan every contiguous run of four and five such peaks spanning ≤1 s with no gap >0.7 s. Return all reliable T-1056 pulse estimates with their picks. Only afterwards score any same-length run with **every** pick within 5 ms of its target and estimate within 0.05 ms of B. Also report timing alone. No waveform or annotation export.

## Decision and power

For each held block pool pairs from other blocks. Ratio r = (exposed hits + 0.5)/(control hits + 0.5), symmetric half counts to avoid zero. Require a pair and a control hit in training for every scored fold, otherwise report unsupported. Fit conditional log likelihood of the actual returning pause among its risk set with unit ridge (subtract half sum squared fitted slopes), train on remaining blocks only. Compare history alone, history plus fixed z log(r) offset with history slopes refitted, and history plus free z slope. Equal event weight. Report held log gains vs history in nats per observed return, pooled fitted HR and number expected exposed by summing risk probabilities. Show per-block gains and range deleting one block including the dominant one with all fits and ratios rebuilt. Repeat the offset comparison for half amplitude and reversed pair labels (reciprocal ratio). Use the same primary calibrations for timing checks only if labelled as such. Also score the primary models on short (4–5 click) held returns separately.

Rival reaches the observed forecast if r<1 pooled, offset gain positive and ≥free gain and above reversed, with plain matches <5% and ≥50% control recovery pooled. Fail if calibrated but any prediction condition fails. Leave unsupported folds or failed calibration inconclusive. This deliberately applies short-call loss to **all** returns as a stress, holding clocks fixed, without correcting past missing calls. Check key counts independently and log disagreements. No claim of absent listener response. With seven possible blocks, unknown dates and many exposed events in B10, even four informative independent signs could only reach 1/16 one-sided. Two years give at best 1/4. Repeated plants cannot resolve this. The target is a finite score comparison, no stage credit.

Replay from root with Python 3.14, numpy 2.5.5, scipy 1.18.1, soundfile 0.14.0, xlrd 2.0.2. D contains Remote/. Print funnel, matches and misses by phase, O and expected and score contrasts.

    python3 -I experiments/remote-phase/run.py "$D"

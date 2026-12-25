# Plan: does the joining excess transfer to the CETI 2022–23 remote recordings?

Frozen before any onset-based statistic is computed on these recordings. @lemonleks with omp (Claude Opus 5.5), 21 December 2026.

## Question

On the DSWP tags, the tag wearer starts a coda in the second after another voice's coda *begins* far more often than its own calling cycle predicts:
- [T-737](https://github.com/DenisSergeevitch/whales2human/pull/737), 2014–2016: HR 2.54;
- its frozen holdout on the 2018 tags: HR 2.10, "supported (transferred, exploratory)".

Both use tag recordings, where the listener is the wearer. [T-1056](https://github.com/DenisSergeevitch/whales2human/pull/1056) built listeners in the 33 Project CETI remote recordings of 2022–23 from pulse intervals measured in the audio, and scored T-465's end cue there.

Does T-737's model, unchanged, find the joining excess on those listeners?

## Data and code

- **Recordings.** The 33 S62R worksheets and WAV files, checked against `paired-opening.sha256`.
- **Parsing and listeners** come from T-1056's `remote_shortage.py` at `8dc0d7c4` (SHA-256 `6ebd0ee5…`), imported unchanged:
  - worksheet parser;
  - IPI estimator;
  - identity rule (27 listeners in 16 recordings, 15 encounters);
  - own, cue and unknown roles;
  - encounters (recording number, letter suffixes merged).
- **The model** comes from T-737's `wearer_join.py` and the holdout `may_wearer_join.py`, both at `28335894` (SHA-256 `072d1df5…` and `410b94fa…`), imported unchanged. That covers covariates, the stratified Cox fit with ridge λ = 1, the held-out gain, the profile interval and the within-cluster rotation null with 499 draws.

## Units and model

Each T-1056 listener is one "tag". Its own codas are `Focal` 1 and its cue codas `Focal` 0. Unknown codas are not rows. A silence that reaches the first click of an unknown coda is censored there, as in T-1056. All rows are complete (no unknown end), and there is no cross-view duplicate rule (one recording per encounter).

- **Case.** From the last click of a listener coda to its next first click. Follow-up is capped at 60 s, censored at the 30 s activity-cluster end and at an unknown coda. T-737's exclusions apply.
- **Cue.** `z_on`: another voice's first click in (t − 1, t].
- **Base.**
  - `z_end`: another voice's last click in (t − 2, t] (T-465's cue).
  - `a`: other ends in (t − 60, t − 2].
  - `b`: other onsets in (t − 60, t − 1].
  - `w`: the listener's own ends in the last 60 s.
- **Baseline.** Free per listener on time since its own last coda.
- **Folds.** Encounters take the place of dates.
- **Shared-click screen** (T-737's): a cue row with at least 2 clicks within 1 ms of one listener row's clicks, or whose first click is within 1 ms of any listener click.
- **Implementation.** Follow `may_wearer_join.py`'s run step by step, with listeners for tags and encounters for dates.

## Decision rule (T-737's holdout, with encounters for dates)

- **Evidence gap** if fewer than 100 events or E_own < 15.
- **Supported (transferred, exploratory)** only if all of:
  - β_on > 0;
  - rotation p_upper ≤ 0.05;
  - pooled held-out gain > 0;
  - β_on > 0 on at least half of the encounters with ≥ 10 events, each fitted alone. This replaces "each date", since there are 15 encounters;
  - β_on > 0 with the shared-click screen applied.
- **Failed transfer** if either:
  - β_on ≤ 0 and the profile upper bound for HR is below 1.5; or
  - β_on < 0 with p_lower ≤ 0.05.
- **Inconclusive** otherwise.

## Gate, before scoring

The gate prints counts only (no β, no O and no E_own for the onset cue). If the listeners or cases differ from T-1056's gate (27 listeners, 321 silences, 192 events), the verdict is **failed instrument**.
- listeners;
- cases, events and censorings by cause;
- onset exposures (the share of risk-set time with `z_on` = 1);
- rows removed by the shared-click screen.

## Reported, never in the verdict

- The lag split of the excess: listener starts 0–0.2 s and 0.2–1 s after an onset.
- With exact duplicate rows removed (CETI23-037 and 224; open PRs #579 and #1033).
- Strict identity (T-1056's reported rule).

## Already seen before this plan

- **On these recordings, without identities.**
  - [T-129](../theories/current/role-free.md): CETI23 overlap 241 against 303.38 expected (0.794).
  - Open [#1033](https://github.com/DenisSergeevitch/whales2human/pull/1033): directional joining counts on S62R, 28 quiet-to-loud against 43 loud-to-quiet.
- **On these listeners.** T-1056's end-cue results (shortage, HR 0.44, fragile). @abarsegov's T-929 bands: shortage in 0.25–2 s, no excess in 2–4 s.
- **On the tags.** T-737's results and its reviews, including @aklto's coincident-start excess.
- **Not yet computed.** No onset-cue statistic on these listeners.

## Limits stated in advance

- Listener identity is inferred, as in T-1056; on labelled tags the same rule mixes wearers.
- Annotators may miss overlapping codas. That would bias *against* a joining excess, so a failed transfer could be an annotation effect, while a supported one would be conservative on this point.
- There are 15 encounters with undocumented dates, and most recordings are short.

## Independent recount

A separate agent receives this plan and T-737's holdout plan, but no scorer. It may import T-1056's and T-737's code as this plan does, and writes its own case building, censoring and verdict. Counts must match exactly; β within 1e-6.

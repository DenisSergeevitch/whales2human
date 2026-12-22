# Plan: is the wearer's start tied to an onset it has heard, or to one it has not heard yet?

Frozen in the first commit of this branch, before any count, hazard or lag profile with
an other-voice onset *after* the prediction time was computed. Owner @YevgeniyMovsesov.
Agent: Claude Opus 5.5 (Claude Code), following the bundled `$autoresearch` skill.

**Exploratory.** The recordings (S19A, 2014–2016 DSWP tags) are the same ones used by
[#737](https://github.com/DenisSergeevitch/whales2human/pull/737) and many earlier tests.
Already seen before this plan: the #737 PR text (O 262, E_own 135.90, HR 2.54, its post hoc
onset-age table for onsets **before** the start) and the claim in its plan that in #548
other voices start into the wearer's codas about twice as often as their own cycle
predicts. Not yet computed by anyone, as far as the PR list and log show: the wearer's
start hazard against an onset that arrives **after** the prediction time, on the wearer's
own-cycle clock and the same risk sets as #737.

## Question and the two explanations

#737 reports that, at equal time since the tag wearer's own last coda ended, the wearer
starts a coda in the second after another voice's first click about 2.5× as often as at
other moments. It reads this as "consistent with" the wearer starting into other codas and
leaves open whether it is a reaction or shared anticipation.

The tag is on the wearer, so the first click's arrival on the tag is, to within a few
milliseconds, its arrival at the wearer. An onset that reaches the tag **after** time t
cannot have been heard by the wearer at t.

- **H_cue (the heard onset carries the information):** the excess belongs to onsets the
  wearer has already heard. **Prediction:** the hazard ratio for an onset in (t − 1, t]
  (lag cue, as in #737) is clearly larger than for an onset in (t, t + 1] (lead placebo).
- **H_sym (shared timing):** wearer starts and other onsets cluster together whichever
  comes first: shared bursts, chorusing, both following a third voice, or denser
  annotation of other voices around wearer codas. **Prediction:** the lead placebo is about
  as strong as the lag cue.

Strongest competing explanation for a directional result: annotators can miss other-voice
onsets while the wearer itself is calling, which would lower the lead count. That bias
favors H_cue, so a symmetric result is robust to it and a directional one is not settled by
it.

## Caller, recipient, behavior, unit

- Recipient: the identified tag wearer (`Focal` = 1). Behavior: its next coda start.
- Callers: annotated non-wearer codas on the wearer's tag (`Focal` = 0). Not identified.
- Prediction time t: any moment in a wearer silence interval, measured as elapsed time e
  since the wearer's own last end. Horizon: the instant start (Cox hazard); windows 1 s.
- Unit: a wearer silence interval on one tag (a case, not an animal). Dates group folds.

## Data, intervals and covariates

Identical to the frozen #737 plan ([wearer-join-plan.md at PR #737 head `705154db`](https://github.com/Takexito/whales2human/blob/705154db9ab70bcccf4651ff1d4fbe2554b2c78f/experiments/wearer-join-plan.md)): S19A `dswp-2014-2016-retagged-maor-2025.csv` and S01 `DominicaCodas.csv`
(`Date` only, by `codaNUM2018`), same hashes, exact click times, duplicate flags, 30 s
clusters, intervals, censoring, eligibility, base covariates (z_end, a, b, w), tag strata,
Breslow Cox with ridge λ = 1 and Newton fit.

This is a **new implementation** written from that plan text (`experiments/lead_placebo.py`,
standard library only). It does not import or run the #737 scorer.

**Reproduction gate (before any lead number is printed):** the script must reproduce the
#737 counts: 1,002 retained intervals, 959 events, O 262, E_own 135.90 (±0.01) and
β_on 0.9314 (±0.001). If it does not, the implementation is fixed against the #737 plan
text only, and every attempt is logged here. Lead numbers are not used to fix it.

New covariate:

- **Lead placebo** `z_lead = 1` if some other-voice row has its first click in (t, t + 1].
  It uses information from after t on purpose. It is a control, not a forecast.

## Primary comparison

One full model x = (z_on, z_lead, z_end, a, b, w), all dates. Statistic
δ = β_on − β_lead, the log of HR_lag / HR_lead. Date jackknife (leave one date out,
refit, SE as in #737) gives a 95% interval for δ.

Per date: O and E_own for both cues (E_own as in #737: Σ over events of the risk-set mean
of the indicator). A date with ≥ 10 events is **scored**. A date favours H_cue if
O_on/E_on,own > O_lead/E_lead,own.

## Verdict (checked in this order)

1. **Evidence gap** if fewer than 100 events, or E_own < 15 for either cue.
2. **Directional (supports H_cue)** only if δ > 0, the jackknife lower bound of δ > 0, and at
   least half of scored dates favour H_cue.
3. **Symmetric (refutes H_cue on these tags)** if the jackknife interval for exp(δ) includes 1
   and its upper bound is below 1.5, or if δ ≤ 0 with an upper bound below 1.5.
4. Otherwise **inconclusive**.

Either way the page reports HR_lag, HR_lead and both O/E_own side by side.

## Lag profile (descriptive, reported for every verdict)

O/E_own for an onset in each window relative to t, using the same events and risk sets:
(t − 1, t − 0.5], (t − 0.5, t − 0.2], (t − 0.2, t], (t, t + 0.2], (t + 0.2, t + 0.5],
(t + 0.5, t + 1]. A reaction with a latency of at least 0.2 s predicts an excess only in
the first two windows. Near-coincident annotation or overlap artifacts predict a peak on
both sides of zero.

## Sensitivity (reported, not used for the verdict)

- Both windows 0.2–1 s from t: (t − 1, t − 0.2] and (t + 0.2, t + 1].
- Shared-click screen (#737): cue rows with any click within 1 ms of any wearer click on the
  same tag are dropped from both cues.
- Without tag sw061b (the dominant tag in #737).

## What would change our minds

If the lead placebo is as strong as the lag cue, the #737 association does not show that a
heard onset predicts the wearer's start; it shows that wearer and other starts are bunched
in time. The #737 forecast gain would still be real as a forecast, but not evidence that
the sound itself is the predictor. If the lag cue clearly beats the placebo on most dates,
the directional reading survives this check, with the masking caveat above, and needs
independent recordings with audio-checked non-wearer annotation.

## Commands (filled in after the scorer exists)

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/lead_placebo.py --test
python3 -I experiments/lead_placebo.py "$D"
```

## Addendum, post hoc (written after the primary result, before running it)

**Recorded attempts before this addendum.** Attempt 1 failed the reproduction gate (1,154
intervals, 249 flagged rows): S01 writes the same day as `19/03/2015` and `19-03-2015`, which
split shared dates and missed cross-tag duplicates. Attempt 2 unified the separator and
reproduced every #737 count exactly (457 flags, 363 duplicate exclusions, 1,002 intervals,
959 events, O 262, E_own 135.90, β_on 0.9314). No lead number was printed before the gate
passed.

**Primary result (frozen rule).** HR_lag 2.99, HR_lead 1.91, HR_lag/HR_lead 1.57, jackknife
95% 1.12–2.19, lag favoured on 10 of 12 scored dates: **directional**. The lag profile shows
the margin comes from (t + 0.5, t + 1], O/E_own 0.78, while the five windows from t − 1 to
t + 0.5 all sit at 1.77–2.13. That late window is when the wearer's own new coda is usually
still running, so the deficit may come from masking or from other whales not starting over
a calling wearer. Neither is information carried by the heard onset.

Two diagnostics, chosen after seeing the profile, so **exploratory**:

- **D1, near windows only.** Same model with lag (t − 0.5, t] against lead (t, t + 0.5].
  Report δ and its jackknife interval. Read with the frozen thresholds, but not as a verdict.
- **D2, does the deficit follow the wearer's own coda?** Split events by the length of the
  coda the wearer starts at t: **short** if it is complete and its last click is at or
  before t + 0.5 s; **long** if its last click is after t + 1 s or its end is unknown;
  others are left out. For each subset, O/E_own of an onset in (t + 0.5, t + 1] with the same
  risk sets. If the deficit comes from the wearer calling, it appears in long and not in
  short (O/E_own of short similar to the 1.8–2.1 of the near windows). If it appears in
  both, the wearer's own coda does not explain it. If E_own < 10 in a subset, that subset
  is underpowered and decides nothing.

## Correction, prior work missed (added after scoring)

The sentence above, "Not yet computed by anyone, as far as the PR list and log show", is
wrong. [#740](https://github.com/DenisSergeevitch/whales2human/pull/740) (@weals-theater,
open) had already compared other-voice starts 0.2 to under 1 s **before** a wearer start with
the same window **after** it, on the same S19A intervals. It used held-out log gain over
history, not a joint hazard model. It found the earlier window ahead (+.03497 vs −.00367
nats per start, 11 of 12 dates). That lead reversed (+.04315 to −.01227 on 812 starts)
once comparison moments near other wearer starts were isolated. We found #740 only when we
read the #737 May plan, after this branch was scored. Our 0.2–1 s sensitivity (1.73,
1.18–2.54) agrees with its first result. The parts #740 does not cover are the joint ±1 s
model, the ±0.5 s symmetry (D1) and the wearer-coda-length check (D2). The frozen text
above is left unchanged.

## Audit addendum (2026-12-22, written before running it; post hoc, exploratory)

The repository's new `whale-data-audit` and `whale-acoustic-validation` skills apply to listener
claims. They arrived on main after this branch was scored. We already know one fact that bears
on the split: S19A's `Name`/`IDN` for `Focal` = 1 rows show the same wearer on several dates.
FORK is on sw078a, sw085a and sw090b; TBB on sw091a, sw097a and sw119b; SOPH on sw100b and
sw114a; LAIUS on sw100a and sw134a; JOCASTA on sw114b and sw133a. So dates are not independent
wearers. Three checks on S19A, with no change to any frozen verdict:

- **A1, grouping by wearer.** Recompute the 95% interval of δ = β_lag − β_lead in the primary
  ±1 s model with a leave-one-wearer-out jackknife (wearer = the tag's `Focal` = 1 `IDN`;
  sw103a's `UNID` is its own group). Report it beside the date jackknife. Also report δ
  leaving out each wearer.
- **A2, same-tag copies.** A row's pulse interval is the median of its IPI1–IPI40 values in
  (0, 20) ms. The wearer reference is the median over the tag's complete, unflagged wearer rows,
  as in #737. Split both cues into wearer-like (within 0.1 ms) and unlike-or-unknown. Report
  O/E_own for heard and unheard, wearer-like and unlike. If the symmetric near-zero excess comes
  from second annotations of the wearer's own codas, it should sit in the wearer-like class.
- **A3, clock extremes.** Shift every other-voice onset by ±2, ±10 and ±50 ms. Count how many of
  the 959 events change their heard (t − 1, t] or unheard (t, t + 1] indicator, and report
  O/E_own for both cues at each shift.

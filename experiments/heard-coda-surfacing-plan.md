# Plan · Does a heard coda forecast the wearer reaching the surface?

22 December 2026 · owner @aklto · agent: Claude Code (Opus 5.5) · track [T01](../theories/current/dive-intention.md) · **exploratory**

This plan is committed before the scorer exists and before any count of
outcomes by cue. The only look at the data so far is a feasibility count
per tag: number of wearer (`Focal` 1) and other (`Focal` 0) codas, how many
of each fall at 2–40 m wearer depth, the 1st percentile of raw depth and the
fraction of readings at ≤1 m. No outcome was tabulated against any cue.

## Question

While a tag wearer is submerged in shallow water (3–40 m), does a coda from
**another** whale, recorded on the wearer's tag, forecast that the wearer
reaches the surface layer within the next 30 s, beyond what the wearer's own
depth, vertical speed, pitch, time since it was last at the surface, its own
calling and the bout's calling activity already forecast?

- **Acoustic distinction:** presence vs absence of a non-wearer coda start
  (S19A `Focal` = 0, `TsTo`) in the 10 s before the decision time.
- **Prediction time:** each point of a 5 s grid (file seconds, multiples of 5).
- **Caller:** any voice the S19A reannotation labels as not the wearer.
  The caller's identity and position are unknown.
- **Recipient:** the tag wearer.
- **Behaviour and horizon:** at least one 10 Hz depth sample ≤1.0 m (raw
  pressure depth) in (t, t+30 s]. This is the surface layer, not a breath.
  Raw depth has a negative surface offset of up to about −1.2 m on some tags,
  so ≤1.0 m raw means at most about 2 m true depth.
- **Expected direction:** a heard coda raises the chance of surfacing
  (gathering at the surface). The score counts any held-out improvement,
  and the fitted sign per fold is reported.

## Units, eligibility and abstention

- **Covered time.** Missing annotation is not silence. A grid point is used
  only inside an annotated coda bout on that tag: codas of any label with
  gaps ≤60 s form a bout; eligible t lies in [first coda + 10 s, last coda]
  so the whole 10 s cue window is covered.
- **Submerged shallow state.** depth(t) in [3, 40] m and every sample in
  [t−5 s, t] deeper than 1.0 m.
- **Attachment.** Use the W02 release cutoffs (stop 30 s before the
  suspected release) for 078a, 106a, 106b, 119a, 119b; the outcome window
  must end before the cutoff and before the file end.
- **Tags.** Every S19A tag with an S06 prh file and at least one `Focal` 0
  and one `Focal` 1 label. 133b (no focal labels) and 114a (one coda) drop out.
- **Unit of inference:** recording date. Tags of one date stay together
  (078a/b/c; 090a/b; 091a/b; 100a/b; 106a/b; 114b; 119a/b; others single).
  A date is scored only if its held-out points contain ≥5 cue-positive
  points and at least one surfacing and one non-surfacing.

## Forecast and score

Baseline features at t: depth(t); vertical speed (depth(t) − depth(t−5 s))/5;
mean pitch over [t−2 s, t] (sign set so head-up is positive, using the
steepest-descent rule from `companion_state.py`); log(1 + seconds since the
last sample ≤1.0 m, capped at 600 s, measured within the file); own-coda flag
(a `Focal` 1 start in (t−10 s, t]); bout activity (count of all coda starts
in (t−60 s, t]). Cue model: baseline plus the heard-coda flag H.

Logistic regression (ridge 1e-3 on standardized features, fitted by
Newton steps) trained on all other dates, predicted on the held-out date
(leave one date out). Brier score per date; **gain = Brier(baseline) −
Brier(cue)**, averaged with equal date weight. Positive favours the cue.

## Comparisons and controls

1. **Rotation null (primary uncertainty).** Within each tag, rotate the
   heard-coda start times circularly over that tag's concatenated covered
   time by a uniform offset of at least 60 s, recompute H, refit and rescore.
   499 draws, seed 20261222. p = (1 + #null gains ≥ observed)/(1 + 499).
   This keeps how heard codas cluster and keeps every movement and wearer
   feature fixed, but it moves heard codas across bouts with different
   activity, so it cannot by itself exclude the bout context.
2. **Placebo future cue (strongest rival: shared situation).** Replace H by
   F = a `Focal` 0 start in (t+30 s, t+40 s], after the outcome window, with
   the same model and score. If heard codas only mark a phase in which the
   wearer keeps visiting the surface, F should gain about as much as H.
   Points where t+40 s passes the bout end abstain from this comparison only.
3. **Date deletion:** gain with each date removed in turn, and the
   dominant date's share of cue-positive points.
4. **Interleaving sensitivity:** drop heard codas that start within 2 s of a
   wearer coda (possible misattributed or overlapping credits) and rescore.

## Verdict rule (fixed now)

- **Supported (exploratory):** equal-date gain ≥ 0.002, positive on at
  least two thirds of scored dates, rotation p ≤ 0.05, and the placebo
  gain below half of the cue gain.
- **Not supported:** gain ≤ 0, or rotation p > 0.20.
- **Inconclusive:** anything else, including fewer than three scored dates.

A supported result here would still be exploratory: every S01/S19A date
has been used for other movement questions ([which recordings count](README.md#which-recordings-count)),
and [T-53](../theories/failed/resurfacing.md) studied returns to the top
10 m on seven of these dates. It would be a lead for independent tags.

## Strongest competing explanation

Shared situation: other whales call during surface-active social periods in
which the wearer also moves up and down near the surface. Time since last
surface, bout activity and the wearer's own calls are in the baseline; the
placebo future cue tests what remains. Neither can exclude that the caller
and the wearer both respond to a third event (e.g. a group member surfacing).

## Related work checked (open PRs and merged records)

Searched ~/whales-data/open-prs.tsv titles and bodies for *surface*,
*resurfacing*, *heard*, *listener*, *ascent*, *depart*, *S19A*.

- [T-53 resurfacing](../theories/failed/resurfacing.md) (merged, failed): a
  fast vs slow opening and return to ≤10 m within 180 s from >10 m. Here the
  cue is presence of any heard coda, the outcome is the ≤1 m layer within
  30 s, the decisions are grid points in covered bouts and all tags are used.
- [#155](https://github.com/DenisSergeevitch/whales2human/pull/155): calls
  in the 2 min before 78 dives vs matched surface time (outcome: leaving the
  surface, the reverse transition).
- [#191](https://github.com/DenisSergeevitch/whales2human/pull/191) and
  [T-553](../theories/failed/surface-budget.md): feeding buzzes and departure
  from or time near the surface on Norwegian tags; no codas.
- [#539](https://github.com/DenisSergeevitch/whales2human/pull/539):
  companions call regularly while the wearer descends (caller side).
- [#429](https://github.com/DenisSergeevitch/whales2human/pull/429): the
  wearer's movement stood out before a companion's call as much as after.
- [#737](https://github.com/DenisSergeevitch/whales2human/pull/737),
  [#865](https://github.com/DenisSergeevitch/whales2human/pull/865): the
  wearer's vocal timing after heard codas (vocal, not movement, outcome).

None of these tests surfacing from shallow submergence after a heard coda.

## Inputs

S19A retagged table (`retag.csv`, SHA-256 checked in the scorer) and the
S06 v2 prh files listed in `experiments/heard-coda-surfacing.sha256`.
No source rows are written to the repository.

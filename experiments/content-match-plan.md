# Plan: does a heard onset that matches the wearer's own opening raise its start hazard more?

Frozen in the first commit of this branch, before any count, hazard or ratio that splits
other-voice onsets by their first gap was computed, on either collection. Owner
@YevgeniyMovsesov. Agent: Claude Opus 5.5 (Claude Code), following the bundled `$autoresearch`
skill. **Stacked on [#865](https://github.com/DenisSergeevitch/whales2human/pull/865)**: it
imports that PR's readers, which reproduce #737 exactly on both collections. Merge #865 first.

**Exploratory.** Both collections have been used before: S19A (2014–2016) and the 27 S04
worksheets (May 2018). We have already seen, for **any** onset, the #737 counts and the T-865
lag/lead results and profiles. We have not seen anything about onset **content**.

## Question and the two explanations

#737 and T-865 ask whether *an* onset predicts the wearer's next start. The project's goal is
whether a *specific sound* does. Sperm whales in a group often exchange codas of the same type.
If the wearer attends to what it hears, an onset that opens like the wearer's own last coda
could invite a start more than one that opens differently.

- **H_content:** at equal own-cycle time and with the same base covariates, a heard onset whose
  first gap matches the wearer's own last opening raises the start hazard more than a heard
  onset that does not match. **Prediction:** β_match > β_unmatch.
- **H_timing:** only the presence and timing of an onset matter. **Prediction:**
  β_match ≈ β_unmatch.
- **Strongest rival for a positive result: bout state.** Matching onsets may cluster in
  same-type chorus bouts, where the wearer starts often for reasons other than the heard
  sound. **Guard:** the same split for onsets the wearer cannot yet have heard, in (t, t + 1].
  If matching unheard onsets carry the same advantage, the content effect is bout state.

## Definitions (everything uses only information available at t, except the placebo)

- Data, intervals, strata, base covariates (z_end, a, b, w), Cox fit with ridge λ = 1: exactly
  as in T-865 / #737, via `lead_placebo.py` (S19A) and `lead_placebo_may.py` (S04). Both gates
  must pass before anything else is printed.
- **Wearer opening g_w:** the first gap of the wearer's last coda W, the origin of the
  interval. It is known at E ≤ t.
- **Heard onset, (t − 1, t]:** an other-voice row whose first click is in that window. Its first
  gap g is known at t only if its second click is ≤ t.
  - **matched:** g known and |g − g_w| ≤ 0.15 · g_w;
  - **unmatched:** g known and outside that band;
  - **unknown:** second click after t, or a one-click row.
  Three indicators, z_match, z_unmatch and z_unknown. Each is 1 if any onset of that kind is in
  the window.
- **Placebo, (t, t + 1]:** the same split by the whole row's first gap: zL_match and zL_unmatch.
  It is used in a separate model.
- 0.15 is fixed here and not tuned. It is a working assumption, not a measured within-type
  spread. The band is meant to keep same-rhythm openings and drop clearly different ones. Two
  other bands are reported as sensitivity.

## Models and score

- **Content model:** x = (z_match, z_unmatch, z_unknown, z_end, a, b, w). δ_c = β_match − β_unmatch.
- **Placebo model:** x = (zL_match, zL_unmatch, z_end, a, b, w), with δ_L the same difference.
- Descriptive: O and E_own for each indicator. A date or tag favours content if
  O/E_own(match) > O/E_own(unmatch).
- Uncertainty:
  - S19A uses a leave-one-date-out jackknife, as in T-865.
  - S04 uses a cluster bootstrap within tags: 999 resamples, seed 20261221, percentile 95%, as in
    the T-865 May plan.

## Verdict, applied separately to S19A (primary) and S04 (transfer), checked in order

1. **Evidence gap** if fewer than 100 events, or E_own < 15 for z_match or for z_unmatch.
2. **Content supported** only if all of these hold:
   - δ_c > 0;
   - the lower bound of δ_c > 0;
   - δ_c > δ_L (the placebo guard);
   - on S19A, at least half the scored dates (≥ 10 events) favour content. On S04 this applies to
     both dates.
3. **Content refuted** if the interval for exp(δ_c) contains 1 with upper bound < 1.5, or if
   δ_c ≤ 0 with upper bound < 1.5.
4. Otherwise **inconclusive**.

The two collections are both scored, once each, with this rule. A supported S19A result that
fails on S04 is reported as not transferred.

## Sensitivity (reported, not used for the verdict)

- Match band 0.10 and 0.25 (both collections; no choice among them).
- Shared-click screen, as in T-865: other rows with a click within 1 ms of a wearer click are
  dropped. This guards against an echo or split annotation of the wearer's own coda being
  counted as a matching onset.
- S19A without sw061b.

## What would change our minds

If matched heard onsets beat unmatched ones on both collections, and the unheard placebo shows no
such advantage, the content of a heard onset carries information about the wearer's next start.
That would be the first sound-specific listener result here, still timing-based and
exploratory. If the two kinds of onset are equal, or the placebo shows the same advantage, the
#737 effect carries no content information at this resolution.

## Commands (filled in after the scorer exists)

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/content_match.py "$D"      # S19A and, if xlrd is available, S04
```

## Audit addendum (2026-12-22, written before running it; post hoc)

As in the [T-865 audit](lead-placebo-plan.md#audit-addendum-2026-12-22-written-before-running-it-post-hoc-exploratory),
some S19A whales wore tags on several dates (FORK on three, TBB on three). So the S19A
interval for HR_match/HR_unmatch is recomputed with a leave-one-wearer-out jackknife (wearer =
the tag's `Focal` = 1 `IDN`). It is reported beside the date jackknife, and the frozen verdict is
not changed.

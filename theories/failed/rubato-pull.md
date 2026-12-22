# T-473 · Does a partner's coda duration pull the listener's next coda?

[PR #473](https://github.com/DenisSergeevitch/whales2human/pull/473) · @fatalbazuka with Claude (Anthropic)
· [Frozen plan and Revision 1](../../experiments/rubato-plan.md) · [Replay](../../experiments/README.md#rubato-pull)

**Retire this prediction on these annotations.** Sperm whales stretch and
shrink the same coda type smoothly from one call to the next, like a
musician playing *rubato*. Sharma et al. ([S01](../../SOURCES.md#s01-dominica-dialogues))
reported that this drift is "imitated across whales". We asked whether
whale B's next coda moves toward the duration of the last coda it could
have heard from whale A, **more than toward a coda A started during B's
call, which B could not have heard in advance**. It does not. On 164
development opportunities (five dates), B's next coda was closer to the
heard coda in **84 of 164** cases. Mean distances were **0.1200 s** to the
heard coda and **0.1211 s** to the unheard one. The fitted extra pull of
the heard coda over the unheard one was **Δβ = −0.039** (date bootstrap
95% −0.197 to +0.710). Adding the heard coda to the listener's own
history made leave-one-date-out forecasts **worse** (MSE gain
−0.000103 s²). Under the frozen rule (Δβ ≤ 0 or forecast gain ≤ control
gain) the verdict is **retire**: no advantage for the heard coda was
detected. Copying is not excluded.

This does not show that whales never copy each other's tempo. The
interval is wide, the sign flips when the largest date is removed, and
only 164 opportunities qualified, and convergence inside overlapping calls
could hide copying. It shows only that this set of annotations gives no
evidence that the listener's change follows *what it heard* rather than
*what both whales were doing at the time*.

**Same recordings as [T-34](rubato-following.md).** T-34 asked the same
question a day earlier on the same seven development dates. This page is a
second analysis of those recordings, not an independent negative. See
[Relation to T-34](#relation-to-t-34).

## The test

All recordings are reused, so the test is **exploratory**. We had seen
only row counts, type frequencies and recording spans before freezing.
Data: Assayag et al.'s retagged table ([S19A](../../SOURCES.md#s19a-retagged-deployment)),
which covers the S01 Dominica tags with Gero's coda types
(`guy_coda_type`), local roles (`Whale`), recording files (`REC`), start
times (`TsTo`) and inter-click intervals. One view per date, as in
[T-189](identity-reply.md).

Inside one recording file of one tag:

1. **b0, b1.** Two consecutive codas of listener role B, same type T, the
   second starting within 15 s of the first. Outcome y = d(b1) − d(b0).
2. **Heard cue a1.** The latest type-T coda by another role A that started
   after b0 and **ended at least 0.5 s before b1 started**.
3. **Unheard control a2.** The first type-T coda by the same role A that
   **started while b1 was in progress**. B could not have heard it before
   starting b1, and A had not yet heard b1's full length.
4. **History.** B's own recent trend (b0 minus the mean of up to three earlier
   type-T codas within 60 s) and b0 relative to the type mean.

If both whales follow a common slow drift, a2 is at least as informative
as a1, because it is even closer in time to b1. If B adjusts toward what
it heard, a1 should win. Regression to the type mean and fixed
differences between A and B affect both cues equally.

### Why the control overlaps b1 (Revision 1, before scoring)

The first frozen control used A's next coda *after* b1. Our synthetic
check showed that it fails when both whales copy each other: A's later
coda is itself a reply to b1 and absorbs the effect (Δβ −0.036 under
simulated mutual copying). We replaced it with the overlapping control
before computing any real outcome and kept the first version in the
[plan](../../experiments/rubato-plan.md#revision-1--control-changed-before-any-real-outcome).
On six synthetic tags the revised contrast gives Δβ −0.168 for drift
only, +0.429 for mutual copying and +0.375 for copying on top of drift.

## Results

| Development view | Opportunities | βP | βF | Δβ = βP − βF |
| --- | ---: | ---: | ---: | ---: |
| sw061b (2015-03-02) | 74 | +0.058 | +0.234 | −0.176 |
| sw085a (2015-03-26) | 48 | +0.389 | −0.369 | +0.758 |
| sw090b (2015-03-31) | 22 | +0.694 | −0.465 | +1.159 |
| sw078a (2015-03-19) | 14 | — | — | — |
| sw114b (2014-04-24) | 6 | — | — | — |
| sw106a, sw119b | 0 | — | — | — |
| **Pooled** | **164** | **+0.051** | **+0.089** | **−0.039** |

Per-date slopes are shown only for views with at least 15 opportunities.
On its own the heard cue has a small positive slope (βP alone +0.130,
bootstrap 95% +0.002 to +0.252): B's next coda does lean toward A's last
coda, which reproduces the direction of the published similarity. The
unheard overlapping coda fits it at least as well.

| Leave-one-date-out (date-mean MSE, s²) | History | + heard cue | + unheard control |
| --- | ---: | ---: | ---: |
| Development, five scored dates | .002812 | .002914 | .002954 |

The heard cue improved three of five dates by small amounts (061b, 090b,
114b) and lost on 078a and 085a, where the losses were larger. Neither cue beats the listener's own
history out of sample. Sign agreement is at chance: y had the same sign
as the heard-cue gap in **83/164** and as the control gap in **84/164**.

**One case.** On sw061b, recording `sw061b001_14375`, S19A rows 355, 357, 358 and
359 (header = row 1) are b0, a1, b1 and a2 of one 1+1+3 exchange between
roles 2 (B) and 1 (A). B lengthened its coda by 0.221 s. A's heard coda
was 0.154 s longer than b0, but A's overlapping coda, which B had not
heard, was 0.156 s longer too. Both whales were drifting longer together;
the example cannot say who followed whom. `--details` lists all 164.

### Later dates (held out from rule choice, not unseen biology)

On 091b, 097a, 100b, 115b, 133b, 134a and sw103a only **28** opportunities
qualified, below the 60 required: **inconclusive**. The joint contrast
there was Δβ −1.47 (date bootstrap −5.11 to +0.07); both cues reduced
MSE (gain +0.000170 heard, +0.000184 unheard). The control again did at
least as well.

### Pre-listed sensitivity (development)

| Variant | n | Δβ | Gain heard / unheard (s²) | Rule |
| --- | ---: | ---: | --- | --- |
| Primary | 164 | −0.039 | −.000103 / −.000143 | retire |
| Buffer 1.5 s | 161 | −0.120 | +.000151 / +.000178 | retire |
| Window 8 s | 154 | +0.129 | −.000081 / −.000088 | inconclusive |
| Type 1+1+3 only | 160 | −0.026 | −.000107 / −.000154 | retire |
| Wearer listens (B = role 1) | 56 | −0.037 | −.000367 / −.000451 | too few |
| Non-wearer listens | 108 | +0.020 | −.000487 / −.000679 | inconclusive |
| Without sw061b | 90 | +0.300 | −.000033 / −.000012 | retire |
| Alternate views | 158 | +0.073 | +.000160 / −.000478 | inconclusive |

No variant reaches the candidate criteria. Two caveats matter. Removing
the largest date (061b) turns Δβ positive (+0.300, bootstrap +0.032 to
+0.915, two of two dates), but the heard cue still fails to forecast.
With alternate tag views the heard cue forecasts slightly better than the
control. That comes from the single opportunity on 078c (each date gets
equal weight); without 078c and 119a (one opportunity each) the heard cue
is worse than history again. These are views of the
same encounters, not new evidence.

## Relation to T-34

[T-34](rubato-following.md) ([PR #34](https://github.com/DenisSergeevitch/whales2human/pull/34),
@ikorfale) tested the same idea on the same seven development dates and
found no detectable following (D −0.124, date bootstrap −0.303 to +0.014).
T-34 reads S01; this test reads S19A, which holds the same tags and
recordings with Gero's coda types added. **The two results are two
analyses of one dataset, not two independent negatives.** We missed T-34
when freezing the plan (it was not yet on `main`); the
[plan note](../../experiments/rubato-plan.md#note-added-2026-12-22-after-maintainer-review-frozen-text-above-unchanged)
records this.

What this test adds:

- **A control that copying cannot reach.** T-34's unheard control is the
  other voice's *next* coda after the listener's. Our synthetic check showed
  that such a control fails when both whales copy each other: the later
  coda is itself a reply to the listener and absorbs the effect (Δβ −0.036
  under simulated mutual copying). T-34 names this limit ("mutual following
  … looks like drift"). We rejected that control before scoring and used
  the other voice's coda that **starts during** the listener's call, so
  neither whale can have heard the other's full coda. On synthetic tags the
  revised contrast separates drift (−0.168) from mutual copying (+0.429).
- **Coda type instead of click count**, from Gero's labels, and a 0.5 s
  hearing buffer instead of 0 s.
- **The same direction.** Both tests find no advantage for the heard coda.
  Ours has a smaller sample (164 against 546) and a wider interval, because
  overlapping same-type codas are rarer than later ones.

Neither test excludes copying. Ours remains open to convergence within
overlapping calls, which T-34's control avoids; T-34's remains open to
mutual following, which ours avoids.

## What the comparison cannot exclude

- **Power.** The upper bound of Δβ (+0.71) is larger than the +0.43 our
  simulation gave for strong mutual copying. Moderate copying is not ruled out.
- **Within-call entrainment.** If a whale adjusts the rest of its coda after
  hearing the other's first clicks, overlapping codas converge and the
  control gains. That biases this test against copying.
- **Attribution.** Roles are local labels from one tag. Simultaneous tags
  can credit a coda to different roles, and a recorder hearing a coda does
  not show that B heard it. True emission and hearing times of non-wearers
  are unknown on the wearer's clock.
- **Coverage.** Missing annotation is not silence. An a2 may be absent
  because a coda was not marked, which removes opportunities but does not
  create matches.
- **Selection.** Overlapping codas come from dense chorusing, the same
  situation the published comparison used.

## Next decisive test

Paired tags with independently identified callers (on-animal IPI or
array localisation) in **new encounters**, with enough overlapping
same-type exchanges to estimate Δβ per encounter. Score this frozen
rule unchanged on them. A within-call version should also predict each
whale's *remaining* gaps after the other's first click, against the same
whale's opening gaps, to test the entrainment caveat directly.

[Inputs and credit](../../SOURCES.md#s19a-retagged-deployment) · [Log](../../LOG.md) · [Failed theories](README.md)

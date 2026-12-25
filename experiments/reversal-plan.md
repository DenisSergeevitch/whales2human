# T02 · Does disagreement predict a reversal before B begins?

Follow-up to [#1089](https://github.com/DenisSergeevitch/whales2human/pull/1089)
by @admitricks with OpenAI Codex. **Exploratory.** We know the original
276 B–A–B errors and inspected the S01 marks there. We read #88, #156,
#176, #207 protocol references, #525, #583, #697, #781 and #932 and
inspected S19A headers, tag/role counts and start spans, S06 sample rates,
sizes and hashes. No reversal scores yet. No fresh validation. The
[original rule](veto-plan.md) failed at B2. Now ask whether A's opening
predicts the **direction**, before B1, without assuming a size in ms.
Unlike #697 the cue is an ordering of two gaps within an intervening
opening. The target needs only three clicks and we know none of them yet.

## Views, split and forecast

Use [S19A](../SOURCES.md#s19a-retagged-deployment) and
[S01](../SOURCES.md#s01-dominica-dialogues) as pinned in
[inputs.tsv](lead-runs/inputs.tsv), [S06](../SOURCES.md#s06-depth-and-posture)
v2 [manifest](frame-qc/files.tsv), one S19A stream and its S06 context
per date. Use all other tag views only to flag credit disputes. S01 is
a label sensitivity on the same observations. Join by deployment and
exact REC. Follow #583's date views. Only these complete deployment dates
enter. Group excerpts, sensors and reannotations by date. No partial
date inference or midnight stitching across uncertain clocks.

| Panel | Dates and tags |
| --- | --- |
| Development | 2014-04-16 106a, 04-24 114b, 04-29 119a. 2015-03-02 061b, 03-19 078a, 03-26 085a, 03-31 090a |
| Later, already used | 2015-04-01 091a, 04-07 097a, 04-10 100b. 2016-04-12 103a, 04-24 115b, 05-12 133a, 05-13 134a |

Fit on development only. For each earlier test date omit that date and
all dates sharing its named focal ID (078a with 085a). For later tests
also exclude matching development wearers (100b with none if absent,
133a with 114b). Treat unidentified 103a as its own date. 091a and
097a share a wearer. Never use later outcomes to adjust rules.

In S19A sort starts by TsTo then file line inside REC. B is Focal=1
and role 1. A is Focal=0 and a different positive role. These are tag
annotations, not verified whales. Look for consecutive B then A starts
within eight seconds. Each opening uses the first three marks, first
gap x and second y in [10,600] ms each. Sign is that of y−x. Abstain on
zero signs in the predictors, tied starts or other starts through A3
after A1. Require prior B3 at least 100 ms before A1. At A3 forecast
whether the next annotated B reverses its previous sign. Disagreement
(A and B signs opposite) predicts more reversals. Use no future calls
to select the cue. Exclude #207 disputed numbers from either input or
the target, using the extended list in depthsign.py. Never reach past
an ineligible next B. Count follow-up by cue, including missing B within
eight seconds of A3, ties, returns less than 100 ms after A3, bad gaps
(same band), and coverage problems. A tied target gap counts as no
strict reversal. Keep any intervening roles after A3. No silence claim.

## Strong alternative and score

B may alternate naturally, or both may be in the same activity state.
Use logistic regression, free intercept, penalty 10 on standardized
slopes (add 10 times identity to slope Hessian), date weights summing
to training n with equal mass per training day. Standardize on training
only. Inputs are log prior B span, signed and absolute (y−x)/(x+y),
sign, log A span and absolute relative difference (so the model knows
A's gaps unordered), B1 to A1 time, B and other start counts in the
10 s before A1, and the sign of the preceding B opening before the
prior B (within 20 s of A1 and fully marked by A1, zero if unavailable).
Include S06 median depth, pitch and roll in the last second before A1,
changes in median depth and pitch from five seconds earlier, and absolute
wrapped heading change over the same window. Use nominal file seconds,
sample zero at zero, no future samples. Require finite histories and stop
30 s before file end or any earlier W02 flag from bend.py. No assumed
precision of acoustic to sensor alignment or confirmed attachment.

For baseline probability p of reversal and disagreement indicator D,
forecast q = 0.9p + 0.1D, a small vote for adopting A's direction.
Primary gain is mean squared probability error (Brier) of p minus that
of q, equally averaging scoring dates. Report raw counts and every miss
via python3 -I experiments/reversal.py ROOT --rows. Require 40 turns,
four dates with both D values, ten observations per D and ten per outcome
in each panel for an adequate test there. A panel fails if adequate and
gain below .005, any scored-date deletion nonpositive (fixed fits), or
no gain over cyclically displaced A signs. Require both panels to pass
for a candidate. Report a failed adequate panel even if another lacks
support. A short panel alone is inconclusive. No biological promotion.

Compare to all nonzero cyclic offsets of A sign in chronological
REC and A role groups (singletons stay fixed). Average losses over offsets,
holding p and B fixed. Report movable cases separately. Bound the possible
gain with answers visible for any convex weights, including separate
weights for D=0,1, by minimizing each quadratic on [0,1]. This is a
diagnostic on frozen forecasts, never retune or refit to those optima.

## Try to break it

* Show results by date, after omitting each scoring date and after
  omitting March 2 from training and scoring. Also omit matching social
  units from training. Preserve the baseline if a subgroup is sparse.
* Re-score fixed predictions on greedy chronological row-disjoint triples,
  on both predictor changes exceeding 2 ms in magnitude, for 250 ms
  clearance on both sides, and excluding competing cross-role clicks
  within 10 ms of the nine marks. Check S01 same REC/start/role agreement
  for each mark series and cross-tag dual focal matches of equal length
  within 2 ms per interval. Screens using later marks are retrospective.
* Compare medians of IPI1–3 as an acoustic check distinct from gap order,
  requiring each in 1–7 ms with range at most .30 ms (#176). Credit a
  pattern only if the Bs are within .05 ms and A differs from each by
  more than .10 ms. Count rival pairings and unresolved cases. No name,
  hearing or causation inference. Repeat with sensor windows shifted
  one second earlier and with no motion features.
* Confirm decisions survive erasing later marks. Independently recount
  case IDs, signs, Brier gains and the weight bound. Freeze code before
  releasing later scores. No second PR.

## Development result and additional challenges, before the later run

Plan 7183c34a, primary code 8b20371d. A first reader failed because line
396 declares 54 clicks but the sheet has only 40 gap columns. Before
getting any scores we treated absent tail gaps as unavailable and stopped
collision marking at the first nonpositive or missing interval. Only the
first two gaps determine an opening. The header counts as line 1.

On the seven development dates, 158 cases, 41 reversals, Brier loss
.258419 to .241072, shifted .248639. The history forecast is worse than
a constant half, and in the 77 pulse-consistent turns rotation beats
the cue. This motivates the following **additional diagnostics**, not a
change to the original forecast or pass criteria. Preserve both outcomes.

1. Compare the same predictions to a half vote in place of D (0.9p+.05),
   and to each held-out wearer's training-date mean reversal frequency
   with no covariates. Also take a B-only local estimate. Before A1, use
   the last ten valid focal openings in that REC including the prior B,
   completed before A1, excluding disputes and zero differences. Use
   (1 + adjacent sign changes)/(2 + adjacent pairs). This also probes
   local persistence. Show pooled versus equal-date scores.
2. Independently draw a uniform cyclic offset **including zero** per
   (REC, A role) for 99,999 draws, NumPy default_rng seed 1089, groups
   sorted by key, in each panel. Keep order within group, B, its history
   and outcomes fixed. Report the lower-loss rank with ties and plus one.
   Recompute on pulse-supported turns and disjoint triples separately.
   The primary test still averages nonzero rotations. No assumption of
   exchangeability across encounters. Show how many signs can move.
3. Stress prediction-time inputs by recomputing after ordering A's two
   gaps the other way around. History must be identical and D flip.
   Check that replacing the post-A3 suffix with no records cannot affect
   the inputs. Independently check dev before the one later run.

## Local-history comparison, also before the later run

On development alone the no-A local forecast in 14d129a0 scored .210072
versus .241072 with the cue in the primary model. The primary rotation
rank was .08415 and rose to .53596 in pulse-consistent triples. A weak
baseline could leave room for any cue that moves forecasts toward a
common rhythm. Before seeing either the cue update to local history
or the later scores, add one direct comparison. Use exactly the same
0.9p+0.1D, loss, weights, rotations, minimums, .005 and deletion rules
with p equal to the local estimate. Do not replace the original model,
combine models, tune the window or select a new threshold. Compare
pulse and disjoint subsets separately. Local scores are conditional on
the same eligible returns and do not use other dates. If the gain fails
here we lack evidence for an improvement over recent reversal history.

## After the later run, attribution of the gain

Frozen 88a933d6 produced 158 and 48 turns. The main forecast gained
.004855 later and lost .001707 without 103a. The local one gained .008915
and passed its numerical checks. Later, there were 10/28 versus 7/20
reversals and the best main weight for disagreement alone was zero.
Break down the two gains into their exact agreement and disagreement
contributions, keeping the original date weights. Bound the best common
weight after deleting each date to test whether a different weight could
plausibly explain the failure. Also check the fixed scores on dates
containing both cues, and grouping repeated named wearers. These are
post-score arithmetic diagnostics on stored predictions. No re-fit,
new cutoff or new prediction. Keep all results and the planned decision.

### Can changing just the weight satisfy both conditions?

The later main optimum without 103a was only .00000484. The plan
requires a **positive** deletion gain, not .005 after deletion. As a
post-score falsification, intersect the common-weight intervals giving
at least .005 overall and strictly positive gain under each single
deletion. A disjoint pair suffices to rule out every common weight,
without assuming that the rotation requirement also holds. Check by
direct loss evaluation at a separating weight. Use the same stored
probabilities and complete panels, without fitting another model.

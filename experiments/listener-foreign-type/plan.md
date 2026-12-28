# Plan: does a wearer take up a foreign coda type it just heard?

Owner: @aklto · Agent: Claude Code (Claude Opus 5.5) · Plan date 2026-12-26 · Branch `listener-foreign-type`

**Exploratory.** Every S19A date is either an S01 development date or an already-scored later date ([which recordings count](../README.md#which-recordings-count)). This study can at most pass the **found** check. It cannot pass **held**.

## Stage and check

Stage 4 **Listener**, check **found** (now 0 of 4), with the listener's *sound* as the outcome.

Passing result (all four required, computed by `score.py` and printed as `FOUND: PASS`):

1. at least 20 informative targets (defined below) from at least 3 dates;
2. observed adoptions M exceed the expectation E under the per-target label null, exact one-sided Poisson-binomial p < 0.05;
3. M − E stays positive when the connected group (wearer IDN or date, see below) with the largest M − E is removed;
4. condition 2 still holds after the echo screen.

Anything else prints `FOUND: NOT PASSED`, with `evidence gap` when condition 1 fails.

**What a pass would show.** The tag wearer's next coda took the type of the *latest* other-voice coda more often than the types of the *other* foreign codas recorded in the same minute. That is a form choice, not a timing correlation. **What it could not show:** that the wearer heard the cue (a recorder hearing it is not the whale hearing it), who made the cue (non-wearer codas pool every other whale), that the cue caused the choice (Stage 5), or that the pattern holds on new encounters (held).

## Question

When a non-wearer coda of a type the wearer has not used in its last five codas (a *foreign* type) comes right before the wearer's next coda, does the wearer adopt that type more often than it adopts the other foreign types that other whales made in the previous minute?

- Acoustic distinction: coda type (`guy_coda_type`) of the cue.
- Prediction time: end of the cue (the target must start after it).
- Caller: any non-wearer voice (`Focal == 0`). Recipient: the tag wearer (`Focal == 1`).
- Behaviour: type of the wearer's next coda. Horizon: the wearer's first coda starting within 10 s after the cue ends.
- Unit: one target (wearer coda). Clusters: connected groups of tags that share a date or a wearer `IDN`, as in [T-1443](../../theories/failed/wearer-heard-type.md).
- Expected direction: more adoptions of the latest cue than the null.

**Strongest rival: the shared moment.** Whales in one minute share a type mix ([T-269](../../theories/current/tempo-following.md): the 30 s tempo of everyone removed the tempo gain; [T-3092](../../theories/failed/count-roles.md); [count-repeat transfer](../../theories/current/count-repeat-transfer.md)). The null below compares the latest cue with the other foreign codas of the same minute, which share that moment, the wearer's history and the group's repertoire. It cannot remove a mix that drifts within seconds: the latest cue is always the closest in time. Sensitivity S2 narrows the decoy window to 20 s for that reason.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment) `dswp-2014-2016-retagged-maor-2025.csv` (Assayag et al. table; SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` as in [inputs.sha256](../inputs.sha256), checked by the script). Columns used: `Tag`, `REC`, `TsTo` (coda start, s, tag clock), `Duration`, `guy_coda_type`, `Focal`, `IDN`, `Date`, `nClicks`, `ICI1..ICI40`. No other table is joined, so no clock offset is involved.

Already examined before this plan: column names, `Focal` counts (0: 2,353, 1: 1,423, missing: 157), rows per tag and date, type frequencies (`1+1+3` 2,181 of 3,933). No cue–target pair was looked at.

**Caller credit.** `Focal` is the annotators' wearer credit. A wearer is close to its tag, so its codas are loud and the credit is usually reliable, but [T-2524](../../theories/current/second-voice.md) and [T-1443](../../theories/failed/wearer-heard-type.md) document double credits on 29 April 2014 (`sw119a/b`) and a second voice in `sw061b` label 2. Sensitivity S3 drops the 29 April 2014 tags. Non-wearer codas are pooled over all other whales.

**Dates.** The date of each tag is read from `Date`, with the Hebrew month names `מרץ` (March) and `מאי` (May) mapped to 03 and 05.

## Rules

Within one `REC` (one annotated excerpt), sort codas by `TsTo`. Coda end = `TsTo + Duration`.

1. **Target t:** a row with `Focal == 1` and a non-missing type.
2. **Cue c:** the coda with the latest start before t's start in the same REC. It must have `Focal == 0`, end at or before t's start, and t's start minus c's end must be ≤ 10 s. If that coda is a wearer coda, has missing `Focal`, or overlaps t, abstain.
3. **History H:** the types of the last 5 wearer codas (`Focal == 1`) starting before t in the same REC. Require at least 2; else abstain.
4. **Foreign cue:** type(c) ∉ H. Non-foreign cues are counted and not scored.
5. **Decoys D:** non-wearer codas (`Focal == 0`) in the same REC that start before c starts and no more than 60 s before t starts, with type ∉ H and type ≠ type(c). D is taken as a set of distinct types.
6. **Candidate set S** = {type(c)} ∪ D. If |S| = 1 the target is uninformative (no comparison) and is reported only as a count.
7. **Adoption** x = 1 if type(t) = type(c).
8. **Informative target:** |S| ≥ 2. (Targets whose type is outside S contribute 0 to both M and E but stay in N.)

**Null (per-target label permutation).** If the latest cue is not special among the foreign types of the minute, each member of S is equally likely to be the one labelled "latest". Then P(x = 1) = 1[type(t) ∈ S] / |S|, independently across targets given the data. E = Σ of these. The null distribution of M is Poisson-binomial; p = P(M_null ≥ M_obs), computed exactly.

**Uncertainty.** Bootstrap of connected groups (2,000 draws, seed 20261226) for (M − E)/N; leave-one-group-out M − E; per-date table.

**Secondary (not part of the pass rule).**

- S1 echo screen: drop targets with the same `nClicks` as the cue and every ICI within 2 ms of the cue's (possible one call entered twice).
- S2 decoy window 20 s instead of 60 s.
- S3 drop the 29 April 2014 tags.
- S4 one tag per date (alphabetically first tag of each date).
- S5 time since the wearer's own last coda: split targets at 10 s.
- Placebo P1 (direction): the first non-wearer coda that starts after t ends, within 10 s, with type ∉ H; same null with its own decoys taken symmetrically (non-wearer codas starting after it within 60 s of t's end, type ∉ H, ≠ its type). This asks whether others take up the wearer's new type; it is descriptive.
- Development dates (2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31) and later dates reported separately.

## What makes the prediction fail

M ≤ E, or p ≥ 0.05, or the result rests on one connected group. With fewer than 20 informative targets the verdict is an evidence gap, not a failure.

## Related work (closest)

Merged: [T-1443](../../theories/failed/wearer-heard-type.md) (S19A wearer types; heard type added to own last type, −0.0286 bits, all cues pooled); [T-252](../../theories/failed/cross-transition.md), [T-1533](../../theories/failed/content-test.md), [T-1280](../../theories/failed/repeat-dose.md), [T-2806 planted answer](../../theories/current/planted-answer.md) (rare copying is missed by pooled tests), the [coda-choice guide](../../theories/current/coda-choice-summary.md), which asks for cases "where the two histories disagree, including uncommon counts". This plan scores only those disagreements and replaces a history model with a within-minute decoy comparison.

Open PRs (from `open-prs.tsv`): #317 (B copies the type just heard, retired, S01 roles), #4 (F05, partner coda vs shared session), #3192 (T-1443 follow-up on the wearer's own earlier sequence), #3155 (T-1280 order of calls), #3280 (ornament echo, S01), #422 (count repeat vs copy). None restricts to foreign types with a same-minute decoy null. Claim `cause-own-click-mask` (same lane file) uses type copying as the outcome of an instrument; this study has no instrument.

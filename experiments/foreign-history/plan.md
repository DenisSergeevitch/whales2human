# Was a foreign form already in the record?

28 December 2026 · @ormeilu with OpenAI Codex (design, code and independent implementation).
Exploratory audit of [T-1443](../../theories/failed/wearer-heard-type.md), following the
[coda-choice guide](../../theories/current/coda-choice-summary.md).

On the **same 14 spent Dominica dates** as [#3481](../../theories/failed/foreign-type.md)
by @aklto, a match after a form absent from B's recent calls could be a return to
B's own earlier form or follow its earlier appearance in another local role C.
An earlier B mark contradicts first recorded use. A form recorded first from C
before A cannot be attributed uniquely to its appearance at A. An advantage for
A over a different candidate first recorded from C with the same prior status
for B would distinguish those predictors.

I have read the published 4/162, including 1/75 versus 2.176 and the four
descriptions, the source schema, dates and role codes. I have not counted older
B or C histories. [#3993](https://github.com/DenisSergeevitch/whales2human/pull/3993)
rotates recent forms, [#3684](https://github.com/DenisSergeevitch/whales2human/pull/3684)
asks about A's previous type. Neither tests precedence of a distinct C on these matches.
I checked open PRs including drafts and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No fresh trio with continuous assignments identified. No reservation or new batch.

## Fixed audit

Use the linked [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV (Assayag,
Gero, Paradise and Diamant, DSWP, 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856).
Keep local, no separate table terms identified. Use only counts in public.
Normalize day-month-year (מרץ = 03, מאי = 05). Dates are 2014 Apr 16/24/29,
2015 Mar 2/19/26/31 and Apr 1/7/10, 2016 Apr 12/24 and May 12/13.
Treat all tags, excerpts and [reannotations](../../SOURCES.md#which-recordings-overlap)
including S01 as shared within date. No fit or split. Show each contributing
date and delete each such date in turn, including the largest. Recurrent IDs
link dates too, so no independent-trial interval.

1. Reconstruct [parent](../listener-foreign-type/plan.md) from every REC sorted by
   TsTo then TsTo + Duration (float seconds, file order ties). For each typed B
   (Focal 1), immediately preceding row A must be typed, Focal 0, end 0 to 10 s
   inclusive before B starts. Take last five earlier typed B rows there, minimum
   two. A's stripped guy_coda_type must be absent. Count exclusions. For the replay
   only, add all distinct other typed Focal 0 forms outside that history starting
   before A starts and at most 60 s before B starts in REC. With at least one such
   alternative, sum 1/set size including A when B's type is in the set, zero otherwise.
   This comparator uses return time and is retrospective.
2. On these same foreign cues freeze history at A's **start**, using only rows
   ending strictly before then. The proposed cue label is available at its annotated
   end. Condition on the immediate recorded return above. No online end detector
   or negative from a missing return. Count earlier B marks of A's form on that tag
   (all REC), then also on strictly earlier dates with same wearer IDN except 0,
   9999 or blank. Split prior counts into 0, 1, 2+ to separate an observed singleton
   from no observation. Report total B history sizes on matches. Zero leaves
   novelty unresolved even with many marks. As a truncation control take B's last
   typed completed row before A on this tag, hide it, and count its form absent
   from the previous five but present further back (require five, one check per cue).
   This tests false novelty without using A's form.
3. For each A form look up the first typed occurrence before A among all complete
   rows on this Tag and Bout ordered as above. C means Focal 0 and Whale different
   from A. Distinguish C first, A first, B first and unseen. Also report C ever
   earlier with that form. Do not follow C across Bout boundaries
   ([#2595](../../theories/current/one-name.md)). A change of local participation
   can mimic uptake. C first is positive evidence of prior circulation, never a
   measure of actual group turnover.
4. Rival on the same return: from the same Tag and Bout prefix take every distinct
   form first credited there to C, outside B's recent set, different from A's and
   with the same 0/1/2+ combined B history bin. Compare exact A hits to mean hits
   across these forms (equal weight per form, sum over returns). Keep only returns
   in A's Bout with the recent B rows all complete before A starts. Abstain with
   no alternative. This breaks the latest-role link while fixing local conversation
   and B history. It cannot equalize timing or frequency. A descriptive lead requires
   more hits even after deleting any contributing date, otherwise unresolved for
   fewer than two dates with a nonzero difference, failed for a nonpositive total
   with at least two such dates. No biological test of absent response. Only four
   published hits on three dates can possibly contribute positive evidence, even
   three independent positive signs give one-sided 1/8. No progress check.
5. Primary audit asks how many of the four have **positive** prior evidence from B
   or C. Zero leaves this explanation unsupported. Report the union, overlap,
   all misses by date, and each match by date and within-date match order (tag,
   time, file order). Recheck prior evidence using only rows inside the inclusive
   [S06-derived attachment intervals](../behaviour-labels/deployments.csv)
   (a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee,
   match swYY_suffix to swSuffix by year), excluding both sides of any
   [S19A pair](../../tools/coda-pairs.md) credited twice to wearers
   (61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b,
   header line 1), and dropping 29 April 2014 and sw061b entirely for disputed
   credits and mixed roles. Require valid A, B and recent history without replacing
   exclusions. No pooling across recorder clocks. As a separate label check on the
   original four require A, B and the prior witness all agree with their own
   decision_tree_coda_type. Do not reselect matches.

[Known faults](../../tools/known-faults.md) forbid inferring independent animals
from these labels. Missing sw133b credits cannot qualify. Same-tag clocks only,
no movement joins or wall times. No direct-path, masking, echo, shared-click,
sample-rate or propagation bounds established. Strict ordering is of annotations
only. Abstain on animal identity, acoustic order at the whale and hearing for all.
Test prefix invariance by dropping every row starting at or after A, including a
synthetic B at cutoff. Independently recount matches and prior witnesses directly
from the CSV. From root run python3 -I experiments/foreign-history/score.py CSV
and python3 -I experiments/foreign-history/check.py CSV.

### Implementation note, 28 December, before running either count

Use IDN from the last recent B mark for the earlier-date lookup. Exclude an
uncompleted recent history from the rival. For the control, report both all
hidden forms absent from the preceding five and the subset known further back.
For both checks, C ever includes C first. Apply the separate classifier check
to witnesses of prior presence (B or C ever), without replacing A's label.

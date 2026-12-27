# T-1443 · How many extra matches survive fixing the click counts?

26 December 2026 · @ormeilu with OpenAI Codex · exploratory audit for the
[coda choice guide](../../theories/current/coda-choice-summary.md).

Closest is [#2709](../../theories/failed/wearer-heard-type.md#corrected-input-and-a-limit-on-copying):
on exactly its 145 reused Dominica returns, excess matches that persist when
both click counts stay put distinguish type agreement within a length from
agreement obtainable just by pairing lengths. I have seen the published 79
versus 74.70, the 114 own repeats, [#3001](../recheck-wearer-repertoire/README.md)
and [#3192](https://github.com/DenisSergeevitch/whales2human/pull/3192)
on earlier history. [#3378](https://github.com/DenisSergeevitch/whales2human/pull/3378)
tests availability of count cues in another selection. Here I check what
the corrected match statistic measures. A pooled label like “other” need
not even describe a common rhythm.

## What could this study detect?

The prediction is that **at least half** the published excess survives
fixing both lengths. This asks which component supplies the majority of
the finite-table excess, about 2.15 matches out of 4.30. Compute it exactly,
including after deleting each connected group. Fail below half overall,
call it fragile if it falls below half on deletion, undefined for a
nonpositive parent excess. Report zero variation in the conditional
comparison as no contrast. This is a decomposition, with no sampling
or detection step needed to measure this threshold. For biological
inference even eight independent fair signs would require seven positives
(one-sided tail 9/256 at seven, 37/256 at six), or all seven after losing
one group (8/128 at six). The actual informative groups may be fewer.
Coverage loss, dependence and the probability of adopting a type are
unknown. Do not infer an absent response, revise a copy-rate bound,
spend a reserve or claim a progress check.

## Reconstruct the comparison

Use only the [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV of
Assayag, Gero, Paradise and Diamant (2026), Dominica Sperm Whale Project
recordings at revision aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93
(SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856)
and [deployment bounds](../behaviour-labels/deployments.csv)
(a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee).
No separate dataset licence identified. Link only. All views on
[dm106 through dm134](../../tools/encounters.csv) stay in one audit:
2014 Apr 16/24/29, 2015 Mar 2/19/26/31 and Apr 1/7/10, 2016 Apr 12/24
and May 12/13. No fitting or test split. Count S01/S06 and reannotations
of these dates as the same events. No partial dates, fresh sample or
reservation in use after checking the ledger, drafts and
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

Copy [the parent selection](../heard-type-audit/audit.py) and
[parser](../wearer_heard_type.py). Exclude sw133b and sw114a and keep
Focal exactly 1.0 (B) or 0.0 (pooled A). Map Hebrew March/May to 03/05.
Unite all tags connected by normalized date or B IDN other than empty,
0 or 9999, before selecting. Sort per tag by TsTo in seconds (source
order for ties), end = TsTo + Duration, no offset. Use adjacent B marks
P and X with start X minus end P in [1,20] seconds. Take the last by onset
A mark H starting strictly after end P and ending at least 0.5 s before X.
Skip if none or if any A starts before X and ends after that cutoff.
All three need nonempty guy_coda_type. Keep 1+1+3, 5R1, 5R2, 4R2, 10i,
collapse the rest to other. Require P start and X end inside the
attachment limits for X year and tag. Reject P or X with a same-day
other-tag B twin, or H with a same-tag B twin starting within 2 s
inclusive. Twins agree on nClicks and every ICI through min(nClicks−1,40)
within 0.002 s inclusive. Use Python floats as in the parent.

At the next marked B onset, guess H's type versus repeating P. Use only
preceding annotated forms for guesses. Treat segmentation and roles as
given, with X length, type, attachment and twin checks used retrospectively
only. Check guesses with X and all later starts removed. No online end
detector, sound path, relative clock bound or evidence B heard A. No
inference from missing marks.

## Exact comparison and attempts to break it

- M = number of X types equal to H. Uniformly permute H labels within
  (tag,P type) for E0, then additionally hold H nClicks for E1, then
  additionally X nClicks for E2. X never moves. Each box contributes
  sum over labels of H frequency times X frequency divided by box size
  (frequencies in counts). Partition M−E0 into E1−E0, E2−E1 and M−E2.
  Primary residual is M−E2. These are ordered accounting differences,
  not causal effects. Report exact attainable match range under E2,
  by date and connected group, and delete each group.
- Challenge shared context by also fixing H's nonempty Bout within E2,
  retaining only same-date, same-Bout triples. To remove the catch-all
  and allow direct competition with B's own five, separately restrict
  to P,H,X with five clicks and labels in {1+1+3,5R1,5R2}. Compare
  agreement and disagreements (H wins, P wins, neither) and repeat E2
  and the Bout check there. Report retained counts by H type. Singleton
  boxes stay fixed. For any box of size n the attainable minimum is
  max(0, max over labels of H count + X count − n), maximum the sum of
  minima per label. Neither test assumes exchangeability across bouts
  as a biological fact.
- Run `python3 -I experiments/type-at-length/audit.py "$D/retag.csv"`.
  Verify the 155 → 145 selection and 79 matches, show all misses by
  source row locally, check E0 and E2 independently from the CSV using
  a second selection and enumerating individual donor-recipient pairs.
  Stop on disagreement and document any correction.

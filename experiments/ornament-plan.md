# Plan · Does an ornament predict the other whale's change of chorusing?

Owner @vdor. Agent: Claude Opus 5.5 (Claude Code). Written and committed
before any of the scores below were computed. Status: **plan, not a result**.

## The claim under test

[Sharma et al. 2024](../SOURCES.md#s01-dominica-dialogues) report that an
**ornament** (an extra final click on an otherwise standard coda) from one
whale is "disproportionately succeeded by a change in chorusing behavior from
the following whale". Their notebook `code/5-ornament.ipynb` at revision
`7228c8e` scores 93/150 ornamented codas against 1524/2985 other codas, Fisher
OR 1.56, p = 0.009. This is one of the few published cross-whale claims in the
project's sources and has not been tested here (no PR mentions ornaments as
of 2026-12-20).

- **Acoustic distinction:** the authors' ornament label (`data/ornaments.p`,
  151 of 3,840 codas), used as published. We do not relabel.
- **Caller and recipient:** caller = local role of the ornamented coda in a
  recording; recipient = any other coda in the same block. Roles are local to
  a deployment.
- **Behaviour and horizon:** the authors' "chorusing state". A block is a run
  of rows on one recording with < 12 s between consecutive starts. Codas are
  paired greedily when the next row starts < 2 s later (state 1), otherwise 0.
  A change is a different state among the coda's own and next four positions,
  or the coda being the last in its block.
- **Unit of comparison:** the coda, as in the paper. Uncertainty is judged by
  recording book and date, never by coda count alone.

## Rival explanations, and what each predicts

1. **Position (strongest rival).** The same notebook shows ornaments are
   over-represented at the start and end of call sequences. The outcome
   credits every block-final coda as a "change", and block ends are where
   pair states run out. If position explains it, the excess disappears when
   the end credit is removed and ornamented codas are compared with others at
   the same distance from the block end.
2. **Repeated views and one date.** S01 has several tags per date that can
   record the same codas; 68 of 151 ornaments come from 2015-03-02 on one tag.
   If this drives the excess, it fails one view per date or that date's
   removal.
3. **No second whale.** A state flip can be made by the ornamenting whale
   itself. The claim needs the flip to come from another role.

A signal reading predicts the excess survives all three.

## Already seen (exploratory exposure)

Phase 1 (`--phase1`) reproduced the notebook counts exactly, 93/57 and
1524/1461, and listed ornament counts per date, tag and role. We have seen
the pooled published result and nothing else: no decomposition, no
stratified score, no per-date outcome. All 13 dates enter because the
published test used all 13; no setting is chosen on any date, so the spent
later dates are scored once, as a reproduction of a published claim, not as
an unseen test.

## Primary score (frozen)

- Outcome `flip`: the authors' change **without the end-of-block credit**.
- Groups: the authors' ornamented codas versus their controls (codas with no
  ornament within four positions).
- Mantel–Haenszel odds ratio of `flip`, stratified by recording book × codas
  remaining to the block end (0, 1, 2, 3, 4, 5+).
- Uncertainty: 2,000 permutations of ornament labels among eligible codas
  within the same strata, seed 20261220. One-sided p = share of draws with
  MH OR ≥ observed.

**Decision rule.**
- *Survives position:* MH OR ≥ 1.30 **and** p < 0.05 **and** MH OR > 1 with
  2015-03-02 removed.
- *Fails:* MH OR < 1.15 **or** p ≥ 0.10.
- Otherwise *inconclusive*.

## Secondary checks (reported whatever they show)

- S1. How many of the 93 "changes" come only from the end credit.
- S2. Unstratified OR with `flip` (end credit removed, no position control).
- S3. Primary score on one view per date (the tag with most codas).
- S4. Other-whale flip: the different state is on a coda by another role.
  Same MH strata and permutation.
- S5. Per-date ornamented and matched expected flips; leave-one-date-out MH OR.
- S6. Counterexamples: list five ornamented codas with no flip and their rows.

## What this cannot settle

The dialogue table is a partial annotation; an unmarked coda is not silence.
"Chorusing" is defined by start times in one recording, not by what either
whale heard. A failed claim here retires this operational version only.

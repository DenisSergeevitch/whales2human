# Plan · Does pulse spacing beat turn order when two tags give the caller's place?

Owner @aklto · agent Claude Code (Opus 5.5) · 2026-12-25 · lane hear-voice · written and committed before any score.

## The check this could pass

**Stage 1 HEAR, check "settled"** (level 3 of 4 now). The [T-2686 coda test](../../discoveries/who-clicks.md#codas-off-hawaii) showed that pulse spacing names the caller of a coda (direction as reference), but **the guess "the whale whose last readable call came later calls again" was as good (41 of 46 each)**, so turn order, the strongest rival for codas, was not ruled out. This study passes "settled" only if every condition P1 to P5 below holds on recordings with a caller-place reference that uses neither labels nor pulse spacing. Otherwise the bar stays.

## Question

When one coda is logged on two tags of the same day, the difference of its arrival times at the two tags (after removing the clock offset) depends only on where the caller was relative to the two tags. Calls with the same delay came from the same place; calls whose delays differ by many milliseconds came from different places, so from different whales (a whale cannot be in two places within seconds). That is the reference, like the direction of T-2686. It uses click start times only, no `Focal` label, no `Whale` number and no IPI.

**Is a coda's pulse spacing nearer to that of the last earlier call from its own place than to that of the last earlier call from another place? And is it right more often than the last-readable-caller guess, in particular when the other place called last?**

- Acoustic distinction: median pulse interval (IPI) of a coda.
- Caller: the whale at the coda's place (unknown identity; may be a wearer or a third whale).
- Unit: a target coda (a matched two-tag call) with one "own-place" and one "other-place" earlier call. Also reported: tag pairs (dates), connected groups (below), 5-minute blocks.
- Expected direction: spacing right in most cases, also where the other place called last.
- Strongest competing explanation: turn order (the most recent caller calls again). Second: position itself shapes the measured IPI (same angle, same distortion). Two views must agree on the IPI (rule 5), which argues against that, but it is named as a limit.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant (2026), field recordings by the Dominica Sperm Whale Project. File `retag.csv` = `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, checked against [inputs.sha256](../inputs.sha256) on 2026-12-25 (match). Columns used: `Tag`, `Date`, `TsTo`, `nClicks`, `ICI1..ICI40`, `IPI1..IPI40`, `REC` (only to report). Not used: `Focal`, `Whale`, `IDN`, `Name`, `Unit`, coda types, pair fields.

**Data already examined.** The header and first rows of this table; the first four rows of an earlier agent's two-tag match file (`hear-who/matches.csv`, not used here), which showed three consecutive calls on sw078a/c with the same implied offset within 0.8 ms and a fourth 47 ms away. I have not compared IPIs with delays on any date. Public results on these rows that bear on the outcome: T-2686's post hoc [dominica.txt](../who-clicks/dominica.txt) (spacing agrees with the `Focal` labels 429 of 470 on 12 dates, last readable caller 249) and [T-2633](../../theories/current/opening-pulse-pair.md) (spacing agrees with labels 187 of 219). Both use labels as reference, not place; they make a high spacing score likely, and they are why the decisive comparison here is against turn order. S19A dates are reused material (see [which recordings count](../README.md#which-recordings-count)); this is a **new reference on reused recordings**, not new observations. The S19A rows were not used in T-2686's planned tests (S09 Norway, S08 Hawaii).

## Closest open PRs (searched for pulse spacing, IPI, voice, two tags, arrival order, turn order, caller)

- [#2934](https://github.com/DenisSergeevitch/whales2human/pull/2934) (T-2934, @eugeneasib): on T-2686's Hawaii array, spacing repeats within 0.1 ms for 50 near-direction references against one far one when both earlier calls are equally fresh. Same rival (turn order, by age matching), other data and reference (towed-array angle). Here: Dominica tags, place from two tags, a direct score against the last caller.
- [#2933](https://github.com/DenisSergeevitch/whales2human/pull/2933) (T-2933): Norway, how often spacing matches when the right source is removed. Other data, other question.
- [#2939](https://github.com/DenisSergeevitch/whales2human/pull/2939) (T-2939): photo labels against a historical pulse gallery, five returns. Other reference (photographs), other timescale.
- [#3029](https://github.com/DenisSergeevitch/whales2human/pull/3029), [#3061](https://github.com/DenisSergeevitch/whales2human/pull/3061): arrival matching across array channels; no turn-order test.
- [#3060](https://github.com/DenisSergeevitch/whales2human/pull/3060) (T-2307 recheck): interior click order on two tags; uses the same two-tag idea for overlap, not spacing.
- [#3005](https://github.com/DenisSergeevitch/whales2human/pull/3005), [#1182](https://github.com/DenisSergeevitch/whales2human/pull/1182): two-tag timing and caller marks; no spacing test.
- Unpublished studies of this contributor (claims file, 2026-12-23) `hear-who-cross-view` and `hear-who-clock-residual` used two-tag delays to check `Focal` credits. This study does not use labels and asks a different question (spacing against turn order); it reuses none of their code or tables.

## Method (every rule)

1. **Tag pairs.** All pairs of tags with the same `Date`. Row time = `TsTo` (s, tag clock). A coda's click times are `TsTo` plus cumulative positive `ICI`s; its end = last click.
2. **Candidate links.** For tags A, B (alphabetical) on one date, a row a on A and b on B are candidates if `nClicks` are equal and ≥ 3 and every one of the first `nClicks−1` ICIs agrees within 2 ms (the [#pulse-views match tolerance](../../discoveries/pulse-views.md#how-we-tried-to-break-the-match)).
3. **Clock offset.** O = the mode of (t_a − t_b) over all candidates of the pair, in 0.5 s bins (bin with most candidates; ties: the earlier bin). Candidates with |t_a − t_b − O| > 1.0 s are dropped. A link is a candidate that is the only remaining candidate of both rows (unique in both directions). Pairs with fewer than 10 links are dropped.
4. **Delay.** δ = (t_a − t_b) − m, where m is the median of (t_a − t_b) over links of the same pair within ±600 s of this link (the clock-drift term; it cancels in every comparison, which only uses δ differences between calls ≤ 60 s apart). Units ms.
5. **Readable spacing.** For each view, the median of the nonzero `IPI` fields of the row (ms). A link is readable if both views have one and they agree within 0.15 ms; its spacing p = the mean of the two. This also excludes the half-interval misreadings of [#748](../../theories/current/audio-ipi.md).
6. **Dates with three tags.** If a date has more than one tag pair, use only the pair with the most links (fixed rule, so no call enters twice).
7. **Places.** For a target link c and an earlier link e (start t_e < t_c on tag A's clock): same place if |δ_e − δ_c| ≤ 2.0 ms; other place if |δ_e − δ_c| ≥ 6.0 ms; in between: neither. (2 ms is 3 m of path difference; 6 ms is 9 m. Fixed from physics, not tuned.)
8. **Earlier calls.** Own: the most recent readable earlier link at the same place starting at most 30 s before t_c. Other: the most recent readable earlier link at another place starting at most 60 s before t_c. (Windows half of T-2686's 60/120 s, because whales and tags move.)
9. **Abstain** if the target is not readable, either earlier call is missing, or |p_own − p_other| < 0.10 ms ("too alike", as in T-2686).
10. **Scores.** Spacing right if |p_c − p_own| < |p_c − p_other| (a tie is wrong). Rival R1, last readable caller: right if t_own > t_other. Reported only: R2, last caller readable or not (the most recent earlier link of any readability within 60 s that is same or other place; right if same); pace (coda duration nearer to own than other; reported only).
11. **Uncertainty.** Two targets can share calls (one earlier call serves several targets, a target can be a later reference). Cases are joined into connected groups (union of target, own and other link ids); the bootstrap resamples whole groups, 10,000 draws, seed 2026, percentile 95% limits. Also reported: by date, and with 5-minute blocks.
12. **Chance.** Spacing with p_c replaced by the spacing of a random readable link of another date: expected 50%.

## Pass and fail (for "settled")

All must hold:

- **P1** ≥ 30 scored cases on ≥ 3 tag pairs (dates).
- **P2** Spacing right ≥ 75%, lower 95% group-bootstrap limit > 60%.
- **P3** Spacing − R1 (paired difference of right counts / n): lower 95% group-bootstrap limit > 0.
- **P4** In cases where the other place's call came later (R1 wrong): n ≥ 10 and spacing right ≥ 70%, one-sided exact binomial p ≤ .05 against 50%.
- **P5** Without the date with most cases, the spacing − R1 point difference stays > 0.

Fails "settled" if any of P2 to P5 fails with P1 met. **Undecided** if P1 fails (too few cases). A pass would rule out turn order as the explanation of the coda spacing match on this material; it would not rule out position-shaped IPI, nor show identity over hours or days.

## Notes settled while coding, before any score (2026-12-25)

1. **Dates.** Some `Date` cells use Hebrew month names (`31-מרץ-2015`, `12-מאי-2016`, `19-מרץ-2015`, `02-מרץ-2015`, `26-מרץ-2015`). They are mapped to month numbers (מרץ 03, אפריל 04, מאי 05) so that tags of one day pair up. Without this, 31 March 2015 (sw090a/b) did not form a pair.
2. **Offset bin.** O is the centre of the modal 0.5 s bin.
3. **Pairs found.** Three pairs reach 10 links: sw091a–b (60 links), sw119a–b (75), sw090a–b (176). sw078a–c and sw133a–b have 9 links each and drop out by rule 3.
4. **Delay spread, seen before any spacing was compared.** Over all links of the three pairs the delay δ lies mostly within ±1 ms (10th to 90th percentile about −1.8 to +2.0 ms; extremes −14 and +3 ms). With the planned place limits (same ≤ 2 ms, other ≥ 6 ms) very few targets can have an other-place call. **Revision R1, fixed now and before any score:** same place |Δδ| ≤ 0.5 ms, other place |Δδ| ≥ 1.5 ms (0.5 ms is about the spread of delays I saw on three consecutive codas in the example above; 1.5 ms is three times that). Every other rule and every pass condition stay. The planned limits (2 / 6 ms) are scored and reported first as the planned result; **the verdict is taken from the planned limits if they give P1 (≥ 30 cases on ≥ 3 pairs), otherwise from R1**, and R1 is then labelled as a revision made after seeing the delay spread. A rival worth stating: with limits this small, timing noise in the annotated click times can put a call of the same whale in the "other" class or of another whale in the "same" class; both errors push the spacing score towards 50%, not up.

## Order of work

1. Commit this plan. 2. Write `score.py` (all rules above), run once. 3. A second program written separately from this text (`recount.py`) recomputes links, places, cases and P1 to P5. 4. Post hoc checks, labelled as such: thresholds 1/4, 3/10 ms; windows 15/30, 60/120 s; IPI agreement 0.10/0.25 ms; agreement of place with the `Focal` labels (report only).

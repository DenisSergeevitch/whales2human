# Plan: at the surface, does a coda type go with being active or quiet, in the same way in different social units?

25 December 2026 · owner to be assigned (the contributor of this branch) · plan, program and page by Claude Code (Claude Opus 5.5). Written and committed before any coda type was set beside any activity value. **Exploratory with respect to the recordings** (all S19A tags have served earlier questions), but the rule below is chosen on one social unit and scored once on the others.

## Stage and check

Stage 6, **Meaning** (0 of 4). This study could pass **found** and then **held**:

- **found** if, on the development unit, one coda type goes with the wearer's activity beyond a circular-shift null (gate below, p < .05);
- **held** if that frozen type and direction then hold on the other social units by the test rule below.

It cannot pass **transferred**: all units are of clan EC1 off Dominica and on the same tags as T-1947. Nor **settled**: the rivals below are measured, not ruled out.

## Why this question

[F04](../../theories/failed/dive-state.md), [T-1947](../../theories/current/way-down.md) and [T-2742](../../theories/current/setting-dive.md) tie coda types to the phase of a dive, chiefly the way down (`5R1`, fast start) against the surface. That axis is spent on these tags. The surface itself has not been split. Sperm whales spend long surface stays socialising or resting; nobody here has asked whether the *type* a whale uses there goes with what its body is doing. If it does, and the same type goes with the same state in other units, that is the least a meaning needs: a call that tells a listener the caller's situation, the same way in different groups.

## Why this design and not another (feasibility looked at, no types)

The first design of this branch compared own codas in the first 5 min after a foraging dive ("arriving") with the last 5 min before the next ("leaving"). Counted without types (`windows.py --counts`): 30 arriving and 23 leaving own codas, on 3 tags. Untestable. A second count compared short breathing breaks (< 15 min between foraging dives) with long stays (≥ 30 min): 44 own codas in short breaks on 6 tags against 496 in long stays (`--stay-counts`), all callers 95 against 1,214. Short breaks are barely annotated, so that contrast is untestable too. Long stays hold most annotated surface codas, so the contrast is made **inside** them. These counts are all that was seen: tags, units, numbers of codas per window class. No type, no activity value.

## Data

- Codas: [S19A](../../SOURCES.md#s19a-retagged-deployment), `retag.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (as in `experiments/inputs.sha256`). Columns `Tag`, `TsTo` (s from tag on), `Focal`, `guy_coda_type`, `Unit`, `Name`, `Date`, `nClicks`, `ICI1`–`ICI12`.
- Depth and acceleration: [S06](../../SOURCES.md#s06-depth-and-posture), `sw*prh*.mat`, checksums as in the S06 `expected.sha256` (all OK on 2026-12-25), read through [tools/s06.py](../../tools/s06.md) with **repairs `faults,end`**. Only depth `p` and the accelerometer `A` are used. The compass repair is not needed: the activity measure is the length of a vector, which does not change when one axis has the wrong sign ([compass-repair](../../discoveries/compass-repair.md)). Heading, pitch and roll are not used, so [drifting-posture](../../discoveries/drifting-posture.md) does not apply. The 11 s skip of `091a`/`078c` is below the 60 s scale used here and is left as is.

## Units, groups and splits

Social units are the `Unit` column of S19A, all clan EC1 in the 2005–2012 catalogue (S01).

| Role | Unit | Tags (date) |
| --- | --- | --- |
| **Development** | A | 061b ATWOOD (2 Mar 2015), 106a FRUIT and 106b SOURSOP (16 Apr 2014), 115b LADYO (24 Apr 2016). From the counts, only 061b has own codas in a long stay. |
| **Test** | F, J, S, U, N, and ZZZ (unknown whale) | All other tags. Long-stay own codas exist on 078c TWEAK and 090a PINCHY (F), 100b SOPH and 133a JOCASTA (J), 119a SALLY and 119b TBB (S), 078a and 085a FORK (U). |

Development dates (2 Mar 2015, 16 Apr 2014, 24 Apr 2016) share no date with a test tag. Test dates 19 Mar, 31 Mar and 29 Apr carry two test tags each; these are kept as separate tags but reported date by date.

## Rules (every constant)

1. **Own codas.** `Focal` = `1.0`. A coda credited by two tags of one day to their own wearer under one consistent offset is left out on both: same click count, every one of `ICI1`–`ICI12` within 3 ms, offset within 3 s of the commonest offset, at least 3 such matches (copied from [experiments/way-down/score.py](../way-down/score.py), T-1947). Codas after the repaired end of a record are dropped.
2. **Depth.** `p`, centred running mean over 5 s (round(5·fs) samples).
3. **Foraging dive.** A maximal run of smoothed depth > 10 m whose maximum is ≥ 300 m and which does not touch either end of the record.
4. **Surface stay.** The time between the end of one foraging dive and the start of the next, or between an end of the record and the nearest foraging dive, or the whole record if there is none. A **long stay** lasts ≥ 30 min (open stays count by the length observed).
5. **Activity.** On the tag's own samples, d(t) = Euclidean length of A(t) minus the centred 2 s running mean of A (VeDBA). a(t) = mean of d over the 60 s **before** t, [t − 60 s, t).
6. **Eligible times.** Seconds t (1 s grid from the stay start) inside a long stay with smoothed depth ≤ 20 m and with the whole 60 s look-back inside the same stay.
7. **States.** For each tag, the tercile cut points q1 < q2 of a over all its eligible times (not only coda times). **Quiet**: a ≤ q1. **Active**: a ≥ q2. The middle third is left out.
8. **Coda state.** A coda takes the state of the eligible second at floor(TsTo); codas at non-eligible seconds are left out.
9. **Type.** `guy_coda_type` as given by the table.
10. **Choosing the rule (development, Unit A only).** Among types with ≥ 10 own Unit A codas in active ∪ quiet, compute log OR = log[(aT+.5)(qN+.5) / ((aN+.5)(qT+.5))], where aT, qT are codas of the type in active and quiet, aN, qN all other codas. The type with the largest |log OR| is **T\***, its sign is the **direction**.
11. **Gate (found).** Null: in each long stay, shift the state series circularly by an integer number of seconds drawn uniformly from [300, L − 300], L the stay length in whole seconds; a coda then takes the state at ((t − start + shift) mod L); a coda landing on a non-eligible second is left out for that draw. Redo rule 10 in each draw and keep the largest |log OR|. 2,000 draws, `numpy.random.default_rng(0)`. p = (1 + draws ≥ observed) / 2,001. **Gate passes if p < .05.**
12. **Test statistic (held).** On test tags, the Mantel–Haenszel log odds ratio of T\* (active against quiet), strata = tags; strata with an empty margin contribute nothing. Sign multiplied by the direction. One-sided p from the same circular shift on all test stays, 2,000 draws, `default_rng(1)`.
13. **Units.** For each test unit, pooled log OR with .5 added (rule 10 formula). A unit **qualifies** if it has ≥ 5 active and ≥ 5 quiet own codas and ≥ 3 codas of T\* among them.
14. **Verdict.**
    - **Held**: gate passed, and the test MH log OR has the development sign with one-sided p < .05, and ≥ 3 units qualify, and at least two thirds of qualifying units show the development sign.
    - **Failed**: gate passed, ≥ 3 units qualify, and the held conditions are not all met.
    - **Not testable**: fewer than 3 units qualify. If the gate fails, no rule is carried: the result is "not found", and the test numbers of the top type are printed for the record only.

**Dated note, 25 Dec 2026, while coding and before scoring.** (a) The `Date` column spells some dates with Hebrew month names (`19-מרץ-2015`), so one day can carry two strings. For "leave one date out" the date key is the tag's day number (`078` for 078a/b/c); no two years share a day number among these tags. (b) If the Mantel–Haenszel sums are zero in either direction (rule 12), the statistic is undefined; such a shift draw is dropped from the null and counted in the printout. (c) Rule 11 and 12 shift only the stays that hold codas of the development or the test units respectively; other stays are left unshifted (they hold no scored coda).

## Expected direction

Not predicted for a named type; the rule picks it on Unit A. Our guess, written now: `1+1+3` (the identity coda of EC1) will be commoner when quiet, and long or fast types (`10i`, `5R1`-like) when active. A guess has no vote.

## Strongest rival and what else is reported whatever comes out

- **Depth (strongest rival).** Quiet whales may hang 5–20 m down, active ones roll at the top; annotation is often missing above 1 m ([T-1487](../../theories/current/deaf-surface.md)) and caller labels err near the surface ([T-748](../../theories/current/caller-audio.md)). So a type–state tie may be a type–depth or annotation tie. Reported: median depth per state; the test MH log OR stratified by tag × depth band (0–2, 2–5, 5–20 m).
- **Group repertoire.** Units differ in types. States are cut within each tag and the MH strata are tags, so a unit's repertoire cannot make the tie by itself.
- **Which whales wore tags.** FORK wears three tags. Reported: leave one whale out, leave one date out, each tag alone.
- **Calling bouts.** Codas come in runs, so the null shifts whole state series rather than single codas.
- **Time in the stay.** Median time since the stay began per state.
- **Others' codas.** The same test on codas of all callers, secondary, no vote (the state is the wearer's).
- **Cut sensitivity.** Halves at the tag median instead of terciles, no vote.

## Closest work

- [T-1947](../../theories/current/way-down.md) (#1947) and [T-2742](../../theories/current/setting-dive.md) (#2742): type with dive phase on the same tags. This study uses only the surface and an activity state they did not use.
- [F04](../../theories/failed/dive-state.md): dive state, pooled types; surface was one class there.
- [T-1895](../../theories/current/exchange-state.md) (#1895): while level, coda tempo went only weakly with turning; type with activity not tested.
- Open PRs, searched in `open-prs.tsv` for type, surface, social, rest, activity, VeDBA/ODBA, posture, 1+1+3, situation, meaning: **#3049** (5R1 timing on other Caribbean islands, no depth or behaviour), **#2009** (1+1+3 rate above and below the surface), **#3024** (coda gap before upright rest), **#2907** (end of rests forecast from the whale's own record), **#1817** (jolts late in rests), **#2997** (listener posture after 1+1+3). None relates coda type to the caller's activity at the surface, nor compares units. The sample (S19A + S06) is shared with all of them except #3049.
- No line of the shared claims file names this question.

## Encounters shared

Every tag is reused. The distinguishing observation: whether a type chosen on ATWOOD's long stay sorts active from quiet on other units' long stays, beyond shifted states.

## Power

Not computed before the score. With ~120 development and ~380 test own codas split into thirds, only a strong tie (odds ratio ≥ 2 on a common type) is likely to be seen. A failure on few qualifying units would say little.

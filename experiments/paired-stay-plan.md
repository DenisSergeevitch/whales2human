# Plan: does an identified caller's fast opening predict that the *other tagged whale* stays down?

Frozen before any recipient outcome or any later-date caller outcome is computed. Status: **exploratory**. Every recording below has been used before for other questions (see "Data already examined").

## Question

[W02](../discoveries/dive.md) found that when a tagged whale makes a fast opening (first to fifth click under 0.5 s) while deeper than 10 m, **that same whale** usually stays below 10 m for at least 20 minutes. W02 only tests the caller, and the caller's earlier descent speed predicts equally well. The project's goal concerns **another** whale. Here we ask:

> On days with two simultaneously tagged whales, when the wearer of tag A makes the first eligible opening of a dive excursion, does a fast opening predict that **the wearer of tag B** stays below 10 m for at least 20 minutes, beyond B's own earlier descent?

A second, smaller question serves as a positive control for the method. Does W02's frozen caller rule hold on the **later tags** (2015-04-01 and 2015-04-10) that its 45 events never used?

## Units, roles and sources

- **Caller.** The wearer of tag A. The wearer is the S01 row with `Whale == 1` on A's REC. A tag carries the voice of its wearer most directly. The role label can still be wrong (#21, #66). Rows that also appear as role 1 on another same-day tag are blocked (see below).
- **Recipient.** The wearer of tag B on the same date. Its depth comes from B's own S06 pressure record. The recipient was in the same group as the caller. That does not show that it heard or attended to the call.
- **Unit of a case.** One caller excursion × one recipient tag. A date with three tags (078a/b/c) gives each caller event up to two recipient cases. Every case is reported. The per-date breakdown is the unit for uncertainty.
- **Dates** come from the S01 `DominicaCodas.csv` `Date` column. They are joined through `codaNUM2018` in the S19A retagged table (Tag → codaNUM2018 → Date). We require a single date per tag. The year in the S06 file name is taken from that date.
- **Pairs used.** All dates with at least two tags whose S06 10 Hz files are available locally and whose wearer timing in S01 can be placed on the sensor clock. Expected: 106a/106b, 119a/119b, 078a/078b/078c, 090a/090b, 091a/091b, 100a/100b. **133a/133b are excluded before scoring.** #295 reports a +7,446.3 s shift for sw133a, and 133b's file samples at 12.5 Hz. Their candidate rows are counted as excluded, with this reason. Tags with only one sensor file on a date (061b, 085a, 114b, 097a, 103a, 115b, 134a) cannot provide a recipient and are not candidates.

## Clock alignment between A and B

Each tag records S01 times (`TsTo`) on its own clock. These times are aligned with that tag's S06 samples (index `floor(10 t)`), as in W02. To place A's call on B's clock:

1. Take every S01 row with at least five clicks on A and on B, whatever the role. A link is a pair with equal click counts whose first four gaps all differ by less than 2 ms.
2. Bin the start differences `t_B − t_A` to the nearest second. The offset bin is the unique modal bin with at least 5 links. If no such bin exists, the pair is unaligned and its cases are excluded with the reason "no clock anchor".
3. The offset is the median of the exact differences in the modal bin. With a 20-minute horizon, a residual error of about 1 s does not matter. The script prints link counts, the offset and the counts in neighbouring bins.

## Depth and movement (per tag, identical to W02 except for index rounding)

- Raw pressure `p` at 10 Hz, with the first sample replaced by the second. Depth is the **trailing** median of the five samples ending at index i. It is undefined for i < 4. No sample after i enters depth[i].
- Indexes are `k(t) = floor(10 t)`. **Never round.** W02's `dive.py` used `round()` for the speed indexes. We use floor and report how many events this changes relative to rounding.
- **Descending** (the movement rule): `(depth[k(t1 − 1)] − depth[k(t1 − 6)]) / 5 ≥ 0.9 m/s`, where t1 is the first click time on that tag's clock.
- **Away** (the outcome): from index `k(t5)` onward, where t5 is the fifth click, there is no run of 50 consecutive samples at ≤10 m that starts within the next 12,000 samples (20 min). This needs 12,050 samples of coverage.
- **Coverage end.** For the dev tags, use W02's release flags minus 30 s (106a 30655, 106b 32175, 119a 33470, 119b 31620, 078a 35600, 090b 32485). For any tag, the record also ends at the start of a final uninterrupted stretch at ≤10 m that runs to the end of the file, because a floating tag cannot be told apart from a whale at the surface. Cases whose 20 min + 5 s window crosses the coverage end are excluded with the reason "coverage".

## Selecting caller events (W02 rule, frozen)

On caller tag A, take S01 role-1 rows with ≥5 clicks. A row is **eligible** if:

- all its gaps are positive;
- no click is within 2 ms of a click of another S01 row on the same tag ("conflicting click");
- depth at `k(t5)` is >10 m, finite and inside the coverage span;
- 20 min + 5 s of coverage follows.

**Excursions** on A are maximal intervals between runs of 50 consecutive samples at ≤10 m. The caller event is the **first eligible** row in each excursion, ordered by start time. Later eligible rows in the same excursion are excluded with the reason "not first in excursion". The fast flag uses the first four gaps only. These clicks have all arrived by t5, the prediction time.

## Recipient cases

For each caller event and each other aligned tag B on that date:

- Map t1 and t5 to B's clock with the offset.
- Require depth on B at `k(t5_B)` to be >10 m and finite, with coverage. Otherwise exclude with the reason "recipient shallow at t5" or "recipient coverage". When the recipient is at ≤10 m, the outcome is decided by the definition. Such cases are counted but never scored.
- Recipient features: B's own descending flag (its own clock, samples ≤ `k(t1_B − 1)`).
- Shared situation, reported only: the caller's descending flag.
- Outcome: B away ≥20 min from `k(t5_B)`.

## Cross-view duplicates (maintainer rule)

Before selecting events, flag every role-1 row that matches a role-1 row on another tag of the same date. A match needs equal click count and every gap within 2 ms. Flag both sides. **Block** a case if any flagged row lies on A or B between the start of the caller's excursion and t5 (mapped to each tag's clock). This covers the cue row and the history used to select it. Report how many caller events and recipient cases this removes.

## Scores and decision rule

For the recipient cases (primary), pooled over all pair dates:

1. **Sound rule**: predict away iff fast. **Movement rule**: predict away iff B was descending. Report the correct counts and the discordant cases (sound right / movement right).
2. **Within-tag exchange null** (as in W02): permute the fast labels among cases with the same recipient tag. Use the exact hypergeometric convolution to give the expected correct count and the one-sided p of reaching the observed count.
3. **Beyond prior behaviour (primary test)**: the same exact exchange, but with permutation only within strata of recipient tag × B-descending. This asks whether the sound adds information once the recipient's own descent is fixed.
4. Per-date table: cases, fast, away, sound-correct and movement-correct.
5. **Dominant date**: drop the date with the most cases and recompute 1–3. No parameters are fitted, so dropping a date from the "training" is the same as recomputing on the rest. Nothing is tuned.
6. **Independent-caller sensitivity**: keep one recipient case per caller event (the B tag first in alphabetical order) so that 078's two recipients do not double-count a call.

**Support** for a recipient effect requires all of these:

- (a) at least 10 scored recipient cases on at least 2 dates;
- (b) a stratified (3) one-sided p ≤ 0.05;
- (c) the sound rule wins more discordant cases against B's own descent than it loses;
- (d) (b) and (c) still hold after the dominant date is dropped.

**Fails** if (a) holds and (b) or (c) fails. **Evidence gap** if (a) fails. That is reported as insufficient data, not as a negative result.

**Positive control (caller, later tags 091a, 091b, 100a, 100b only).** W02 transfers if the sound rule beats the within-tag expectation with one-sided p ≤ 0.05 and at least 8 events exist on these tags. With fewer than 8 events, the control is inconclusive. We also report the dev-tag caller events as a reconstruction check against W02's 45-event manifest (overlap count only). They are no test.

## Strongest competing explanation

**Shared situation.** Paired whales in one group often forage on the same schedule. A caller that is already descending makes fast openings (W02, #224), and its companion is probably descending too. The rival therefore predicts that B's own descent explains B's outcome and that the sound adds nothing once B's descent is fixed. Comparisons 1 and 3 test this directly. Even a pass would only be *consistent with* B using the call. Common cause through the caller's and recipient's shared dive schedule cannot be excluded by these data.

## Abstention

No forecast is made if the caller is not deeper than 10 m at t5, if B is at ≤10 m at mapped t5, without a clock anchor, without coverage, for blocked duplicates or for conflicting clicks. Every candidate row is printed under exactly one disposition, and the totals reconcile.

## Independent check

A second script, written from this plan without reading the scorer, must reproduce every count, offset, case list and p value exactly. Exact integer counts and hypergeometric sums allow no tolerance. Any difference is reported and explained.

## Data already examined

- W02's 45 caller events on the dev dates (outcomes known), the #224 redundancy decomposition, and #211, which uses non-wearer voices on the listener's own tag, including later tags 091b and 100b.
- The T01 paired-descent replay (`paired_descent.py`) on the dev pairs, with a 35-second new-descent outcome.
- Our own local runs used 091/100 S06 files for jerk (sudden movement) and the dev pairs for depth-gap and vertical-move outcomes. We have not computed 20-minute stay-down outcomes on any recipient tag, or caller outcomes on 091/100.

## Prior work checked

- **#211** (W02 listener, 20-min horizon) is closest. Its cue is a non-wearer role on the listener's **own** tag, and its 48 decisions include 091b and 100b. Here the cue is the **identified wearer of the other tag**, placed on the recipient's clock through cross-tag coda links. The cue therefore comes from a known, separately instrumented caller, and its time is aligned to that caller's own clock.
- **#224** decomposes W02's caller cue against caller descent on the 45 dev events. It has no recipient.
- **#1, #94, #172** (T01/F05) test listener departure or 20-s depth after other voices. **#14 and T01 paired descent** use linked openings on dev pairs, with a 35-s new-descent onset outcome. None scores the 20-minute stay-down of the paired tag.
- **No PR applies W02's frozen caller rule to 091a/091b/100a/100b.** #211's later-tag rows are listener cases.
- Our own local results (1522, 1544, 1620, 1634, 1714, 1754, 1804, 1844, 1926, 1938, t04) use vocal outcomes, short-horizon vertical movement, jerk or depth convergence. This plan uses a 20-minute dive-persistence outcome on the paired tag, with an identified caller. It is not a mirror, a re-threshold or a same-cue/same-outcome variant of any of them.

## Sources

- S01: Sharma et al. 2024, dialogue roles and times, and `DominicaCodas.csv` dates.
- S19A: Assayag, Gero, Paradise and Diamant 2026, `Tag` and `codaNUM2018` for the date join.
- S06: Jacobs et al. 2024, Mendeley v2, 10 Hz pressure.
- S18: Johnson 2013, tag field conventions.

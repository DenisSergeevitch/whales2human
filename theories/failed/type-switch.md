# T-135 · Does one whale's change of coda type spread to the next caller?

**No, not on the development dates.** Whale A ended a coda of a different
type from its own previous one, and then another role B called. B's coda was
no more likely to change type from B's own previous coda than when A had
kept its type. Adding A's switch to B's history and the shared bout state
*worsened* the held-out forecast, by 0.0038 bits per opportunity averaged
over dates (298 cases after the post hoc [cross-view screen](#cross-view-screen-post-hoc-after-review); 299 and −0.00379 in the earlier version). A placebo using A's *next* coda, which B could not yet have heard,
scored higher on the planned date average. That edge comes from an 8-case
date, and pooled over cases both cue and placebo lose. The 2023 birth encounter shows a raw
association. A weaker association also appears with that placebo. This is
consistent with shared bout state but does not show it, because A's next coda
can itself respond to B.

@Takexito · [PR #135](https://github.com/DenisSergeevitch/whales2human/pull/135) · [Plan, frozen before scoring](../../experiments/type-switch-plan.md) ·
[analysis](../../experiments/type_switch.py) ·
[how to repeat](../../experiments/README.md#type-switching) ·
sources [S01](../../SOURCES.md#s01-dominica-dialogues),
[S05](../../SOURCES.md#s05-birth-encounter)

## The test

- **Sequence.** B calls (`P_B`), A calls (`C_A`), then B calls again
  (`X_B`).
- **Cue.** A switched type: `C_A` differs from A's own previous coda `P_A`.
- **Outcome.** B switched type: `X_B` differs from `P_B`.
- **Primary type.** Click count. **Secondary type.** Click count plus the
  position of the longest gap, or "regular".
- **Timing.** The cue must end at least 0.5 s before B starts and at most 10 s
  before.
- **Abstain** when no cue lies between B's two codas, when another coda
  starts inside that 0.5 s, when a duplicate view is possible, or when any of
  the four codas falls outside 3–12 clicks or gaps of 0.02–1.5 s.
- **Baseline.** B's previous switch, B's and the other roles' switch rates
  over the previous 120 s, B's own call interval, and whether A's coda already
  matched B's (the copying state).
- **Score.** Leave-one-date-out logistic forecast, log-loss gain in bits.

This differs from copying a type (local t04), from calling again after a
match (local auto-20261220-1522), from reply latency after a change of
count ([#45](https://github.com/DenisSergeevitch/whales2human/pull/45)) and from
switching into the split form at paired starts
([#16](https://github.com/DenisSergeevitch/whales2human/pull/16),
[#17](https://github.com/DenisSergeevitch/whales2human/pull/17)).

## Result

**Development dates.** Seven launch tags, one per date. They are exploratory
because earlier work had used these dates. There were 299 opportunities on
six dates in the version first published. After the post hoc
[cross-view screen](#cross-view-screen-post-hoc-after-review) 298 remain. 2014-04-29 had none.
The tables below give the screened numbers, with the earlier version beside them where it differs.

**Exclusions.** Every annotated coda is a candidate `X_B` and is either
retained or excluded at the first rule it fails. The totals reconcile
exactly. The first two rows were silently skipped in the version first
published and were added after review. The cases themselves are unchanged.

| Reason, in order of checking | Development | S05 | Later S01 |
| --- | ---: | ---: | ---: |
| Candidate codas | 2,453 | 5,731 | 592 |
| `X_B` outside 3–12 clicks or gaps 0.02–1.5 s | 113 | 200 | 11 |
| First coda of its role in the recording | 190 | 96 | 69 |
| No eligible `P_B` within 30 s | 95 | 384 | 6 |
| No other-role coda ending before the margin | 198 | 54 | 90 |
| Latest cue not after `P_B`, more than 10 s early, or ineligible | 1,436 | 4,104 | 306 |
| Another coda starts inside the margin | 80 | 499 | 7 |
| Possible duplicate view | 0 | 0 | 0 |
| No eligible `P_A` | 42 | 75 | 10 |
| Disputed role-1 credit on another tag (post hoc, after review) | 1 | not applied | 4 |
| **Retained** (earlier version) | **298** (299) | **319** | **89** (93) |
| Of these, no future A coda for the placebo (earlier version) | 31 (32) | 35 | 11 (12) |

By development date, candidate codas and retained cases were: 2014-04-16
107/9, 2014-04-24 50/6, 2014-04-29 94/0, 2015-03-02 1,284/204, 2015-03-19
185/28, 2015-03-26 436/32 and 2015-03-31 297/19 (297/20 in the earlier version). Most candidates fail because
the latest other-role coda does not fall between B's two codas, which is
usually because B called twice in a row.

| Date | n | B switched after A switched | B switched after A kept type | Held-out gain, bits |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 9 | 2/5 | 2/4 | −0.0109 (earlier −0.0110) |
| 2014-04-24 | 6 | 0/0 | 0/6 | +0.0023 |
| 2015-03-02 | 204 | 9/35 | 40/169 | −0.0072 (earlier −0.0073) |
| 2015-03-19 | 28 | 0/1 | 4/27 | −0.0015 (earlier −0.0016) |
| 2015-03-26 | 32 | 2/2 | 1/30 | −0.0053 (earlier −0.0051) |
| 2015-03-31 | 19 (earlier 20) | 0/2 | 1/17 (earlier 1/18) | −0.0003 (earlier −0.0001) |

| Check | Planned requirement | Observed |
| --- | --- | --- |
| Date-mean gain | ≥ +0.005 bits | **−0.00383** (earlier −0.00379) |
| Positive dates with ≥ 10 cases | ≥ 4 | 0 of 4 |
| Sign-flip p over dates | ≤ 0.10 | 0.94 |
| Beats future placebo, same 267 cases | cue > placebo | −0.0058 vs **+0.0281** |
| Rotation tail, MH log OR +0.039 | ≤ 0.05 | 0.43 |
| Without 2015-03-02 | > 0 | −0.0032 (earlier −0.0031) |

The verdict is **refuted**. The decisive condition is that the cue's own
date-mean gain is at most zero. That condition does not depend on the
placebo. The placebo condition also fails as planned, but it is fragile, and
it does not identify a cause (see below). 2014-04-16, with 8 cases, gives the placebo +0.174 bits.
Pooled over cases the placebo is −0.0217 and the cue −0.0060 (earlier −0.0059). Neither one helps. One date (2015-03-02) supplies 68% of
the cases. There, B switched 26% of the time after A switched and 24% after A
kept its type.

**Sensitivity, not used for the verdict.**

| Variation | Cases | Date-mean gain (cue) | Future placebo, same cases |
| --- | ---: | ---: | ---: |
| Secondary type | 298 (earlier 299) | +0.00285 (earlier +0.00291) | +0.0184 vs cue −0.0063 |
| 0.2 s margin | 376 (earlier 377) | −0.00158 (earlier −0.00156) | +0.0265 vs cue −0.0083 |
| Alternate tags on five dates | 265 (earlier 266) | −0.0199 (earlier −0.0201) | −0.0073 vs cue −0.0001 |

The secondary type was positive on all four larger dates (p = 0.016). However,
it missed the +0.005 floor and lost to the placebo, so it also fails.

**Transfer, model frozen on the development dates and scored once.**

- **[S05](../../SOURCES.md#s05-birth-encounter) birth encounter, 8 July 2023.**
  This is a different year and a different annotation team.
  - B switched in 33/82 cases after A switched and in 47/237 cases otherwise.
    The Mantel–Haenszel log odds ratio is +0.68, rotation tail 0.060.
  - The frozen forecast gained only +0.0030 bits (95% bootstrap over 17
    recordings −0.0004 to +0.0085; earlier version, fitted on 299 development
    cases, +0.0031, −0.0004 to +0.0087). Gains were positive in 9 of 17 recordings.
  - A post-hoc check that was not in the plan: on the 284 cases with a future
    A coda, the cue's log OR was +0.70 and the placebo's +0.42. The placebo
    association is consistent with shared bout state, but it does not show
    how much of the cue's association is shared state. The first version of
    this page said "most of the association is therefore shared state". That
    claim is withdrawn, for the reasons below.
  - This is one encounter.
- **Six later S01 dates (spent by F04, sensitivity only).** 89 cases after the screen (93 earlier), gain
  +0.0059 bits (earlier +0.0057), but the log OR was −0.32 (rotation tail 0.87). The direction
  disagrees with S05.

## What the future placebo can and cannot show

A's "future" coda is A's first coda that starts at or after the start of
`X_B`. A may therefore be answering B. It can even begin and end while B is
still clicking. If B's switch makes A's next coda more likely to switch, the
placebo is associated with B's outcome without any shared drift. The arrow
then runs from B to A, which is the reverse of the tested direction. Two
log odds ratios computed separately are also not additive shares of one
association. So +0.42 against +0.70 does not mean that 60% of the link is
shared state.

The frozen plan reads a placebo that gains as much as the cue as "shared state
explains the link". That reading is too strong, and this page no longer uses
it. The planned decision rule is applied unchanged. Condition 4 still counts
as failed. The verdict does not depend on it, because condition 1 fails
first. What remains is narrower. On these data, the heard cue did not
forecast better than a coda B could not have heard. Shared state and
reply-to-B both remain open explanations for the S05 association, and so
does a real effect of A on B.

## Independent check

A separately written recount sweeps the raw CSV rows by index, with no
shared code. It rebuilt all 299 development and 319 S05 opportunities of the earlier, unscreened version. Every
per-date 2×2 cell and both MH log odds ratios matched exactly. It is a
calculation check by the same analyst on the same data, not a replication.
The logistic gains were not reimplemented.

## Limits

- Roles are annotator labels local to a recording. They are not identified
  animals, and they may pool several whales.
- The 0.5 s margin does not show that B heard A.
- Annotation is partial, so `P_B` may not be B's true previous coda.
- A dropped click creates a false switch.
- Switches are rare (about 1 in 5 B codas on development). Five dates
  contribute fewer than 35 cases each.
- A modest true effect, as hinted at the birth encounter, is not excluded.

## Corrections after review

- **History rates used only finished codas only by luck.** The two
  switch-rate features selected transitions by start time alone. A long
  other-role coda that started before `C_A` but was still going on when `X_B`
  started would have been counted with its final type. That breaks the plan's
  rule that only codas ending at least 0.5 s before `X_B` are used. Both
  codas of every counted transition must now have ended by that cutoff. No
  development, transfer or sensitivity case contained such a coda. Every
  feature value, and every number on this page, is unchanged. A synthetic
  timeline shows that the fix matters: the old code gave 0.833 and the
  corrected code gives 0.75.

- **Cross-view role-1 credits were not screened.** See the next section.

## Cross-view screen (post hoc, after review)

The duplicate-view rule of the plan compared `C_A` only with `P_B` and `X_B`
inside the scored recording. It could not see a coda credited to role 1 on
both tags of the same day. On 2015-03-31 the case `P_B` 2549, `C_A` 2550,
`X_B` 2551 in sw090b004 has `P_B` and `X_B` (and B's earlier coda 2547) matched
by role-1 codas 2261, 2263 and 2259 on sw090a004, equal click counts with
every gap within 2 ms. Role 1 is the tag wearer, so one of each pair of
credits is wrong and B's identity is disputed. The same rows were removed by
the [T02 audit](latest-gap.md#checking-both-tags).

The screen, chosen after review and not in the frozen plan, follows that
audit. Compare every S01 role-1 coda (≥ 2 clicks) with the role-1 codas on the
other tags of the same day, whichever tag is scored. Flag both rows of each
link for equal length and every gap within 2 ms. Abstain, as a last rule, when
`P_A`, `C_A`, `P_B`, `X_B` or B's coda before `P_B` is flagged. Flagged rows stay
in the time line, so no replacement call is promoted. There are 58 links
touching 109 rows: 39 on 2014-04-29, 8 on 2015-03-31 (the 47 of T02) and 11 on
2015-04-01. S05 has no second tag and is not screened. `--no-screen`
reproduces the earlier version.

One development case is blocked (2015-03-31, above; no cue, no switch, no
future placebo) and four later-S01 cases on 2015-04-01 (`X_B` 2835 and 2842,
`C_A` 2842, `P_B` 2842; all linked to sw091a 2661, a possible chance match). The
date-mean gain moves from −0.00379 to −0.00383 bits. The placebo, the
same-denominator comparison (267 cases), the MH log OR and the rotation tail
are unchanged, because the blocked case had no future A coda and does not
change the log OR to four decimals. **The verdict stays refuted.**

## Next decisive test

Use new encounters with independently localized callers, for example other
CETI 2023 recordings with Haifa-style annotation on different days. Pre-register a
control that B's own outcome cannot cause, for example A's switches at a
matched position in another recording from the same day.
Keep the future placebo too, but only as a secondary check. A real contagion
should make the heard cue beat these controls on each new day.

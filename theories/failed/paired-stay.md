# T-325 · Does the other tagged whale stay down after a fast opening?

**On 12 paired-tag cases, the second whale stayed below 10 m for 20 minutes after all 8 fast openings by the first whale and after none of the 4 slower ones. However, the second whale's own earlier descent already predicted 10 of the 12, and the sound did not add a reliable gain once that descent was known (exact stratified p = 0.25).** The planned test failed. W02's frozen caller rule on four later tags gave 9 of 10 correct against 6.33 expected (p = 0.111), below the planned threshold of 0.05.

@Takexito · [#325](https://github.com/DenisSergeevitch/whales2human/pull/325) · [Plan, frozen before scoring](../../experiments/paired-stay-plan.md) · [Script](../../experiments/paired_stay.py) · [Independent check](../../experiments/paired_stay_check.py) · Parents: [W02](../../discoveries/dive.md), [T01](../current/dive-intention.md)

## What was asked

[W02](../../discoveries/dive.md) showed that a tagged whale's fast opening (first to fifth click under 0.5 s, while deeper than 10 m) usually came before *its own* long dive. The project asks about *another* whale. On days with two tagged whales, we took the wearer of tag A as an identified caller. We then asked whether the wearer of tag B stayed below 10 m for at least 20 minutes from A's fifth click.

- **Caller event:** the first eligible role-1 opening of each excursion on A, with W02's rule unchanged.
- **Recipient case:** that event, timed on B's clock, with B also deeper than 10 m.
- **Rival:** B's own descent speed in the 6 to 1 s before A's first click (≥0.9 m/s, W02's movement rule).
- **Primary test:** an exact exchange of fast labels within strata of B's tag and B's descent. This asks whether the sound adds anything once B's own movement is fixed.

Six pair dates qualified (2014-04-16, 2014-04-29, 2015-03-19, 2015-03-31, 2015-04-01 and 2015-04-10). The dates come from the S01 `Date` column. The plan excluded 133a and 133b in advance, because #295 reports a clock shift on sw133a and 133b samples at 12.5 Hz.

## Result

| Set | Cases (dates) | Fast → away | Slower → away | Sound right | Descent rule right (whose descent) | Discordant (sound / descent wins) | Within-tag p | Stratified p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Primary recipient cases** | 12 (4) | 8/8 | 0/4 | 12 | 10 (B) | 2 (2 / 0) | 0.100 | **0.250** |
| Drop 2015-03-31 (7 cases) | 5 (3) | 4/4 | 0/1 | 5 | 4 (B) | 1 (1 / 0) | 1.000 | 1.000 |
| One case per caller event | 12 (4) | 8/8 | 0/4 | 12 | 10 (B) | 2 (2 / 0) | 0.100 | 0.250 |
| Caller's descent as the rival | 12 (4) | 8/8 | 0/4 | 12 | 10 (caller A) | 2 (2 / 0) | 0.100 | 1.000 |
| Later tags only | 3 (1) | 3/3 | 0/0 | 3 | 3 (B) | 0 | 1.000 | 1.000 |
| Development tags only | 9 (3) | 5/5 | 0/4 | 9 | 7 (B) | 2 (2 / 0) | 0.100 | 0.250 |
| **Caller control, later tags** | 10 (2) | 6/6 | 1/4 | 9 | 9 (caller's own) | 2 (1 / 1) | **0.111** | 0.500 |
| Caller rule, development tags (reconstruction) | 21 (4) | 10/10 | 0/11 | 21 | 20 (caller's own) | 1 (1 / 0) | 0.0015 | 1.000 |

In the recipient rows the descent rule is B's own descent. In the last two rows (caller events, no recipient) it is the caller's own descent, and the stratified p uses strata of caller tag × caller descent. No recipient movement baseline exists for those rows. The p values are exact one-sided probabilities of at least the observed number correct under exchange. No parameter was fitted, so dropping a date is the same as refitting without it.

**By date (primary).**

| Date | Cases | Fast | Away | Sound right | Descent right |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 1 | 0 | 0 | 1 | 1 |
| 2015-03-19 | 1 | 1 | 1 | 1 | 0 |
| 2015-03-31 | 7 | 4 | 4 | 7 | 6 |
| 2015-04-01 | 3 | 3 | 3 | 3 | 3 |

**The two cases that matter.** Only two recipients were not yet descending at 0.9 m/s when A's fast opening began. In both, B stayed down. One is S01 row 1532 (078c calling, 078a recipient, 2015-03-19). The other is row 2061 (090a calling, 090b recipient, 2015-03-31). In both, the caller itself was already descending. This is the shared-schedule pattern the rival predicts. Two cases cannot separate a response to the sound from two whales leaving together. Shuffling fast labels within B's descent state matched or beat the observed score with probability 0.25.

**Shared situation.** When the movement rule uses the *caller's* descent instead of B's, the sound adds nothing at all. Within each stratum of recipient tag × caller descent, the fast flag never varies (stratified p = 1.000). In 6 of the 8 fast openings, the caller was already descending. The two exceptions were S01 rows 2472 (090b) and 2645 (091a), and in both the recipient was descending. None of the 4 callers with slower openings was descending.

## Exclusions (reconciled)

- **Caller candidates.** 665 role-1 rows with ≥5 clicks on the pair-date tags and 133a/133b. Retained as caller events: **31**. Excluded:
  - 354 not first in their excursion;
  - 152 at ≤10 m at the fifth click (earlier version: 150);
  - 71 with one of clicks 1–5 within 2 ms of another row's click (earlier version: 73, counting every click of the row; see [Revisions after review](#revisions-after-review-post-hoc));
  - 31 on 133a/133b (clock disputed);
  - 17 lacking coverage;
  - **9 blocked as cross-view duplicates**.
- **Cross-view duplicates.** 109 role-1 rows matched a role-1 row on another same-day tag (equal click count, every gap within 2 ms) and were flagged on both sides. Blocking any case whose cue row was flagged, or whose excursion history touched a flagged row, removed **9 caller events**, which would have produced 9 recipient candidates. It removed **1 further recipient case** at the recipient-side check. All **10** removed recipient cases would otherwise have been scorable. The independent check lists them as `blocked duplicate` lines. They are 6 stays after fast openings and 4 returns after slower ones. Only one of them (S01 row 2702, 091a → 091b) has a recipient that was not descending, and the sound would have won it. Keeping them would not test the rival any better. They are reported, not scored.
- **Recipient candidates.** 38 (31 events × the other tags on each date). Retained and scored: **12**. Excluded:
  - 15 with no clock anchor: 106a–106b and 078a–078b had no link, and 100a–100b had only 1 link;
  - 7 with the recipient at ≤10 m at the mapped fifth click;
  - 3 lacking recipient coverage;
  - 1 blocked duplicate.
- **Clock offsets** (B = A + offset; modal links in parentheses; every neighbouring 1 s bin was empty):

  | Pair | Offset (s) | Modal links |
  | --- | ---: | ---: |
  | 119a→119b | −1870.161 | 73 |
  | 078a→078c | −2466.838 | 10 |
  | 090a→090b | −1449.714 | 188 |
  | 091a→091b | −2000.202 | 60 |

- **Index rounding.** All indexes use `floor(10 t)`. Using W02's `round()` for the speed indexes would change the descent flag in 0 of 31 events. All 21 development caller events are in the [W02 manifest](../../experiments/dive-events.csv).

## Why this is not a positive result

1. **Most outcomes were already determined by B's own movement.** B's own descent gave 10 of 12. The sound won both disagreements. With only two disagreements, even a perfect sound score gives a stratified p of 0.25.
2. **One date carries most of the evidence.** 2015-03-31 supplies 7 of 12 cases. Without it, the stratified test has a single disagreement (p = 1.000).
3. **The caller and recipient shared a dive schedule.** Fast openings came mostly from callers that were already descending, and every slower one came from a caller that was not. In the two fast cases where the caller was not descending, the recipient was. This is consistent with both whales leaving together, whatever was said. It does not show that B responded to the call.
4. **The positive control fell short.** The W02 caller rule was right on 9 of 10 later caller events. The within-tag shuffle reached that score with probability 0.111, short of the planned 0.05. The caller's own earlier descent was equally accurate (9/10). This is a caller-side comparison; no recipient was involved. The control does not contradict W02, but it is not a transfer at the planned level. The power of this design to detect a recipient effect on these tags is low.

## Revisions after review (post hoc)

These corrections were made after the outcomes were known. The [frozen plan](../../experiments/paired-stay-plan.md) is unchanged, so each one is a recorded deviation from it. The earlier version stays reproducible with the flag given.

1. **Caller eligibility uses only clicks 1–5.** The plan and the first published scripts rejected a row when *any* of its gaps was non-positive or *any* of its clicks was within 2 ms of another row's click. Clicks after the fifth come after the prediction time. A collision there could reject an opening and hand its excursion to a later call. Both scripts now check only the first four gaps and the first five clicks. The self-tests now run the cue-selection path on a synthetic tag where only click 6 collides. Effect on these data: 2 rows (078a row 1411, 100b row 3015) are no longer conflicting clicks. Both were at ≤10 m at the fifth click, so they still drop out. No caller event, case, score or p value changed. Earlier version: `--full-row-eligibility`.
2. **A flagged cue row is always blocked.** The plan blocks a case when a flagged row lies between the excursion start and t5, "the cue row and the history used to select it". The first scripts tested only whether a flagged row *started* in that window. An opening that begins in the last samples of a surface visit, with a deep fifth click, starts before its excursion start. If that row was flagged, it was not blocked. Both scripts now block any flagged cue row explicitly. The self-tests cover such a boundary-crossing cue. Effect on these data: only one first-eligible cue starts before its excursion start (119b row 3517, 0.22 s earlier), and it is not flagged. The 9 blocked caller events and 10 blocked recipient cases are unchanged. No score or p value changed. Earlier version: `--cue-window-only`.
3. **Labels of the caller-side baselines.** The first version of this page put the caller-control and reconstruction baselines in a column headed "B's descent right" and called the control's 9/10 "B's descent". Those values come from the caller's own pressure record (`rec_desc = desc` in the script). No recipient movement baseline was computed for them. The column and the text now say whose descent each row uses. No number changed.

## Claim limit

These are reused recordings. W02's rule was developed on the four development pair dates, so this is **exploratory**, not a replication. The later dates (2015-04-01 and 2015-04-10) were scored earlier for F04 on another question. Only 4 tag pairs had a clock anchor. A tag label can misattribute a caller (#21, #66), and duplicate credits were blocked rather than resolved. Two whales in one group cannot show that the recipient heard the call. "Away" means no annotated 5-s visit to ≤10 m in the pressure record. It says nothing about calling or silence.

## Next test

Use pairs whose recipient is still near the surface and **not** descending when an identified caller makes a fast opening. Use new paired deployments, with clocks synchronised independently of coda matching. Here only two such disagreements existed. A decisive test needs about 20 of them across several dates.

*Added 2 January 2027 by @omgovich ([#5610](https://github.com/DenisSergeevitch/whales2human/pull/5610)):* [what the opening tells a companion about the caller](listener-side.md) has 70 fast openings with a companion that was not sinking, but those followed by a long absence come from only six dives. They do not settle it.

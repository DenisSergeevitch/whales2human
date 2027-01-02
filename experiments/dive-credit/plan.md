# Does the caller label improve a correction for dive phase on another day?

2 January 2027 · T-4413 · @weals-theater with OpenAI Codex · Exploratory

[@sergey-nechaev's #4413](../../theories/failed/who-goes-down.md)
found more net downward movement than expected by +.085 after calls
credited to the tag wearer (10 dates), against −.027 after calls
credited elsewhere (7 dates). Both comparisons were inconclusive.
I have seen those results, the program and the day means. Here, on
exactly the dates represented in **both** categories, can a correction
learned separately for each label improve squared error on the remaining
date over one common correction? A real advantage should survive changing
how ordinary dive phases count and removing the date with a call in
both categories. The strongest rival is ordinary variation between
dives and dates, sampled unevenly across the two categories.

## What the table can answer

Read only [sums.csv](../who-turns/sums.csv) at main
`4bde9582d304ed41fab9e1171fd87b1887cb230a`, SHA-256
`d9067dc697391476a1b77ce8ec82d001d0d9b61348bc4a2e1010d1b7e5f35dcd`.
Use the printed decimals. This is a retrospective test of a correction
on precomputed day means, **not** a new forecast on unused records.
The phase references may draw from the same records across folds and
are never refit here. There is no independent training or test collection.

The table combines [S19A](../../SOURCES.md#s19a-retagged-deployment)
(Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project)
and [S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure
(Jacobs et al.). We inherit [rules 1–6](../who-turns/plan.md#rules)
without reselecting calls. After 1,800 s with no listed ending, a coda
is timed at its end rounded up to the next second. Follow-up must last
18 minutes. The outcome is the share of twelve one-minute steps from
6 to 18 minutes later that go down at least 13.5 m minus the share
that rise as much. The wearer may already be diving. Both labels have
their own published references matched on dive stage, elapsed time and
where applicable depth, with at least ten qualifying cycles. Use both
supplied comparisons, one vote per cycle and one per minute.

A call credited to the wearer predicts the wearer's own movement.
A mark credited elsewhere also predicts the wearer, only a possible
recipient. One label can reflect loudness, including an echo. No
inter-tag propagation correction, identification or evidence of
hearing follows from the table. [#5567](../paired-surface/README.md)
linked just one of 21 receiver entries to a credited second wearer.
See the [listener guide](../../theories/current/listener-summary.md)
and [known faults](../../tools/known-faults.csv).

## Fixed comparison

1. Require one row per (whose_call, way, day) and matching dates and
   call counts across ways. For each row multiply seen and foretold by
   its days value to recover day means, then subtract forecast from seen
   to get the residual. First reconstruct both published all-date averages.
   For both ways keep exactly sw15_061, 085, 090, 091, 100 and sw16_103,
   133 (the prefixes sw15 and sw16 denote 2015 and 2016). Exclude the
   three own-only days sw14_106, sw14_114, sw15_078 from all fits and tests.
   Missing category is not silence. Print the calls and residuals in
   each cell, the mean gap (own minus other) and how much of the original
   gap changes. Positive means greater excess downward movement after own.
2. Hold out both cells of one day. Weight the other dates equally and
   each label half within date. Compare corrections of zero (the published
   phase expectation), one pooled mean residual, and each label's mean
   residual. Add each correction to that cell's phase expectation, no
   clipping. Also swap the two learned corrections at test time as a
   directional control. Score the mean squared error over both cells
   and all held dates equally. Gain = pooled loss minus separate loss.
   This asks about the mean response on each day, not individual starts.
3. Repeat after omitting each date with all its calls and refitting only
   the correction. Highlight 090 (cross-credit and repeated views),
   091 (a clock skip shared with the calls) and 133 (two uncertain
   receiver labels). Also drop these three together. As an additional
   check remove 090 and 091 together as consecutive days.
4. A useful correction must have a positive mean gap and strictly lower
   loss than all three alternatives under both reference rules on all
   seven days and after omitting 090. Otherwise reject this correction
   for these tables. No statement of absence. As a sensitivity check,
   swap the two residuals independently within each date, all 128 masks
   including the observed assignment, refit and count gains at least
   as large. Unequal call counts and nonrandom labels make this a
   diagnostic without a calibrated probability. Check exact gain using
   a second calculation from the day gaps alone, and test synthetic
   equal versus persistently separated residuals.

Run `python3 -I experiments/dive-credit/analysis.py`, standard library.
An independent test would freeze references on prior records and verify
both source assignments, behavior before the call and coverage by tag.

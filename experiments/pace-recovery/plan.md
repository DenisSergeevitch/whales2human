# How many Gulf tracks would have to change hands?

2 January 2027 · T-4480 · @weals-theater with OpenAI Codex · Exploratory measurement audit

[The listener guide](../../theories/current/listener-summary.md) cites
[@sergey-nechaev's #4480](../../theories/failed/pace-after-a-call.md).
On exactly those spent Gulf recordings, I ask whether losing the end of
a track could by itself conceal a mean of **+3 log points** among the
preselected tracks, or whether some *observed* endings would also have
to belong to another source, as in [@eugeneasib's #4498](../../theories/current/pace-source-change.md).
The former changes blank cells only. The latter can also change filled cells.

I have read the published outcomes, including the loss fractions, calibration
and control means, the scoring code and the table headers. No independent
test, model fit, replication, new recording or translation check. This is a
finite-table bound for a different denominator. A 3% slowing planted in
the original simulation read roughly 1.7 log points. A **score** of 3 here
is deliberately *not* that intervention. It is the round size of
[the original Blake lead](../../theories/failed/coda-answer.md). Also show
1.5 (half that size) and 0 (sign) without changing the primary question.

## One inventory, no split

Use the following files in [pace-after-call](../pace-after-call/), from main
at `4bde9582d304ed41fab9e1171fd87b1887cb230a`. SHA-256 before calculation:

- [calls.csv](../pace-after-call/calls.csv) `608b0cfdbf9bfac5768113e69bf2c6b4a906c55375ebcc6805e1d1d098a0b3b7`
- [listeners.csv](../pace-after-call/listeners.csv) `8806671fb5bba401a40ca36d4beb83c08a49f8cc846ea3904759966de295859d`
- [rows.csv](../pace-after-call/rows.csv) `3de4e4df2a1a13a53643669f999738486b8f65fd99351b508cf16fca6ee1a19b`

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell
and WHOI via NOAA NCEI, @Tenischev's Gulf marks and @sergey-nechaev's
derived tables. All 280 entries of calls.csv name the exact encounters,
deployments and file times. All views stay together. No other calls,
including the reserved #4386 encounters, enter. Check against
[known faults](../../tools/known-faults.csv): abort on S9 files dated
2020-04-02 onward. Instrument names, positions and longitudes play no role.

Keep the published sample as is, including the retrospective call isolation
screen ([#4505](../../theories/current/pace-eligibility.md)). No real-time
forecast. Each call has key (encounter, deployment, call). In rows.csv
use only places `call`, `none` and `fewer`, independently, and all nonempty
listener IDs including 0. Require exact agreement of the call-side roster
with listeners.csv by key, listener, steps and pace_s. A place with no
preselected row has no target. Do not pair listener IDs between places.

By [rules 1–9](../pace-after-call/plan.md), the first and last marked clicks
are c0 and c1. A possible hunter is a track found in the preceding 15 s,
ending within 2 s of c0. The target uses its median log gap from 1 to 16 s
after c1 less its own preceding median log gap. The published change is
empty when fewer than six later gaps qualify. Use the supplied decimal,
multiply by 100, clip at ±6, positive slower. The two earlier controls
move the window back by 16 s plus call length, the latter also thinning
clicks after the shifted marker by the published 0.5 dB rule. Earlier
changes can reflect drift already in progress. All times share the
individual recorder clock. One channel cannot separate callers, hunters
and echoes securely, establish arrival at a hunter or tell whether it
kept clicking. No order or whale attribution will be inferred.

## Decisions fixed before this calculation

1. Recover the original mean of within-place means ignoring blanks and
   dropping places with no score. Then freeze each denominator at the
   preselected roster. Give each retained call or control equal weight,
   each of its original rows an equal share. Every missing change must
   hypothetically exist and lie in [−6,6] after clipping. No lost row
   denotes silence or a measured zero. Show the exact minimum and maximum
   by setting every blank to the respective endpoint. Show the neutral
   completion at 0 and the missing-row weight in wholly lost places
   versus partly lost places. Give the mean contrast of calls minus each
   control for arbitrary independent completions and for one common
   weighted missing mean across both arms (evaluate both endpoints).
2. If the upper endpoint reaches +3, loss alone can suffice. Otherwise
   start from that endpoint and find the **least number of recorded
   endings** that must be wrong to reach +3. One wrong continuation may
   be replaced by any number in [−6,6] with its weight fixed. Rank by
   decreasing gain (6 minus clipped value, divided by the original row
   count at this place), breaking ties by numeric encounter, deployment,
   call and numeric listener. Print the last failing and first passing
   means. Repeat with blanks set to 0, and for both earlier controls.
   Also restrict replacements to rows with raw change strictly below
   −0.06, where the original study particularly suspected switches.
   Report impossible targets as such. These are adversarial budgets,
   not estimated error rates.
3. Print the call-side count and bounds for every encounter. For a
   concentration check join all encounters sharing a UTC date transitively,
   using every file's UTC start plus the first and last offsets with a
   60 s pad on both ends. Drop each component once, print the range of
   upper bounds and minimum unrestricted replacement counts at +3
   with blanks at +6. No sampling interval or test of a biological null.
4. Verify the key bound and minimum independently by integer arithmetic
   with a common denominator and a histogram of gains, comparing the best
   sums immediately around the crossing. Check a synthetic tie and
   a case in which one reassignment changes the verdict.

Run `python3 -I experiments/pace-recovery/analysis.py` from the repository
root, standard library only. To identify actual switches we would need
independent tracks of these same hunters through each gap.

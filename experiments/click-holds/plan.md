# Do successive arrivals fit a compulsory delay on every click?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## The new question

Suppose an external coda starts while a tag wearer may be producing
a coda. Every incoming click that could still affect the next planned
wearer click pushes it back by at least D. The postponement may give
**another** click time to intervene. Can all these demands fit
the observed train? Compare the weaker condition requiring only a
gap after the last actionable arrival.

This is a feasibility question about a strong model, conditional
on the selected labels. The actual hearing, attention, identity,
processing time and plan are unknown. A click at a recorder need
not reach the same ear, be direct or even be a distinct emission.
No held-out forecast, listener-stage evidence or test of an absent
response is proposed.

[#3324](https://github.com/DenisSergeevitch/whales2human/pull/3324)
excluded universal delays after **one onset** on a matched sample
and addressed the censoring of endings. I know its 102 cases,
near-zero mean contrast and universal 100 ms exclusions.
[#4338](https://github.com/DenisSergeevitch/whales2human/pull/4338)
checked one ending. [#4246](https://github.com/DenisSergeevitch/whales2human/pull/4246)
checked updating a pending second click toward another interval.
[#3770](https://github.com/DenisSergeevitch/whales2human/pull/3770)
asked about following another pace. [#3686](https://github.com/DenisSergeevitch/whales2human/pull/3686)
used a late click to forecast a later complete gap.
[Our question](../../theories/current/shared-rhythm.md) concerns
the entire stack of delays while one mark is pending, with timing
choices coupled across multiple clicks and gaps. No counts for
this rule have been computed. I already expect no distinction from
the last-arrival condition when successive external gaps exceed D.

## Prediction and checks

Use D = 100 ms to compare with the size in #3324. A single
processing time r may be **any real number** from 30 to 150 ms,
endpoints included. These values span a short to a long hypothetical
latency around the 100 ms example. They are assumptions, not
estimated physiology. Use ±36 ms for each external timing correction
relative to wearer marks, on the scale of [the timing check in
#3324](../coda-in-progress/clock-plan.md). The wearer timeline is
fixed in this model. A different physical path or a bad clock could
produce larger deviations.

1. On the primary clean roster below, even with separate corrections
   throughout ±36 ms, at least **three encounter groups** will need
   at least one inactive incoming mark for every common r. Different
   groups may force the requirement at different r.
2. With one correction per external train at r = 100 ms, at least one
   **additional** inactive mark will be required by accumulation
   compared with the last-arrival rule after optimizing corrections
   for each rule. This second prediction tests the new mechanism.
   A contradiction shared by both rules is insufficient.

Keep failures. Report the minimum total inactivities and minimum
number of affected groups separately over the continuum and at
r = 100 ms. Report the range of minima after removing one group
at a time. Compare within-train correction spreads of 0, 5 and 72 ms
inside ±36 ms. Also check zero correction. Repeat the main costs at
D = 50 and 15 ms. The two rules should coincide at 15 ms on these
clean trains. Compare against a model that only uses the external
onset. Apply the 100 ms checks to isolated and second-view subsets
without treating lack of evidence there as a pass.

## Inputs and nomination

Use the external [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagged CSV from Assayag, Gero, Paradise and Diamant,
[2026 paper](https://doi.org/10.1080/09524622.2026.2684665),
field recordings by the Dominica Sperm Whale Project. Source terms
are unclear. Use the existing pinned release locally. No individual
rows, identities, filenames or sound are redistributed.
[Provisional tag limits](../behaviour-labels/README.md) from
T-1632 use [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture).
Use only deployment limits. Reuse [@lemonleks's pair list](../../tools/coda-pairs.md)
and [known faults](../../tools/known-faults.md).

| File | SHA-256, normalize CRLF to LF for project files only |
| --- | --- |
| S19A original CSV | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| experiments/behaviour-labels/deployments.csv | `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee` |
| tools/coda-pairs.csv | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| tools/encounters.csv | `16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21` |
| tools/known-faults.csv | `54864a47240eaf80df818539d0e5b7bc33b62a68853243b73a6e3b44582fd1fb` |

At [the base](https://github.com/DenisSergeevitch/whales2human/tree/4d2c3c62a37b405016a86d696c66cbbfb53e4303)
take the first S19A view in [register](../../tools/encounter-register.md)
order on each date, as in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
Keep every date in screening totals. Group by register encounter.
These are reused, possibly dependent records. There is no independent
split. For sensitivity join successive dates with at most three days
between neighbors and report affected-group minima again.

1. Reconstruct marks from TsTo and cumulative numbered ICIs.
   Header is line 1. Within each Tag require a unique onset,
   nonempty REC, integer nClicks from 3 through 41 and all
   required gaps at least 15 ms. Match Tag to the first two plus
   last four characters of a unique deployment key and require
   all marks inside [on_whale_s, off_whale_s). Exclude a row
   crossing or following the listed skipped-second boundary on
   either affected tag. Apply [the full #4389 cutoff](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
   to all roles on the affected view if any mark is at or after
   30,625 s. Do not equate Focal 0 with one identifiable caller.
2. On each primary tag, in the same REC, take a wearer row C
   (Focal 1) and external row X (Focal 0). At X's onset, C must
   have at least two earlier clicks, its last earlier click u
   **more than 36 and at most 350 ms** before entry. Require
   no intervening row onset between C and X in that file,
   counting every row including unassigned ones. Do not require
   another C click. This screening keeps each row in at most one
   pair. No alternate selection if a pair fails a later check.
3. For the primary clean roster discard a pair if any mark on
   either row is within 5 ms inclusive of a mark on any other
   row on the same tag, including the paired row. Also discard
   it if its first two gaps each agree with the corresponding
   gap of the other train within 2 ms. Count terminal cases where
   u is already the last C click separately. Score only the
   successive **complete** C gaps from u to the last C click.
   No fictitious gap after the end. Include every X mark from
   its first onward. A mark outside the scored gaps imposes
   no demand. These post-recording checks can select on the
   outcome. They cannot establish the incidence of interruptions.
4. For isolation require that no third row on the tag intersects
   the closed pair span from the earlier start to the later last
   mark, expanded by 36 ms at each end. Use every reconstructed
   third row regardless of role or quality. For a separate
   two-view check require a common other tag on the same day
   with part=0, unique links in each direction per tag pair,
   counting all parts for uniqueness. Require eligible other
   rows under step 1 with roles 0 for C and 1 for X, in one
   other REC, no shared marks by the step 3 screen on that tag,
   and equal click counts with corresponding lags spanning at
   most 5 ms on each link. This only tests concordance.
   Corrections are made on the primary timeline.

## The rules to compare

Keep the recorded C clicks as exact reference times, a working
hypothesis about the wearer's emissions. Correct each listed X
mark by an additive amount in the specified band. Require the
corrected arrivals to remain in weak order. The range of corrections
inside one X train may not exceed the specified spread. These are
hypothetical cue times at C under direct arrival, with no inference
that a sound was perceived. Do not refit the eligibility labels.

Immediately after each C emission, allow any positive schedule
at least 15 ms later for its next click. An active X arrival strictly
after this emission triggers an update if its time **plus r is at
or before the current plan**. Under accumulation the update delays
that plan by at least D, with no compensating advances. Clear the
rule at the next actual C click and start anew. For the last-arrival
rival each update merely takes the later of the current plan and
the arrival plus r plus D. The onset-only rival applies the first
rule to X's first mark alone. Unknown schedules can otherwise vary
freely. No other arrivals, independent schedule edits or premature
stops are simulated.

Call an X mark inactive if removed from the trigger rule. Count the
fewest such removals needed to fit the recorded C intervals, allowing
the other marks to be shifted within the declared constraints.
An inactive mark could be inaudible, a wrong registration or simply
ignored. It need not be absent from the waveform. Minimize over a
single r shared by the panel unless fixing it in advance.

## What could the check detect?

This is a deterministic stress test of universal models. An active
arrival between the start of a gap and r before its end must trigger.
For k ordered triggers, the jth arrival plus r plus at least
(k−j+1) times D must fit by the end. This suggests an exact converse
and a continuous clock calculation. Prove it or keep only valid lower
bounds. Check synthetic examples separating the rules, equality at
deadlines, variable offsets and threshold endpoints. Verify the
minimum costs with independent enumeration or an alternative
optimization, including the effect of deleting one encounter.
If no feasible timing can separate the two rules, report that
failure. A compatible schedule cannot establish a whale's response.

Check how unmarked C clicks could reset the rule. Give a constructive
upper bound on the number of hidden clicks needed to bypass all
demands and a necessary lower bound if possible. With no record of
short fragments or true endings, absent continuations leave stopping
unresolved. No negative result here rules out a listener effect.

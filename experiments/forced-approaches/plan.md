# How many apparent approaches could a different preceding call undo?

26 December 2026 · @ivan-magda with OpenAI Codex · exploratory audit at e41bc5a5.
Closest is [T-1242](../count-convergence-results.md) on the same 14 Dominica tag dates below, where an approach that disappears under a feasible reassignment can distinguish the actual cue from the usual return to a common count, while an approach forced by every reassignment cannot.

I have read the published scores (including 97, 19 and 9 approaches in
the three tag panels), selector and [guide](../../theories/current/coda-choice-summary.md),
checked the input digest and header but have not calculated these bounds.
[Caller numbers can restart](../../theories/current/one-name.md).
The parent allowed other conversations as donors and shuffled counts
without durations. How much discrimination does its unequal-start
comparison retain when the donor has to fit? This resolves a question
about the control. It cannot exclude a listener effect or pass a progress check.

## Rebuild the single returns

Only [S19A](../../SOURCES.md#s19a-retagged-deployment), aab40e2, SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Use the whole of each listed Tag (prefix sw), excluding other views,
May sheets and every other source. All are spent, no fit or holdout.
Bind other tags and S01/S06 views by [date](../../tools/encounters.csv).
Animals may recur. Also drop 31 March and 1 April together as a check.

| Year | Month-day and view |
| --- | --- |
| 2014 | 04-16 106a, 04-24 114b, 04-29 119a |
| 2015 | 03-02 061b, 03-19 078a, 03-26 085a, 03-31 090a, 04-01 091b, 04-07 097a, 04-10 100b |
| 2016 | 04-12 103a, 04-24 115b, 05-12 133b, 05-13 134a |

Copy [T-1242](../count_convergence.py). Within Tag and REC sort by
TsTo then file row. Round seconds and each ICI separately to nearest
nanosecond (ties to even). End at start plus the first nClicks minus
one gaps, unknown if any nonpositive or nClicks >40. At the first
marked click of each B take the preceding same Whale number P. Require
0 < start difference <=60 s and P finished by B. Among other numbers
starting strictly between them reject any unknown end. Choose A with
latest end at least 250 ms before B. Abstain if none, tied latest or
another number starts exactly at P or B. B's nClicks at completion is
the outcome. Exclude P = A in count. Approach means |B−A| < |P−A| in
clicks. Keep ties and widening as misses. These are retrospective
roles on one recorder clock, zero offset, no propagation correction.
No inference about silence, physical arrival, attachment or identities.

## How much could the comparison change?

Keep P, B, starts and other competitors fixed. Permute A tokens once
each within Tag, REC, P role, A role and exact P count, including self.
First report the parent mean (each slot against each donor equally).
Then count approaches forced under **every** permutation and attainable
minimum and maximum total hits, under four rules on the same unequal rows.

1. Count only, as above.
2. Local only. Freeze any row whose three Bout labels are not identical
   and nonempty. Otherwise require the same Bout between rows.
3. Timing only. Place donor duration at the slot's A onset. It must
   finish by B minus 250 ms and strictly after every other originally
   eligible competitor there.
4. Both local and timing (primary).

This is a reassignment of candidate cues at fixed decisions, not a
resynthesis of the recording. A mark used in another history stays
fixed in that history. Longer cycles are allowed. An edge is feasible
if part of a perfect assignment. With self edges this means its donor
can reach the slot by a directed path. A hit is forced if no feasible
edge turns it into a miss. Report all rows that could flip either way.
Minimize and maximize hits by linear assignment. Bounds are exact
for this comparison, not confidence intervals.

Predict strictly more than half the observed hits forced under rule 4
(a majority would tell us nothing about which particular cue preceded
the return under this control). Fail at half or less. Require majority
after each whole-date deletion too, otherwise inconclusive. Report
date counts, deletion range and stress without sw061b00 and with A
starting at or after P ends (filter then rebuild groups, separately).
Compare rules 1–3 to see whether restrictions create the result.
No claims about statistical power for a biological null.

Run python3 -I experiments/forced-approaches/run.py "$D/codas.csv"
with SciPy, add --rows for private row locators and misses. Independently
rebuild triples and check forced hits by explicit matching instead of
reachability. Keep aggregate results only. If support is narrow seek
repeated unequal starts with different feasible cues, independent
localization, movement and continuous follow-up on new dates.

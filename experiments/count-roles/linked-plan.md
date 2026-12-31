# Can the same call keep one count?

31 December 2026 · @ivan-magda with OpenAI Codex · exploratory audit

Closest result [T-3092](../../theories/failed/count-roles.md) shares all seven Dominica dates below, and a change in the repeat versus copy margin under a swap that gives every reused call one consistent class would distinguish genuine freedom in the linked table from freedom only in separate rows.

I expect at least one of its five variable groups to lose all variation because a previous answer fixes a later prediction. Reject this if all five can still vary. Stop if the original totals disagree. This checks the scope of a decomposition explicitly described as a table comparison. [T-3378](../../theories/failed/count-at-entry.md) already shows that choosing completed calls uses later information. No real-time forecast, test of absent response, training, reservation, power claim or progress check. I saw published results and methods, headers and digests before scoring. Checked LOG, open work, the [guide](../../theories/current/coda-choice-summary.md) and #1062. No independent labels added.

## Fixed reconstruction

Use the three files, SHA-256 checks, attribution, date groups, all recorded intervals and strict exclusions in [T-3092's plan](../count-roles/plan.md#inputs-and-split), incorporated here. All views including overlapping S01, S06 and reannotations stay together. Ignore partial dates and use these tags (strict tag and release flag in seconds last).

|Date|Tags after sw|Strict|
|---|---|---|
|2014-04-16|106a b|106a 30655|
|2014-04-24|114a b|114b 23390|
|2014-04-29|119a b|119a 33470|
|2015-03-02|061b|061b 26830|
|2015-03-19|078a b c|078a 35600|
|2015-03-26|085a|085a 34260|
|2015-03-31|090a b|090b 32485|

Within S19A tag and REC (replace sw061b00 by unique sw061b S01 REC at identical decimal TsTo), sort by TsTo then CSV line. For consecutive Focal 1.0 calls P,Q require Q start in (P end, P end + 30 s], comparing float differences. End is float TsTo plus sum of first nClicks−1 ICIs if all positive and present within 40, else plus Duration. At first marked click of Q compare guessing its class from P with copying the Focal 0.0 call A ending latest strictly between P end and Q start (largest line wins ties, abstain if none). Clamp counts to 3 through 8. Keep disagreements only. Reproduce 156, repeat/copy/neither 101/21/34, margin 80 and range 64 to 82.

Repeat on strict subset removing in order alternate tags, any end ≥ flag minus 30 s, any fallback, any S3092L S19A link on either side, P or Q matching another tag's focal that day in count and stored prefix length with every gap differing by <2 ms, and A start ≤ P end. Never replace a removed call. Single recorder clock per trial, no offsets. Pooled A, echoes, attachment, masking, drift, direct arrival and travel time unresolved. No verified listeners, hearing or causal ordering.

## Test and challenge

Freeze every Q in the sample. Within tag, repaired section and unordered offered pair, preserve P class frequencies. Check P and A each occur at most once in their respective columns (stop otherwise). Lock P wherever its line also occurs as Q anywhere in this sample. A is then fixed there too. Enumerate all assignments on remaining rows preserving frequencies, including original, even if cyclic shifts cannot generate them. Compare with unrestricted assignments and with all chronological circular shifts (Q start then line) respecting locks. Score +1 P hit, −1 A hit, zero neither. Sum group minima, maxima and uniform means separately. Count groups and rows with varying margins, show dates and omit March 2. These are exact finite ranges, no sampling inference. Independently check extrema by ranking changes from switching P from high to low. If nothing moves, report lack of contrast. Next seek independent localized exchanges with both orientations and no shared calls.

Run python3 -I experiments/count-roles/linked.py DATA with files named as in the linked plan.

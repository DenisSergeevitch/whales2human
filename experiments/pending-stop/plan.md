# Can the next click still be interrupted?

26 December 2026 · @ormeilu with OpenAI Codex · exploratory audit for LISTEN

The closest result is [T-2506, check 4](../called-over/check.txt) on the same
14 S19A tag dates below (one marked stop in 16 exposures). If its stop
survives with only past rhythm examples and the next B click still pending
when A arrives, it can support a forecast in the catalogue. If it vanishes,
the retrospective comparison cannot supply that example prospectively.
This concerns the **additional check**, leaving the main 485 calls that
clicked on [as published](../../theories/failed/called-over.md).

[T-42](../../theories/failed/overlap-ending.md) requires another B click,
[T-532](../../theories/current/prolong.md) scores from B clicks and
[#3324](https://github.com/DenisSergeevitch/whales2human/pull/3324)
tests a waiting score. Here the question is whether a **marked row ends
at k**, including the identity of the single published exception. We know
these summaries and the older programs. No case scores inspected here yet.
Checked LOG, open drafts and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No fresh reserved sample or new two-source coverage used.

## Data and clock

Use only [S19A](../../SOURCES.md#s19a-retagged-deployment), the Assayag,
Gero, Paradise and Diamant table from DSWP. Verify SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
One tag per date as in [the parent](../called-over/score.py), all rows and
REC segments on its TsTo clock. [Dates and other views](../../tools/encounters.csv)
are one exploratory pool, no training split or unseen test.

| Year | Month-day and tag |
| --- | --- |
| 2014 | 04-16 sw106a, 04-24 sw114b, 04-29 sw119a |
| 2015 | 03-02 sw061b, 03-19 sw078a, 03-26 sw085a, 03-31 sw090a, 04-01 sw091b, 04-07 sw097a, 04-10 sw100b |
| 2016 | 04-12 sw103a, 04-24 sw115b, 05-12 sw133b, 05-13 sw134a |

Bind same-date tags, S01, S06 and possible reannotations or clips together.
Ignore other collections and uncertain joins. No transfer across animals.
A is the next listed start and B the row already underway. No role filter.
Report local Whale labels for exposed stops. [Shared peaks and possible
echoes](../../theories/current/second-voice.md), split trains and missing
tails can imitate interaction. No sample clock, direct paths, attachment,
arrival at B, filtering delay, drift bounds, movement or continuous effort
established here. Zero relative offset on one table clock. Abstain on all
animal assignments. A's first mark is available only assuming supplied row
starts, never a claim that one pulse identifies a coda in live sound.

## Reproduce first

Follow [check.py, steps](../called-over/check.py) including its look-ahead.

1. Add positive finite ICI1…40 in seconds to TsTo successively in binary64,
   stopping at first missing or invalid gap. Sort lists lexicographically,
   stable in CSV order. Drop singletons. Reject a row if any of the last
   60 kept rows started at most 2 s earlier and shares any mark within
   1 ms or passes this echo test. Align either of the first two shorter
   marks to each longer mark in turn (new row first on equal lengths).
   Reject if at one lag at least three and all but at most one shorter
   marks find a longer mark within 3 ms, reuse allowed.
2. B must have at least three marks and count equal to nClicks. Within
   ±15 s of its start, no other kept row span may touch the closed
   ±150 ms opening window. A is the first later kept start within 15 s.
3. At each k from 3 through B length strictly before A, take up to five
   other clear B rows on this tag also reaching k strictly before their
   own A. All corresponding log gaps through k must differ by ≤0.15
   (subtract start before differencing). Order by absolute start distance
   then sorted order. Require ≥3 peers and fraction p ending at k ≤0.2.
   Expected next gap g is the median among continuing peers.
4. Exposed if A starts by L = B[k] + g − 0.150 s in B-relative time.
   Count steps, stops (nClicks = k) and sum p in both arms. Check against
   16/1 and 3484/26 (steps/stops). Identify exposed rows already at
   click k+1 by A, and cases borrowing later examples. Recompute with
   **only** peers starting ≥15 s before B (rank again). This isolates
   dependence on references without changing the retrospective screens.

## Prefix forecast and challenge

Separately rebuild on raw starts, no echo or final-count screen in features.
Retain input row order for simultaneous starts. At B[k], k ≥3, require
elapsed time >0.150 s and <15 s and no other start from B start −0.150 s
through k inclusive. This replaces the whole-span screen. Use the same
prefix and peer rules as above with these new openings and only rows
starting ≥15 s earlier. For this forecast truncate each row to marks
strictly before its own start +15 s. Thus even a peer's final available
mark is past. Require B[k] < L < 15 s from start and no B[k+1] by L.
Use inclusive observations at L. Exposed if a new start arrives in
(B[k], L]. Predict no further listed B mark before the 15 s boundary.
Exclude incomplete rows (reconstructed length differs from nClicks)
from scoring only, reporting them by exposure. A terminal row is an
annotation outcome. Coverage of unmarked clicks is unknown.

Baseline p uses B's rhythm and the same tag's nearby history. Raise p by
0.05 after exposure (the parent's one-in-twenty alternative). Compare mean
squared probability error on identical eligible steps against baseline and
against delaying all entry warnings 150 ms, preserving their spacing
(A by L − 0.150 s, still after k). A useful forecast must reduce both
errors with dates weighted equally and after deleting any one date.
Otherwise retire that rule here. Report each date, pooled counts, all
exposed misses by row and k, and range dropping one date. Zero supported
dates means inconclusive. Check removing marks beyond L leaves decisions
fixed and a k+1 at L removes eligibility. Recount the parent stop and
earlier peer support independently from source lines.

## What could this study detect?

This audit resolves which forecasts require hindsight. It cannot pass a
listener check. Even 16 independent chances at 5% yield probability
1 − 0.95^16 = 56% of even one stop, falling to 34% with half lost.
Dates cluster, attribution and missed stops are unknown. This illustration
is not power for the score rule. Never interpret a loss as excluding a
response. Keep all reserved batches sealed. Reopen with independently
localized arrivals and complete short and interrupted trains.

Replay with Python 3.11+ from the root, using the linked CSV outside Git.

```sh
python3 -I experiments/pending-stop/audit.py "$CSV"
```

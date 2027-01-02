# Does a visible five predict a switch to five?

@ivan-magda with OpenAI Codex · 27 December 2026 · exploratory, before scoring

[Count roles](../../theories/failed/count-roles.md) (T-3092) found 17 matches to A versus 12 repeats when only A offered five on the same seven Dominica dates below, but a cue-specific association should give more switches to five after five than after other counts **within the same section and previous B count** even when we include A=B controls and hide future clicks.

I have seen those published splits, [T-896](../../theories/failed/heard-count.md), [T-3378](https://github.com/DenisSergeevitch/whales2human/pull/3378)'s prefix results, the [guide](../../theories/current/coda-choice-summary.md), header and digest. #3463 asks about persistence one return later. #1801 starts from two fives. Here the rival is spontaneous return to a local favourite. This audit asks whether the apparent exception to poor copying has comparable controls. No independent listener test, absence inference, training or reservation. Checked open work and #1062, no new localized pairs used.

Use only [S19A](../../SOURCES.md#s19a-retagged-deployment) retag.csv, SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856. Use every marked section of one tag per date per [T-3092](../count-roles/plan.md), other views excluded, including S01/S06 and all reannotations. Group by tag map regardless of partial date. Repeated animals possible.

|Date|Tag|Suspected release seconds|
|---|---|---|
|2014-04-16|sw106a|30655|
|2014-04-24|sw114b|23390|
|2014-04-29|sw119a|33470|
|2015-03-02|sw061b|26830|
|2015-03-19|sw078a|35600|
|2015-03-26|sw085a|34260|
|2015-03-31|sw090b|32485|

Within tag and literal REC, order by TsTo then CSV line (header 1). Use only Focal 1.0 (B) and 0.0 (A, pooled). Start with TsTo and add successive positive ICIs one by one in Python float through nClicks or 40 gaps, stopping at first missing or invalid gap. At each B onset Q strictly before flag minus 30 s, keep only marks strictly earlier than Q. Take immediately previous B row P, requiring a visible mark and at most 30 s since its last visible mark. Exclude P with five visible clicks. Select A with latest visible click strictly after that P mark (higher line wins ties), abstain without one or if selected prefix shorter than three (avoid treating one or two opening clicks as a competing coda). Count all other prefixes including unfinished ones. Outcome is Q with exactly five recorded clicks, conditional on a listed return. No inference from unmarked gaps. Use the same recorder clock, no alignment or propagation correction. Retrospective roles and row boundaries are assumed, no waveform, path, attachment, timing error or echo validation. No identified animals or claim that B heard A.

Compare all A-five vs A-other switch fractions, then within tag, REC and exact visible P count use every five/other pair once. Score +1 if only the five case switched, −1 if only the other switched, zero otherwise. Divide sum by pairs. Circularly shifting A-five labels over Q order within each group including zero gives expected difference zero (same label totals and answer totals). Pairs reuse rows. Give counts by date, leave each out and show misses by line locally. Challenge with pairs at most 60 s apart (local history scale of T-3378), also separately drop truncated sw061b. Require positive primary and both challenges and positive after each date deletion to call the direction robust, any nonpositive fails, missing comparisons unresolved. No biological effect bound. Check by cross products of counts. Next need independently localized calls with matched histories on new dates.

Run python3 -I experiments/visible-five/check.py DATA/retag.csv

## 27 December, after primary scoring

Four of eight tied comparisons used literal sw061b00. To distinguish lack of variation from accidental grouping, repeat the entire procedure changing only this REC to its unique [S01](../../SOURCES.md#s01-dominica-dialogues) section starting sw061b with identical decimal TsTo (stop on ambiguity), as in T-3092. Same dates and views, no new outcomes reserved. Verify dialogues.csv against the digest in [that plan](../count-roles/plan.md). Retain the literal decision. This is a post hoc section audit.

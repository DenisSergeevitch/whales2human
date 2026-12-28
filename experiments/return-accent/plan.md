2026-12-26 · @dKosarevsky with Codex · exploratory reuse. Saw S01
examples and outcomes in #235, #245, #247, #275, #278, #282, #290,
#307, #315 and #2401. Only the pinned [S01](../../SOURCES.md#s01-dominica-dialogues)
dialogues CSV. Use all excerpts of 106a,114b,119b,061b,078a,085a,090b
on 2014-04-16,24,29 and 2015-03-02,19,26,31 respectively, one
view per date. No unseen dates, other tags, S19A reannotations or
training across dates. Group within REC, sort TsTo ascending then
CSV line (header 1). Ties are ambiguous. Treat Whale as a local label.
No verified identity, paths, hearing, full coverage or silence.
Also saw #3658 on ordering in these recordings. Check CSV SHA-256
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.

# Does a returning context predict the shape of the reply?

[#158](../../theories/current/partner-switch.md) compared first
intervals after similar prompts. [#1042](../../theories/failed/voice-context.md)
used spectrum. Here remove tempo, allow unlike prompts and require a
return to a previous context after a switch. Partner is shorthand
for a local role immediately before B, never a proven addressee.

For each B start use only its immediately preceding mark X in REC.
Require different roles, both starts unique in REC, lag <=5 s and
all of X's intervals positive with final click strictly before B's
onset. At B onset forecast its first three intervals normalized
by their sum, scoring on reaching click four. Short or nonpositive
prefixes cannot be scored and do not enter history. For each B
keep the ordered set of these scoreable replies. When X differs
from the prior eligible context Y, look back for the most recent
eligible B after X. Require both reference replies to have reached
click four strictly before target start and to start within the
preceding 60 s. No fallback. Forecast the old X shape versus B's
most recent eligible shape. Also compare B's last complete positive
three-gap prefix (any context, latest earlier B onset with fourth
click strictly before target, within 60 s). Include all scored
targets, including overlapping histories.

Use L1 error (sum of three absolute component differences). Average
baseline minus X error over targets per date then equally over dates.
Check drift and local context frequency by all circular shifts of
the eligible X sequence within REC and B, preserving B timings
and shapes. Recompute eligibility. Compare the pooled improvement
against Y with total gain over all shifts divided by total scored
targets over shifts (including zero, i.e. weight shifts by their
opportunity count within each sequence, sum across sequences).
Report individual wins and date omissions. Require >=2 dates,
positive gains vs both alternatives on each contributing date,
pooled gain above rotations. If pooled gain vs Y is nonpositive
on >=10 targets retire this rule on these recordings. Otherwise
a missed gate is inconclusive. No absent responses scored. Verify
separately. Run python3 -I experiments/return-accent/run.py FILE.

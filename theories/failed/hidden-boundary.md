# Do isolated omissions change the comparison by at least a tenth?

T-4557 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**The prediction failed without the largest date.** In the
[S19A table](../../SOURCES.md#s19a-retagged-deployment), consecutive
starts change binary role more often than expected after shuffling
within blocks. A gap over ten seconds begins a new block. A missing
coda could make two blocks look separate and change the relevant
shuffle.

Allow at most one additional start per observed gap and none past
the ends. To erase the excess on 14 dates, fixed blocks need 340
additions. Allow joins and 239 suffice. The expected changes grow
much faster than the changes in the reconstruction. Remove 2 March
2015 and the cost falls only from 207 to 195, a saving of 5.80%.
The [plan](../../experiments/hidden-boundary/plan.md) asked for at
least 10% on both lists. [Splitting rows containing several codas](../../experiments/hidden-boundary/repair.txt)
leaves that decision unchanged.

Keeping 2 March but forbidding joins there raises the cost to 329.
[Sixteen specific gaps](../../experiments/hidden-boundary/README.md#where-an-independent-check-could-matter)
on that date must each contain a missed start for the cheapest
239-addition scenario to work. At 306 additions any one of those
gaps can be left alone. A check against continuous audio would need to
cover all possible bridge times and account for detection errors.
The [mapped S07 audio](../../experiments/hidden-boundary/audio.md)
reaches part of only one of the 16 windows. These data cannot tell us
that whales took turns.

[Results, evidence limits and replay](../../experiments/hidden-boundary/README.md) ·
[Earlier test allowing clustered losses](../current/hidden-intervals.md) ·
[Choosing a comparison](../current/chance-summary.md)

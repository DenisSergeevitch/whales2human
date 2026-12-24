# Does the runner-up tell us when to withhold a name?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[#609](https://github.com/DenisSergeevitch/whales2human/pull/609) tested
absolute distance. We have seen its profiles, ranks, threshold failures
and sensitivity checks. [T-166](../theories/failed/remote-voice.md) used
two fixed limits on a remote three-click prefix.
[#592](https://github.com/DenisSergeevitch/whales2human/pull/592) used
five-click timing. Here test **every** common acceptance rule that favors
a closer winner and a more distant runner-up on the wearer's own tag.
A stranger could land near an isolated reference. Can such a rule keep
at least half of return queries correct without ever giving a wrong name?

1. Reuse the screened ten-coda comparison in #609. On all previously
   studied [S19A](../SOURCES.md#s19a-retagged-deployment) dates take
   named focal credits with valid ID, the 30 s release guard in dive.py
   and at least three positive finite IPIs except 65535 in the first
   min(nClicks,40) fields. Exclude both sides of any same-day, other-tag
   focal pair with equal count and all gaps within 2 ms. Require complete
   gaps for this veto. Use the first ten remaining series by tag time
   (CSV order breaks ties), abstaining if fewer. Compare the median
   of coda medians, their median absolute deviation and median within-coda
   absolute deviation from each coda median, by summed absolute distances.
2. After batch annotation, rank the earliest qualifying enrollment per
   name on strictly earlier dates. Abstain on ties or under two names.
   Score each deployment once. A mistake includes naming any first
   appearance or misnaming a return. Also hide each returning name
   and rerank, counting these errors separately. These are paired
   challenges, never additional encounters. No listener, behavior
   forecast, independent caller verification or fresh test dates.
3. Let x and y be nearest and second distances. A correct choice forces
   every mistake with x no larger and y no smaller. Count the maximum
   possible correct accepts forcing no errors. Contrast x alone, x/y
   alone and the whole monotone class. Also count the fewest errors
   forced at each attainable target of at least k correct returns.
   These are hindsight bounds. Show the fixed rule 2x ≤ y for context.
   Inconclusive below four returns, three returning names or six new
   queries. Require at least half the returns at zero errors and a strict
   gain over x alone to keep the proposal.
4. Show witnesses, support and rebuilt bounds omitting each qualifying
   date. Repeat with median alone and with first appearances and
   unmasked errors only. To check library size, compare each masked
   return to the same query after deleting each single wrong name
   instead. Count by return. Verify independently on the same source.

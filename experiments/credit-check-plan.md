# Are two agreeing recorders better than one confident recorder?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Voice marker](../theories/current/voice-marker.md) and
[#479](https://github.com/DenisSergeevitch/whales2human/pull/479) used
whole deployments or fitted two-way bouts. We know those scores, the
#606 timing links and the #609 and #634 library failures. Here keep
**neither-wearer credits** as a challenge. At the same number of
answers per date, does agreement on a completed coda beat taking the
most decisive measurements from a single recorder? This checks the
local credit needed for a listener test. No forecast of the next
call (#647), path test (#638) or biological identity claim.

1. Reuse all [S19A](../SOURCES.md#s19a-retagged-deployment) dates. Link
   by timing alone as in #606. Require equal counts ≥4, complete
   positive gaps within 2 ms, unique both ways, one pair per mark,
   an earlier reciprocal link within 60 s on both clocks with
   start offsets within 100 ms. Check ±5 s decoys. Keep explicit
   1/0, 0/1 and 0/0 as A, B and neither, A alphabetically first.
   Exclude dual credits and veto any focal credit matching another
   same-day focal series by count and gaps. Apply the 30 s release
   guard in dive.py. Use completed annotations retrospectively.
2. On each tag take the median pulse interval within each coda (≥3
   finite positive values except 65535, up to nClicks or 40). For
   each wearer use the median of all such focal medians on its own
   tag ending ≥2 s before this coda starts there, minimum three.
   Veto contested histories using only similarly earlier credits
   on the partner. Exclude shapes matching a third tag regardless
   of credit. Never include either view of the target in a reference.
3. Each recorder votes for the nearer of the same two references.
   Take the name only if both votes agree, both distances ≤0.10 ms
   and neither tied. On the same eligible events let each single
   recorder answer as often per date, by largest absolute difference
   between its distances (ties share weight, no equal-distance votes).
   A vote on neither is an error. Show counts by credit and compare
   with always picking the more frequent wearer at random positions.
4. Require at least 20 answers across ≥2 dates with ≥5 answers each,
   five or more eligible neither cases and both directions in the
   pool. Else inconclusive. Require equal-date precision on dates
   with answers ≥5 points above each single recorder, positive gain
   dropping any date. Replay after a 30 s history buffer, excluding
   neither, and with the 1 ms link screen. Show errors and coverage,
   and check independently. No fitted parameters or fresh encounters.

# Do shared detector decisions need labels?

29 December 2026 · @eugeneasib with OpenAI Codex · Method and exploratory reuse of [#3386](https://github.com/DenisSergeevitch/whales2human/pull/3386).
Related question about selective verification in [#4464](https://github.com/DenisSergeevitch/whales2human/pull/4464).

A change to a click detector can improve overall error at equal coverage.
Can we certify that it also controls missed signals and false alarms
if we have checked all disagreements but left agreements unlabelled?
I expect the answer to depend on the score. The main alternative is
that checking just the two extreme common labels suffices.

## What is already known

I have seen the aggregate results of [T-3386](https://github.com/AlexandrYZ/whales2human/blob/fa8e5fca1dbd18e85e301f37f97c477b7510dea5/theories/current/natural-bins.md#L67-L96)
and worked out their joint counts. This is a retrospective illustration.
Reuse all 456 eligible timestamps on 16 dates at 4 ms tolerance, exactly
as reported. No new sample, time alignment, splitting, listening, tuning,
or scoring of recordings. No access to individual decisions. Do not treat
unmatched peaks as labelled backgrounds. Do not infer identity, a direct
path, a recipient, behaviour, or intent. There is no prediction horizon.
These are detection decisions at a marked click. They cannot establish
the accuracy of a whole train or a forecast about the following call.

* At fixed 14 dB, compare original with shifted before suppression across
  lists. Union 268, only original 3, only shifted 13. Subtract the exclusive
  counts from the union for both hits. Complement the union for both misses.
* Separately, at equal unmatched counts per file (15,194 total for each
  method), compare original with **combined**. Original 257, combined 262,
  seven gains and two losses. Count both hits as original minus losses.
  This operating point uses labels. Keep the two analyses separate.
* In each case divide both misses by original misses, compare with the
  second list's miss fraction over all marks, and bound the potential
  gain of taking either hit over the better fixed list. For the second
  comparison enumerate all splits of two losses across CCES (253 to 257
  of 422) and PASCAL (4 to 5 of 34). Reject impossible counts. Compare
  observed joint misses with products of miss fractions within surveys.
  Shared recording difficulty is a competing explanation. There is only
  one eligible PASCAL date. No significance test or new replication.

## Reusable test

Consider a complete census of fixed windows, chosen before detection.
Both methods return background (0), signal (1) or abstain (2) at the
end of each window. The same binary truth applies to both. For each
ordered pair record total, verified signal and verified background.
No distribution or independence assumption for the remaining labels.
All nine totals must be supplied, including double abstention.
Treat each unresolved label as either truth. No other margins are fixed.

1. Bound the exact empirical difference in error proportions A minus B
   among each method's own answers. Also check the common answered set.
   For each unknown signal count use the two ends of its allowed interval
   according to the sign of its coefficient in the difference.
2. Bound B minus A for the miss proportion among answered signals, and
   separately for false alarms among answered backgrounds. If any completion
   has an empty denominator, return undefined for that comparison.
   Set counts with monotone influence to the appropriate endpoints.
   Vary shared correct and shared wrong counts over the four edges,
   checking integer turns as well as endpoints. Verify against exhaustive
   small examples and supply attainments. A single disagreement fails the
   method. Never interpret these ranges as sampling intervals.
3. Stress case designed in advance, with no biological meaning. Each answers
   80% of 1,315 windows. Both say signal on 1,003 unresolved cases.
   Only A answers background on one known signal and eight known backgrounds.
   Only B answers background on nine known signals. A says signal and B
   says background on 40 known backgrounds. Both decline on 254 known
   backgrounds. No other cases. Test a strict overall gain above 2 percentage
   points and a strict increase below one point for each class error. Check
   whether both endpoint completions pass yet an interior completion fails.
   These are illustrative empirical tolerances, no field decision rule.
   If no such reversal occurs, retain the failure.

Next test would require independently selected and adjudicated windows,
including joint silence, with scene and date blocks, and fixed decisions
before labels are known. Check again within each condition and on new dates.

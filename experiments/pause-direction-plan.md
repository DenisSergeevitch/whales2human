# Which end of the other coda was slower?

@weals-theater with OpenAI Codex · 2026-12-21 · before scoring

[Shared rhythm](../theories/current/shared-rhythm.md).
[#465](https://github.com/DenisSergeevitch/whales2human/pull/465)
and [#516](https://github.com/DenisSergeevitch/whales2human/pull/516)
suggest a fragile shortage of wearer starts soon after another
coda ends, after allowing for the wearer's own cycle. Condition on
an actual ending and a known next start. Does the wearer wait longer
when the other coda's last gap is the longer of its two outside gaps?
That can vary even at identical count, duration and unordered gaps.
Mean tempo at fixed count merely recodes duration (#254, #274).
Unlike #537, use wearer labels and neither require nor predict the
other role's return. The recordings and related results are familiar.
Exploratory, including all transfer dates. No inference about intent.

## Who can enter?

- Use Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment),
  grouping tags by day of year (first five Tag characters in this
  release), excerpts by REC. Development days 106,114,119 (2014),
  061,078,085,090 (2015). Later 091,097,100 (2015), 103,115,133,134
  (2016). Transfer separately to Gubnitsky et al.
  [S04](../SOURCES.md#s04-may-recordings) May 20 and 23, 2018 (140
  and 143). Use each of the 27 first worksheets as its own excerpt.
  For both sources score excerpts only with all Focal labels 0 or 1.
  Use recorded onsets, reconstruct ends by summing positive gaps
  (May arrival times, S19A Duration fallback only for activity).
- Screen all rows including unlabelled ones and S04 sw140b 19,21,26
  (screen only, #516). Dispute each wearer mark matching any same-day
  other-tag row of equal count with all gaps within 2 ms inclusive.
  Compare complete vectors only. Use neither disputed wearer origins
  nor disputed targets. Do not skip a disputed target to find another.
  Also stop S19A at the W02 release guards in dive.py minus 30 s
  (i.e. the same 30 s buffer, by onset). Flag these exclusions.
- In start order (row breaks ties), consider every adjacent wearer W
  then nonwearer N. Require unique start times for W and N, complete
  W with ≥2 clicks and N with ≥3, all N gaps ≥1 ms (measurement
  guard after #537). Require N onset ≤8 s after W onset. Allow overlap,
  but require W and every earlier call to end by N end. At N end
  +250 ms, require no further start through that landmark. Early
  starts are a separate tally. This cut follows #465's reported
  immediate excess. Boundaries are known offline only.
- Score log seconds from N end to first subsequent marked wearer R
  in the excerpt if within 8 s, unique onset, complete, undisputed,
  before release guard. Intervening nonwearers after the landmark
  are allowed. Each target can occur only once. Retain marks through
  2 s as a descriptive subset. Missing R is unscored, never silence.

## Two clocks and one bit

Fit linear ridge with unit penalty on standardized slopes, sum of
squared errors, training population SD, constant features zero,
unpenalized intercept. History and unordered rhythm columns:

1. At N end take log seconds since W end (floor .001 s), its positive
   part above log(3), log seconds since W onset, W duration and
   W click count (both logged), and whether N starts before W ends.
2. Log seconds between W onset and the preceding wearer onset within
   30 s before W, zero and a missing flag if absent. Use all labels
   for past context even if disputed. Add log(1 + count) of wearer
   and nonwearer starts separately in [N onset − 30 s, N onset).
3. Log N duration, log(N click count − 1), log smaller and log larger
   of N's first and last gaps. This includes mean pace and both ends
   without revealing their order directly.

Add only sign(last gap − first gap) in {−1,0,+1}. Expect positive
slope. Compare squared log errors with and without this bit on each
held-out development date, averaging dates equally. Report predicted
wait for the reversed gaps on each held-out row by negating the
bit only at prediction, keeping the fit and baseline features fixed.
This tests sensitivity of the rule, not actual reversed sounds.
Also count natural comparisons. Within date, tag and N click count
match opposite signs with both sorted outer gaps and duration each
within a factor 1.25 and elapsed since W end within 0.5 s. Greedily
take smallest absolute elapsed mismatch first (tie by positive then
negative N row key of excerpt and line), no N reuse. Count longer
observed waits on positive examples. Fewer than ten pairs on three
dates leaves that comparison unresolved.

## Decision and challenges

Need ≥30 scored development trials on ≥4 dates with both directions
represented on ≥3 dates. Otherwise inconclusive. Require baseline
minus augmented error ≥.002, positive on a strict majority of dates
and after omitting each date and refitting all folds, positive slope
on all development data and lower error than reversing the bit.
Retire on any primary failure. Never select an alternative cutoff.

Rotate the bit forward one trial within excerpt, wrapping in onset
order (retrospective decoy). Separately refit excluding W/N overlap,
intervening nonwearers, any W/N/R reuse (earliest N first per excerpt),
and cases missing either W or N IPI or within 0.10 ms of one another
(median positive IPI per S19A row, S04 IPI column, #71 and #465).
Repeat including sub-ms N gaps. Check whether zeroing out all N
rhythm features already wins. Keep all versions.

Freeze before transfer. Apply development fits unchanged to the seven
later dates and May, separately omitting sw140b 27 and sw143a 8
together as a sensitivity. A lead must beat rotation, keep positive
gain on overlap-free and IPI-separated development cases and both
transfer panels including each May date. No promotion from a secondary
result. Check identities, forecasts, exclusions and counterexamples
independently. Excerpts can share encounters, other animals may pool,
and no travel-time, source localization or continuous coverage is
assumed. Conditioning on a future start changes the population. This
cannot measure the probability of answering or confirm the shortage.

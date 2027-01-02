# Does an inter-receiver waveform margin reject outsider calls?

Exploratory local follow-up. [Lagtag](id-lagtag.md) reported 244 pooled
calls including 216 hits and 24/122 outsiders on three reused transfer
dates, five pairs and 19 multi-link windows. The [seed gate](id-lagtag-gate.md)
used local spectra. [Delayfusion](id-delayfusion-receiver-plan.md) tested
early-to-late waveform comparisons within a receiver. #2324 compared
simultaneous waveforms across receivers for missing marks on another grid.
Here the question is refusal among fixed #1631 calls via the cross-receiver
contrast against every rival lag. No reclassification or extra input stream.

Reconstruct the pooled timing decision from #1600 marks using #1631's
20 s grid, 51 s correction, links and annotations. Verify denominators and
hashes. Use all 408 transfer queries including unissued cases for coverage.
For each issued call rank by the #2324 maximum absolute Pearson correlation
(channel 2, 16 kHz, 4th order Butterworth 2–7.2 kHz zero phase on 100 ms,
10 ms starting 2 ms before the A mark against B at the predicted lag ±10 ms)
minus the strongest rival's same statistic. Ignore later track membership
in ranking. Compare to the timing gap (nearest pooled B residual at best
rival minus that at winner), winner correlation alone and placebo margins
shifting all B excerpt centers by ±500 ms separately, holding calls fixed.
Do not suppress nearby lag alternatives. Flag overlapping searches (≤20 ms).
Check all excerpts and stop on incomplete data.

Keep floor(half the calls) per file for each ranking, ties by earlier query
and input position. Report kept and dropped hits, outsider and represented
errors per date, block support, date omissions, and unfiltered refusals.
Require fewer outsider acceptances and more hits than timing and both
shifts overall and after each omission, with #1631's 5% outsider,
90% precision and 30% represented recall ceilings/floors assessed separately.
Do not tune the budget. Automatic tracks and repeated calls are dependent,
not independent animals, source verification or a deployment test.

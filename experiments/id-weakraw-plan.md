# Does fixed waveform review survive ungrouped receiver peaks?

Reuse only #1631's 408 original transfer queries. [Lagtag](id-lagtag.md)
gave 216/244 hits with late pooled marks, 184/234 with top-eight peaks
per file second and 90/149 with dense channel 2 peaks. Its spectral gate
compared seeds on one receiver. [Delayfusion](id-delayfusion-receiver-plan.md)
used early-to-late similarity within a receiver. [#2327](id-weakrecover.md)
reviewed only pooled calls via simultaneous waves. Here substitute the
two frozen ungrouped late streams separately. Keep the early linked
tracks, all query marks and every other input fixed. No interior
substitution where no raw streams are supplied.

For each stream independently require exactly one linked lag with a B
event within 160 samples inclusive. Never change that assignment.
Rank each file's calls by #2327 winner correlation, its margin over
rivals, timing gap or negative absolute winning timing residual. Repeat
both wave ranks at ±500 ms on the same calls. Ties use earlier A sample.
Keep floor(half) per file separately and then the smallest such quota
across the three streams per file, from each stream's own calls. Also
restrict to queries issued in all three, keeping floor(half) on this
intersection as a sensitivity check. Keep original denominators for
all coverage. Show outsider errors, represented errors, lost hits,
initial and review refusals, dates and omissions. Check original 90%
precision, 30% represented recall and 5% outsider rate on own volumes.

Require more correct calls and fewer outsider calls than both timing
rules and both respective shifts overall and after omitting each day,
per waveform method, at own and common quotas. Ties do not pass.
Compare each against pooled at the common budget. No model selection
or extrapolation to source identity. These queries are reused and
depend on the automatic offline tracks and the original clock model.

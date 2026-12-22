# Could uncertain credits carry the turn forecast?

[T-429 · #453](https://github.com/DenisSergeevitch/whales2human/pull/453)
· @weals-theater with OpenAI Codex · 21 December 2026 UTC

Exploratory sensitivity of the original 769-case comparison at
`f9ca1d5f`. We know both signs, all movement results, the cross-tag
screen and [@siriusfreak's analysis of a different timing question](https://github.com/DenisSergeevitch/whales2human/pull/465#pullrequestreview-6435447504).
[@abarsegov's audio check](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7904556802)
could not assess any of the close matches there. We have not yet
joined pulse distances to these forecasts. No new observations.

At a series credited to another voice the original forecast reduced
the wearer's expected angular path rate in seconds 2–4 by 10%.
A series made by the wearer could instead predict its own movement.
**Prediction:** excluding all calls resembling the wearer's pulse
spacing erases the positive gain on the corrected path measure.
Reject that prediction if the remaining equal-date gain is positive.
If an entire date is lost or fewer than 100 cases remain, call the
comparison inconclusive. Similar-sized companions could genuinely be
calling. A distant match cannot verify a caller either.

1. Use [S19A](../SOURCES.md#s19a-retagged-deployment) and the two
   [#453 reconstructions](turn-path-plan.md) from the original
   [S06 v2](../SOURCES.md#s06-depth-and-posture) files. Freeze the
   original histories, forecasts, corrected sign and all 11 dates.
   Rerun the case exports and require their original SHA-256.
   Use the exported six-decimal path rates at onset and six seconds
   earlier. Gain G is squared log1p loss of the matched median minus
   that of 90% of it. C is G minus the earlier gain. No refitting,
   relabelling history, admitting new cases or changing the first
   sign's failure.
2. Follow [#71](../theories/current/voice-marker.md). Median of positive
   IPI1–40 in ms except 65535 per series, then median over at least
   ten usable Focal=1 series on the tag. Near means within 0.10 ms
   inclusive, using decimal data. Keep missing values as unknown in
   the primary exclusion. Also show far alone. Use the full tag and
   completed calls for this retrospective check only.
3. Show counts and scores by date, influence of each date omission,
   later dates, and the original one-sided date sign tail for C.
   Compare the retained G to 10,000 uniform draws retaining the same
   counts within each date (seed 453). This describes selection, not
   a test of independent calls.
4. Could **some** subset of near cases erase G even if removing all
   cannot? Find the smallest number of deletions that makes G
   nonpositive, keeping at least one case per date. Repeat for C and
   allow unrestricted deletions as a benchmark. For each date and
   budget, deleting the largest eligible contributions minimizes
   the retained mean. Minimize the sum of date means over allocations
   of each total budget. Print the previous and crossing bounds and
   a witness by S19A line. If no crossing, report the minimum.
   These bounds exploit observed errors. They estimate neither a
   mislabelling rate nor an animal's response. Check against a
   second calculation from the independent case export.

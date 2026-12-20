# T02 · Check the simple rival after the first result

**2026-12-20 · exploratory sensitivity only, same dates.** In the
[frozen test](recipient-pace-plan.md) the two fitted models both lost to
repeating the wearer's last opening. On 114 returns, date-mean absolute errors
were 99.8016 ms (history), 98.1129 (add cue) and 51.1192 (repeat). The gain
was 1.6887 ms against a 5 ms target; local rotation tail 492/1000. This
retires the planned forecast. The scores and verdict stand.

Could a simpler use of the cue have substantially improved the strongest
baseline here? Bound the **best possible in-sample saving** from moving a
constant fraction `w` from the last wearer span towards the incoming span,
`0 ≤ w ≤ 1`. Include exact repetition and full copying. Absolute error is
piecewise linear: check both ends and every point where a prediction would
equal an observation. Then allow a different best fraction for each date,
an even more generous bound. Use the same date weighting, cases and controls
(omit each date, lag, interleaving and alternate instruments). Compare with
5 ms as a scale only. Use no result to select a new forecast.

This diagnostic deliberately gives the best blend access to the answers.
It can rule out a large gain for this family **on these rows**. A gain under
these favorable conditions would need a separate prospective test. Neither
outcome measures what a listener heard.

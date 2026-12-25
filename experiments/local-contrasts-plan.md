# Can the seven sparse cues be distinguished inside a recording?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Earlier counts and losses are known. [#946](https://github.com/DenisSergeevitch/whales2human/pull/946)
found four to eight dates with varying cues in five role 2 panels.
[#947](https://github.com/DenisSergeevitch/whales2human/pull/947)
found an earlier median crossing gain, losses on additions and both
May dates, and few maxima. These studies used whole dates as donor
pools. Different recordings on the same date may capture different
animals, activity or annotation practice. We have not inspected the
local contrasts below. There are no unused dates here.

Keep S19A role 2 and S58B, timing, assignment and two-case date
rules from #946. Condition at A end on B as the next marked return
in P's slot. Expect more first-to-last gap order reversals with
more crossings of P's median pulse spacing at A. For five-click
wearer A expect longer log waits with disagreement, larger increases
in log second/first gap ratio with isolated centre, more three-click
B calls with late switches, and both opening gaps to increase more
often with adjacent minority labels in 3–2 splits. For #947 keep
both gates and S04 as a separate check. At B click three given four,
predict B gap three above P's opening median, or above B's first
two gaps, from the corresponding binary event at A. Keep disputed
credit exclusions. Timing and caller slots are conditional annotations.

Enumerate **all** distinct pairs of triples with different cue values
on a date. Count how many share a tag and recording (sheet in May),
then require six distinct source rows. Report the ceiling on dates
with both cue and target contrast in such a pair, even allowing the
choice to use outcomes. For #947 additionally require the same
end gate status within opening pairs as a sensitivity. These are
coverage counts only. Never select scoring pairs by target.

For scoring take just one eligible local pair per date, closest
A starts then recording and source lines to break ties. Score both
members even for constant outcomes. Train as before on **all** other
qualifying earlier dates. For labels and pulse use #946 original
histories, for #947 use smooth history with and without A's event.
Compare adding the cue against history, training prevalence or
median, zero for the opening asymmetry change, and swapping only
the added scalar within this pair. This last diagnostic breaks
local pairing and may give an impossible combination with history.
Ridge 10, free intercept, training scaling, clipped Brier or absolute
error. Average within each pair then equally over dates. Never train
on May. Report losses, misses, omissions, date counts and 9,999
resamples of fixed date losses (seed 44946). Recount the contrasts
and check scores separately.

Can any cue even supply five earlier dates with both contrasts?
That is a necessary design target here, not a general power rule.
Fewer rules out that design on this sample. Keep original sparse
claims open. Otherwise require five such dates among selected pairs,
positive mean coefficient and at least 1% lower loss against every
control with positive omissions and lower 95% bounds to motivate
a fresh test. A supported selected panel losing to any control
fails this version. Otherwise inconclusive. Show May separately.
No hearing, distinct identity or independent replication follows.

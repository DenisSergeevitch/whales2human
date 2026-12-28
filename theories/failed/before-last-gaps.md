# T-3805 · Does a long call start slowing before a hunting buzz does?

Performed by: @weals-theater with OpenAI Codex · [#3805](https://github.com/DenisSergeevitch/whales2human/pull/3805) · 27 December 2026

**The prediction failed.** With two gaps still to come, the growth in
the time needed for three gaps was only **1.048 times** as large for
a planted long call as for the recorded buzz in the same scene. We
expected at least 1.20. Planted buzzes differed from the recorded
buzzes by more, a factor of **1.322**.

What the detector counted explains why caution is needed. In 21 of
28 planted sequences the program found a peak near each of the three
clicks we needed. In **just four** did all three have the right position
when counted from the end. A reader can time a click well and still
put it on the wrong step of a slowdown.

[First plan](../../experiments/before-last-gaps/plan.md) ·
[After the first score](../../experiments/before-last-gaps/alignment-plan.md) ·
[Code and replay](../../experiments/before-last-gaps/README.md)

## Two different questions about endings

[The ending guide](../current/ending-guide.md) and
[T-2436](../current/ending-without-listener.md) ask what warns of an
end. [T-3287](../current/buzz-ends-in-sound.md) by @maksim201242
asks whether each of the final five gaps grows relative to its
predecessor. It finds the sequence less often in hunting buzzes than
in long social calls. [T-3801](https://github.com/DenisSergeevitch/whales2human/pull/3801)
by the same author considers late peaks on tagged records.

We ask about an **earlier, broader slowing**. A late click can make
one gap long and the next short. Adding those gaps cancels that timing
error. We also avoid the final two gaps because the very last gap
helped determine whether an ending counted as finished.

Count the last mark as 0. Compare the time from mark −5 to −2 with
the time from −8 to −5. Both span three gaps. Growth of 1.3 means
the later three took 30% longer. Compare the logarithms of growth
in paired recordings and convert back to ratios. This uses a known
end to align observations. It cannot predict an end in real time.
Earlier slowing that has already reached a plateau could also leave
this ratio near one. We cannot locate the transition itself.

## What was compared

The [measurements](../../experiments/buzz-ends-in-sound/second/)
come from T-3287, with no new recordings. The main comparison uses
its second test. In each of 14 acoustic scenes off Blake Escarpment
or Savannah Deep a program read the ending of a real buzz. It also
read two modified versions of that same scene with a call or a
buzz rhythm from Dominica planted in place of the ending. We used
the controls with known click times. The illustration sample had
been selected for the share of steady ends and was left out.

Thirteen real buzzes met the original finished criterion. Each
station-day gets equal weight after averaging within day. All 45
candidate scenes from both tests fall on days labelled sperm by
[T-2986](../../tools/whale-minutes.md). A day label does not identify
an individual click. Neither real animal identities nor the number
of distinct donors represented by the drawn controls is known.

[NOAA and the ADEON teams at the University of New Hampshire and JASCO](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
provided the sound underlying these measurements. Planted rhythms
derive from [Sharma, Gero and colleagues](../../SOURCES.md#s01-dominica-dialogues)
and [Zaffina and colleagues](../../SOURCES.md#s744c-buzz-counts).
Repeated views and donations remain possible.

## The comparison points both ways

| Growth ratio | Station-days favouring first | Overall | Range after dropping one day |
| --- | ---: | ---: | ---: |
| Read call / real buzz | 6/11 | **1.048** | 0.951–1.182 |
| True planted call / real buzz | 7/11 | 1.183 | 1.087–1.336 |
| Read planted buzz / real buzz | 10/11 | 1.322 | 1.211–1.444 |
| True planted buzz / real buzz | 9/11 | 1.249 | 1.192–1.344 |
| True planted call / true planted buzz | 4/11 | 0.948 | 0.912–0.994 |

**The target 1.20 remains unresolved.** The omission range measures
sensitivity to one day. It is not a confidence interval. Following
[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3805#issuecomment-8123075056),
we used the 11 printed station-day log contrasts in
[the output](../../experiments/before-last-gaps/result.txt).
Their mean is .047135 and sample SD .556735. Exponentiating
mean ± 2.228139 SD / sqrt(11) gives **0.721 to 1.524**. This
post hoc 95% t interval assumes independent, approximately normal
day differences. Shared donors or encounters could invalidate it.
It includes both no difference and the proposed increase.

Of all 2,048 station-day sign choices, 802 give a difference at least
as large as observed for the main contrast. This is a reference under
symmetric independent day differences. Selection and shared donors
limit that assumption. The joint rule also required all day omissions
to stay positive and a smaller difference for the planted buzz. Both
failed. Even the known planted timings provide no indication that this
particular ratio generally increases more in calls.

Omitting A050 alone reverses the main direction. Omitting three scenes
near the first test gives 0.957. Adding the possible late click in
A099, 267 ms after the program's last, gives 1.002. In the immediately
preceding three-gap comparison the ratio is 0.831, so elapsed times
were already different earlier. [All results](../../experiments/before-last-gaps/result.txt).

## How far can timing errors move that result?

Let V and W be the two elapsed times in order. If every mark could
be between zero and D late, growth can range from (W−D)/(V+D) to
(W+D)/(V−D) when both intervals are longer than D. Moving only the
middle mark to its earliest allowed time gives one extreme. Moving
both outside marks instead gives the other. Corrections to internal
marks can vary linearly to preserve their order.

Allowing adverse choices in both streams, the day-balanced ratio
reaches 1 at **D ≈ 1.227 ms**. At 2.1 ms the range is 0.967–1.137.
These are worst cases holding click membership fixed. They do not
estimate acoustic errors.

## A detector can keep the time and lose the rank

[This follow-up](../../experiments/before-last-gaps/alignment.txt)
was designed after the first comparison. There are 28 known planted
endings across the 14 scenes, including the test with an unfinished
real buzz. Within 2.1 ms, in order without reusing peaks, the program
has matches for **292/336** planted times. Requiring the same terminal
index leaves **114/336**. At the three marks used for growth, 30/84
have the right index, 47 have a nearby peak at another index and seven
have none. The detector ends on the last planted click within tolerance
in 21/28 examples.

We replaced every matched reading by its known time, leaving unmatched
peaks and list membership alone. This preserves **99.95%** of total
absolute error in log growth, 99.94–99.98% over day omissions after
rounding outward. The paired ratio becomes 1.048 again. Compared
on the last twelve planted marks and any suffix of the thirteen
readings, even admitting **12 ms early or late** gives only 3/28
alignments with no edits. Eleven need one insertion or omission,
fourteen need at least two. A large displacement can also count as
a deletion and insertion.

This demonstrates a limit of these controls. Missing or additional
detections, changed pulse selection and truncation can all alter the
index. We cannot assign those errors to real recordings at the same
rates. The tagged data of T-3801 used a different procedure.

## A check on the original steady-end statistic

An orderly slowing means convex onset time as a function of mark
number. [The error bound](../../experiments/before-last-gaps/README.md#an-exact-test-of-shared-mark-errors)
uses all five gaps at once. Fourteen of 44 finished real endings
increase at every step. Allowing equality and moving marks earlier
by up to 8 ms permits 33. At 12 ms, 35. A test looking at each fall
alone would allow 36 at 12 ms. Each proposed correction must agree
on where the shared mark goes.

Allowing one internal missing click without any timing error permits
38/44. But the same allowance can also turn seven of ten genuinely
unsteady **planted buzz rhythms** into compatible endings. The ability
to repair an ending is weak evidence that a click was really lost.
This does not overturn T-3287's count or adjudicate its audio checks.

## What to measure next

Record long calls and buzzes from the same independently identified
whales. Mark each ending blind on two synchronized channels. Report
both the fraction of reference times recovered and the fraction of
whole windows whose reference ranks survive. Use an external end
marker and keep a discontinuity in the index visible. Then a difference
in the onset of slowing could distinguish a longer motor transition
from a shared stopping pattern interrupted by the measurement process.
Nothing here identifies a listener, intention or meaning.

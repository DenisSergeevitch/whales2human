# T-1000 · Implementation choices and audit trail

[Plan c9c0910](https://github.com/Waland2/whales2human/commit/c9c0910dbf4b47f2e83d27f7d48161deef0a1483)
· [PR #1000](https://github.com/DenisSergeevitch/whales2human/pull/1000)

## Before either score

The two named pairs' later marks still fall in the same second by direct
inspection. Four WAV headers agree with their proposed durations. Input
checks found missing intervals, including line 396. Use the later of
reported and reconstructed ends for blocking incomplete rows only.
Use original gap precision for the 2 ms match. Screen unsafe intersections
tag-wide. The ±15/30 ms checks also search tag-wide. For the recent
activity strata count earlier starts in the block, including only safe
rows. For the lead placebo use (t, t + 1 s]. Each date is one tag. Keep
even dates with no varying cue if there are scoreable returns. Re-seed
per panel and use one common shift per block for all voices.

For the stereo comparison use A's click nearest B1 as the anchor. Learn
A exemplars from the same offset on its other clicks and B exemplars
from B2 onward. Omit exemplars within 2 ms of a competing marked click.
Check shared samples around the crop-implied offset (±1 ms). Use B's
clip for B and A's for A. At each center take the largest summed absolute
amplitude within ±0.5 ms. Compare the two channels together by normalized
dot product (zero outside the window). Vote B only if its best score
exceeds A's. Compare a parabolically interpolated cross-channel delay
to the train medians, requiring ≤2 µs to the winner and >4 µs to the
other for a directional call, borrowing the scales from #914.

Hold out each A exemplar, then add each later B exemplar to that A
peak-to-peak without amplitude scaling. Hide both exemplars used for
the mixture from the template banks. Use the **correlation** vote for
these controls. Require ≥2 exemplars per bank and ≥80% correct both
for A alone and for A+B to interpret a directional template choice as
distinguishing a mixture. These are sensitivity checks on these clips,
not independent trials or a limit on fainter arrivals. An A-like pulse
alone never establishes a missing B. Keep both starts in the bounds.

## After development, before later dates or audio scoring

[First scorer e81852b](https://github.com/Waland2/whales2human/commit/e81852b1)
gave +0.002175 nats per return across seven dates against +0.005
required. Even the best 30 ms reassignment gave +0.003595.
Activity matching gave −0.006882. Retire doubling as planned.

Is the factor too large? As a diagnostic, maximize date-mean gain
on the unchanged development marks over constant multipliers ≥1.
Use concavity in log multiplier and bisection. Apply that **one** fitted
factor unchanged to the later panel. No reselection, no change of
verdict. Also bound the best possible development gain if the factor
and disputed starts could both be chosen in hindsight. On the same
assignments as before, compute maxima by group over starts at each
log multiplier on [0, 8] in steps of 0.002. Bound interpolation error
using absolute curvature ≤1/4 per return for each fixed assignment.
Check every assignment is declining in aggregate at 8 by summing
maximum slopes. Report the range of observed joins and excesses over
expected across assignments too. These are measurement sensitivities,
not new predictions. No new cues or cutoffs.

## Freeze before the later panel

The unaltered development marks gave a fitted multiplier of
**1.48267422** (+0.00544464 nats). Apply the unrounded value.
It is estimated on development data and cannot replace the planned
factor of two. On development, even choosing both the timing and
multiplier after scoring gives at most 0.005746 at 15 ms and
0.006294 at 30 ms.

## After the later scores and the two template tests

[7e49e1b](https://github.com/Waland2/whales2human/commit/7e49e1b3)
gave +0.039356 for doubling and +0.024750 for the development fit
on the separate seven dates. [a4701f5](https://github.com/Waland2/whales2human/commit/a4701f5f)
favored A at 43 and abstained at 141 (0/10 mixtures detected).
Two limits warrant retrospective checks. No new forecasting rule.

1. Could even the *whole* B call have A's pulse signature? As a source
   sensitivity, rebuild comparisons on surviving pauses only. For each
   call use the median of at least three positive IPI1–40 values other
   than 65535, on the [#403](../theories/failed/size-reply.md) grids.
   Require ≥10 safe A medians on that tag and B's return median more
   than 0.10 ms from their median, following #548's band. Then require
   its previous call also be far and both B medians within 0.05 ms,
   following [#176](../theories/current/alternating-voices.md). Report
   lost support against the same five-date and 40-change floors. These
   checks use future marks, and cannot prove identity.
2. A strong A pulse can conceal B. Can we predict channel 2 from
   channel 1 as on other A pulses? In the same windows, fit a complex
   gain per Fourier bin on A alone (Hann, ridge 0.001 times the maximum
   summed channel-1 power). Compare residual RMS at B1 with the range
   on held-out A pulses. Test sensitivity by adding the B exemplars to
   each held-out A at −0.2, 0 and +0.2 ms, zero padding, at full
   and half amplitude. Count mixtures above the largest A-only error.
   This checks masking in these snippets, with no claim that excess
   energy identifies its source. Keep the original abstention.

## Last data-quality check

Reading the misses exposed a 4.7 µs gap on line 2838, the only
changed forecast on 097a. I found positive gaps below 15 ms on
43 development calls and seven later calls, including otherwise
unsafe rows. As a post hoc measurement check flag these entire calls
as unsafe, using the same intersection rule, and repeat the nominal
score without tuning. The 15 ms limit matches the primary pulse
screen and is a stress test, not a biological minimum.

## Follow-up on the duplicate screen

After [the first report](https://github.com/Waland2/whales2human/commit/698c229da75a8c5de1828b10eaf1322f12aa0eed),
before rescoring. The screen flags even calls credited to only one
wearer if the other tag also recorded them. This can remove exactly
the evidence needed to check B. I know the reported concentrations
on 31 March and 1 April from [T-297](../theories/current/pair-range.md),
[#762](https://github.com/DenisSergeevitch/whales2human/pull/762)
and [#979](https://github.com/DenisSergeevitch/whales2human/pull/979).
This post hoc check uses the two spent panels separately, with no fit.
No change to the original decision.

1. Change only the duplicate screen. On S19A match complete same-day
   calls across tags with equal count ≥3 and every gap within 2 ms.
   Before using credits, require ≥5 matches in a unique most frequent
   whole-second offset bin per pair. Accept candidates within 1.5 s of
   that bin, unique both ways across tags. Check decoys at ±30 s.
   Restore only unambiguous matches with one focal and one explicitly
   nonfocal view. Keep all double credits, unknown credits and competing
   matches flagged by the original screen unsafe. Keep one scoring tag
   per date. No second observation for a second microphone.
2. Rebuild the fixed one-second score on the original clock, including
   the ±15 ms bounds, old vs added pauses, date deletions and recent
   activity check. Do the additions move the development gain across
   .005, or erase the later gain? Old comparisons can also change.
3. Separately keep only pauses whose two B calls have single credits on
   the same second tag, consecutive among its wearer calls in one REC
   with the same overlap, 30 s and safety requirements. Do **not**
   require an A cue for entry. Compare only the same linked A starts
   in those two RECs, scoring on each tag's local clock from B's prior
   end. Keep voices, blocks and paired recordings separate. Check
   whether the same starts precede the return on both clocks and with
   ≥200 ms lead. Show individual rows, not just pooled counts. Require
   the original 40 changes on five dates per panel for a two-view
   timing comparison. Sparse annotation can miss both a cue and an
   intervening start. These labels do not independently verify identity.
4. Rebuild the links and decisive counts separately. Use
   `python -I experiments/join_views.py "$D"` with the same retag.csv.
   This audits #1000's selection, not the different timing windows or
   clock fits in prior work.

## After linking, before checking the one informative pair

[First run](https://github.com/Waland2/whales2human/commit/e8d9dc8e)
restored 129 and nine returns. Gains +.002841 and +.039206.
Only 43 and eight pauses had B on both tags. Just one changed a
prediction, 3602→3605 with 3604 in the last second, also 3507→3510
with 3509. The independent SQL rebuild also tried the original 30 ms
stress test on restored rows. The development maximum crossed .005
(+.005163). Include that sensitivity alongside the planned 15 ms range.

I inspected the counts, first two gaps, starts and first three pulse
spacings around that pair and around a lost cue (2708, six clicks
vs 2617, five). Two final retrospective checks on the same 51 pauses,
without changing the forecast or adding any observations to it.

- Count wearer starts in the same second on A without requiring a
  matching cue. For each lost start, compare local leads to B's return
  on the other tag. List any nonfocal starts within 50 ms of that lead
  as in [#762](https://github.com/DenisSergeevitch/whales2human/pull/762).
  Include the click counts. Coincidence alone cannot supply a link.
- Could the one informative case have one smooth arrival path? For
  each B click bracketed by two clicks of A's 3604, interpolate those
  clicks' arrival times on the second tag in proportion to elapsed
  time on the first. Subtract observed from predicted. Positive means
  B's click was earlier on B's tag than the A timing predicts. Compare
  with absolute interpolation errors at interior clicks of every other
  linked coda on that pair of tags, excluding the two B calls and A.
  Use the largest per coda. Compare the same three calls' median pulse
  spacings separately on each tag by the original 0.05/0.10 ms checks.
  This looks for clock and pulse contradictions within one example.
  Matching itself selects similar gaps. Motion, different paths,
  pulse choices and the unknown timing errors preclude identifying
  animals or estimating distance. No population test.

## Can the expanded 30 ms upper bound come from a later pulse?

[Paired results](https://github.com/Waland2/whales2human/commit/2c2f6246)
gave 401.6 and 400.3 ms leads, with the three interleaved B clicks
1.280–1.298 ms early relative to the interpolated A clicks. The
largest of 21 control errors was 0.739 ms. Only one tag gave B
consistent pulse spacing. A second possible cue, 179.4 vs 179.2 ms
on 1 April, failed the equal-count match.

One unresolved measurement question arose in the independent rebuild.
With restored rows, **even the best** ±15 ms case still fails, but
the ±30 ms ceiling exceeds the original target by .000163. That
stress test allowed the implicated A click to come **after** B's
first mark. A later pulse of a marked A click cannot precede it on
the same recorder. On the expanded development panel only, recompute
the 30 ms ceiling requiring an A mark **strictly before** B1. For
both timing screens, find the minimum number of changes needed to
reach .005, if possible. Report blindly moving every eligible mark
as a comparison. This bounds a specific error mechanism under the
recorded order, allowing the same disputed marks and no new fitting.
It cannot resolve missed A clicks, label or clock errors. The original
decision and both later scores stay fixed.

### Result of the order check

With either order, changing all 69 openings gave +.002894. The best
eight gave +.004933. A best nine gave +.005011. Every one of those
nine B marks came before its nearest A click. Among marks with
A strictly first (32), changing all gave +.001454 and no combination
improved on +.002841. Retire doubling. A two-tag timing test remains
inconclusive. See the [hit and miss in one recording](../theories/failed/join-pulse.md#one-informative-comparison-on-two-clocks).

The script prints the nine lines with their signed differences.
Within each block and B role, enumerate joint changes as in the
original bounds. Divide each subtotal by that date's return count
and by seven. When combining groups, retain the best running sum
for each exact number of changed marks. This is sufficient since
the next group's contribution is independent of the choices already
made. The check used a second implementation with SQL, matrices and
separate per-date maxima combined after scoring. A direct calculation
using differences between tag times reproduced the three interpolated
errors and the 21 controls.

## Before looking at May scores

One other source has wearer labels and consecutive marks on dates
outside S19A. On [Gubnitsky et al., S04](../SOURCES.md#s04-may-recordings)
the second role can pool several voices. Test the same fixed one-second
rule for the **next non-wearer mark**. This is a weaker timing question.
The May dates are different recordings but were studied extensively
in the project. I read [W03](../discoveries/paired-starts.md),
[T-202](../theories/failed/sensor-shape.md),
[T-213](../theories/failed/next-turn.md), [#108](../theories/failed/early-entry.md)
and [#62](../theories/current/paired-opening.md), including an example
in 140b sheet 25. I saw headers, row and role counts and the presence
of pulse measurements in the 27 launch sheets. No join scores.

1. Use the [27 launch sheets](README.md#other-recordings). Drop 140b
   sheet 27 and 143a sheet 8 as disputed, eight sheets with incomplete
   roles and four with only the wearer. Also get 140b sheets 19, 21
   and 26 from the same folder as in T-202 for duplicate screening
   **only**. Flag across different tags on a day among all 30 sheets,
   exactly as in the primary screen. First sheet, Excel row numbers,
   arrival times from column five, round to ns. Focal 1 is A, 0 is B.
   Work within each sheet because time resets. No link across files.
2. Apply the primary eligibility, score, 15/30 ms bounds, activity,
   200 ms lead, future and 999 shift checks. Average within date by
   return then equally across 20 and 23 May 2018. Report every sheet
   and date, and remove each sheet. Report the same score after
   requiring the two B rows' sheet pulse intervals to agree within
   0.05 ms and differ by >0.10 ms from the median of ≥10 safe wearer
   calls per tag across retained sheets. Use positive values other
   than 65535. These supplied summaries differ from S19A's raw
   measurements. This is an attribution challenge only.
3. To illustrate the cost of pooling, collapse all local non-wearer
   roles together within each original S19A recording. Keep all other
   primary rules. No re-estimation or pooling dates across archives.
   Look for a positive gain on each May date. Nonpositive on either
   would contradict improvement on both. Even success cannot satisfy
   the five-date floor or demonstrate transfer to individual listeners.
   Independently rebuild from worksheets. No further selection.

### May decision

[6ab90bf](https://github.com/Waland2/whales2human/commit/6ab90bfcd74c2538adc8b75abaf9c1a77e3ad235)
gave +.00924 and +.00664 on 20 and 23 May. Both are positive,
but omitting one recording on each date can reverse the result.
Matching recent activity gave −.00375 on average. A future start
gave +.03040. Only three forecasts changed after the pulse check,
all on one date. The pooled timing pattern does not resolve the
individual return question. Separate parsing with python-calamine
0.11.0 and a matrix calculation agreed on all 141 cases, shifts
and bounds. A separate SQL comparison recovered +.00450 and +.03625
after pooling the original labels. [Details](../theories/failed/join-pulse.md#two-more-dates-with-a-weaker-voice-label).

## After the independent review

[@siriusfreak's recount with Claude](https://github.com/DenisSergeevitch/whales2human/pull/1000#pullrequestreview-6446614623)
reproduced the primary analysis and audio. The reviewer did not
assess the two-tag or May work. I have seen the reviewer's timing
counts, pulse comparisons and uncertainty estimates. The following
is an explicitly post hoc reproduction using the original S19A
panel only, after reading the [#552](https://github.com/DenisSergeevitch/whales2human/pull/552)
and [#564](https://github.com/DenisSergeevitch/whales2human/pull/564)
results. It changes no decision. No claims of independent dates.

- Compare observed and expected presence of A **before** and
  **after** the same B risk times in (0, 50), [50, 200) and
  [200, 1000] ms, also (0, 200), (0, 1000] and (1000, 2000] ms.
  Use only A starts strictly after B's prior end. Keep exact ties
  out. Count whether any start is present in each band and check
  overlap before attributing the total. Compare excesses and gains
  in both orders. An A start after B is never a usable forecast.
  Repeat (0, 200) and [200, 1000] restricting elapsed times to
  strictly exceed the upper edge for equal room before and after.
  Missing marks, busy periods and B's own coda can break symmetry.
- Report illustrative Student intervals over the seven date means,
  nominal and ≥200 ms lead. Omit 133a and 134a together. Check the
  null means and upper ranks. Use only non-wearers for the previous
  B activity flag as originally intended. Compare the output before
  and after this correction.
- Use the same pulse medians as the original check. Compare joined B
  with the most recent qualifying A in the same pause, within 0.10 ms.
  Check gaps and pulse intervals in the 10.8 ms example. Verify the
  timing decomposition separately from the source.

### Review decisions

The [recount](https://github.com/Waland2/whales2human/commit/89fc00536f1936a3923f9771c7a22d882737ce85)
and separate SQL and matrix check agree. The [order table](../theories/failed/join-pulse.md#which-voice-started-first)
reports the concentrations and the below-target development gain for
200–1,000 ms. Label the later panel a reproduction on spent dates.
Show the two uncertainty estimates, shift means and joint omission.
A look ahead of 1–2 s is a separate diagnostic outside the original
one-second window. Correcting the previous B activity flag left all
four scripts' original outputs byte-identical.

Two review counts depend on boundaries. These alternative calculations
reproduce the counts without assuming how the reviewer implemented them.

- We get 54 vs 34.78242 on development with A strictly less than 200 ms
  **after** B. Line 2294 starts exactly 200 ms after 2293. Counting it
  here instead of in the next band gives 55 vs 34.94908, adding 1/6
  to the expectation. No other query sits on that edge.
- Exact pulse medians put 93/202 development joins within 0.10 ms
  (89 strictly inside). Lines 66→67, 251→252, 733→734 and 1705→1706
  sit on the edge. Taking the medians of the raw CSV values as binary
  floats and subtracting before comparison instead gives the review's
  90/202. Three of those four differences become 0.10000000000000009.
  Later the result is 16/43 either way. This compares B to the actual
  preceding cue. The original voice screen instead uses the median
  over the tag's safe wearer calls.

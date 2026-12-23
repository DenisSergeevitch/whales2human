# T-533 · Decision log

1. [First commit](https://github.com/Waland2/whales2human/commit/038843e605870be7867630826b2cdfc1264d6a76)
   fixed the [test](overhang-plan.md). No outcomes scored.
2. [Implementation](https://github.com/Waland2/whales2human/commit/c437ef831a2695b0913fcb45ef1a2e3941893d72)
   passed balanced synthetic schedules with a full reset and with no
   reset. Count from the first positive gaps, stop on a nonpositive
   interval. Reject incomplete B anchors, and abstain if a truncated
   A prefix ends from 1 s before B onset through issue. The busy count
   includes an earlier B still active at B onset. Use inclusive 2 ms
   screens, and the first sheet in each workbook. B-only has the
   first nine predictors, through recent B activity.
3. Development, 307 returns. B-only, context and full reset equal-date
   MSE 2.52154825, 2.78091388 and 2.83864343 s². Full reset failed.
   The motion check on 301 returns also lost (1.79422394 to
   1.87044339). Removing 061b and refitting gave +0.09791412 s² saved.
   Keep the rule, report this exception and score the three later
   dates without tuning.
4. Before later scoring, add **diagnostics only**. The unbounded ridge
   put expected X outside [0,1] for 53/307 development trials. Bound
   that estimate to [0,1] and both resulting wait forecasts to [1,10].
   Also compare absolute errors. Check cases with a complete A by issue
   (retrospective), distinct pulse spacings and no near-duplicate gap
   pattern, and inspect marked May arrivals in the audio. Recount by
   a separate implementation. No new acceptance tests or change to
   the original forecasts.
5. [Freeze before later dates](https://github.com/Waland2/whales2human/commit/131735ddf60d7a7ffcb0e319ad9a6dac7652bcdb).
   The unchanged rule on 94 returns gave 3.69399498, 3.82429328 and
   3.83502620 s². [Retire it](../theories/failed/overhang.md).
   All ten dates are used. No new fit to the later answers.
6. After scoring, added the [source and sensitivity audit](overhang_audit.py).
   Checked the main scorer again after adding an input count check and
   simplifying array arithmetic. Its full output was byte-identical.

## Where the opportunities went

S19A tag days uniquely identify the dates in this subset. Sort by
onset within REC or sheet. Keep 140a and 140b on one date. Exclude
eight S04 sheets without usable binary roles (243 rows). Six alternate
S19A tags (530 rows) and three duplicate S04 sheets (89 rows) serve
only to detect conflicting wearer credits. The screen flags 90 and
18 rows respectively across both sides before choosing views.
A conflict is a precaution, not proof of a duplicate.

| Sequential screen | Development | Later |
| --- | ---: | ---: |
| Primary excerpts / calls / readable click marks | 101 / 2462 / 13938 | 33 / 649 / 3525 |
| Wearer starts to check | 955 | 321 |
| Incomplete anchor | 2 | 0 |
| Disputed wearer anchor | 45 | 9 |
| Overlapping own call or already restarted | 3 | 10 |
| Broken other stream nearby | 2 | 0 |
| No qualifying overlap | 448 | 190 |
| Multiple candidates | 31 | 2 |
| Shared mark within 2 ms | 76 | 3 |
| No later B in excerpt | 16 | 8 |
| First next B after ten seconds | 25 | 5 |
| Disputed next B among survivors | 0 | 0 |
| **Scored returns / contributing excerpts** | **307 / 48** | **94 / 17** |

Eleven primary S19A rows have incomplete timing, including two B anchors.
No complete B coda has an internal gap over one second. Local grouping
and focal labels come from finished annotations. A live detector may
not know them in time. The cross-tag check uses full gaps for identity
screening only. Start counts keep the annotated history. The two label
sets need not have the same detection errors.

## Attempts to break the prediction

Keep the original test scores above. The movement, omission, rotation
and fractional checks were in the plan. On 301 early returns with
prior [S06](../SOURCES.md#s06-depth-and-posture) movement, the reset
wins 144 and costs 0.07622 s². Six 106a trials lack eligible motion.
Restricting the original forecasts to the same 301 costs 0.09999.
The earlier measurements cannot control the caller's unobserved motion
or changes during the coda.

If the context error is e = observed minus predicted and the unexpected
extension is r, adding k times r saves **2k mean(er) − k² mean(r²)**.
Use equal-date means. The early terms are −0.00494744 and 0.04783467.
Every positive k loses. Later they are 0.00386142 and 0.01845576.
Even choosing k in hindsight (0.2092) saves only 0.00081 s² against
0.03824 required. A true response could be hard to see. For example,
if e equals r plus noise uncorrelated with r and with zero mean, the
expected saving at k = 1 is just mean(r²) for fixed forecasts.
On the later cases that is below the desired margin.

### Post hoc checks

The [audit](overhang_audit.py) rescores printed forecasts without
refitting. Positive numbers favor the reset. Each date with retained
trials gets one vote. These subsets can use information after issue.

| Restriction | Early n / saved s² | Later n / saved s² |
| --- | ---: | ---: |
| Take earliest first, no call used twice | 208 / −0.08524 | 63 / −0.07311 |
| At least 250 ms between issue and return | 304 / −0.05309 | 94 / −0.01073 |
| No further A marks after issue in that coda | 299 / −0.00396 | 92 / −0.01081 |
| Distinct pulse spacings, stored values | 173 / +0.01519 | 42 / +0.06144 |
| Distinct pulse spacings, rounded grid | 172 / +0.02313 | 42 / +0.06144 |

Dropping a single excerpt gives −0.09999 to −0.00909 early or
−0.03040 to +0.02232 later. One early miss illustrates the short lead.
[S19A](../SOURCES.md#s19a-retagged-deployment) rows 1648–50 give
0.924 s of extra clicks. The forecast moves from 3.993 to 4.612 s,
but B returns in 1.129 s, only 129 ms after issue.

For pulse spacing use the S04 sheet IPI in ms or the S19A median
of at least three positive IPIs excluding 65535. Require B anchor
and return to agree within 0.10 ms and A to differ from both by
more than 0.10 ms. No A pattern matches the entire anchor or return
within 2 ms per gap. Following [T-71](../theories/current/voice-marker.md)
and [T-403](../theories/failed/size-reply.md), check the 1/120 ms grid
for these S19A tags, allowing half steps for medians. A difference of
0.10000005 ms at B line 293 becomes 0.10 and no longer qualifies.
Even with this correction the reset **loses to B alone** by 0.18246
and 0.09204 s². Only two early dates gain over context. Bounding the
expectations cuts the later gain over context to 0.00508.

For the 76 May trials, check the last B mark, latest A by issue
and first returning B mark against the [S04 audio](../SOURCES.md#s04-may-recordings).
Compare RMS within ±2 ms with windows 25 ms either side, using
a 2–20 kHz fourth-order Butterworth bandpass forward and backward.
All three exceed twice their louder local control on 66 trials.
Those save 0.05967 s² over context but lose 0.11565 to B alone.
Removing any with a sample at ≥99.9% of full scale leaves 21,
only one on May 23. This checks energy near marks. It cannot rule out
a reflection, a competing click or an incorrect role.

## Independent calculation

Codex also wrote a separate local reader using rational times, consecutive
wearer pairs, a fresh overlap search and augmented least squares instead
of normal equations. It matched the 108 conflict flags by count, all
401 trial keys, 301 movement keys and every output per case to within
5.1 × 10⁻¹⁰ of the nine-place printout. This checks arithmetic on the
same records. The committed audit independently reconstructs both times
and verifies the next wearer start for all 401 printed triples. The
[commands](README.md#overlapping-codas-and-the-next-start) run the
scorer and that audit. No manual calls were relabelled.

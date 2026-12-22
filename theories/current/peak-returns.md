# Do both peak pickers agree on the fourth click?

T-981 · [#981](https://github.com/DenisSergeevitch/whales2human/pull/981)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/62c0ac94362cf532b0bebcdcf1f21944b7805d77)
· [Replay](../../experiments/README.md#fourth-click-on-may-peaks)
· [Check](../../experiments/peak_returns_check.py)

**On 23 May, both waveform methods verified all 16 return labels
after A ended. Adding a threshold flag still raised Brier loss
from .014887 to .021743.** The proposed gain on both May days
fails even allowing each unresolved answer either binary outcome.
Only one of those 16 labels was positive. The general crossing
question remains open.

## Which timing decision is at risk?

After a five-versus-seven mark disagreement in
[#974](https://github.com/DenisSergeevitch/whales2human/pull/974)
we asked how much the fourth click could alter two forecasts.
Freeze the [#947](https://github.com/DenisSergeevitch/whales2human/pull/947)
worksheet-based predictions, including eligibility and all known
history. Replace only the answer from the first four marked arrivals
of B. This does not establish that the earlier features are accurate,
or that the four sounds include every direct click.

Take consecutive marked starts P (wearer), A (other local role),
B (wearer) in one recording. At click three of B given four, ask
whether gap three of B exceeds the median of P gaps 1–3, or both
of B's earlier gaps (maximum). Retain the P median at its recorded
value. Apply the analogous test to A and add that flag to a forecast
already using A gap three continuously. Expect lower error.

Fit only on [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment),
with a single tag per date, most valid known wearer calls and lexical
tie break. Require P and B to carry the same known ID, local credits
1,2,1 and focal 1,0,1. For [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings)
use 1,0,1 focal flags. The May dates are distinct from training but
both already inspected in #947 and
[#972](https://github.com/DenisSergeevitch/whales2human/pull/972).
The new comparison is to peak-based answers. There is no new
encounter or independent source assignment. B has already begun.

Require unique onsets, at least four marks, first three intervals
≥10 ms each, P finished before A and successive starts ≤30 s apart.
Exclude alternate-tag matches with every gap within 2 ms (strict,
same count, both wearer credits in S19A, any roles in May).
Of 704 candidate May triples on 27 sheets, remove 112 on
sw140b_Coda_27 and sw143a_Coda_8, 20 for quality, 493 for roles
and 16 for history. Require B click three ≥50 ms after A click four
(opening gate). This leaves 55. Also requiring B start ≥50 ms
after A ends (primary end gate) leaves 33. Earlier gates retain
130 and 72 respectively on 11 dates after requiring two cases per
date. Repeat keeping the earliest triples without reusing any call
by sheet then time in May, by time then recording on earlier dates.
Refit on that reduced training set.

Use ridge 10, training population scaling, free intercept and
clip to [0,1]. History uses P duration, click count, first three
gaps and median, A and B opening gap pairs, the two start lags and
B opening gaps relative to threshold, including crossings. Durations
and ratios are logged. Compare history H, H with A flag F, H with
log A third gap and log ratio to threshold S, both additions C,
training event rate R, and C after replacing A gap three with
each other on that test date D, recomputing its features and
averaging the losses. D is a diagnostic and can use later calls.

## Check each answer against the sound

On the 60 kHz mono FLACs use both #972 pickers, squared first
differences summed over 13 centred samples and absolute first
difference. Require a strict maximum within ±120 samples and at
least four times the median at offsets ±5 through ±12 ms in
1 ms steps. Match each of the first four B worksheet times to one
peak within 1 ms, requiring peak gaps ≥1 ms. Require margins for
both shifted searches, reject competitors within 2 ms of another
row's mark. Use worksheet times expressed in samples throughout
as in #947. Anchoring search windows on existing marks cannot
recover entirely unmarked arrivals.

Each row below includes all gate-eligible triples on that day.
Paired means complete trains from both methods and matching event
labels. Positive counts refer to those paired rows. The last two
columns count shifted matches by energy and step separately.

| Gate | May | Cases | Energy | Step | Paired | Median yes | Maximum yes | −17 ms | +17 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| End | 20 | 17 | 16 | 16 | 16 | 1 | 0 | 0/0 | 14/14 |
| End | 23 | 16 | 16 | 16 | 16 | 1 | 0 | 0/0 | 0/0 |
| Opening | 20 | 31 | 29 | 29 | 29 | 1 | 0 | 0/0 | 25/25 |
| Opening | 23 | 24 | 22 | 23 | 22 | 1 | 0 | 0/0 | 0/0 |

No recovered label changed for either question. Only four of 31
on May 20 have both pickers and no shifted train. An echo or a
secondary pulse can follow the same rhythm. This was a timing
check on the same recording. It does not identify the path.

### Paired Brier losses

| Event, gate | May | H | F | S | C | R | D |
|---|---:|---:|---:|---:|---:|---:|---:|
| median, end | 20 | 0.112945 | 0.116410 | 0.115575 | 0.115626 | 0.060957 | 0.122132 |
| median, end | 23 | 0.015642 | 0.020986 | 0.014887 | 0.021743 | 0.060957 | 0.030198 |
| maximum, end | 20 | 0.011585 | 0.010056 | 0.011203 | 0.009974 | 0.001736 | 0.010016 |
| maximum, end | 23 | 0.044063 | 0.043239 | 0.046273 | 0.044562 | 0.001736 | 0.047834 |
| median, opening | 20 | 0.055495 | 0.061242 | 0.058592 | 0.062065 | 0.037586 | 0.065303 |
| median, opening | 23 | 0.012191 | 0.021922 | 0.012972 | 0.022196 | 0.046364 | 0.041994 |
| maximum, opening | 20 | 0.005049 | 0.005020 | 0.004994 | 0.004987 | 0.001479 | 0.005212 |
| maximum, opening | 23 | 0.008221 | 0.008067 | 0.008488 | 0.008368 | 0.001479 | 0.011103 |

For the median end gate the original full worksheet losses S and
C were .109733 and .111579 on May 20 and .014887 and .021743 on
May 23. On May 20, sw140a_Coda_3 rows 13/14/15 alone lost .173381
more with the flag. The worst May 23 end case was sw143a_Coda_7
rows 53/54/55, adding .063051. On disjoint paired returns the May
20 losses were .143355 and .147228 (12), and on May 23 .016534
and .024095 (11). Both dates still lose. For maximum, even though
C beats S on both end panels, training prevalence beats both on
both days. Zero positives means we cannot assess discrimination.

## What if every missing answer favoured the flag?

For each triple compute S loss minus C loss twice, once per
possible answer. Hold the paired answer fixed. For every other
row average each extreme over the entire panel, retaining all
fixed values. These are exact bounds for unrestricted missing
binary labels with predictions held fixed. In the stricter version
also free all answers having either shifted match. Show dates
separately. With only two previously studied days these are
sensitivity bounds, without a population confidence claim.

| Median | May | Paired bounds | Free shifted too |
|---|---:|---:|---:|
| End | 20 | −.001846 to +.008608 | −.030588 to +.022617 |
| End | 23 | −.006856 to −.006856 | −.006856 to −.006856 |
| Opening | 20 | −.006148 to +.000885 | −.026718 to +.012456 |
| Opening | 23 | −.018576 to +.015133 | −.018576 to +.015133 |

Thus the May 23 end loss persists under all these alternatives,
including disjoint end cases (gain −.007561). The opening result
can change sign. The two gates overlap.

## Five other T-974 questions

Every first sheet has one IPI field per row. Three pulse spacings
per series are needed. No manual and automated five-click spectral
labels or coda number key for [S58B](../../SOURCES.md#s58b-spectral-labels)
are provided there. These are **unscorable**. The table only counts
how many targets could be available before applying missing-source
filters. Blank features never became zeros.

| Missing cue | Target without cue | May 20 | May 23 |
|---|---|---:|---:|
| Pulse crossings | Reversed first/last order | 0/18 | 2/16 |
| Label disagreement | Distinct waits | 17/17 | 19/19 |
| Isolated middle label | Distinct changes in log opening ratio | 17/17 | 19/19 |
| Late switches | Three-click return | 0/17 | 0/19 |
| Adjacent minority | Both gaps lengthen | 9/17 | 5/19 |

Use the same disputed-sheet exclusions and May alternate-tag
screen. For pulse require consecutive focal flags 1,0,1 with end
gate and the first two gaps ≥10 ms. For labels require a five-click
focal A free of alternate-tag matches, followed 50 ms to 10 s later
by a nonfocal B. Take the last eligible nonfocal P ending 50 ms to
60 s before A. Require three or more marks, positive gaps and
unique starts. These upper pools do not assert who made each call.
In particular, even perfect label recovery on these sheets could
not supply the missing three-click events.

Codex recounted both pools, checked all 330 waveform searches by
direct local maxima, and rebuilt the predictions and both potential
losses using decimal input and QR. The 292 scored entries across
gates, disjoint subsets and questions reuse the same 55 returns.
Keep the seven questions open. Test on at least five new informative
dates with independently localized calls, verified peaks, per-click
pulse measurements and matched spectral labels.

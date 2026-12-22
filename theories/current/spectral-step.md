# T-639 · Does a slowing opening predict a spectral change?

The fourth marked click changed spectral code in 36 of 264 test
codas. Keeping the order of the first two intervals lowered
equal-date Brier error from .135345 to .133792, a **1.15% gain**.
The [plan](../../experiments/spectral-step-plan.md) required 2%
and a date sign reference at most .05. The reference was .091.
**Inconclusive.** Eight of 11 dates improved. A constant training
probability beat the ordered forecast when each call counted equally.

[@weals-theater](https://github.com/weals-theater) with OpenAI Codex ·
[#639](https://github.com/DenisSergeevitch/whales2human/pull/639) ·
[Reproduction](../../experiments/README.md#spectral-change-at-click-four)
· Exploratory reuse of the 2023 Galápagos recordings.

## What could be read at the third click?

[Gašper Beguš's S03 table](../../SOURCES.md#s03-galapagos-codas)
assigns spectral codes `a` and `i` to clicks. We used the first
three characters of `autovpkcodastr` as a prefix and predicted
whether the fourth character would differ from the third. The
question is conditional on a fourth mark. Timing is known in
sequence order. We cannot verify whether extracting those codes
required later samples or whole-coda segmentation. This is a
retrospective check by click index.

The two openings 100 then 200 ms and 200 then 100 ms have the
same duration and magnitude of contrast. The first slows, the
second speeds up. Our baseline gives them the same probability
when their first three codes agree. It uses eight prefix indicators,
log total opening time in seconds, its square and the absolute log
ratio of the two gaps. The added predictor is the signed natural
log of second over first. Its fitted slope was +.03996 per log
unit before clipping. The model can therefore give a slowing
opening a larger probability of change.

Fit weighted ridge regression with an unpenalized intercept and
penalty .01 on squared standardized slopes. Compute scaling and
prevalence on the first 12 dates only. Give dates equal weight,
then calls equal weight within each date. Clip forecasts to [0,1].
The comparison direction differs from
[#560](https://github.com/DenisSergeevitch/whales2human/pull/560),
which used the first three spectral codes to forecast a sixth mark.
The present model never uses a whole-coda mixed label.

## Where the comparison can be scored

Of 687 rows, eight lacked three usable marks with both opening gaps
at least 15 ms. We issued 679 forecasts and abstained from scoring
121 without a fourth code and positive third interval together.
A missing observation cannot establish silence.

| Dates | Rows | Issued | Scored | Changes |
|---|---:|---:|---:|---:|
| 15 Feb to 8 Apr, training | 354 | 346 | 294 | 67 |
| 9 Apr to 4 May, testing | 333 | 333 | 264 | 36 |

| Test | Calls | Always no change | Training probability | Baseline | Ordered | Reverse order |
|---|---:|---:|---:|---:|---:|---:|
| Equal dates | 264 | .155803 | .136053 | .135345 | .133792 | .134978 |
| Equal calls | 264 | .136364 | .125286 | .129436 | .127353 | .128277 |
| Require fifth mark, equal dates | 172 | .159014 | .137832 | .138814 | .136698 | .138871 |
| Round to 1 ms, equal dates | 264 | .155803 | .136053 | .135466 | .133886 | .135095 |

Reversing the signed ratio at test time raised error compared with
the ordered forecast. The interior check used the original predictions
but required a fifth code and positive fourth gap, selecting on later
information. Rounding both input gaps to the nearest millisecond
before refitting kept the original eligibility and a similar gain.
This addresses timing precision in the same archive as
[#626](https://github.com/DenisSergeevitch/whales2human/pull/626).

| Date in 2023 | Issued | Scored | Changes | Baseline | Ordered | Gain | Gain without date |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2023-04-09 | 31 | 30 | 6 | 0.163551 | 0.161177 | +0.002374 | +0.001470 |
| 2023-04-10 | 30 | 30 | 3 | 0.133110 | 0.128279 | +0.004831 | +0.001225 |
| 2023-04-11 | 30 | 30 | 3 | 0.135045 | 0.130639 | +0.004406 | +0.001267 |
| 2023-04-12 | 30 | 27 | 2 | 0.106619 | 0.104053 | +0.002566 | +0.001451 |
| 2023-04-13 | 31 | 31 | 6 | 0.164132 | 0.167531 | -0.003400 | +0.002048 |
| 2023-04-29 | 30 | 19 | 2 | 0.080033 | 0.082652 | -0.002619 | +0.001970 |
| 2023-04-30 | 30 | 17 | 5 | 0.182956 | 0.181946 | +0.001010 | +0.001607 |
| 2023-05-01 | 30 | 7 | 3 | 0.261117 | 0.266216 | -0.005099 | +0.002218 |
| 2023-05-02 | 30 | 27 | 3 | 0.082994 | 0.079331 | +0.003663 | +0.001341 |
| 2023-05-03 | 31 | 18 | 0 | 0.046502 | 0.041055 | +0.005447 | +0.001163 |
| 2023-05-04 | 30 | 28 | 3 | 0.132735 | 0.128837 | +0.003898 | +0.001318 |

The date omissions keep the forecasts fixed. Under independent
symmetric date gains, 187 of 2,048 sign patterns gave at least the
observed improvement. These dates can share animals and recording
methods. On 3 May every scored code persisted. A lower error
on that date reflects better predictions of persistence only.

The largest contributions in both directions came from 1 May,
when just seven of 30 forecasts had targets. On CSV line 159
(header one), the code changed and the probability rose from
.1402 to .1507. On line 158 it also changed, yet the probability
fell from .4433 to .4021. The weighted contributions to the gain
were +.000232 and −.000619.

An [independent calculation](../../experiments/spectral_step_check.py)
using rational input gaps and augmented least squares agreed on
all 700 scored rows across the primary and two sensitivity panels
within 1e−12. These rows reuse observations. Different sound paths
or recording conditions can affect spectral codes. No caller or
listener is established. On new dates, assign spectra without
access to future clicks and mark timing independently before
testing the same comparison again.

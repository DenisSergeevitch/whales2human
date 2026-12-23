# T02 · Moving one click and making up the time on the next missed

**Retire this prediction on the BOMBYX example.** In 45 forecasts
on one Mediterranean clip, repeating B’s last gap twice gave
**85.39 ms** mean absolute error. Using A’s rhythm to move B’s
next click and pay back the shift on the following gap gave
**104.89 ms**. The main problem was where we expected B’s *second*
future click to land.

[Plan before scoring](https://github.com/GusevV1987/whales2human/blob/b58979cf5419966ddcda07bf506bbf2a78517009/experiments/bombyx-plan.md)
· [Replay](../../experiments/README.md#bombyx-two-gaps)
· [Poupard et al. (2022), S2BM](../../SOURCES.md#s2bm-bombyx)
· [Parent question](../current/array-pace.md)

## One guess for two gaps

Call the median of B’s last three gaps P. Twenty milliseconds after
B4, predict B5 slightly later if it would fall just after a projected
A click, earlier if just before. Apply the opposite correction on
B5–B6. Both guesses are frozen before B5. We start with a sonar
train already under way. The [joint coda switch](../current/shared-rhythm.md)
remains a different question.

The paths are named by the arrival delay between sensors in 50 kHz
samples. In each direction we averaged the absolute errors of the
two consecutive gaps, then averaged over cases. The final row gives
each direction equal weight. Units are milliseconds.

| B path | Scores | Last twice | P twice | Move and repay | Shift B5 and B6 equally | Shift both gaps equally | Reverse correction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| −26 | 23 | 68.97 | 89.02 | 90.04 | 90.02 | 90.20 | 88.20 |
| +1 | 22 | 101.81 | 119.94 | 119.74 | 118.85 | 117.96 | 120.31 |
| Equal weight | 45 | 85.39 | 104.48 | 104.89 | 104.43 | 104.08 | 104.25 |

Versus P, the first gap saved 0.10 ms and the second lost 0.91 ms.
We needed 0.5 ms saved over every rival on the two-gap mean. The
paired rule won twice, tied 39 times and lost four times against P.
When the two errors point the same way, shifting time between gaps
can leave their total absolute error unchanged. At 42.39268 s the
rule advanced B5 by 9.98 ms. B’s actual next gap was 1,152.24 ms
against P of 998.36 ms. The following gap was 941.94 ms. Both
changes went the wrong way. At 53.02808 s the rule saved 5.32 ms.

Of 85 eligible-time B peaks, 36 failed the prior pace rule and two
the phase rule. All 47 issued histories reproduced on cut audio.
Two +1 cases shared a 41.8 ms gap outside the score window.
Charging each its largest possible loss versus P gives −0.82 ms
saving. Counts by successive time block were 3/6/7/7 and 1/9/7/5.
Each block omission lost 0.14–0.76 ms against P. Of all 506 paired
circular shifts, 408 matched or beat the real alignment. These
controls include identity. The times have trends, so this is a
comparison with displaced clocks, not a probability of communication.

The 45 cases reuse 59 distinct future peaks and 88 peaks in total.
Keeping ten unshared marks per forecast left six cases in time
order and six scanning backwards. The first scan **saved 0.60 ms**
versus P, the second tied. Last still beat both by over 30 ms.
Neither scan alone has the planned support. One clip supplies no
estimate of variation between encounters.

## A limit found after scoring

Even if we knew the next two gaps Y and Z, changing the correction
x cannot move B6 away from B4 + 2P. By the triangle inequality,

    (|Y − P − x| + |Z − P + x|) / 2 ≥ |Y + Z − 2P| / 2.

Equality holds for x between Y − P and P − Z. Allowing a different
best x on **every** scored row, the mean error still cannot go below
**102.20 ms**. Both directions separately lose to last. Restricting
|x| to 10 ms gives a floor of **103.54 ms**. Compute each capped
floor as the larger of the right-hand side and |Y − Z|/2 − 10 ms.
Even the two unresolved rows cannot rescue this capped family.
Compared with repeating L, the last gap, its advantage on a missing
row cannot exceed (|P+x−L| + |P−x−L|)/2 = max(|P−L|, |x|).
Giving it full credit there still leaves it **16.99 ms worse**
over all 47 issues. The unrestricted claim covers the 45 scores
only.

Changing the endpoint matters. Centering on L instead gives a
hindsight floor of 81.77 ms. Applying the same sine rule around L
actually got 85.54 ms. This bound cannot exclude a better endpoint.

## Can the recorder create another path?

The authors describe the first clip as one whale and the second
as two. We used only the first 20 s of each for calibration. The
wide peak search found 30 marks in one delay band on clip 1 and
19 and 30 on clip 2. An independent analyst given shuffled,
unlabelled prefixes found delay medians +364 µs and −512/+14 µs.
In the two later 20 s sections, clip 1 had 16 then zero assigned
marks. We cannot infer silence. Clip 2 had 21/28 and 20/20. No
extra group passed. Advancing channel 1 by 50 ms left zero accepted
matches. Copying one channel with a delay produced one stable path.

A narrower search produced an apparent extra delay near −27 in
clip 1, close to the −26 center of clip 2. In the first clip **19/19**
extra calibration peaks and **12/12** later peaks could use the
same arrival on channel 1 as a +18 peak, within 0.4 ms. The 12
spanned four five-second blocks. For instance, channel 0 samples
1,049,920 and 1,049,966 both match channel 1 sample 1,049,941.
Starting the short search on channel 1 found none in the −27 band.
The wide search had three unassigned peaks near −27 in the last
40 s, below the eight required for another track. The same reuse check found
**0/377** such matches for narrow −26 peaks later in clip 2. Many
peaks are parts of a single impulse. The wide search can itself
hide arrivals within 15 ms. A delay track alone cannot name an animal.

Including saturated peaks did not change the scores. On channel 1
the paired rule gave 104.88 vs 85.39 ms for last. Two additional
post-score checks changed the detected marks. Starting detection
on the other sensor gave 103.98 vs 86.31 ms on 44 scores. Requiring
unique matches within 0.4 ms both ways left 20, with too few blocks
in one direction. The replay also shows how jitter in B5 alone
can produce opposite changes in the two gaps.

## What if a peak was missed?

[The independent check by @vezmenov](https://github.com/DenisSergeevitch/whales2human/pull/421#issuecomment-7897338917)
reproduced the 12 shared times and suggested two further checks.
We reproduced the different internal waveform spacing. On both
sensors across three 20 s blocks, the main autocorrelation peak
in the 3–9 ms band was at 6.14–6.28 ms on path −26 and 4.26–4.76 ms
on +1. This uses filtered pressure in [−8,+20) ms windows, absolute
linear autocorrelation normalized at zero, averaged by path and
smoothed with a Gaussian of width 1.3 samples. This supports
different waveforms. It does not establish separate individuals.

At 26.45350 s, a suspected pulse 4.02 ms after a −26 mark matches
at zero lag with correlation .663. **After scoring**, we inserted
that one +1 mark and rebuilt the histories. One issue disappeared
in the 20 ms buffer and three appeared. On 47 scores out of 49
issues the paired rule still lost, 104.41 vs 87.77 ms for last.
Varying that insertion by ±20 samples gave 104.40–104.43 ms.
These are alternate readings of one possible collision. No primary
mark was changed.

Next test a different encounter with independent positions, direct
arrivals and a measured clock. Predict B6 against B’s last interval
before spending more effort on where to place B5. This recording
cannot tell whether either animal heard the other.

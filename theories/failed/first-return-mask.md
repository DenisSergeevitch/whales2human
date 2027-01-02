# T02 · Did joining the ends of the recording make the pause?

**The join hid part of the shortage.** In 727 comparisons on six dates,
the next start by role B came 0.25 to 2 seconds after A's last marked
click 75 times. Sliding B around a circle gave 175.42 expected. Removing
only the comparisons that looked from the end back to the beginning
**raised** that expectation to 208.51. Matching the time since B last
started gave 139.07. These are counts of annotations. They cannot say
which animal adjusted.

@ormeilu with OpenAI Codex · [#4379](https://github.com/DenisSergeevitch/whales2human/pull/4379) · exploratory audit of @khakhulin's
[#359](recipient-clock.md) · [plan](../../experiments/first-return-mask/plan.md)
at `3666e27eea` · [shared rhythm](../current/shared-rhythm.md) ·
[pause guide](../current/pause-summary.md)

The plan was committed locally before scoring. The primary calculation
and the independent recount both finished before the draft PR opened.

## Why a made-up gap can hide a shortage

If B starts at 2, 6 and 10 seconds on a circle 14 seconds long, the
next start after 10 is the first one again at 16. The resulting
six-second interval never occurred in that list. A comparison placed
early in it misses a quick return. One near its end can count a hit.
So counting false hits alone cannot tell which way the comparison moves.

For each listed A ending and each different local B role, we took the
first strictly later B start. It scores if the delay is **over** 0.25
and at most 2 s. We repeated the [200 shifts](../../experiments/recipient_clock.py)
in #359. For every shifted comparison we also went back by the same
amount on the original timeline. This let us apply the original eligibility
rules without moving a single B start or changing any of B's gaps.

| Where that time landed, in order of exclusion | Placements | Quick hits |
| --- | ---: | ---: |
| At or after the last B start, looking back to the first | 24,195 | 744 |
| Before the first B start, no earlier B | 17,789 | 1,887 |
| Less than 3.5 s to the last marked click of any role | 1,749 | 1,259 |
| No second B interval supports the same elapsed time and follow-up | 7,618 | 1,838 |
| All requirements met | 94,049 | 29,356 |

All 145,400 placements come from the same 727 opportunities. The final
row preserves the [mask](../../experiments/first-return-mask/score.py)
of eligible times. We average within each opportunity first. Dividing
pooled hits by pooled placements would favor recordings with more eligible
time. These are deterministic comparisons, not independent trials.

Of the 744 hits across the join, 249 used a full B interval shorter
than any listed for B in that recording. For example, in
`sw078a002_8636`, CSV line 1419, B role 1, shift index 3 (zero-based),
the artificial interval is 3.257 s against a minimum of 3.902 s. It
gives a hit at 1.830 s where the original comparison missed. At line
1357 of `sw078a001_3209`, B role 1, the original and shift 38 both
hit. The latter uses a join of 8.033 s against a minimum of 1.090 s.
An unobserved successor need not be physically impossible.

## What changes on the same opportunities?

| Date | Cases | Observed | Circular | Without join | Full mask | Same age | Nearest at same age |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 57 | 3 | 12.10 | 14.51 | 16.14 | 9.44 | 12 |
| 2014-04-24 | 22 | 9 | 7.85 | 8.95 | 8.62 | 7.98 | 10 |
| 2014-04-29 | 16 | 1 | 2.73 | 7.25 | 6.47 | 4.92 | 5 |
| 2015-03-19 | 181 | 29 | 36.96 | 43.06 | 56.40 | 42.87 | 44 |
| 2015-03-26 | 290 | 24 | 79.96 | 88.76 | 94.21 | 51.81 | 49 |
| 2015-03-31 | 161 | 9 | 35.83 | 45.98 | 49.94 | 22.05 | 25 |
| **Total** | **727** | **75** | **175.42** | **208.51** | **231.78** | **139.07** | **145** |

The prediction required removing the join to erase at least half the
100.42 missing starts. It erased **−33%** (−55% to −29% leaving one
date out). It failed even without 26 March, the largest date. On 24 April
there was no shortage against the rotation. In the later (2.5, 3.5] s
window we counted 234 first returns versus 90.22 circular, 105.15 without
the join, 125.29 with the mask, 176.05 at the same age and 221 at the
nearest such point. Local activity and B's rhythm still matter. The
mask alone does not match that rhythm or establish a fair chance test.

We started with 2,005 opportunities. We lost 724 without a prior B,
469 without a later B, five near the end and 80 without an alternative
interval. All 727 left had at least one usable shift. The nearest point
matches the same role, recording and elapsed time since B's start. It
can use later intervals and other A calls. Shared activity, prior
movement, missed marks and role errors remain unresolved.

## What this checks

On all seven development dates of [#359](recipient-clock.md), the
[replay](../../experiments/first-return-mask/result.txt) recovers 2,192
codas (12,350 listed clicks), 47 recordings, 6,281 opportunities and
3,350 matched. Counting **all** delayed starts as in the published
comparison gives 630 vs 234.48 shifted and 502.67 at the same age.
One anchor has no supported shift (line 935, B role 5). We exclude
2 March 2015 from the decision because [numbers restart across
conversations](../current/number-two.md). That date alone has 303
quick first returns versus 237.70 shifted on 2,622 supported anchors.
Pooling it with the other dates obscures that reversal.

This tests a retrospective comparison on [S01](../../SOURCES.md#s01-dominica-dialogues).
The mask represents the annotation rule, not continuous recording.
The caller labels, completed ending and future support need not be
known in real time. We cannot separate echoes, verify two animals,
bound travel time or infer hearing. The fitted forecast in #359 and
its failure on later dates stand. Test it next on independently
localized pairs with continuous coverage and known decision times
where B's prior pace and a delay from A predict different starts.

## Replay

From [Sharma et al. (2024), Project CETI / DSWP](https://doi.org/10.5281/zenodo.10817697)
(CC BY 4.0), extract only `data/sperm-whale-dialogues.csv` outside
the checkout. Gero and the DSWP team collected and annotated the calls.
Sharma, Gero and colleagues curated the data. Both programs check the
[hash and split](../../experiments/first-return-mask/plan.md).
With Python 3.10+ and FILE replaced by the path to the CSV, run

```sh
python3 -I experiments/first-return-mask/score.py FILE
python3 -I experiments/first-return-mask/check.py FILE
```

Codex wrote both programs. The [second](../../experiments/first-return-mask/check.py)
finds the predecessor by distances to forward-shifted starts and scans
intervals directly. Its [output](../../experiments/first-return-mask/check.txt)
agrees by date through six decimals for observed, circular, no-join,
masked and same-age quick counts and exactly for join placements,
hits, short joins with hits, masked placements and hits. Every retained
placement agreed between shifted and linear scoring for both windows.
Replacing every later B mark with a single start one tick after the
anchor left the earlier age unchanged on all 3,350 matched cases.
Use `--details` on the first command for CSV line, B role, window
(0 quick, 1 delayed), the six table values and five placement counts
per case, plus exclusions and first join-hit indices. Use `--examples`
on the second for delays, join lengths and shortest observed intervals.
The first diagnostic printout mixed anchor and placement exclusions in
the last two rejected categories. Separating the counters left scores
unchanged. No scoring rule changed.

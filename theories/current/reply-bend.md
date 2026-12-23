# Can one smooth delay track fit a candidate reply?

[T-638 · #638](https://github.com/DenisSergeevitch/whales2human/pull/638)
· @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

**In one of 11 exchanges the three starts pass every two-start check,
but their middle lag bends too sharply for the specified model.** When
we include the rest of each call, two clicks already expose the problem
at the same tolerance. No other exchange fails. This bounds the error
needed to fit one smooth track. It does not count animals.

## The exception, 1 April 2015

A is sw091b and B is sw091a. Each recorder marks all three five-click
series. Rows in [S19A](../../SOURCES.md#s19a-retagged-deployment) count
the CSV header as one. Subtract 2,000 seconds from each B minus A lag
for readability. The unknown constant offset cancels.

| A / B rows | Credited wearer | Time from first start on A | Lag at first click |
| --- | --- | ---: | ---: |
| 2758 / 2688 | A | 0 | 201.0 ms |
| 2759 / 2689 | B | 0.6822 s | 196.2 ms |
| 2760 / 2690 | A | 4.3944 s | 201.2 ms |

The middle series starts 0.6774 s after the first on B. Both recorders
therefore put it within two seconds, as in
[#606](https://github.com/DenisSergeevitch/whales2human/pull/606).
The new question is whether its lag fits the path of the two flanking
calls. We need the later call to answer it. **No response forecast.**

Taking A's marked times as fixed, allow error ±e per lag, initially
1 ms. Require every pair to differ by at most 2e plus 6 ms per second
on the longer of the two clock intervals, following the allowance in
[#81](two-tag-order.md). The closest pair to failure here has 1.2932 ms
to spare. This checks pairs as in
[#395](https://github.com/DenisSergeevitch/whales2human/pull/395).
It does not require a single smooth function through all three.

Let h and k be the two spacings in seconds on A. A twice differentiable
lag in ms with absolute second derivative at most K deviates from its
linear interpolant at the middle by at most K h k / 2, by the linear
interpolation remainder. The two endpoint errors have weights summing
to one. With the middle error the allowance is **2e + K h k / 2**.
Linear clock drift cancels. K = 1 ms/s² tests a smooth track where
the slope can change by at most 1 ms/s each second. This and the
pairwise limit are assumptions, not measured limits on motion.

The middle lag falls **4.831 ms below** the line, exceeding 3.266 ms
allowed. At e = 1 the track needs K ≥ 2.236 ms/s². The exception
survives e = 0.5 and using median lag per call. At e = 2 no start
violates the bound. Even the larger 5 ms deviation at 2689/2759 →
2690/2760 → 2693/2763 passes because its allowance is 11.469 ms.

## Does the third point actually help?

[Follow-up after seeing the starts](../../experiments/reply-bend-checks.md).
At each of positions 1 to 5 separately, using that position from all
three calls, the same triple passes the pair screen but violates the
bend bound. These are repeated measurements of one exchange.

Allow **different positions** in the comparison and the answer changes.
From 2758 click five to 2759 click one, the lag changes by 4.7841 ms
in 0.3579333 s on A. The 4.1476 ms pair allowance fails. Dropping any
one of 15 linked positions still leaves a failing pair. At e = 1
the bend check therefore adds **zero** cases over checking all pairs
in these 11 exchanges. At e = 2 every pair in this example passes,
but a smooth curve still fails.

| Test on all 15 linked positions | Smallest e needed |
| --- | ---: |
| Pass every pair inequality separately | 1.318250 ms |
| Fit one curve with K = 1 | 2.069363 ms |
| Fit one straight line | 2.439184 ms |

The curve bound is sharp. Use 2758 click five, 2759 click one and
2760 click one in the interpolation inequality. Solving for e gives
the lower bound in the second row. With t in seconds since 2758 began,
the quadratic **0.5 t² − 2.3062884 t + 199.6100148** (ms after removing
2,000 s) attains that bound across all 15 positions. Endpoint slopes
are −2.3063 and +2.4027 ms/s. For K = 0 use positions 1, 5 and 1.
The [script](../../experiments/reply_bend.py) checks both fits with
exact fractions. Digits describe arithmetic, not known tag accuracy.

No other marked series comes within 2 ms of a click in the example.
A post hoc caution comes from the medians of positive within-click
pulse intervals. On A, the three medians are 3.083, 2.875 and 3.092 ms.
On B they are 1.500, 2.883 and 1.450 ms. The flanking estimates disagree
strongly. Different pulse picks or paths could mimic a new track. Timing
cannot verify those assignments, direct arrivals or what a whale heard.

## Selection and controls

[Plan](../../experiments/reply-bend-plan.md) · [Replay](../../experiments/README.md#reply-delay-curvature)
· Assayag, Gero, Paradise and Diamant (2026), retagged Dominica Sperm
Whale Project annotations. All dates previously used, no training or
new encounters. Earlier lag clusters and #606 counts were known.

- Among 3,933 series on 14 dates, 3,863 have ≥4 clicks and complete
  positive gaps. Require equal counts and each gap within 2 ms on
  different tags that day, unique both ways (308 links). Exclude any
  competing focal assignment (109 affected rows). 142 links credit
  only A. Of these, 128 have a previous link within 60 s on both
  clocks, offset within 100 ms. None has multiple qualifying partners.
- In 8 s select the next nonfocal start on A and next focal start on
  B independently. Abstain at consequential ties or unknown roles.
  34 have only the first, 60 neither. Of 34 with both, 17 targets
  match reciprocally within 100 ms of the cue offset and meet the
  credit and same-excerpt rules. Absence of marks cannot show silence.
- Use the latest eligible cue per distinct return (16), then the
  nearest following A credit in the same excerpts within 8 s on both
  tags and 100 ms of the return offset (five missing). All 11 pass
  the onset pair screen, above the floor of five. They share 17 calls
  and 85 linked click positions. Ten come from two excerpt pairs on
  1 April 2015 (8 + 2), one from 29 April 2014. Omit 2015 and the
  sole exception goes away. Omit 2014 and it remains, 1/10.
- Bracket any A credit or neither-wearer link by A credits with the
  same time windows and earlier anchor. Of 142 A credits, 64 lack a
  left and 27 a right bracket. Of 222 directed neither-credit views,
  200 lack a left and 11 a right. No triple counts twice. At onset
  0/51 repeats and 0/11 neither-credit controls violate the bound.
  With all positions one neither-credit case also violates it
  (2044–2046 on 31 March 2015, e ≥ 1.071 ms for the tightest triple).
- These groups have unequal power. Subtracting 5 ms from every
  middle onset lag in turn gives only 6/11 low flags on the replies,
  0/51 on repeats and 5/11 on neither-credit controls. Four, zero
  and five respectively fail the pair screen first. The repeat
  comparison cannot establish specificity.

Codex independently rebuilt the triples with integer times and a
spatial index. After fixing the checker's reversed tag lookup, both
passes agreed on the 11, 51 and 11 cases and all exceptions. A separate
linear program for quadratic coefficients reproduced both curve errors.
Next, test on independently localized sources with calibrated onset
error and matched call spacings before interpreting changes of caller.

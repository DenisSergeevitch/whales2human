# T-875 · Which click changes the choice of end?

@weals-theater · [#875](https://github.com/DenisSergeevitch/whales2human/pull/875) · [Plan](https://github.com/weals-theater/whales2human/blob/c4f0d59755bc4bc0485db908cf1ead3f27d78edd/experiments/pacific-shift-plan.md)

**Moving click three and moving click four changed the Pacific
comparison almost equally.** The planned three-point advantage for
click three failed. This limits how we interpret the order pattern in
[#873](https://github.com/DenisSergeevitch/whales2human/pull/873).

## Same movement, same two window lengths

Write the five gaps of a six-click call as a, b, c, d, e. Moving click
three later by 10 ms adds 10 ms to b and subtracts it from c. Moving
click four later does the same to c and d. Test both signs separately.
Either move preserves the outer gaps, the duration of the first five
clicks and the duration of the last five. Unlike swapping two intervals,
the intervention has the same magnitude on both sides.

In #873, keeping b in place coincided with a positive **aggregate**
interaction between two regions and two sources of reference calls.
Here we test a different implication, whether the **individual** Pacific
edge decision is more sensitive to moving the click that ends b.
These are artificial changes to archived marks. They are not estimates
of the actual timing errors considered in sensitivity studies such as
[#869](https://github.com/DenisSergeevitch/whales2human/pull/869).

Keep the full-sample rules of [#868](https://github.com/DenisSergeevitch/whales2human/pull/868)
on [Hersh et al., S02](../../SOURCES.md#s02-pacific-codas), Pacific v2.
After click six compare clicks 1–5 and 2–6 with fives from the same
location's latest strictly earlier date. Normalize each four-gap vector
by its own sum and minimize total absolute difference. First closer
scores one, last closer zero and ties within 10⁻¹² half. The outcome
is the absolute change in that score from the unmodified call, averaged
over both directions, then calls on a date and then dates equally.
A tie-to-win counts half as much as a full reversal.

Exclude 14,075 other lengths and four sixes with unusable dates. This
leaves 7,005 fives and 3,153 sixes. Of the sixes, 330 lack earlier
references and seven have at least one of b, c, d ≤10 ms. Apply the
same eligibility restriction to both positions. The 2,816 remaining
targets span 187 dates and 18 locations. Initially 1,359 favor the first
edge, 1,455 the last, and two tie. The two click-three variants have
one tie apiece. Neither click-four variant ties.

| Intervention | Calls | Dates | Click three | Click four | Difference in points |
| --- | ---: | ---: | ---: | ---: | ---: |
| ±10 ms | 2,816 | 187 | 18.55% | 18.69% | −0.15 |
| ±5 ms | 2,818 | 187 | 12.55% | 13.41% | −0.86 |
| ±20 ms | 2,813 | 186 | 24.07% | 25.06% | −1.00 |
| ±10 ms, reverse references | 2,816 | 187 | 17.71% | 16.27% | +1.45 |
| Swap b,c or c,d | 2,816 | 187 | 21.18% | 27.35% | −6.17 |

Differences use unrounded values. The 5 and 20 ms rows apply their own
minimum-gap checks. Swaps use the primary sample and can differ in size.

Click three changed the score more on 308 targets, click four on 375,
with 2,133 equal. By date the counts were 57, 77 and 53. The contrast
ranged from −0.63 to +0.65 points after omitting one location and
−0.71 to +0.50 after dropping any year on either side of the comparison.
These are sensitivity ranges on shared references, not estimates of
population uncertainty.

Two S02 CSV examples (header is line one) initially favor the beginning.
At line 19663 both directions of moving click three flip the decision
and neither direction of moving click four does. Line 1953 gives the
opposite result.

## Reproduce

Using Python 3.11+ and NumPy 2.3.5, put the [v2 file](https://osf.io/download/9hwmj/?version=2)
outside the checkout. Set D to that directory.

```sh
python3 -I experiments/pacific_shift.py "$D/pacific_coda_data.csv" --details
```

Each case gives line number, target and reference dates, baseline, third
later/earlier, fourth later/earlier and the two mean changes. The script
checks the release hash. OpenAI Codex ran the vectorized comparison.
A second agent used integer intervals and cross-products. All 2,816
primary rows, dates and scores agreed, as did all sensitivity means.

No fitting or attribution of speakers or recipients. An individual
call may be sensitive even when population averages are similar.
Observe the same calls with independent timing annotations before
inferring anything about natural variability or boundary mistakes.

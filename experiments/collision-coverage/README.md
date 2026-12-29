# T-3901 · Replaying a selective exposure check

[Question and answer](../../theories/current/collision-coverage.md) · [Plan](plan.md) · [Per-direction counts and bounds](output.txt)

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), clall.txt under Related Files in [Tiago A. Marques's 2024 supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd). Credit the contributing field and annotation teams including the Dominica Sperm Whale Project. Redistribution terms unclear. Keep it outside the checkout and set D to its directory. From the repository root, Python 3.12.16 and NumPy 2.3.5 were used.

```sh
X=experiments/collision-coverage
python3 -I "$X/examples.py"
python3 -I "$X/cover.py" "$D/clall.txt"
python3 -I "$X/after.py" "$D/clall.txt"
```

[cover.py](cover.py) verifies the two source readers from @NikitaZhidkov's [T-2655](../near-collision/README.md) and @lazarevtill's [T-429](../../theories/failed/next-click.md). The first verifies the input SHA-256. Use Python without optimization so the digest assertion runs. No manual assignments. [examples.py](examples.py) checks a 30 ms plant with and without an audible trigger, 285 small coverage tables and 105 comparisons with enumerated block shifts.

## Reading the output

A>B identifies the list of partner clicks and the possible listener. `retained` is the partner count outside vetoes. At an extra 0.5 s, N counts marks near any usual listener click, K counts those near enough to trigger a shift at an eligible click and M includes the wider set near any listener click at the same 15 ms gate. Descriptive totals of 334,611, 18,053 and 18,360 can reuse a mark between directions. They are not independent observations. The next five columns after H70required give minimum audible trigger counts at the specified overall coverage, rounding the number audible up. At 95%, two directions still permit zero. At 99% all guarantee at least 78% of K.

The second table supplies maximizing fractions separately for each delay class. The last fraction is an upper bound under timing error and may be unattainable. No whole direction can be empty. Date and omitted-date maxima follow. The test concerns all directions, so one failure would suffice. Retain all eight previously examined dates, including the Norway sensitivity. The original 078c clock split, missing buzzes and exposure to sonar on 241, and potential copies matter ([source cautions](../../tools/known-faults.md)). We keep the original veto on the partner only, because the planted response acts before listener scoring. The marks here differ from the earlier table of eligible listener clicks at a wrong clock.

## Two reusable calculations

For H audible among N with K potential triggers, the number of audible triggers ranges from max(0,H+K−N) to min(H,K). Assign all available losses to the K first for the minimum and to the other marks first for the maximum. These endpoints are sharp without restrictions on missingness. Uniform sampling of H gives expectation HK/N. To guarantee at least 70% of K requires H ≥ N−floor(0.3K) when K>0. An implementation is in [envelope.py](envelope.py).

The timing sweep merges the listener's open windows on integer microsecond ticks before translating them to allowed delays for each source mark. This counts the union even where several activity windows cover one mark. Counts jump only at the entry or first excluded tick. To maximize a ratio of total masked to total active marks over blocks, start with an attaining pair (a,b) of counts, b>0. Within each block maximize bM−aN. If the sum is positive, use that assignment as a strictly better ratio. Otherwise the current ratio is optimal. There are finitely many breakpoints. For per-arrival ±5 ms errors the 20 ms gate includes every possible loss and the 1.495 s gate counts only guaranteed active marks, giving a conservative bound.

These assumptions allow abrupt delay changes and unordered arrivals. Several source marks could then fall near one anchor. K counts **marks**. The corresponding responses can coincide. In the zero-trigger construction all are masked. For nonzero coverage, a guaranteed number of audible marks need not identify a behavioural effect. The ordinary-gap gate is retrospective. We use the original response rule to define possible triggers on an unchanged schedule, without rerunning its drifting, shifted simulations. No assumption that a whale could anticipate its own future click is required to interpret the result as an observational ambiguity.

## Independent reconstruction

A second Codex agent used the [input reader and veto](https://github.com/weals-theater/whales2human/blob/9198cb5926454cdf3f2aedae17de1d2d0052650c/experiments/clock-couplings/independent.py) from T-3895 (SHA-256 `5db166e420f1060c1f58704a289ff47105a24a90c645095a76b6d98fcb9f320a`). Its optimizer adds sets of attainable count pairs across blocks, dropping pairs dominated by a smaller denominator and at least as large a numerator, or the same denominator and a larger numerator. All counts (retained, N, K and M), each minimum H for 70% of triggers, lower guarantee and optimized fraction agreed on the registered grid in all 22 directions. Minimum primary N was 5,170.

Save that pinned reader as D/independent.py outside the checkout.
[check.py](check.py) verifies its hash before importing it. Run

```sh
python3 -IB "$X/check.py" "$D/clall.txt" "$D/independent.py"
python3 -IB "$X/check.py" "$D/clall.txt" "$D/independent.py" --half
```

Compare the [integer grid](check.txt) and [half ticks](half.txt).

A post hoc extension kept times rounded to microseconds and allowed real-valued block shifts. All cut points are then at integer microseconds. Counts are constant within each open interval between ticks, so adding half ticks covers the continuum. Two primary M/N maxima change, both on 20 May 2018. For 140b to 140a the ratio goes from 3,361/22,117 to 3,362/22,117. For 140a to 140b it goes from 3,307/21,133 to 3,307/21,131. Some secondary fractions change too. The largest fraction across directions in each column stays the same. These are timing sensitivities on the same observations.

## Can a decision be made in time?

[Post hoc timing check](after-plan.md), at the fixed 0.5 s delay only. [after.py](after.py) compares each retained mark with all eligible listener clicks and checks the totals against [output.txt](output.txt). For the one-sided rule, discard an arrival at time a exactly when there was a usual listener click in (a−15 ms, a]. A click just before the listener's cannot be removed this way. The usual clicks are spaced by more than 30 ms, so none of those early arrivals can lie inside the preceding listener click's 15 ms veto either. In the [result](after.txt), 8,983 of 18,053 triggers remain. This counts marks on the original schedule, without simulating a changed schedule after surviving triggers.

A symmetric veto based on **instantaneous** loss would require suppression already in effect before the listener click. For availability to guide a later response, a distinct hypothetical rule can instead hold each mark for 15 ms and then discard it if a listener click occurred in the previous 30 ms, excluding both endpoints. The code implements that delayed decision in time order. Every decision for a candidate trigger at listener click b is done by b+30 ms, well before the earliest ordinary next click. The rule uses only own times through the decision and never needs to classify the gap as ordinary. Selection of these lists, their gates and delay sweeps remain retrospective. The program models neither hearing physiology nor real-time acoustic detection.

# Can better first-entry predictions leave both timing distributions unchanged?

[T02 · Shared rhythm](../theories/current/shared-rhythm.md) · @ZabelinK with OpenAI Codex · 21 December 2026

## Order of work

This is an exploratory release plan, written after seeing the nominal comparison. It records the earlier design and adds a check on what the construction predicts beyond the first arrival. No dates are new. [#980](https://github.com/DenisSergeevitch/whales2human/pull/980) already found a score gain for a different penalty on the same features. On its screened 100 ms grid we found a conflict at the first tick in 406 of 406 primary predictions. That led to the forecast below. We then saw gains of .010753 and .008667 nats per decision. The full clock sweep is in progress. Do not treat this sequence as preregistration on untouched data.

## Original comparison

Use the screened [#980](https://github.com/DenisSergeevitch/whales2human/pull/980) predictions through ten seconds. O is the pooled other role, W the wearer. For each recorded history separately, ask if the baseline and challenger could give O the same distribution of its own next start time and W the same distribution of its own next start time. Count a second arrival even when the other role arrived first. Include an absent mark by the horizon. Dependence is free. Only the first occupied time and its O, W or mixed label, or no further mark, enter the original score.

Keep the baseline's first tick. Shift the remaining challenger logits together to restore its original forecast total of O alone first. Both procedures retain each tick's first-entry probability, its mixed probability and the terminal atom. Scale the residual O-alone differences d by the largest λ in [0,1] admitting the two common margins. The W differences are −λd. At each tick t compare λ times the sum of |dₜ| and all earlier positive differences with all earlier W-alone probability in the baseline. Require it to fit. Reverse signs and roles and require that too. Verify by constructing joint distributions.

The target set before scoring was positive equal-date mean log gain over the fine baseline, retaining at least 75% of the original broader-penalty gain on the screened primary 100 ms view, positive after each date omission and likewise positive on the alternate view and its omissions. Keep all issues including mixed and terminal outcomes. Also check two ticks held, one margin at a time, alternative whole tracks, the 200 ms fit and the unscreened roster. Refit across all common 100 ms origins on both screened views with recorded roles. The ten-origin pilot allowed the full sweep within the original two CPU hour budget per sweep. Report the worst mean and deletion and width satisfying 75% retention.

## New checks after the nominal result

1. Measure the unavoidable difference at tick two when reusing the fitted rule after each occupied tick, rather than choosing an arbitrary conditional law after the first arrival. Since both rules agree on the first tick after every history, any second-tick difference in O winning transfers unchanged to O's own second-tick mass in this sequential use. The argument for W is symmetric. Report each view's count of nonzero differences above 1e−12 and equal-date mean absolute difference.
2. Count actual starts of both roles by ten seconds on these same screened 100 ms grids, including ties. Compare with sharp minimum and maximum feasible probabilities from the joint tables. These are bounds on distributions at each issue. A typical observed rate inside that range would say little about calibration. The extreme constructions may badly miss second arrivals.
3. As an exploratory stress test, complete both distributions with strictly positive later arrivals estimated from earlier dates. Score the actual pair of waits, including ties and missing marks. Report any reversal. An extra forecast for the second time requires assumptions absent from the first-event score. Never read the score gain as evidence that the underlying biological clocks are unchanged.

Use only annotations and the original date split for forecasting. No new claims about hearing, recipients, individual voices or independent encounters.

## Completion rule specified before scoring the two waits

Use the screened 100 ms recorded tracks, same earlier fit and same seven dates. After one role starts alone, the missing role can first appear at each later tick until the horizon. Intervening starts by the winner do not count as a second role. In each elapsed band from the original issue use a common hazard h for this appearance, stratified by initial observed role label and first winner. Estimate h on the seven earlier dates from (hits + .5)/(at risk + 1), counting risk from the tick after the first winner through the first missing-role appearance or tick 100. Use odds multipliers 1/2, 1 and 2 as a sensitivity. Do not select among them.

For O hidden behind W, write δ for the scaled changes. At each t the baseline must assign at least δₜ⁺ of later O probability and the challenger at least δₜ⁻. At any tick the unmatched earlier W-win mass is identical across laws before those allocations. Call it R. The greatest cumulative common extra allowed by tick t is the suffix minimum for u ≥ t of

    sum strictly before u of min(w, w − δ) minus |δᵤ|.

Assign an extra h times the difference between this ceiling and the common extra already used. Add the appropriate compulsory amount to that increment in each law, then divide by R for the conditional hazard. This spreads the demand proportionally across still-eligible earlier winners. Reverse roles and signs for W hidden behind O. The ceiling protects future feasibility. If any cells have forced zeros, report them. With positive slack, positive h below one gives positive probabilities.

Compare date-balanced log scores for the two complete predictions and decompose into first-result gain and additional change from the second arrival or its absence. Also compare each completed law to using h directly after the same first prediction without any common-margin constraint. Include observed versus predicted both-role rates. A common hazard after a first win is intentionally simple. The second score tests this completion rule and cannot decide whether a different rule would work. These are forecasts issued once, with time measured from that decision throughout. No part of this check changes the primary first-entry comparison.

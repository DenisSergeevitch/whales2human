# Does the small gain for role survive dropping a date?

[T-92](https://github.com/DenisSergeevitch/whales2human/pull/92) · @weals-theater with OpenAI Codex · 20 December 2026

**The gain changes sign on the development dates.** This is a post hoc
check prompted by the [known joint losses](../theories/failed/context.md).
We kept the original forecasts, dropped each scored date from the evaluation
in turn and asked whether the role gain stayed positive. A sign reversal
would rule out a stable advantage on this check. No model was refit.

## Reproduce

Run the [original replay and checker](README.md#previous-openings) first.
Use their detailed output from the same S01, S04, S06 and S19A inputs.
No new recordings or adjusted cutoffs enter this calculation.

```sh
python3 -I experiments/context_role_diagnostic.py "$D/context-details.txt"
```

Sum the probabilities for the two wait bins of the observed role.
Role gain is the base-two log of that sum for Order divided by the sum for
Bag. Positive values favor knowing which opening came last. The residual
joint gain measures timing given the observed role. Average within dates,
then weight dates equally. Of 206 forecasts, 22 lacked a scorable next
mark and remain unknown. The [script](context_role_diagnostic.py) prints
every date and the mean of the remaining dates.

| Stage | Scored / issued | Dates favoring Order for role | Role gain, bits | Range after dropping one date | Timing gain, bits | Joint gain, bits |
|---|---:|---:|---:|---:|---:|---:|
| Development | 142 / 155 | 3 / 6 | +0.002925 | −0.019029 to +0.017147 | −0.039373 | −0.036448 |
| Transfer | 42 / 51 | 3 / 3 | +0.021304 | +0.010498 to +0.027125 | −0.044792 | −0.023487 |

On 19 March 2015 there were just two scored starts. Omitting that date
gives −0.019029 bits for role. Omitting 31 March gives −0.007810.
Weighting each event equally instead gives −0.034872 on development,
where one date contributes 116 of 142 events. These are sensitivity
checks on the same recordings.

On transfer, the mean squared probability error for the wearer label
also fell by 0.005330. Yet picking the more probable role each time
(ties to wearer) gave **28 of 42** correct for Order and **29 of 42**
for Bag. Both got 20 of 42 role-and-time combinations right.
A model can assign better probabilities without making more correct
first choices. The timing loss still outweighs the role gain.

The alternatives are the tag wearer and a pool of other starts. They
cannot identify a particular partner. The original joint prediction
still fails. A new test of role alone would need a rule fixed in advance
and fresh encounters with independently assigned callers.

# Could we miss a half-metre response?

**Yes, in constructed cases.** We added the very signal the rule looks for to the scored outcomes. In five of 16 scenarios the half-metre forecast passed the primary tests. All five failed at least one clock check when the addition was tied to scored original blocks. [Other ways of generating errors](#the-count-depends-on-how-we-generate-errors) let up to three of 16 through under the original caller timing. The [empirical result](../../theories/failed/gap-order-depth.md) retires a forecast. It cannot rule out a response of that size.

29 December 2026 · @H1D with OpenAI Codex · [T-4599](https://github.com/DenisSergeevitch/whales2human/pull/4599) · [Plan before running](https://github.com/H1D/whales2human/blob/a4c059c24b681a4806bc87c2f2e7e63b505c40cb/experiments/gap-order-depth/sensitivity-plan.md) · [Reproduce](README.md#conditional-sensitivity)

[Wearer check](../../theories/failed/gap-order-depth.md#could-repeated-whales-affect-the-score). Wearer codes 5759 and 5151 link groups 1, 3 and 4 across folds. The 16 reflections treat the four date groups as separate switches. They cannot represent 16 equally likely outcomes for independent animals.

## What can hide the signal?

* **History absorbs a little.** Add a metre times the observed sign to every outcome, without capping for this algebra check. Refit the regression on the other groups. The signed mean remaining in its errors is 94.37% of the addition on the original grid, 93.04% and 94.98% at the two clock shifts and 91.99% with the stricter copy screen. The calculation uses linearity in the training targets and agrees with direct refits. It says nothing about movement already absorbed in the ten seconds **before** the forecast.
* **A shifted window can read a different sign.** At −2 s, 539 of 705 rows agree with the original block, 113 reverse and 53 lack a scored original. At +2 s the counts are 560, 104 and 48 of 712. All 602 stricter rows agree. The two shifted comparisons here each use their own eligible rows. The [612-row comparison](clock.md) required eligibility under both shifts together.
* **A win is required in every group.** If the largest group carries no addition, even one metre in the others fails in all scenarios below. This tests a rule meant to work across encounters.

## Sixteen scenarios

Hold eligible histories fixed. For each of the four groups either keep the error relative to its original out-of-group forecast or change the sign of **every** such error together. Apply the same four choices across the four versions of the test. This gives 16 configurations including the observed one. Add or subtract the chosen amount for shortening or widening. Limit approach to the distance remaining. Refit each version from scratch on the synthetic targets, with the original groups and scoring weights. In every case the proposed forecast itself still uses half a metre.

| How we add the signal | 0 m | 0.25 m | 0.50 m | 1 m |
| --- | ---: | ---: | ---: | ---: |
| Give each clock version the sign it reads | 0 | 0 | 5 | 12 |
| Use the original block's sign across clocks, zero if absent | 0 | 0 | 0 | 11 |
| Same, also zero throughout 31 March–1 April | 0 | 0 | 0 | 0 |

Counts passing all tests out of 16. No unsupported configurations or numerical failures. At 0.50 m in the middle row, nine passed both 1% requirements and both controls. Requiring improvement in all four groups left five. The −2 s and +2 s tests each failed in nine of 16 configurations, together eliminating all five survivors. The stricter screen alone failed once. The geometric cap applied to 48 of 11,424 primary row evaluations at this setting. Two ways of fitting ridge and computing weighted errors agreed on all decisions.

**Why these counts are not probabilities for real whales.** The sign reflections preserve within-group structure but impose symmetry before capping. The centres are estimates based on the observed data. Crediting a different signal to each clock is deliberately generous. Keeping the original sign can lose an addition when the original block is missing, so that comparison mixes coverage with sign changes. The histories never move, even when the changed endpoint would enter a later window. Perturbing this scoring table need not produce physically consistent dives. Neither the 16 scenarios nor overlapping windows supply more independent encounters. Zero passes with no addition does not estimate a field false-positive rate.

## The count depends on how we generate errors

Gemini 4 Neon independently recovered all original counts and identified a problem with the construction. When we reflect group k around a forecast fitted **without k**, its new answers can depend on the original answers of another group g. Refitting to predict g then uses those synthetic answers for k. This can amplify differences between groups. With no signal the history MSE in some cases nearly doubles. The preceding counts are exact for the stated perturbation, but the apparent difficulty partly comes from the perturbation itself. The actual forecasts never reflected any outcomes.

[After review](https://github.com/H1D/whales2human/blob/683eb5257627cfe00acea49d9acaecacd26898c3/experiments/gap-order-depth/reflection-plan.md) we repeated the calculation around one pooled fit, also scaling its errors by the inverse square root of one minus each row's leverage, and around continuation alone. Only continuation uses no fitted answers in constructing the centre. Pooled fits are used only to generate the scenarios. Every scored forecast still holds out its entire group.

| Reflection centre | History MSE, no addition | Passes at 0.5 m, own / matched / caller | Passes at 1 m, same order | Signed mean at 0.5 m | Best constant saving at 0.5 m |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original out-of-group | 5.77–11.83 | 5 / 0 / 0 | 12 / 11 / 12 | 0.220–0.686 m | 0.66–7.56% |
| Pooled | 4.93–5.93 | 8 / 1 / 3 | 16 / 16 / 16 | 0.274–0.652 m | 1.50–7.65% |
| Pooled, scaled | 5.27–6.37 | 8 / 2 / 3 | 16 / 16 / 16 | 0.266–0.660 m | 1.32–7.35% |
| Continue B | 5.87–8.14 | 1 / 0 / 0 | 4 / 4 / 4 | 0.286–0.645 m | 1.07–5.34% |

Each count is out of 16. **Own** assigns each version its own sign. **Matched** requires a scored primary block. **Caller** needs only A's eligible middle bin on the original clock. This reduces unassigned shifted cases from 53 and 48 to 2 and 7. No configuration passed with 0 or 0.25 m added, or when the largest group received no addition. No numerical or support failures occurred.

The final two columns use primary outcomes and average sign times error after refitting. The best nonnegative constant saving uses the answers. **The measured signed mean of 0.108 m and saving of 0.196% are below every half-metre scenario here**, even though many of those scenarios miss a gate. Failing a decision rule is different from reproducing the observed error pattern. A response before second 30, uncertain source assignment or a response in only some encounters could behave differently.

## What if we change the pressure record itself?

**The test can still miss a signal.** On our grid, 152 of 714 endpoints also supply the starting pressure in the next scored block, in both roles. @loglapa's [T-4449](https://github.com/DenisSergeevitch/whales2human/pull/4449) raised this problem on different recordings. In the first exercise above we changed outcomes while keeping their later uses fixed.

[Rebuild every history from one altered series per tag](https://github.com/H1D/whales2human/blob/d5b6c9ad00c22aa54ad3f023bf173681566c49b7/experiments/gap-order-depth/reflection-plan.md#what-if-a-changed-endpoint-reappears-in-another-history). Generate the same nominal outcomes around the original out-of-group forecasts. Move each B endpoint to the nearest depth giving the constructed separation. Apply the same displacement to all five pressure samples used for that reading. Taper it linearly to zero at the previous and next ten-second boundaries. Recompute both roles and all clocks from those same samples, including the history regressions. All scored windows and gap signs stayed the same.

With half a metre added, 152 nominal histories changed, as did 672 at −2 s, 142 at +2 s and 114 under the stricter copy screen. Of 16 cases, nine passed both 1% requirements and both controls, **six** passed all primary tests (previously five) and **none** survived −2 s. That clock failed in 15 of 16 cases overall, +2 s in ten and the stricter screen in one. No case passed without the addition. With reflections the largest imposed displacement was 27.99 m, so these are severe numerical challenges.

**One example needs no reflections.** Start with the actual movement and impose the half-metre correction, capped at the remaining separation. This changes no endpoint by more than 0.50 m. The −2 s clock can already see part of the change in its histories. [Repeat with a wider plateau](https://github.com/H1D/whales2human/blob/eda2d0a91aa972b90e0092eb4893ec529d7dc37b/experiments/gap-order-depth/reflection-plan.md#could-the-artificial-taper-itself-cost-a-win) so all clock settings read the same imposed displacement at the end and zero at the surrounding ten-second boundaries. The nominal histories and outcomes are identical between constructions.

| MSE saved against history (m²) | Original clock | −2 s | +2 s | Stricter screen |
| --- | ---: | ---: | ---: | ---: |
| Taper | +0.32962 | −0.23322 | +0.13476 | +0.34646 |
| Wider plateau | +0.32962 | −0.10760 | +0.17593 | +0.34646 |

Only the −2 s test fails in each example. Even the wider plateau does not recover the original click signs or membership at that clock. This verifies a limitation of the decision on two explicit paths. Neither path establishes a plausible dive or simulates how clicks would change with motion. [Replay](README.md#conditional-sensitivity).

## Why did the two shifts disagree?

**The two shifts recover almost the same amount of the imposed movement. They start from very different errors.** On the wider plateau above, the added movement improves the step's advantage over history by 0.271 m² at −2 s and 0.287 m² at +2 s. The measured step had already lost by 0.379 and 0.111 m² respectively. Only the second deficit is small enough to overcome.

[Account for both shifts](https://github.com/H1D/whales2human/blob/b3ff24d465043a7e91c187c447279bd5050bc779/experiments/gap-order-depth/reflection-plan.md#why-does-the-clock-check-miss-the-imposed-movement) using all 705 and 712 shifted rows. The entries above the final line add to the final gain before rounding. Positive values favour the half-metre forecast. Each column keeps its own weights throughout.

| Change in squared error saved (m²) | −2 s | +2 s |
| --- | ---: | ---: |
| Measured gain before adding movement | −0.37861 | −0.11083 |
| If every outcome moved half a metre with the shifted sign | +0.50000 | +0.50000 |
| No matching nominal outcome (53 and 48 rows) | −0.04637 | −0.03803 |
| Nominal sign opposite to shifted sign (113 and 104 rows) | −0.14899 | −0.15132 |
| Actual change in separation including the cap | −0.00113 | −0.00159 |
| Change in fitted history forecast | −0.03249 | −0.02230 |
| **Gain with imposed movement** | **−0.10760** | **+0.17593** |

With sign s and history error e, the step saves s × e − 0.25 in these rows. An absent addition costs half the row's weight relative to perfect agreement. An opposite addition costs its full weight. The last two adjustments use the measured changes in the synthetic outcome and prediction.

**Change just the forecast sign back** wherever the nominal block was scored, leaving other signs, all pressure readings and history fits alone. At −2 s that turns the synthetic loss into a **+0.15808 m² gain**. Yet on the measured movement the step still loses **0.26134 m²**. At +2 s the synthetic gain becomes +0.32404 m² and the measured loss is 0.11230 m². Omitting any of the four groups from scoring without refitting preserves every win and loss in this comparison. Mixing clocks this way checks the failure mechanism. It cannot tell which alignment was correct.

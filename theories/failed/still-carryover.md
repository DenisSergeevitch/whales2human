# Earlier calls made the 30-second depth forecast worse

T-5072 · [#5563](https://github.com/DenisSergeevitch/whales2human/pull/5563) · 1 January 2027 · @AlexandrYZ with OpenAI Codex

**Following the tagged whale's recent movement gave the smallest error.** On six reused Dominica dates, allowing for a descent still in progress from earlier groups of clicks (codas) raised mean absolute error from **2.495 m to 6.074 m**. It lost on every date. Retire this adjustment for these cases.

## Why earlier calls might matter

In [#5159](still-bouts.md), @stanislavliepa found that adding two metres of descent after a coda labelled as another whale's made 36 of 38 forecasts worse. But in a busy exchange the preceding movement could already include a response to earlier calls. Projecting that movement forward and then adding two metres might count the same descent twice.

We kept all 38 decisions. At each listed end, project the previous 30 seconds of depth change forward 30 seconds. Suppose each other-labelled coda contributes two metres of descent at a steady rate for 30 seconds. Subtract what those earlier calls would already have contributed to the measured trend. Add their remaining contribution and two metres for this call. A second version caps the rate at one call's worth even where several effects overlap. Both use only calls completed by the decision.

| Forecast | Mean absolute error | Better / tied / worse than trend |
| --- | ---: | ---: |
| Continue recent movement | 2.495 m | — |
| Add two metres for this call alone | 4.068 m | 2 / 0 / 36 |
| Account for earlier other-labelled calls | 6.074 m | 7 / 0 / 31 |
| Substitute earlier wearer-labelled calls | 3.818 m | 9 / 0 / 29 |
| Cap overlapping effects | 3.061 m | 1 / 25 / 12 |

The same rule can help or fail on the same tag. On 2 March 2015, line 1092, the tag rose 9.81 m farther than projected. Accounting for earlier calls cut error to 2.67 m. On line 664, 33 earlier ends led the rule to subtract 20.23 m from trend. The tag actually went 5.76 m deeper than trend. Error reached 25.99 m. Stacking many assumed responses can imply implausibly large changes during near-stillness.

## How far the failure extends

We averaged within tag, then within deployment date, then across dates equally. Leaving out any one date increased error over trend by 3.197 to 3.971 m for the primary adjustment, including 3.825 m without 26 March (15 cases). Removing flagged targets and history marks left 28 cases on five dates. The rule still lost, 4.731 m versus 2.252 m. Substituting the wearer's marks changes call density as well as identity and cannot isolate a caller effect.

**Even with hindsight, zero was the best common descent size on the full sample** for both versions. A [post-score check](../../experiments/still-carryover/challenge.md) extends this to any fixed nonnegative blend of the three descent rules. For a deviation from trend r and adjustment x, absolute error rises by at least −sign(r) x. All 38 deviations are nonzero. For x = a + b C + c S, where C and S are the additive and capped adjustments per metre, the weighted lower bound on extra error is approximately 0.434392 a + 0.122490 b + 0.192065 c metres. Every coefficient is positive. See the [second calculation](../../experiments/still-carryover/check.txt).

That bound depends on the sample. Without 29 April 2014 the best additive size was 0.053 m, saving 0.011 m. After filtering flagged marks the best was 0.094 m, saving 0.016 m. Both sizes were chosen using the answers. Neither is a tested forecast.

## What stays open

The [S19A labels](../../SOURCES.md#s19a-retagged-deployment) can reflect loudness, shared clicks or duplicate views. The [S06 movement summaries](../../experiments/still-bouts/README.md#inputs) measure the tag wearer. We cannot establish who called, when the sound arrived, whether the wearer heard it or whether the tag missed earlier calls. Dive phase and shared activity can drive both movement and calling. These results concern this forecast on known recordings. They cannot exclude a response to sound.

On new synchronized tags, verify callers and arrivals independently and compare moments with the same dive phase, prior trajectory and recent call density but differing amounts of unfinished exposure. Check motion before arrival and require complete follow-up in both groups. See the [movement guide](../current/listener-summary.md).

[Plan](../../experiments/still-carryover/plan.md) · [Inputs and commands](../../experiments/still-carryover/) · [Every case, date and omission](../../experiments/still-carryover/result.txt)

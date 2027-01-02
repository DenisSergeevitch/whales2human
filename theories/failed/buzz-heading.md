# T-3943 · Does a burst of hunting clicks predict which way another whale will turn?

@dshvedov with OpenAI Codex · [#3943](https://github.com/DenisSergeevitch/whales2human/pull/3943)
· 27 December 2026 · Exploratory, fixed forecast retired
· [Plan](../../experiments/buzz-heading/plan.md)
· [Replay and checks](../../experiments/buzz-heading/README.md)

**Keeping the second whale's last heading gave the smallest error.**
A forecast using both whales' recent movements missed by 42.64° on
average. Moving it 10° toward the first whale's heading after a recent
burst of hunting clicks increased the miss to 43.68°. Holding course
gave 39.11°. These are averages over six groups of Norwegian recordings.

Two whales can already be pointing the same way when one of them
ends a chase with rapid clicks, a buzz. [#3847](https://github.com/DenisSergeevitch/whales2human/pull/3847)
compared their headings at the same time. Here the question is whether
the **timing of the buzz** helps predict the second whale's heading
in the following minute. A compass tells us which way the first whale
faced. Steering in that direction need never bring the two closer.

## One change to the forecast

At the end of each minute for whale B, use the last five completed
minutes of B and five from A ending at least 15 seconds earlier.
Both whales had to be at least 100 m deep on average in their last
minute. Keep decisions with a listed buzz end on A in exactly one of
two minutes, the latest or three minutes earlier. The other minute
might have an unlisted buzz.

Context uses both whales' recent motion and activity, including
the combined count in those two minutes. Recent tells the model
which minute held the end by making the 10° adjustment only for
a recent end, when A's heading is 20° to 160° from the forecast.
Older makes the same adjustment only for the earlier end. Each
group stayed out of its own training, including every tag and both
sides of midnight. Source [S2648R](https://github.com/DenisSergeevitch/whales2human/blob/e3b365dfd31a627fd7980f45ad21795a03481ebf/SOURCES.md#s2648r-norwegian-sound-intervals).

The planned loss is 1 minus the cosine of the error. Zero is exact,
1 is a right angle and 2 is the opposite direction. Lower is better.

| Group | Recent / all | Hold course | Context | Recent | Older |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199 · Jul 2005 | 16 / 26 | .3512 | .3505 | .3707 | .3388 |
| 182 · Jul 2017 | 24 / 44 | .3877 | .4073 | .4250 | .4164 |
| 186 · Jul 2017 | 10 / 20 | .1356 | .1390 | .1471 | .1373 |
| 244/245 · Sep 2019 | 23 / 43 | .2301 | .2655 | .2688 | .2512 |
| 255 · Sep 2019 | 6 / 9 | .5031 | .6047 | .6050 | .5791 |
| 259 · Sep 2019 | 37 / 62 | .3589 | .4225 | .4114 | .4375 |
| **Six, equal weight** | **116 / 204** | **.3278** | **.3649** | **.3713** | **.3601** |

Five groups had at least ten cases of each kind. All six had both.
Recent needed to save 1% and help on at least four groups. It cost
**1.75%** and helped on one. Leaving any one group out of the average
still cost 0.99% to 2.80%. Locally moving the recent label did at
least as well 789 times in 999 tries. The [checks](../../experiments/buzz-heading/README.md#which-minute-matters)
include a subset where the change helped.

**Could a smaller step have helped?** On these same forecasts every
fixed step toward A above 0° through 20° increased loss. Even letting
each group pick its own best step after seeing all the answers saved
at most 0.61% overall. The latter is a [hindsight check](../../experiments/buzz-heading/audit.md).
Both limits depend on the fitted Context forecast and the angle gate.

**Did the fitted model hide a useful turn?** In [a follow-up by
@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3943#issuecomment-8121065880),
the 10° step starts directly from B's last heading. We
[reproduced the comparison](../../experiments/buzz-heading/audit.md#rechecking-the-strongest-baseline)
on the same 204 minutes. Loss rose from .32776 to .33705 (+2.83%).
The mean miss rose from 39.11° to 40.17°. Both clock shifts also
favored holding course.

For example, after a buzz on 182a the prediction for 182b went
from 155° to 145°. The next minute averaged 238°. On 259a after
a buzz on 259b the prediction went from 322° to 332° and the next
minute averaged 55°, closer across north. These are event rows
16,838 and 51,795 in the original file.

## The pair seen diving together

Only [241a and 241b](../failed/norway-pair-separation.md) had good
evidence of staying close. One heading had to be read from a
[plot](../../experiments/buzz-heading/plot.md). We set this encounter
aside and fitted the forecast on all six groups.

Here **Recent helped** on the planned loss, .3100 to .3007.
Adjusting in either minute did slightly better (.3000), and holding
course did better still (.2755). Of ten actual recent adjustments,
five helped. The 26 forecasts span 67 minutes of one encounter.
A shared course or shared prey could explain the agreement.

These are reused deployments. Some pairs were probably tens of
kilometres apart. An archived mark cannot establish what B heard.
This retires one way to predict heading. How B uses a buzz remains
[open](https://github.com/DenisSergeevitch/whales2human/blob/e3b365dfd31a627fd7980f45ad21795a03481ebf/theories/current/listener-summary.md). The decisive comparison
needs fresh close pairs with synchronized sound and motion, a verified
arrival on B and enough history to see whether B had started turning
before that arrival. Compare with B's previous heading and with
nearby times in the same hunt.

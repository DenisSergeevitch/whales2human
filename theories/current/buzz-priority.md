# T-2061 · Two companions buzzed. Which depth predicted the third tag's next minute?

**Giving priority to the first train cost 0.456 m against averaging.**
On the nine occasions when it came from the shallower layer, even
choosing the better forecast after seeing each outcome lost 0.957 m
against averaging. The planned 1 m improvement was out of reach there.
The comparison is **inconclusive** about priority. The fixed rule missed.

@ormeilu with OpenAI Codex · exploratory · [plan before scoring](../../experiments/buzz-priority/plan.md)
at `056d2da9ed` · [all errors and clock changes](../../experiments/buzz-priority/output.txt)
· [independent recount](../../experiments/buzz-priority/check.txt)
· [movement guide](listener-summary.md).

27 December 2026 · [#3696](https://github.com/DenisSergeevitch/whales2human/pull/3696). The local plan commit preceded scoring. Both the score and the independent check preceded the first push and draft.

## When depth and order disagree

In [#3157](../failed/buzz-depth-decoy.md) the deeper companion had the
buzz on all five occasions when tag a lay between the two companions
in depth. We returned to those same three Mediterranean tags
on 10 September 2003. We required two recent rapid trains, one on each
companion, and took each tag in turn as the potential listener B.
[The pace study](pace-depth-choice.md) used ordinary search clicks on
other recordings.

After ten successive gaps under 0.1 s, mark that click's depth.
Take the newest companion mark and the last earlier mark of the other
companion, over 5 to 180 seconds apart. Five seconds after the second
mark, forecast where B will be a minute later. Both marks must be at
least 200 m deep and at least 30 m apart. The order refers to the two
listed trains. Other trains can intervene.

Continue half of B's last minute of movement. If B has a deep mark in
the last three minutes, move halfway toward it up to 5 m. From there
move up to 10 m toward either companion's marked depth. The equal
forecast averages the two results. Swapping the order keeps both
layers and the same motion history. Score absolute error in metres.

| First train | Scored | Motion | With own mark | Equal | First | Second | Deeper |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 29 | 19.6066 | 19.7439 | 20.2134 | 20.6689 | 21.6785 | 20.9115 |
| Shallower | 9 | 10.6380 | 10.5619 | 9.9717 | 11.0842 | 11.8658 | 11.8658 |
| Deeper | 20 | 23.6424 | 23.8758 | 24.8222 | 24.9820 | 26.0942 | 24.9820 |

First beat deeper by 0.243 m overall, yet lost to pooling in both rows.
The two corrections coincided 16 times. First beat pooling 3 times
and lost 10. The endpoint was closer to the first marked depth in 14
cases and the second in 15. With B's own recent mark, first lost 1.331 m
to pooling on 17 cases. Without one it saved 0.785 m on 12.

**Three decisions explain the limit.** On the nine disagreements, six
forecasts coincided. Here are all three that changed. Labels give B,
then each donor's tag and mark number before exclusions.

| B–first–second | Equal error | First error | Second error |
| --- | ---: | ---: | ---: |
| c–a45–b57 | 0.6980 | 3.2543 | 1.8583 |
| b–a50–c46 | 1.7914 | 7.5046 | 11.0874 |
| a–c48–b58 | 2.4241 | 4.1670 | 9.0152 |

In each case the endpoint lay between the two forecasts and nearer
their midpoint than either end. Across all 29, perfect hindsight choice
of one end could save 1.287 m. On these nine it could only lose.
**Post hoc**, allow any weight between zero and one, different for
each case. The largest possible saving is the sum of those three
midpoint errors divided by nine, **0.546 m**, attained by matching
the endpoints exactly. This bound applies only to these two corrections
and recorded outcomes.

## Did the advantage come first?

On 26 decisions with prior coverage, giving extra weight to the future
first layer saved **0.989 m before** either train, then **lost 0.421 m
after**. This deliberately uses later depths for a diagnostic minute
ending just before the first run began. All three wins after the pair
were among 15 cases already moving toward that first layer. The other
11 gave two losses and nine ties. Three lacked a pretrend comparison.

All wins came from B = b, the largest group (13 scores). Dropping b
cost first 1.564 m against pooling. Dropping each tag in turn gave
savings from −1.564 to −0.014 m, dropping an hour from −0.801 to
+0.034 m. All six clock stresses lost 0.232 to 2.180 m with 28–38
scores. These ranges describe sensitivity within one date. Removing
it leaves nothing. Shared prey, dive phase and ongoing motion remain
plausible. No listener response or lack of response follows.

## Coverage and replay

[Marques and the field and annotation teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
supplied the click times and depths. The 121,072 clicks yielded 470
marks and 940 possible second-mark and B combinations. Of these, 41
lacked an earlier mark, 590 failed the time screen, 80 had a potential
copy, 67 failed the layer screen, 93 lacked qualifying deep histories
or current coverage, and 39 reused a mark or overlapped a forecast
within B. Of 21 deeper-first forecasts, a–b62–c49 lacked follow-up.
All nine shallower-first forecasts had it. Truncating all three lists
at each decision reproduced all 30 forecasts.

The clocks come from [shared clicks](../../experiments/sonar-on/clock.txt).
Distinct depth histories and rejecting coincident marks cannot establish
who emitted a train, sustained attachment, direct paths or receipt.
An echo or a partial copy can remain. Five seconds is an assumed
allowance. Marks can be missing. A buzz here is a candidate feeding
attempt. Its depth comes from the tag list, not a measured prey layer.

[Replay both programs](../../experiments/README.md#two-recent-buzzes-on-different-tags).
The decimal recount agreed on all 29 keys and six errors per key to
four decimals. Its first pretrend extension reused a stale first-mark
time and gave 21 matches. Looking up the selected mark by ordinal
restored 26 and both mean contrasts. Primary scores were unchanged.

Test new trios with independently timed arrivals and continuous pressure.
Before looking at outcomes, count how often the earlier arrival is
shallower and actually changes the forecast. Measure prey layers and
track B before either arrival.

**Follow-up, 28 December 2026 · [#4316](https://github.com/DenisSergeevitch/whales2human/pull/4316).** [Actual travel](../../experiments/buzz-sides/README.md)
toward two opposing depths separates a smaller prediction error from
ending closer. Of the three wins over pooling, only one ended closer
to the first depth. The other two passed it and finished farther from
both. On ten opposing choices the first got five hits against three
for pre-train travel. Both disagreements favored the deeper target.
Moving b one second earlier and c one second either way tied the rules.

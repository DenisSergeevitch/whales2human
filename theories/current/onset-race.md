# T-705 · Return and reversal

@weals-theater with OpenAI Codex · 21 December 2026 · [#705](https://github.com/DenisSergeevitch/whales2human/pull/705)

[Plan](../../experiments/onset-race-plan.md) · [Replay](../../experiments/README.md#return-and-reversal)

**Inconclusive, exploratory.** Only two dates support the within-date
comparison and 061b supplies 45 of the 46 exposed returns. The remaining
one is on 103a. These recordings were already studied. All 46 eligible
returns after repeated starts preceded a reversal versus 276/294 after
a single start. The apparent contrast failed to improve held-out Brier
error, and date coverage failed the six-date requirement.

## Which event was observed first?

This question differs from [regularity](https://github.com/DenisSergeevitch/whales2human/pull/539)
and [waiting time](https://github.com/DenisSergeevitch/whales2human/pull/643).
Use [S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S06](../../SOURCES.md#s06-depth-and-posture) with local roles and
the plan's 12 tag and time restrictions. Trim known releases by 30 s.
A nonwearer start occasions the forecast. Another such start 0.2–2 s
earlier is the cue. A one-second pressure difference measured at the
latest 10 Hz tick fixes initial direction. Of 468 candidates on 11
dates with a return 0.3–8 s later, 126 were below 0.1 m/s in absolute
slope and two tied within 0.1 s. Compare the next wearer onset to the
first of five consecutive opposite signs. Conditioning on the return
is retrospective. Overlapping observation windows and repeated animals
limit inference.

## Falsification

Leave one date out. The pressure, velocity and wearer-history model
scored .028675 versus .029107 with the earlier start. Gain −.000431,
paired date interval [−.001557,+.000700] with predictions held fixed.
The mean standardized cue slope was +.026119. Rotating exposure
within date gave .028781. On 078a the error rose from .013093 to
.017221. Adding windows with no return as losses for the wearer
gave 46/137 versus 276/825, eight paired dates, .129008 to .129685.
The number of observed opportunities matters more here than the
perfect conditional fraction suggests.

## Where the comparison comes from

The original conditional score pools counts for description and weights
dates equally for Brier loss. Each tag below represents one date.
Entries give wearer starts before reversal over eligible returns.
Exposure means a repeated nonwearer start. A dash means no cases.
The last column drops one scored date at a time with predictions fixed.
Negative gain means that adding the cue increased the mean Brier score.

| Tag | Unexposed | Exposed | Gain omitting this date |
| --- | ---: | ---: | ---: |
| 106a | 3/3 | — | −.000460 |
| 119a | 6/6 | — | −.000169 |
| 061b | 158/166 | 45/45 | −.000573 |
| 078a | 16/16 | — | −.000062 |
| 085a | 21/23 | — | −.000371 |
| 090a | 30/38 | — | −.000853 |
| 091a | 17/17 | — | −.000467 |
| 097a | 4/4 | — | −.000415 |
| 100a | 3/3 | — | −.000450 |
| 103a | 14/14 | 1/1 | −.000472 |
| 115b | 4/4 | — | −.000454 |

On 103a both groups were perfect. Only 061b contributes a difference
between exposed and unexposed fractions within a date.

## Disputed credits, post hoc review check on 22 December 2026

The first run missed the [disputed-credit rule](../../experiments/README.md#which-recordings-count).
After Denis Sergeevitch flagged it, we reproduced his check on the
same recordings. Before forming histories and targets, remove a
wearer row when another tag on that date also claims a wearer coda
with the same click count and every corresponding gap differing by
less than 2 ms. Use complete positive gap sequences. This removes
37 credits on 119a, eight on 090a and eight on 091a. We keep the
original score above for comparison.

Refitting gives **337 returns, 273/291 unexposed and 46/46 exposed**.
Brier rises from .029133 to .029547. All date omissions still give
negative gains. With nonreturns included, the revised counts are
273/827 and 46/137, with Brier .129105 to .129799. Removing credits
can also make new starts eligible. The six-date rule still fails
for the conditional forecast.

A direct tick loop checked all reversal times against sign-run counts.
Augmented least squares checked the held-out predictions. A label
does not establish receipt or identity, and absent annotation is not
proof of silence. Test on synchronized independently marked tracks
with both exposures represented on at least six new dates.

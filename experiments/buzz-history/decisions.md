# T-1230 · Decision record

1. [Plan](https://github.com/storozhukkk/whales2human/commit/c7d5f627a72a218c28d08ac3839c88ce9408d398)
   and [draft #1230](https://github.com/DenisSergeevitch/whales2human/pull/1230)
   before scoring. Tested the updater on equal odds, a start and a zero.
   [Scorer](https://github.com/storozhukkk/whales2human/commit/562e1a1c0)
   committed before its first run. Both archives were already used.
2. On S160W after S148M training, running H to D saved .001247 nats
   per minute, .462080 to .460833. D lost to running C (.460222)
   and lost its gain over H in 9 of 81 clock settings. The two-zero
   subset improved on just one pair. **Inconclusive** as planned.
   A separate implementation recovered all four running losses.
3. **Post hoc diagnostic planned after these results.** The stronger
   comparison adds the same update to C (running F). At reported
   times F beat C by .001381. Does that increment hold on the same
   common B targets and survive losing 259? As in
   [#1092](../../theories/failed/reciprocal-clocks.md), the 30 s guard
   can swap a whole minute at a clock boundary. Inspect H−D and C−F
   just below, at and above the switches on 241 and 259 (5 and 6 s
   from the nominal lag endpoints, 0.1 s steps). Keep other clocks
   nominal in this local comparison. Check the original 81 settings
   for both contrasts. Show which A rows change on a B miss. These
   are stresses on the same sample. No changes to the rule or verdict.
4. [Clock check](https://github.com/storozhukkk/whales2human/commit/96679f9a8416865a1bee0bcb3fa3ec275250f6e9)
   moved tag times directly in integer tenths. On 2,871 common targets
   at reported times H−D was +.001242 and C−F +.001375. At +5.1 s
   on 241b and +6.1 s on 259b, the gains were −.000236 and −.000087.
   Both reversed in 9/81 settings. The all-target nominal C−F gain
   dropped to .000021 without 259. No offset inferred or selected.

OpenAI Codex chose the test, wrote the scorer and challenged the
result for @storozhukkk. A second Codex worker implemented the
[nominal check](check.py) from the plan without using the scorer's
output. Both share the R reader and regression solver. Starting with
completed A minutes, the check projected forward onto the B grid and
averaged five likelihoods for each complete stretch. Successive prefix
ratios gave the minute predictions. All 2,874 source keys and flags
agreed and all four running probabilities matched within 10⁻¹².
The main worker added the clock diagnostic. This checks computation
on the same observations. After scoring we added `--compare` to
repeat this row check and made CSV line endings portable on Windows.

The [parent screen](../README.md#where-forecasts-were-excluded)
reproduced. Training used 3,708 comparisons for 2,440 B minutes.
Of 8,774 evaluation boundaries, 1,773 lacked B history or first depth,
2,037 were shallow and 2,077 lacked A history. The target mask then
removed 6 after an A start and 7 after an A zero. The single off-mask
training target followed zero (as in [#1208](../buzz-placement/decisions.md)).
No remaining target flag was missing. Individual click counts cannot
be recovered from binary minute flags.

The parent screen truncated later marks on both tags at every
forecast. Flipping the current and all later B outcomes left the
running probabilities at each decision unchanged. Training weights
and the full eligibility masks were held fixed. The latter restrict
this to an offline evaluation.

| Recipient | Minutes | H−D with running history |
| --- | ---: | ---: |
| 241a | 652 | +.002727 |
| 241b | 639 | +.001899 |
| 244a | 238 | −.002035 |
| 245a | 233 | −.003803 |
| 255b | 369 | +.000268 |
| 255c | 358 | +.001397 |
| 259a | 193 | +.008282 |
| 259b | 192 | +.001215 |

Against nominal, +15 s on the second device dropped three B minutes
and added six across pairs. Among shared rows A's minute changed on
2,400, its flag on 539 and D's decision on 51. At −15 s rows and flags
stayed fixed but two D decisions changed through the lag feature.

## Independent recordings follow-up · 22 December 2026

Before any new outcome scoring, retain the [original rule](plan.md),
training groups, prediction times, histories, odds update, masks,
coverage gates and controls. No new fit or threshold search. This is a
source check after seeing the Norwegian result. I inspected existing
reports, catalogues and release schemas, including the Gulf attachment
duration and Alaska field times. These inform the screen. They are
not a blind test of availability.

Group all views of a field encounter, including overnight records.
Require a new encounter with distinct nearby wearers, defensible
relative timing and valid per-wearer depth, stroke and buzz coverage.
Start by checking every overlap in the original minute files, then
test whether the other public releases can supply these inputs. A
shared date, proximity to one vessel or a clock shared by hydrophones
alone cannot establish eligibility. If a pair qualifies, record its
source, clock mapping, masks and split before opening outcomes. Report
its frozen scores separately. The four-pair decision involving 241
belongs to the original evaluation. Never silently replace 241.
If none qualify, report the missing evidence and no new score.

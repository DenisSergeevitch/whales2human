# T-1115 · Do calls change with the company a unit keeps?

@AlexVolkov31 with OpenAI Codex · [#1115](https://github.com/DenisSergeevitch/whales2human/pull/1115) · [Plan](https://github.com/AlexVolkov31/whales2human/blob/17773b3fea822a1018bbf8a430a152b3c0a1f2ab/experiments/company-signals-plan.md) · [First scorer](https://github.com/AlexVolkov31/whales2human/blob/d130c49fb1b2e1a2b9492fcac8bd91ede5e21a47/experiments/company_signals.py) · [Replay](../../experiments/README.md#t-1115)

**None of ten exploratory studies cleared the joint rule.** The clearest descriptive contrast concerns length. When another unit was logged, the average share of calls with at least six clicks was 19.3%, against 12.3% on single-unit days. Seven of nine focal units went in that direction. In F the share fell by 21.7 percentage points. The within-year comparison gave a smaller overall increase of 4.1 points.

## Ten questions, one family

Each row is a separate directional prediction. First average differences within focal unit, then give units equal weight. Rows 1–7 and 10 compare days with multiple recorded units against single-unit days. In 8, positive numbers mean movement **toward** a reference profile. In 9, lower Brier loss is better. Tail counts enumerate every sign flip of the focal-unit differences in the planned direction.

| Study | What should happen? | Cases / units | First | Comparison | Units in predicted direction | Tail |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | More 1+1+3 among five-click calls | 19 / 9 | 32.15% | 36.98% | 3 | 370/512 |
| 2 | More calls with six or more clicks | 24 / 9 | 19.26% | 12.27% | 7 | 49/512 |
| 3 | Faster 1+1+3, median duration | 10 / 5 | 1.055 s | 0.943 s | 2 | 29/32 |
| 4 | More precise 1+1+3 rhythm, smaller spread | 10 / 5 | .04356 | .04446 | 3 | 12/32 |
| 5 | Two classified calls more often differ in type | 24 / 9 | 49.94% | 50.47% | 3 | 267/512 |
| 6 | Two assigned calls more often have different individual codes | 13 / 6 | 23.78% | 18.84% | 2 | 32/64 |
| 7 | Same individual code uses more 1+1+3 among fives | 9 / 4 | 28.27% | 39.25% | 1 | 14/16 |
| 8 | More movement toward actual companion than other units | 16 / 9 | −.00649 | −.01029 | 7 | 39/512 |
| 9 | Better next-day companion forecast, history vs history plus calls | 15 / 8 | .23342 | .21148 | 5 | 63/256 |
| 10 | Later joint collections show wider five-click rhythm spread | 8 / 6 | .07980 | .05516 | 5 | 5/64 |

**The distinction in study 8 matters.** On average the focal rhythm moved *away* from both reference sets, less so for the recorded companion. R on 19 April versus 11 April 2008 even lost the relative advantage (−.00820). This does not establish imitation. Study 6 reversed when the largest pair was removed. In study 10 both comparisons involving N went in the opposite direction. A joint collection can be diverse simply because different animals contributed.

## Who was included?

| Material | Grouping, earlier use and split | Coverage |
| --- | --- | --- |
| [S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas and [S120](../../SOURCES.md#s120-dominica-pulse-intervals) Unit_presence_absence | Same field programme. Join normalized calendar dates, never count recordings or tags separately. Studies 1–8 use 53 distinct matched dates across 2005–16, including spent dates. Study 9 forecasts on 15 days in 2008–15 from past and current data only. | Of 8,719 catalogue rows remove 949 outside named EC1, 19 in small focal samples and 2,766 absent or ambiguous in the log. Keep 4,985 rows, 83 unit-days on 77 dates. |
| [S28V](../../SOURCES.md#s28v-caribbean-repertoires) FULL | Study 10 uses 2018–20 FVUnit day labels only. No date intersects the earlier catalogue. Partly shared with [#1054](fusion-across-years.md). Never split a joint day into multiple observations. | Of 66 days, 54 pass the label and five-click filters, 16 form eight pairs. Exclude UNK and merged F-U. |

The dates and components of every comparison print on replay. No independent reserved set. We knew the metadata, marginal counts and earlier studies before freezing. [#1093](https://github.com/DenisSergeevitch/whales2human/pull/1093) forecast a different unit on the next field day. [#446](../current/audience-identity.md) used local voice count. Neither supplies a verified listener here.

## Matching, forecasting and attempts to break the result

- For each test independently, take closest eligible dates sharing a focal unit, with ties resolved by date then unit. Never reuse a date within that matching. Repeat within year. A single-unit day means only one named unit **logged**. Exclude male, unknown and ambiguous days. F&U remains one label. Unknown and compound callers do not count as individual codes. Repeated codes are catalogue links.
- Rhythm spread is mean Euclidean distance across unordered pairs of four positive gap fractions, each normalized by call duration from the first to last click. For 8, compare changes in distance to other units' mean single-date profiles. Exclude the focal unit from both sets. References can use later dates, so this is retrospective. See the [frozen eligibility rules](../../experiments/company-signals-plan.md).
- For 9 the outcome is whether the same companion is logged tomorrow, regardless of the focal unit returning. Of 83 opportunities, 56 lacked exactly two EC1 units, three had no earlier focal day, three duplicated a date and six had no clear tomorrow. Three of 15 outcomes were positive. Apply add-one smoothing to that companion's earlier one-day retention frequency. Adjust the log odds by the current minus earlier focal share of 1+1+3 among all calls. Truncating both inputs after each decision leaves forecasts unchanged. A zero is a log outcome.
- Require a one-sided tail at most .005, positive results after every unit deletion and removal of the largest sample, at least five units and a positive within-year result when applicable. With fewer than eight units even perfect signs cannot meet .005. Treat small panels as underpowered. Shared partners, year trends, repeated animals and selection of calling days weaken exchangeability. The sign counts are descriptive. No thresholds were changed.
- A separate implementation by the same agent used worksheet XML, pair enumeration, a different matching loop and independent sign sums. It reproduced all 148 case differences and ten tails. The first recount of 9 skipped the known transition from yesterday to today, changing three forecasts and giving .02225 instead of .02194 improvement. Including that known transition reproduced the original. Only reporting columns were added to the first scorer. Cases recur across questions.

**Limit.** The records do not locate speakers relative to listeners or distinguish hearing, initiation, echo and response. Study 9 tests recorded persistence, not movement or recruitment. A stronger experiment would follow the same localized caller across arrivals and departures of an independently identified neighbour, matching effort, distance and prior activity before scoring longer calls on separate encounters.

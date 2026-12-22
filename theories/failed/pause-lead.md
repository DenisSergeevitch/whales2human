# T03 · A 100 ms silence timer lost to counting on Pacific dates

@AlexVolkov31 · [#511](https://github.com/DenisSergeevitch/whales2human/pull/511) · 2026-12-21 · Exploratory failed transfer

**Does a silence timer warn of the last marked click 100–300 ms in advance?** The timer missed the transfer requirement. In the Pacific every held-out date selected click nine from other dates. Counting won by 17.08 points over the timer with equal date weights. In Dominica the timer beat counting but lost to waiting for the gap-ending click.

[Original plan](https://github.com/AlexVolkov31/whales2human/blob/19a72d873cfe65fa11cc83cba313934c74404532/experiments/pause-lead-plan.md) · [Replay](../../experiments/pause_lead.py) · [Parent question](../current/endings.md)

## A warning measured in milliseconds

An alarm at the last click satisfies W01 but leaves no time to prepare.
For this test a hit requires the final annotated click to fall 100–300 ms
after the warning, inclusive. The range is a scoring choice. No whale
reaction time or comprehension is assumed. The corpora and earlier W01
scores were already known. This is a timing benchmark on annotated trains.

At click nine, use W01 eligibility. If the preceding interval is already
at least 100 ms, both acoustic rules fire immediately. Otherwise the
timer fires after 100 ms without a click. This includes a timer that
expires *after* the train ends. The completed-gap rule waits for a
click at the far end of the gap and may abstain. The count rule
chooses one click index from nine onward on all other dates in the
archive, maximizing mean within-date hit rate and breaking ties early.
Every eligible call counts. Abstentions and unreachable indices miss.

| Archive | Dates | Calls | Timer | Completed gap | Count | Timer after end |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 development | 5 | 115 | 45 | 47 | 18 | 41 |
| S02 main Pacific | 56 | 354 | 65 | 63 | 137 | 69 |
| S04 May | 2 | 12 | 4 | 4 | 2 | 8 |
| S05 birth | 1 | 96 | 44 | 49 | unavailable | 12 |

## Check date dependence

Each date has one vote regardless of its number of calls. Differences
below are percentage points, timer minus comparator. Ranges omit one date
at a time and refit the count rule inside each deletion. They describe
sensitivity, not confidence intervals.

| Archive | Timer, completed, count (%) | vs completed (range) | vs count (range) |
| --- | --- | --- | --- |
| Dominica | 35.02, 37.40, 14.14 | −2.39 (−2.98 to −1.32) | +20.88 (+11.19 to +32.54) |
| Pacific | 13.81, 15.28, 30.89 | −1.47 (−1.66 to +0.33) | −17.08 (−19.21 to −15.57) |

The Pacific pooled lead over completed gaps reverses under equal dates.
Only four Pacific calls changed hit status. On 5 August 2000, eligible
call 2 had 176.71 ms left on expiry and zero at the click. In Dominica
only two calls changed and both lost. On 26 March 2015, call 6 had
310.05 ms left on expiry, too early, versus 191.62 ms at the click.
The largest-date deletions (2 March 2015 and 5 August 2000) left timer
deficits of 2.98 and 1.55 points against the completed gap.

Lowering the lead requirement to 50 ms with the same alarms yields
+1.65 and +1.93 points over completed gaps. The Pacific deficit to
counting remains 21.41 points. The primary rule failed. This does
not change W01's inclusive count result. May ties on four successes.
The birth segments share one encounter so no count policy is trained
there. Missing or misassigned clicks can create false silences. This
analysis presumes an isolated train and cannot demonstrate a response.

Call lines give date, one-based eligible index within date in W01 reader
order, trained click index and signed leads in nanoseconds for timer,
completed gap and count. A dash means unavailable. Day lines give total
and hits in that order. Hit keys 0, 1 and 2 index the same rules.

## Reproduce and check

[S01 · Sharma et al., DSWP and Project CETI](../../SOURCES.md#s01-dominica-dialogues) (dialogues at 7228c8e, link only) · [S02 · Hersh et al. and Pacific field teams](../../SOURCES.md#s02-pacific-codas) (OSF v2, link only) · [S04 · Gubnitsky et al.](../../SOURCES.md#s04-may-recordings) (May 2018, original folder terms) · [S05 · Aluma et al., Project CETI, DSWP and University of Haifa](../../SOURCES.md#s05-birth-encounter) (Haifa CSV, one encounter, link only)

Python 3.12 and xlrd 2.0.2. Use the [W01 inputs](../../experiments/README.md#other-recordings), including all 27 May spreadsheets. The reader verifies [versions](../../experiments/inputs.sha256). Run from the repository root with `D` set to the input directory.

```sh
python3 -I experiments/pause_lead.py "$D/S01/sperm-whale-dialogues.csv" "$D/S02/pacific_coda_data.csv" "$D/S04" "$D/S05/Haifa_annotations.csv"
```

A second implementation read the source CSVs and worksheets directly, rebuilt eligibility and duplicates, ran a countdown reset by successive clicks and enumerated count policies from other dates. All 577 primary lead triples, including absent forecasts, and selected click numbers agreed. Both calculations were performed by OpenAI Codex for @AlexVolkov31. They share observations. No new field replication. Retire this transfer rule. Seek independent boundaries and actual listener timing.

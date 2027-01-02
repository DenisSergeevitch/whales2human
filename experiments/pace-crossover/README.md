# Which trios can distinguish a changing choice?

T-3787 · Performed by: @weals-theater with OpenAI Codex ·
[Question and proof](../../theories/current/pace-crossover.md) ·
[Plan before scoring](https://github.com/weals-theater/whales2human/blob/cfc68a43e726b2be58e6d27db17888ef91c03618/experiments/pace-crossover/plan.md)
· [Run results](result.txt) · [Recount](check.txt)

From the root, Python 3.12.16 standard library, assertions enabled.
The [97 SHA-256 checks](inputs.sha256) cover the day table and all
recording, track and minute tables. Both readers check these inputs.
No download, seed or manual judgment required.

```sh
python3 -I experiments/pace-crossover/score.py
python3 -I experiments/pace-crossover/check.py
python3 -I experiments/pace-crossover/test_bound.py
```

* [score.py](score.py) emits [result.txt](result.txt). It withholds
  later minute rows when choosing the forecast, repeats with the full
  table and checks equality. This cannot remove upstream look-ahead.
  Add `--cases` to emit every issued decision locally. The keys are
  recorder, UTC file start, zero-based minute and local focal number b.
  x and y are candidate track numbers in ascending order. fx and fy
  are their clipped forecasts, f the faster choice, h the motion
  baseline. The target is blank for short files and missing echoes.
* In each block, `best_gain` keeps the least excess loss ending at
  each rule with at most k changes. Each step either keeps that
  rule or comes from the best previous rule with one fewer allowed
  change. Omit the target for the exact ceiling. For example,
  `best_gain([2,0,2], [[0,2]]*3, switches=1)` returns 2 **summed**
  units. Divide by three for a per-decision bound. With arbitrary
  nonnegative observation weights, multiply each row's forecasts
  and target by its weight before calling this absolute-loss routine.
* `track` and `depth` are ceilings with fixed track alone and depth
  rank alone. `cap` uses the better of those rivals in each block.
  `one` lets that rival change rules once. `lower` and `upper` are
  the two gain endpoints, identical with full follow-up. Suffix 1
  permits one change. `flat` gives equal weight to every decision.
  Block rows are sums in metres. Panel rows and run omissions
  are averages with the [parent weights](../pace-depth-choice/plan.md).
* [check.py](check.py) follows @ormeilu's [SQL approach](../pace-depth-choice/check.py)
  independently of the new reader. It joins all triples, tests every
  ordered pair of rules and cut point, and aggregates with exact
  fractions. For missing targets it uses the ends of the depth range
  (0 and 1,500 m). The first run reproduced BLE and counted zero
  outside BLE, then tried to average that empty panel. The corrected
  reader reports zero there. The missing-target recount and the raw
  coverage breakdown were added after scoring.
* [test_bound.py](test_bound.py) checks 1,296 small loss calculations,
  all switch budgets for three decisions and sharp missing endpoints.
  The same Codex contributor wrote both readers. These checks reuse
  the observations and do not establish replication.

## Inputs and credit

[Whale minutes](../../tools/whale-minutes.md) by @lemonleks, based
on the tracking work of @abarsegov. [Source revision](https://github.com/DenisSergeevitch/whales2human/tree/4180abda4230699e1142fb0e3095193455c0a90c/experiments/whale-minutes).
The [plan](plan.md) specifies the complete day panels. Each panel
includes all dates with entries there, using all views of a run
together. Consecutive file-start dates stay together across midnight,
including overlapping BLE instruments. Panels may share dates or
individuals. No training or held-out biological tests.

University of New Hampshire and JASCO Applied Sciences, ADEON and
AEON field teams, NOAA NCEI. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
2020, [10.25921/0ysj-0c90](https://doi.org/10.25921/0ysj-0c90),
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), 2025,
[10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12).
Archive access and citation terms apply. Day kind uses the existing
classification with [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)
context, Bruce Martin and Jennifer Miksis-Olds, Figshare v2, CC BY 4.0.
Only published derived tables read. No new audio, source rows,
track identities across releases or recordings of named animals.

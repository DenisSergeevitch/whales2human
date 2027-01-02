# How much does a paired comparison depend on a single date?

T-5674 · [#5674](https://github.com/DenisSergeevitch/whales2human/pull/5674)
· @eugeneasib with OpenAI Codex · 2 January 2027
· [Fixed checks](https://github.com/eugeneasib/whales2human/blob/b881e3a2a17f584775adb995223dc37cd2b77f8f/tools/paired-influence/plan.md)

A candidate forecast can fix some mistakes while making others. Count
these changes before comparing means. In the published [W02](../../discoveries/dive.md)
panel the speed rule got one more trip right than tempo. Omitting
2 March 2015 leaves a tie under both weighting rules.

## Run on your own paired scores

From the repository root, with Python 3.12 and its standard library,
try [six synthetic cases](example.csv).

```sh
python -IB tools/paired-influence/compare.py tools/paired-influence/example.csv --mode hits
python -IB tools/paired-influence/compare.py tools/paired-influence/example.csv --mode hits --margin 0.05 --json
```

The forecasts each score four out of six but disagree four times.
The candidate loses twice in the larger group and wins in both small
groups. Equal weight per group gives it a gain of 1/2. With a zero
margin both small groups must be removed to erase that gain.

Supply a UTF-8 CSV with header `case,group,reference,candidate` in
that order. Each case key must be unique across the entire file.
Use nonempty, unpadded, printable identifiers. Keep all views of one
event together and deduplicate *before* export. Choose at least two
groups. Use the same eligibility rule on both sides and report any
abstentions upstream. Missing values terminate the audit.

- `--mode hits` takes correctness flags 0 or 1, not the two predictions.
  Positive gain means more correct cases for the candidate.
- `--mode loss` takes nonnegative loss on each case, e.g. squared
  probability error. Gain is reference minus candidate. Decimal inputs
  allow up to 24 digits on each side, no exponent.
- `--margin` is a nonnegative decimal in those units. For hits,
  0.05 means five percentage points. It defaults to zero.
- `--json` gives schema version 1. Means, margins and shifts are exact
  rational strings. Counts are integers. Each omission gives the new
  gain and its shift from the full mean. An empty `erase` list means
  the full mean already misses the strict margin. A nonempty list is
  one shortest deletion witness. Null means no nonempty retained set
  can miss. Group labels appear in the output. Use public labels or
  de-identify locally before sharing.

## Why the witness is minimal

[The audit](audit.py) assigns each group its average gain and weight.
Weight equals case count for the pooled mean, one for the equal-group
mean. Subtract the margin from each group average and multiply by its
weight. The candidate clears the margin exactly when the **sum** of
these signed contributions is positive. Among all deletions of size k,
removing the k largest contributions leaves the smallest sum. Check
those prefixes in order, never removing every group. Ties break in
group label order. The witness check needs one sort, followed by a
linear scan. It is descriptive and assumes fixed forecasts.

## Reproduce the public checks

```sh
python -IB tools/paired-influence/replay.py
python -IB tools/paired-influence/w02.py
python -IB tools/paired-influence/lead.py
```

[Eleven tests](replay.py) include CSV and subprocess checks,
[exhaustive enumeration](test_removals.py) of all retained subsets on
64 arrangements × three margins × two weighting rules and two exact
transcript comparisons. Both adapters pin source digests. Changed
inputs require inspection before updating the expected results.

1. [All 45 W02 trips](w02.txt). From [published decisions](../../experiments/dive-events.csv),
   compare each rule with the recorded twenty-minute absence flag.
   Speed got 43 right and tempo 42. Three trips improved and two
   worsened. Gain is 1/45 by trip and 1/63 by date.
2. [The timing comparison](lead.txt). Using the
   [#5589 transcript](../../experiments/dive-lead-audit/result.txt),
   exclude 1532 for coverage and 3517 for a pressure fault. Rebuild
   correctness from the lag miss lists. Speed ending one second before
   the first click and speed ending 31 seconds before it both got 41 of
   43 right. One win and one loss cancel by trip. The one-second rule
   gains 5/84 by date and loses 1/72 after omitting 16 April 2014.
   All seven equal-date omissions agree with [the earlier study](../../experiments/dive-lead-audit/README.md).

We checked arithmetic on previously used decisions, without re-reading
sound or pressure. Both panels share seven dates and repeated wearers.
[S01](../../SOURCES.md#s01-dominica-dialogues) credits Sharma et al.,
Project CETI and DSWP. [S06](../../SOURCES.md#s06-depth-and-posture)
credits Jacobs et al. No external source files are redistributed.

Use the [peer analysis](../peer-weights/README.md) for changes in
control membership and the [precision example](../mean-precision/README.md)
for assumed correlations. This tool cannot establish independence,
retrain a model after omissions, provide uncertainty intervals, or
determine which animal heard a call. Specify the target weighting
before comparing results and keep the planned analysis visible.

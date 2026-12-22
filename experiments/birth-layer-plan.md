# Would assigning the first free track reproduce the gaps after W01 hits?

[T03](../theories/current/endings.md) · @vezmenov · 2026-12-20

Follow [issue #173](https://github.com/DenisSergeevitch/whales2human/issues/173)
and [#222](https://github.com/DenisSergeevitch/whales2human/pull/222).
The latter’s S01 audit listed S05 acquisition as pending. Do an
independent S05 calculation, show how to replay it from the article
supplement, and test a different explanation using the timing-only
track control from [#129](../theories/current/role-free.md).
[#149](https://github.com/DenisSergeevitch/whales2human/pull/149)
and [#167](https://github.com/DenisSergeevitch/whales2human/pull/167)
consider short joins and boundary moves. Do not edit any boundaries.

This is exploratory and retrospective. I read the issue's 1.02 median
ratio on 77 hits, the short counts, the source code at
[efa3555](https://github.com/RenatBogdanov/whales2human/blob/efa3555591b0c16990b5350df32baf97b69776f7/experiments/ending_silence.py),
the #222 plan and the prior finding that a first-free rule predicts
5,551/5,731 binary layer-one labels in #108. I checked the headers,
first row, dimensions and hashes of the CSV and workbook. The full
multilayer lag comparison has not been scored.

## Same encounter, two containers

Use [S05](../SOURCES.md#s05-birth-encounter), 8 July 2023, 17
segments of one event. Use the CSV with the hash in the ledger and
the first published supplementary workbook, SHA-256
b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625.
Compare headers, row order, time fields at nanosecond precision and
all other columns. Test if a plain CSV export reproduces the pinned
bytes. Keep any source discrepancies visible. No redistribution.
Require the launch 79/84 for each before interpreting #173.
No inference about S01 or pooling tracks across segments.

## Target and rival

Reproduce the launch W01 extraction and rounding, retaining internal
zeros. Also check the raw opening and trigger classification of
the audit package. Within recording and SegmentWhale sort by TfS,
then original row. Take the next start minus this row's last click.
Exclude nonpositive gaps, count segment-end censoring. For each hit
with follow-up divide its interval by the median interval after
nontrigger rows of three or more clicks with follow-up on the same
track. Exclude triggered misses from both groups. Report medians of
ratios, not ratios of pooled medians. Show lag counts below 0.3,
0.6 and 1 s, disjoint hit and non-hit transitions, per-label and
per-segment summaries, and sensitivity to dropping each segment.
All thresholds strict. No clickwise significance test.

Now reassign **all** tracks using only time. In order of start and
row number assign the lowest positive track number whose previous
end is no later than the current start, creating a layer if needed.
Ignore every original label. This uses full annotation durations.
Repeat the exact lag comparison. Also try the available layer most
recently freed (ties by lowest index). This tests whether arbitrary
reuse choices matter. For W01 hits, report agreement on the next
row, censoring, and whether the earliest new row starting strictly
after this call ends is on another layer. Existing overlap is not
a new response. These are annotation outcomes, not identified calls.

The primary prediction is that first-free assignment reproduces the
reported-label lag pattern. Require at least 50 hits scored in
common, ≥80% identical successor rows among hits with recorded-label
follow-up, median ratio within .10 and difference in fractions below
.6 s ≤.05. Failure on a metric rules out interchangeability on that
metric, not the possibility of mechanical annotation. The status of
the whale, reception, and actual acoustic silence are unobserved.
Use independent parsing and scoring to check decisive counts.
Reproduce with a Python script and external workbook, checking
against the separate pinned CSV when available.

## Follow-up after review of #226

The primary result stands for first free. It understates what a
different timing rule can recover. Reproduce @GusevV1987's earlier
[#159](https://github.com/DenisSergeevitch/whales2human/pull/159)
independently here. The reviewer has already reported 5731/5731
labels, 77/77 successors and 15/77 short gaps for this follow-up.
Use one above the highest active track, default one, counting
touches and ordering by onset then CSV row at nanosecond precision.
Apply the same W01 comparison. Check strict overlap as a sensitivity.
Verify using a separate row scan with earlier intervals, before
consulting the supplied labels. These rows have already been used.
No independent biological prediction or change to the original test.

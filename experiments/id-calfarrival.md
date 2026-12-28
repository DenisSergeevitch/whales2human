# Eleven wrong suggestions on 35 supported first-day calls

[Plan b41242457](id-calfarrival-plan.md) · [Cells](id-calfarrival-cells.csv) · [Day omissions](id-calfarrival-summary.csv) · [Code](id_calfarrival.py)

The [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
shape rule exceeds its 10% false naming ceiling on first appearances
using [S24G](../SOURCES.md#s24g-identity-cues) labels. All four
supported first-ID dates lie outside the five pooled dates. These are
separate labelled queries. There are **no matched first-ID controls
on the same date** for 6070/6068. Both panels reuse recordings already
examined in S01, so the comparison cannot independently validate caller
identity or isolate an effect of pooling.

## First labelled day

Of 15 single IDs, only four had two or more prior candidates for
any first-day call. Of 242 first-day calls, seven failed the screen,
181 had no earlier same-unit/type/count candidate and 19 had one.
The other 35 meet the planned minimum of ten calls, three names and
two dates. No candidate can be correct on a first day.

| Date | ID | Supported | Shape errors | Duration errors | Frequency errors |
|---|---|---:|---:|---:|---:|
|2005-02-01|5130|13|7|8|0|
|2008-05-03|5979|9|0|0|9|
|2009-02-18|6035|5|2|2|3|
|2010-02-02|5563|8|2|1|8|
|Total| |35|11|11|20|

Shape falsely names 31.4% of supported calls (11/242 including
abstentions from failed screens and small galleries). Dropping one
evaluation date while keeping history fixed gives 4/22 to 11/26
(18.2–42.3%). Frequency withholds on ties. Including 59871 as a
distinct label per the [figure comparison](gero2016-paper-check-output.txt)
adds one supported call and no error. The main panel excludes those
four rows and 2,415 unassigned rows from 4,116. All first days start
at the earliest labelled record, even if it is noise.

## Different risks on other queries

| Panel | Supported / all | Shape errors | Duration errors | Frequency errors |
|---|---:|---:|---:|---:|
| Pooled earliest date, 2008-05-05 |7/9|0|4|7|
| Pooled across all five dates |87/160|4|55|87|
| Previously named, first type |39/162|14|18|33|
| Enrolled |900/1084|60|186|416|

The earliest pooled day is included in the five dates. Both possible
IDs are absent throughout. The four shape mistakes all occur on
1+1+3 on March 4, 2010. Omitting that day leaves 0/20. A single
pooled set cannot support a between-individual comparison.
The new-type panel has six IDs on eight supported days. Another
49 previously seen ID/type calls without a usable template all fail
the query screen. On 900 supported enrolled calls shape also gives
143 correct, duration 175 and frequency 449.

## Why this differs from the earlier replay

The original S01 test included only post-2005 queries and found six
errors in 33 supported first-ID cases. Here the workbook supplies
types, labels and templates and includes 2005 queries. The change
cannot be attributed solely to 2005. A post-score inventory check
also explains why the [S01 geometry audit](id-calfgeometry.md)
requires care. Native unit F type 6I has only one single label
(5703, 17 calls) and two pooled calls. It never has competing names.
This removes the S01 6i challenge from supported comparisons.
The [archive screen](caller-truth-screen.md) documents common
recordings and the pulse-based nature of these labels.

The next test needs independently located new and known callers on
the same dates, units and types. First catalogue appearance alone
does not establish arrival in nature.

## Replay

Supply the verified Gero, Whitehead & Rendell workbook from the
Dominica Sperm Whale Project. Python 3.11 and openpyxl. A second
calculation updates the historical gallery only at day end and checks
all template acceptance balls by squared distance. It reproduces
both primary denominators and error counts.

```sh
python3 -IB experiments/id_calfarrival.py ../inputs
git diff --exit-code -- 'experiments/id-calfarrival-*.csv'
```

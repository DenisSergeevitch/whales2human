# Were the clicks counted as remaining still in the future?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory timing audit

[@Tenischev’s #5825](https://github.com/DenisSergeevitch/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/theories/current/endings-live.md)
reports hits and calls already over at the 200 ms warning. Its
[silence_read.py](https://github.com/DenisSergeevitch/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/experiments/endings-live/silence_read.py#L41)
stores the number of final assigned clicks after the last currently
known click plus 1.6 ms. [silent](https://github.com/DenisSergeevitch/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/experiments/endings-live/silence_read.py#L58-L62)
moves the time to the later of state availability and last plus the wait
but carries this count unchanged. If every intervening click enters
the live track immediately the two answers may agree. On the same
Gulf and Pacific Islands rows, one uniquely linked count impossible
at the stated warning after allowing rounding would refute exact
equivalence. This audits chronology, separate from [#5865](https://github.com/DenisSergeevitch/whales2human/pull/5865),
which takes printed outcomes as given, and [#5841](https://github.com/DenisSergeevitch/whales2human/pull/5841)
on two different W01 readers. Tables, headers, first examples and
published aggregates seen. See the [ending guide](../../theories/current/ending-guide.md).

## Fix both readings before joining

Check [words.csv](https://github.com/DenisSergeevitch/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/experiments/endings-live/words.csv)
SHA-256 779ad9f31743b83cd535c0918aebd5ec5155d030d81fa17103b6612b632455b9
and [#3250's calls-1 and calls-2 CSVs](../own-clicks/) at
7c3fa798c083ac31a72abbe86505265e0ee5d7d3. [count.py](../own-clicks/count.py)
prints the same final t list as a first time and gaps. Use all table
rows, separately by sea. Exclude Gulf dep04_s9 files from 20200402
inclusive throughout. Count lost and not-in-table separately. Match by
sea, deployment, file and exact four-decimal start. Require same
encounter, same final clicks, n−1 positive printed gaps, and a unique
candidate in each table within **2.1 ms** either side inclusive
(2 ms parent matching plus two rounded starts). Count unmatched,
ambiguous and inconsistent rows, no fallback with a nearest time.
Also show the subset with w01_left available, without rejudging W01.

Use 200 ms as primary. Report the six other printed waits 100, 125,
150, 175, 250 and 300 ms as diagnostics. For each row build cumulative
times from zero in ms. At zero-based click i take nominal slack as
sum of first i gaps minus 1000 times said_WAIT. Count strictly positive
slacks. Rounding allows ±(0.05i + 0.50 + 0.10) ms, conservatively
allowing two rounded starts. Count definitely later and possibly later
by strict positivity of lower and upper slack. Repeat at 200 ms adding
1.6 ms to the warning, the [same-click tolerance](../own-clicks/count.py).
This is not a claim about the detector's true latency.

Compare left_WAIT with the interval. Count contradictions in each
direction, hits (≤2), already over (=0), one/two remaining and forced
classification changes. Report a witness by CSV line numbers with
warning and a decisive click and check the interval independently with
decimal arithmetic. Include synthetic exact ties. For each sea merge
table rows transitively by common encounter or common file date. Show
block results, the range after any single deletion and removal of the
largest by links, ties by earliest date. One contradiction suffices for
the printed-count question. A change to the hit criterion requires
a forced threshold crossing. Without either, leave the weaker
possibility open. Never impute outcomes to unmatched rows.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI, and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC via NOAA NCEI. Reused derived tables only, no audio, holdout
or fitting. This tests the timing of annotations. It cannot establish
a physical endpoint, single source, receiver, silence or behavior.
Run `python3 -I experiments/spoken-time/analysis.py words.csv`.

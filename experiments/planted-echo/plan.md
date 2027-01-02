# Does the ground reader's gain increase when the inserted echo is stronger?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory calibration

[@Tenischev’s #5722](../../discoveries/coda-catalogue.md) reports
26.8 vs 31.6 percent whole recoveries by the click and ground methods
in round one, 20.7 vs 25.8 in round two. A different classifier
could score better even if the early echo carried little information.
The planting experiment varied the strength of that echo randomly.
Here ask whether the gain changes **with the inserted echo**. This
is distinct from [#5791](https://github.com/DenisSergeevitch/whales2human/pull/5791)
about moving thresholds across files. No new recording or biological
claim. No inference about a real ground path, whale identification,
receiver, behavior or progress.

## Public simulation

The [export](../coda-catalogue/finder-test/README.md) has scores,
counts and requested levels but omits the echo settings. A feasibility
check using counts and requested levels **before pairing echo settings
with scores** reproduced all 477 pieces and 14 placements per piece
under the following model. Of the first 13 placements per piece, 30
have alternative echo draws. All original aggregate findings and
sample rows inspected. Entire roster spent.

Replay [hide3.py](../coda-catalogue/finder-test/hide3.py) with
NumPy default_rng([4, sea, i]) with sea 1 Gulf or 2 Pacific, i
0–119 inclusive, appending 77 as fourth seed for far pieces.
For each piece of that sea and near/far class match all 14 hidden
rows in printed order by n and requested level rounded to three
decimals. Simulate one through twelve attempts. Each far attempt
consumes one integer choice then one uniform. Each near attempt
consumes one integer, optionally one more (a one-element choice
takes none), then a uniform. Accept only paths matching all 14.
An early feasibility check used the optional near draw after the
uniform. Repeat that convention as a check, expecting the same
usable settings since the integer half cached by NumPy is unaffected
by a double draw. Reject a duplicate piece for any (sea,kind,i)
combination.

For each placement draw n as integers(3,11), two integer choices
for timing pattern and donor, one uniform for position, then requested
level uniform(18,38). In [hide2.lay](../coda-catalogue/finder-test/hide2.py)
consume n normal deviations, either one integer choice for starting
click or none, then D1 uniform(.0025,.013) seconds, early attenuation
uniform(8,18) dB, D2 uniform(.03,.45) seconds, late attenuation
uniform(3,16) dB. Consume one normal for slope and n times
floor(.03 × sample rate) standard normals for the tails, with rates
197368 and 200000 respectively. All unspecified integer choices
represented by integers(2) consuming one 32-bit draw. This assumes
no rejected draw, sufficient donors and a position draw. The model
is conditional on this simulation path, not verification of the
unreleased donor list, sound or simulation file.

Drop slot 14 because no later requested level witnesses its echo
draw. Require identical echo settings on all matching paths for
a placement. Verify all retained settings by a second replay using
one starting click draw every time, chunking noise by click, changing
nonessential integer bounds to 16. Stop on disagreement or missing
piece. No saved generator states or source material needed.

## Test

Use pieces.csv, trials.csv and finds.csv at project
7c3fa798c083ac31a72abbe86505265e0ee5d7d3. No dep04_s9 from
20200402 onward allowed. Follow [recount.py](../coda-catalogue/finder-test/recount.py)
with both seas pooled in each round. H = sum of seconds on hunting=1
pieces divided by 3600. For each method sort hunting finds in
decreasing score. Success means a nonblank score strictly greater
than the entry at zero-based index floor(10 H). Reproduce published
shares on hidden placements ≥22 dB before restricting to the
replayed subset. Keep those levels for every contrast.

Within each piece, subtract the mean gain (ground hit minus first
hit) on weak placements from the mean gain on strong placements.
Strong means early attenuation ≤13 dB. Require both in the piece.
Give pieces equal weight within (sea, recorder, recording), then
files equal weight within round. Report the two methods separately,
round-specific differences, pooled plant counts, leave-one-file
ranges and percentile 95% intervals resampling files 10,000 times
at original count, sorted file keys and NumPy PCG64 seed 5722 reset
for each round and contrast. Linear percentiles. The rounds share
recordings. Hold calibration fixed.

Support the prediction only with ≥30 files in each round, both
point differences ≥+.05 and both lower endpoints positive. A
round with ≥30 files and upper endpoint below +.05 opposes that
size. Otherwise unresolved. Separately compare the combined method
(both minus first) by the same early split, and ground minus first
splitting by late attenuation ≤9.5 dB in place of the early split.
The later echo could also affect detection. Show the primary split
by sea and by requested level below 30 versus at least 30, rebuilding
within-piece support. No diagnostic changes the primary.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI via NOAA NCEI. [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC, CC0. [S01](../../SOURCES.md#s01-dominica-dialogues)
timings from Sharma, Gero and colleagues, CETI and DSWP. No raw
audio, metadata or source rows republished. Run
`python3 -I experiments/planted-echo/analysis.py`.

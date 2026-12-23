# A SAV peak filter did not beat level on BLE

T-1622 · [Plan](id-peakquality-plan.md) at d7feea13e ·
[Counts](id-peakquality-counts.txt) · [Equal budgets](id-peakquality-rank.txt)

**Failed in both directions.** With AMAR705 receiving, a trained
quality check recovered 30 of 64 series against 31 for relative
peak level alone. With AMAR384 receiving, it recovered 41 of 64
against 42 for level. Both full fits missed 90% mark precision.
The two tests use overlapping recordings and must not be pooled.

## Training and evaluation

The [#1615](https://github.com/DenisSergeevitch/whales2human/pull/1615)
two-interval search works from a supplied query track on one array
and raw channel 2 peaks at another. The lag search stays fixed. Here
we train on the geographically separate SAV station to remove picks
unlikely to match a four-channel SW mark. Training includes all 13
evaluation days including days without a query. Of 284475 channel 2
peaks, 10488 were within 1 ms of an inferred mark. The two classes
have equal total training weight. A second Newton fit verified these
labels and agreed on both models' cutoff decisions on all 815702 BLE
peaks. That checks implementation only.

The logistic model uses relative level, bandpass RMS relative to
peak, two energy fractions, flanking energy contrast and 12 shape
bands. The level comparator uses the identical training procedure
with peak envelope relative to its two-second median only. Keep
scores >=0.5 and withhold sets below four. A hit matches the linked
track within 1 ms, one-to-one. Recovery requires four hits and 80%
of retained marks correct. Search still uses the original dense peaks.

Reverse the two recorders on the common time axis and rebuild the
early references under the same collision and support rules. This
changes both the eligible queries and the receiving hardware. The
eight forward clock-screen queries are separate.

| Receiver | Filter | Issued | Hit marks / picks | Recovered | Lost vs raw |
|---|---|---:|---:|---:|---:|
| 705 | None |47|319/380|31/64|0|
| 705 | Level |46|314/367|31/64|0|
| 705 | Full |45|308/358|30/64|1|
| 384 | None |51|364/432|40/64|0|
| 384 | Level |49|352/396|42/64|0|
| 384 | Full |50|349/394|41/64|1|

The full filter retained 308 of 1113 total partner marks on 705
and 349 of 1183 on 384. It lost 11 and 15 correct raw picks. Among
first occurrences it recovered 9/18 and 10/19, tying level.
Screen cases gave 2/8 for every rule, with 19/25 hits for the full
filter. All interval reversals gave zero recoveries. Each direction
had zero full-filter issues on 512 shifted windows.

| 2019 | 705 recovered | 705 hits | 384 recovered | 384 hits |
|---|---:|---:|---:|---:|
| Oct 30 |10/19|92/101|13/19|104/124|
| Oct 31 |13/25|132/151|14/21|126/130|
| Nov 2 |0/2|9/14|4/6|50/57|
| Nov 5 |7/18|75/92|10/18|69/83|

Every date omission retained the advantage over reversal. Both
directions missed the required comparison against level.

## Same number of retained marks

[Post-score plan](id-peakquality-plan.md#score-ranking-after-the-threshold-result)
at 44544dbf1. Limit both models to the smaller retained count per
query and rank the original picks by each model. Forward, both got
307/357 and recovered 30 queries. Two hits were exclusive to each.
Reverse, full got 348/389 and level got 346/389, with four versus two
exclusive hits. Both recovered 41. On queries with both hits and
misses, the mean probability that a hit ranked higher than a miss
was 49.69% versus 43.14% forward (24 queries), 57.93% versus 51.41%
reverse (26). These changes do not rescue the planned test.

The training task is membership in any SW track. It cannot reliably
distinguish the requested track from another legitimate source. The
receiving channel contributes to the reference, which can miss real
pulses. Earlier matches, competing late tracks and continued partner
presence are supplied by the evaluation screen. This gives no
animal identities or unconditional deployment precision.

## Replay

Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90)
and #1060, #1152, #1435, #1570, #1600, #1612 and #1615. Use sibling
checkouts of [#1570](https://github.com/alitsvin/whales2human/tree/a6401000bf8cc03cb01f99bbc75ff7ce69e6edec/experiments),
[#1600](https://github.com/alitsvin/whales2human/tree/c14b613eaa10c27ad0e2dc7a7128647687c0b849/experiments)
and [#1615](https://github.com/alitsvin/whales2human/tree/2e1cc70bd8d1f288c4329607b414a96baa6b34bb/experiments).
Use their original replay instructions for ADEON and adeonline-data
(SAV subset), dual-audio and twoarrays (original 40 files), in
../inputs. No extra automatic-only files are needed. From the
repository root with Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and
SoundFile run

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
src=../research-id-twoarrays/experiments
mono=../research-id-crossmono/experiments
for group in SAV first second; do
  python3 -IB experiments/id_peakquality_data.py "$src" "$mono" ../inputs "$group"
done
python3 -IB experiments/id_peakquality.py "$src" "$mono" ../inputs
python3 -IB experiments/id_peakquality_rank.py "$src" "$mono" ../inputs
```

## Earlier receiver template

[Additional plan](id-peakquality-plan.md#source-conditioned-ranking-after-both-failures)
at ee13fc9ce · [Results and omissions](id-peakquality-template.txt).
Using the same variables, run

```sh
python3 -IB experiments/id_peakquality_template.py "$src" "$mono" ../inputs
```

Use the earlier matched peaks on the receiving channel, with no
reference labels, to form the median spectrum. Compare each late peak
to this template. The same timing fit used both intervals. AUC is
the chance a hit outranks a miss within the same query, averaging
only the 24 forward and 26 reverse queries containing both.
Keep three quarters of each query's picks, rounded down with a
minimum of four, for the secondary fixed-budget comparisons.

| Score | AUC forward / reverse | Hits / 273 forward | Hits / 310 reverse | Recovered / 64 forward and reverse |
|---|---:|---:|---:|---:|
| Earlier spectrum |.559 / .545|234|262|34 and 39|
| Earlier relative level |.554 / .553|234|262|35 and 39|
| SAV full |.497 / .579|230|264|31 and 37|
| SAV level |.431 / .514|229|263|32 and 39|
| Within-query delay consistency |.632 / .661|236|269|34 and 41|
| Next query's spectrum |.479 / .452|230|261|32 and 39|

The template missed the .65 goal in both directions. The timing
comparison ranked hits better than any acoustic score in the pooled
query averages, but it gave only 236/273 and 269/310 precision.
On the eight screen queries every method recovered two. Cycling to
the next template can retain a source and is even identical when only
one query is present. The screen had only two mixed queries.

## Review without BLE recordings

[Unfiltered picks](id-peakquality-picks.jsonl) · [Scorer and export](id_peakquality_picks.py) · [Output](id-peakquality-picks.txt)

Each derived record has a direction, AMAR384 file timestamp, zero-based
20 s block, anchor and receiving track IDs, first-occurrence flag and
receiving marks in block seconds for the target and other tracks.
Each pick lists its time and the level and full logits before filtering.
The scorer retains nonnegative logits and requires at least four picks.
It recomputes one-to-one matches, hits on other tracks and series
recovery. This checks scoring of the main unshifted queries only.
It cannot verify source labels, peak extraction or the lag search.
Run with Python and NumPy alone.

```sh
python3 -IB experiments/id_peakquality_picks.py
```

The [Newton check](id_peakquality_check.py) and [output](id-peakquality-check.txt)
cover the 13 training files and all 40 BLE files. The label audit uses
interval bounds on sorted mark times. The independent Newton solve
compares both filters with the original L-BFGS fits before any picks.
After preparing the caches in the recording replay above, run

```sh
python3 -IB experiments/id_peakquality_check.py "$src" ../inputs
python3 -IB experiments/id_peakquality_picks.py "$src" "$mono" ../inputs experiments/id-peakquality-picks.jsonl
```

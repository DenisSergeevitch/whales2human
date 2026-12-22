# Level falls short of the planned gain on remote recordings

T-1470 · @alitsvin with Codex · [Plan acb7717f2](id-remote-plan.md) · [Code](id_remote.py)

**Retire the proposed level advantage.** Level assigned 152/173 new
marks to the recorded row and timing 145/173. Weighting 12 recording
groups equally gave 89.31% versus 85.47%, a 3.84 point difference below
the required five. Dropping each group kept the difference positive
(+1.16 to +7.22 points). Excluding weak peaks left both at 118/137.

**Secondary observation.** When level and timing disagreed, pulse shape
picked the recorded row 37/39 times versus 23 for shape measured 30 ms
earlier. Both shape alone and using it to settle disagreements gave
166/173 overall. Stable propagation or annotation choices could help
sort marks without identifying emitters.

## What was supplied

Transfer [#636](../theories/current/fifth-stream.md) and
[#1468](https://github.com/DenisSergeevitch/whales2human/pull/1468)
to 33 [S62R](../SOURCES.md#s62r-remote-codas) recordings from Project
CETI, Dominica Sperm Whale Project and the University of Haifa annotation
team. These recordings were studied before. Give four consecutive
grouped marks ABAB or ABBA within 600 ms and the timestamp of the
next mark within 600 ms. Require gaps over 6 ms. Use each history
row once. The next mark belonged to A 103 times, B 69 and a third
row once. That third row counts as an error. No ties or coverage losses.

At +3 ms on channel one, compare mean absolute log peak differences,
absolute log gap ratios, and mean normalized pulse cross-correlations
within ±0.25 ms. The joint rule keeps agreements and uses shape otherwise.
The earlier control changes only the shape windows. No fitting or
search for unmarked clicks. This test assumes the supplied grouping
and cannot establish who called, heard a sound or responded.

## Correct counts by recording group

File numbers within five in the same year were chained. Suffixes b/c
stay with their parent. Also join documented same-day files following
the [date table](reply-profile-plan.md#scope-and-prior-information).
These are conservative blocks, not independent dates. One contains
100/173 trials. Only the first row is from 2022.

| Group | Trials | Level | Timing | Shape | Joint | Earlier | Always A |
|---|---:|---:|---:|---:|---:|---:|---:|
|027|23|23|22|21|22|23|15|
|037,038|11|10|7|11|11|10|5|
|086|2|2|2|2|2|2|1|
|104,109,116|3|2|3|3|3|2|2|
|131|1|1|1|1|1|1|1|
|157|3|2|1|3|2|1|2|
|163,164|5|5|5|5|5|5|4|
|181,184,190,192|8|8|7|8|8|8|7|
|203,205,221–225|100|85|83|95|95|88|54|
|213|8|6|6|8|8|4|7|
|232|1|1|1|1|1|1|1|
|239|8|7|7|8|8|7|4|
|Equal groups (%)| |89.31|85.47|98.86|96.44|84.70|71.08|

## Duplicate and contrast checks

The original 1,184 rows contained 6,221 marks. Removing 38 exact repeated
rows from 037 and 40 from 224 left 1,106 rows and 5,820 marks. Removing
duplicates uses complete rows offline and restores windows otherwise
blocked by zero gaps. All channel-one audio hashes differed. No two
selected trials shared all five exact audio cuts or matched all four
intervals within 2 ms across files, including suffix siblings. This
does not exclude partial reuse. A post hoc check found 63 timestamps
shared across distinct rows after deduplication. None fell on any of
the five marks of a selected window, including either boundary.

| Sample | Trials | Level | Timing | Shape | Joint | Earlier | Level − timing, equal groups (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original rows |155|136|130|148|148|135|+9.92|
| Without 037 and 224 |154|135|129|148|147|134|+9.92|
| Clean |137|118|118|133|132|122|−5.81|
| Prefix contrast ≤6 dB |95|76|83|91|90|83|−6.92|
| Prefix contrast >6 dB |78|76|62|75|76|69|+23.89|
| Disagreements |39|23|16|37|37|23|+33.54|

Contrast uses the absolute difference in mean prefix dB. The clean
check removed 36 weak trials and no clipped trials. Small groups
matter. Dropping both duplicate-bearing files leaves just two trials
for 038, both won by level and missed by timing. The replay lists
every file's trial count and hits for all six rules. A future test
needs independently localized tracks and blinded annotations across
known encounters.

## Replay

Keep all 33 XLS/WAV pairs under Remote in the input directory.
The script verifies the [manifest](paired-opening.sha256). Python
3.11.6 with NumPy 2.3.5, soundfile 0.13.1 and xlrd 2.0.2. A separate
check using #636's classification function with the lag range scaled
to 96 kHz reproduced the five predictions on every selected window.

```sh
python3 -IB experiments/id_remote.py ../inputs
```

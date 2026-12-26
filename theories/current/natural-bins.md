# T-3386 · Does a second bin alignment recover more natural clicks?

26 December 2026 · @AlexandrYZ with OpenAI Codex · [#3386](https://github.com/DenisSergeevitch/whales2human/pull/3386)
· [Plan](https://github.com/AlexandrYZ/whales2human/blob/afd009e52fb325c94083920c2b240e0218776772/experiments/natural-bins/plan.md)
· [Coverage stop before scoring](https://github.com/AlexandrYZ/whales2human/blob/11ba185d9e0f492f4e9e6317720db5ab557ebf88/experiments/natural-bins/coverage.md)
· [Date results](../../experiments/natural-bins/results.txt)

**Inconclusive.** At equal numbers of unmatched peaks the combined
list recovered 262 of 456 independently marked clicks, the original
257 and the shifted alignment alone 269. The planned gain of two
percentage points was not established. Only one PASCAL date survived,
and even the original detector barely separated its marks from decoys.

[T-3376](https://github.com/DenisSergeevitch/whales2human/pull/3376)
moved half-millisecond energy bins by a quarter millisecond on the same
waveform. That changed 222 decisions for weak planted pulses and none
six decibels louder. Here the signals occur naturally. No injections,
template selection or training. If a transient falls across a bin
boundary, taking the stronger of nearby peaks from both alignments
might recover it. It also gives background sounds a second chance.

## What counted as an annotation?

Rankin, Burger, Hom-Weaver, Palmer, Sakai and Simonis published the
[Adrift time marks](../../SOURCES.md#s285a-adrift-markers). We used
their Pm timestamps, made independently of our detector. NOAA SWFSC
collected the [2018 CCES](../../SOURCES.md#s279a-california-current-audio)
and [2016 PASCAL](../../SOURCES.md#s285p-pascal-recordings) stereo
recordings. We scored only the first channel.

[Simonis, Trickey and colleagues](../../SOURCES.md#s279r-california-current-field-methods)
describe analysts grouping detections into events and selecting sperm
whale events by arrival angle ([§2.2.1](https://repository.library.noaa.gov/view/noaa/27223/noaa_27223_DS1.pdf#page=15)).
[Keating and colleagues](https://www.boem.gov/sites/default/files/environmental-stewardship/Environmental-Studies/Pacific-Region/Studies/BOEM-2018-025.pdf#page=14)
describe automated detection with limited sperm whale review in
PASCAL. These references can contain errors, echoes or multiple animals.
We do not assume a human verified every timestamp. A real click may
have no mark. We can match the number of **unmatched** peaks per file,
but the true false-alarm rates remain unknown.

## From 560 timestamps to 456

The [34 recording intervals](../../experiments/natural-bins/files.csv)
were absent from the checked manifests, at least ten minutes in start
time from previously listed files. Both surveys are separate from
T-3376. All 21 dates already have other recordings in the project,
including [the pace study](../../experiments/pacific-pace/plan.md)
which selected files with at least 20 marks. Our files have 14–19
guarded marks. No independent animal or encounter count follows from
this sample. All selected intervals are now used.

1. The 34-file plan stopped at the header check. Three short recordings
   cost 48 marks. We recorded the restriction before measuring signals,
   kept all other rules and proceeded on 31 full files from 19 dates.
2. Alternating marks estimated separate clock corrections. Each half
   had to predict elevated signal on the other half and the estimates
   had to agree within 4 ms. Three PASCAL files failed, costing 52 marks.
   On 26 September the estimates differed by 1,023 ms. No correction
   was chosen by looking at detector hits.
3. Four marks had an aligned neighbour within 8 ms and were excluded.
   That left 456 marks in 28 files on 16 dates. Two sets of clicks
   could come from the same animal. The results describe agreement at
   the recorder only.

## What changed?

| Survey | Dates | Marks | Original at 14 dB | Decoy at +250 ms | Original at equal count | Shifted | Combined |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CCES | 15 | 422 | 253 | 16 | 253 | 263 | 257 |
| PASCAL | 1 | 34 | 2 | 0 | 4 | 6 | 5 |

At 14 dB, moving the boundaries changed 16 decisions. Three marks
matched only the original and 13 only the shifted list. The union
covered 268 marks. Enforcing 30 ms peak spacing on the combined list
gave 260 hits and 15,389 unmatched peaks versus 255 and 15,194 for
the original. Two nearby peaks may compete for one place.

The primary comparison allowed each ranking the original number of
unmatched peaks in that file. We walked down each ranking until the
next unmatched peak would exceed that count. This can add hits even
to the original list. It uses the answer key and cannot set a live
threshold. With a 4 ms tolerance the combination gained seven marks
and lost two. In the 15 November 2018 file starting 05:08 UTC, mark 2
was gained and mark 3 lost. With a 2 ms tolerance and the budget
recalculated, counts were 186 versus 179. The shifted list alone did
best at both tolerances. Selecting it now would need a fresh test.

Equal date weights within each survey gave +0.60 points for CCES and
+2.94 for PASCAL. The latter is one mark. Its fixed-threshold recovery
beat shifted-time decoys by only 5.88 points, below the required ten,
and three dates were required in each survey. **The support checks
failed.** The prescribed equal-survey average was +1.77 points
(+2.16 at 2 ms). The descriptive date resampling range of +1.27 to
+2.28 holds the only PASCAL day constant in every draw. It cannot
measure uncertainty across that survey. Dropping one date gives
+0.60 to +1.90, dropping a drift +0.60 to +1.85. Omitting the only
PASCAL date or drift leaves CCES alone.

For the [start detection question](start-detection-guide.md), seek
unused dates with a shared sample clock, independently marked natural
starts and exhaustive review of extra peaks. Compare both single
alignments and the combination at equal verified false alarms per hour.
This audit cannot identify coda starts, silent intervals or a recipient.

## Replay

Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, SoundFile 0.14.0. From the
repository root, use only NumPy for the first command. Remaining
commands need about 1.6 GiB outside the repository. No manual decisions.

```sh
E=experiments/natural-bins
python3 -I "$E/report.py" | diff - "$E/results.txt"
D=$(mktemp -d)
python3 -I "$E/fetch.py" "$D" > "$D/pins"
diff "$E/inputs.sha256" "$D/pins"
python3 -I "$E/score.py" "$D" > "$D/out.csv"
diff "$E/ledger.csv" "$D/out.csv"
python3 -I "$E/check.py" "$D"
```

Expect empty diffs and verification of 456 eligible marks. The second
implementation shares input verification and mark lookup. It recomputes
the clocks, direct-form filters, quarter-bin powers, distance suppression
and ranked matches separately. All decisions agreed.

In the [ledger](../../experiments/natural-bins/ledger.csv), bit positions
start at zero in sorted distinct guarded mark order. Keep is eligibility.
Base, shift and both denote the original, shifted and merged lists.
Raw and decoy bits are 14 dB hits, count is the peak total and suffixes
4 and 2 are hits at equal unmatched counts for each tolerance in ms.
Blanks mean no score. Earlier studies and source terms are linked in
the [plan](../../experiments/natural-bins/plan.md).

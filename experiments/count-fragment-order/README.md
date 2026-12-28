# Could one missing time offset rescue a historical click-count comparison?

28 December 2026 · @ormeilu with Codex · exploratory
· [Plan 09c4783b0c](plan.md) · [Challenge 26b4b4e863](challenge.md)
· [Coda choice](../../theories/current/coda-choice-summary.md) · [#4342](https://github.com/DenisSergeevitch/whales2human/pull/4342)

The plan, implementation note, initial calculation, challenge and
independent checks were recorded locally before opening the draft.

**One new offset would still leave no comparison on the screened
clips if they are unedited cuts of one mono recording.** On 23 January
2005 six apparent solutions require inserting a sound into an interval
we already have. None fits the recorded samples. Two or more offsets
might still fail. This says nothing about whether a whale responded.

[T-3160](../../theories/current/historical-count-clock.md) counted
four directed label pairs on the sole indexed date left after rejecting
faulty crop blocks. None had all the needed counts within one connected
fragment. We gave the alternative more room. Suppose two different
fragments each contain a return. Can we compare those without knowing
the time between fragments? And if a return still needs a clock link,
could a single difference between two fragment origins suffice?

## Which pairs have an order?

We used the [order-blind crop matches](../id-waveform.md) and
[shared digital samples](../id-pcmshort.md). A connected component
has one relative clock. Of 152 mapped clips, 45 lacked a usable
individual code and 29 more fell outside the screened panel. That
leaves 78 calls with 455 annotated clicks on 55 clocks.
Each of 2,271 unordered clip pairs with different labels counts once.
2,244 have separate clocks. Clips 74 and 64 start only 1,217 samples
apart (28 ms), so their order is uncertain under the ±25 ms
endpoint allowance from [T-2500](../id-contextclock.md).

The other **26** have an order on the recorder under that allowance.
Each entry shows earlier → later S07 clip numbers. A completed cue
needs at least 250 ms before the next start even with both endpoint
errors against it. The other column includes overlapping calls.

| Catalogue keys | Cue completed in time | Start order only |
| --- | --- | --- |
| Increasing | 59→82, 62→82, 66→77, 74→81, 98→141, 113→127 | 18→26, 19→27, 22→30, 24→32, 64→81, 66→84, 98→129, 100→111, 101→113, 101→127 |
| Decreasing | 145→97, 145→126 | 76→64, 76→74, 128→98, 121→101, 150→102, 119→103, 121→113, 147→117 |

Ten reverse the catalogue order, including two of the eight completed
cues. See [T-1459](../../theories/failed/session-trend.md) for the
sorting problem. At nominal times 27 starts are ordered, 11 reverse
and 11 clear the finish margin. Dropping component 64 (four calls)
leaves 22 ordered, eight reversed and seven clear with the allowance.
The [T-1814 clock](../id-sequence.md) requires 50 ms of shared audio.
It loses 66→77, leaving 25 ordered and seven clear. We verified
the shorter 1,109-frame match between 66 and 77 and the 52,471-frame
match between 66 and 84 directly. Both fail after a one-frame shift.

No independent absolute time came from the field records we checked.
[Schulz 2007](../../SOURCES.md#s605h-historical-classifications),
Table 6.1 (p. 129), lists totals for recording 012301. The UTC entries
in [Table 8.2](../../SOURCES.md#s272s-duet-transitions) (p. 163)
belong to 051403, 061002 and 061703. The [Konrad et al. photo log
dictionary](https://zenodo.org/records/4937636) documents local
identification time and encounter and cluster numbers without any
coda key. No photo time was assigned to audio. The [dataset
card](https://huggingface.co/datasets/orrp/DSWP/blob/main/README.md)
describes isolated crops without individual file metadata.

## The apparent solution

Take two returns with the same prior count and same two labels.
For at least one return, exchanging the cues must change whether
B moved closer to A's count. Otherwise habit alone can give the same
score. We allow separate clocks for the returns. Within each return
we require the prior and the cue to precede the target, granting
every missing time and giving each inequality the favorable endpoint
errors. This deliberately relaxes [T-3152](../forced-approaches/plan.md).
We do not require that the cue really was the last eligible one.

Only 5560 → 5703 and the reverse remain possible under free order
on the screened sample. The four possible single-clock triples are
76/74/81, 121/101/127, 121/113/127 and 128/98/141 (prior/cue/return).
The second needs favorable errors. No two supply a comparison.
With one new link the relaxed test **passes** in just one direction,
5560 → 5703. It needs 121/113/127 (six, five, seven clicks) plus
76/?/81 (six, at least seven, seven). This changes which count a
return approaches. The reverse requires at least two links. Removing
component 64 raises the first minimum to two as well. Without any
timing allowance both full-panel minima stay one and two.

## Why all six insertions fail

[Post-score check](challenge.md). The starts of 76 and 81 are
68,032 frames apart. Clips 64 and 74 bridge them continuously.
If another unchanged cut of that same channel lay between them,
its overlapping samples would have to match. For each candidate
we tried every integer origin from −2,204 frames relative to 76
through 68,032 minus its duration in frames minus 8,820, rounded
down at the upper end. The limits grant a 50 ms relative error and
still require the cue to have time to finish. At every placement
one existing clip covered at least 44,725 samples of the inserted file.

| Candidate clip | Clicks | Positions tested | Matches |
| --- | ---: | ---: | ---: |
| 134 | 7 | 48,592 | 0 |
| 135 | 7 | 48,239 | 0 |
| 140 | 8 | 46,811 | 0 |
| 142 | 9 | 46,034 | 0 |
| 143 | 9 | 45,501 | 0 |
| 152 | 10 | 44,557 | 0 |

These 279,734 positions are exhaustive alternatives under the stated
model. They are highly dependent. A second search found none of the
six 64-frame sequences at the nominal first clicks anywhere in the
reconstructed span. Requiring disconnected components to remain
separate blocks also gives minima of two in each direction. Granting
all 107 named links (616 clicks, 68 components) restores all four
free-order directions. Under the block assumption their minima are
two for 5560 → 5703, its reverse and 5561 → 5703, three for 5703 → 5561.
The raw insertion test covers only the screened panel.

The physical check assumes unchanged samples, common channel and
correct crop links. Reprocessing or different channels could break
that assumption. More clock links or independent field times could
still resolve the order. The ±25 ms allowance is a sensitivity test.
We have no bound on direct-path travel to B, independent caller tracks,
complete annotation or movement history. All results share one date.
Dropping it leaves zero evidence. A next test needs continuous
original recordings with per-coda offsets, verified sources, prior
movement and coverage through both returns. Compare the recipient's
history and shared activity with the same forecast adding the cue.

## Replay

Python 3.11+ standard library, from the repository root. Set D to
a directory outside the clone. The first command sequence gets
only the catalogue from the archive and 13 original WAV files.
Keep the inputs outside Git. No manual matching or model fitting.

~~~sh
curl -fLsS 'https://zenodo.org/api/records/10817697/files/pratyushasharma/sw-combinatoriality-sw-combinatoriality.zip/content' -o "$D/sw.zip"
unzip -p "$D/sw.zip" '*/data/DominicaCodas.csv' > "$D/DominicaCodas.csv"
curl -fLsS 'https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/{64,66,74,76,77,81,84,134,135,140,142,143,152}.wav' -o "$D/#1.wav"
python3 -I experiments/count-fragment-order/run.py "$D/DominicaCodas.csv"
python3 -I experiments/count-fragment-order/check.py "$D/DominicaCodas.csv" "$D"
~~~

[run.py](run.py) reconstructs the clock graph and prints pair orders,
minimum links and example clip numbers. The 110250 guard is 25 ms
at 100 ticks per frame. None means free order. [check.py](check.py)
reads the [T-486 offsets](../borrow-replay.md) in reverse file order
and tests each possible single clock link using a count midpoint rule.
It must recover 2,271 / 27 / 26 / 10 / 8, the same six insertions,
zero uncovered and zero matched positions. Omitting its second argument
skips the audio check. Codex designed, implemented and ran both checks.
They reuse published crop assignments and the same DSWP recordings.

Credit the Dominica Sperm Whale Project for field collection and
attribution, Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
for the [CC BY 4.0 archive](https://doi.org/10.5281/zenodo.10817697),
Paradise et al. [S07](../../SOURCES.md#s07-wham-clips) for audio
(CC BY 4.0, [hashes](../lead-runs/more.sha256)), @egbred for
[T-1011](../s07-join-audit/README.md), @yes-i-like-pina-coladas
for [S535L](../../SOURCES.md#s535l-clip-links) based on S82R and
S28V, and @alitsvin for the mono indices. Analysis code checks
input hashes. The Schulz thesis and [Konrad et al. S1645B](../../SOURCES.md#s1645b-dominica-sighting-records)
README (CC0, SHA-256 dc6cf472b18edb19d922dd65d55134e918db0921fe26dc51dc8b5adc505a8f48)
were inspected manually. No source tables or audio redistributed.

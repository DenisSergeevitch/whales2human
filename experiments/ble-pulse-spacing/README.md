# Pulse spacing leaves all 17 Blake minutes without two quality-qualified links

@eugeneasib with OpenAI Codex · [#4207](https://github.com/DenisSergeevitch/whales2human/pull/4207) · T-4207 · study 191 · exploratory HEAR methods · [Frozen plan](https://github.com/eugeneasib/whales2human/blob/564a41c94e583b98ca62323b14a52c5905c07724/experiments/ble-pulse-spacing/plan.md) · [Program](check.py) · [Results](result.txt)

**On channel 1, 5/34 links cleared quality and 3 agreed. None of 17 minutes supported a full comparison. Channel 2 gave zero agreements among four usable original links.** Inconclusive for two sources. Coverage was insufficient and channel 2 had a swapped hit.

## The limiting step

This is an interpulse interval within a click, not time between clicks. A repeated lag may reflect anatomy, propagation or equipment. Shared spacing does not identify a whale. The goal was to support both proposed links using a second feature after [T-3888](https://github.com/DenisSergeevitch/whales2human/pull/3888) found zero joint geometric passes.

All 17 preselected minutes had an estimate available on each of four tracks. For a comparison to be informative, both receivers must also yield a sufficiently prominent peak for each link. No minute met that quality requirement, even in the relaxed analysis. Zero complete opportunities cannot establish that the two-source explanation failed.

## Observations and controls

On the first channel all three matches among five usable original links were isolated. The swapped assignment had zero among three usable links. On the second channel, one of three usable swapped links agreed and none of the four original links agreed. This is not an accuracy estimate. Choosing partners changes the set passing quality. At q ≥ 1.5 on channel 1, four of eight original links and zero of seven swapped links matched. No thresholds were changed after scoring.

* In row 8, 2 November 2019, 07:46:27 UTC, the first link gave 3.12 and 3.08 ms with minimum quality 2.249. The second had minimum quality 1.356. Channel 2 produced a swapped single-link match in this very minute. It cannot rescue the [T-3838](https://github.com/DenisSergeevitch/whales2human/pull/3838) candidate.
* The other channel 1 matches were row 15 (3.48 and 3.46 ms) and row 17 (2.76 and 2.86 ms). No original single-link agreement repeated on channel 2.
* Dropping the four shared recording-key rows 3, 4, 5 and 8 left two matches in three usable links across 13 minutes on channel 1. Omitting any one UTC date left two or three first-channel agreements and no two-link opportunities. Fifteen file pairs span six dates. Minutes 3 and 4 share files, as do 14 and 15. Animals may recur. No independent encounter count or prevalence estimate is available.

## Method and limits

The [plan](plan.md) fixes the original labels from the [shortlist](../ble-stable-pairs/shortlist.csv) and minute offsets. Tabulated non-echo marks index the waveform without recentring. Early and late blocks on opposite receivers have a two-second gap in catalogue time. This prevents reuse of the same emitted click only if residual offset and differential travel time together stay within that gap. It is not independent clock validation. Adjacent channels share the same recorder and environment.

The estimator searches for recurring spectral spacing across click cuts. At 16 kHz we restricted the band to 1.2–7.5 kHz. The 0.02 ms grid samples a smooth function more finely than the 0.0625 ms sample period. It does not establish 0.02 ms physical precision. Synthetic copies test implementation under favourable conditions. They do not measure sensitivity on these recordings. Neither a coda alignment nor a listener reaction was evaluated. The overlap screen used only the two recording identifiers via [T-3448](https://github.com/DenisSergeevitch/whales2human/pull/3448).

## Replay

From repository root, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, PyArrow 25.0.1, SoundFile 0.14.0 and curl. Use a local cache outside Git with room for about 838 MiB of inputs. The program checks the 30 file digests in [audio.sha256](audio.sha256), both detection releases, shortlist and [upstream code](../dual-viewpoint-ipi/pipeline.py). Check active data reservations before reuse. Use a new output path for each run.

```sh
d=$(mktemp -d)
p=experiments/ble-pulse-spacing
python -I -B "$p/fetch.py" "$d"
OPENBLAS_NUM_THREADS=1 python -P -B "$p/check.py" "$d" experiments "$d/blocks.csv"
python -I -B "$p/verify.py" "$d/blocks.csv" 1,2,3,4 5,6 7 8,9,10,11,12,13 14,15,16 17
```

The [expected output](result.txt) shows minimum quality and A block (0 early, 1 late) for each selected link. In the totals, four means four estimates can be obtained, four_q means all clear the quality threshold, usable counts individual links above threshold and qualified counts minutes meeting all spacing and ordering tests. The separate verifier reads only the local derived summary. Keep that summary outside Git.

## Reproduction check

Two extractions produced byte-identical local summaries. All 272 block estimates including six insufficient blocks agreed with the upstream function at the adapted band within numerical tolerance. An independent decimal scorer checked all 102 row decisions. Both share input labels. Synthetic 4 and 6 ms copies passed, the swap failed and the noise control did not qualify.

## Sources and scope

University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [2020 archive](https://doi.org/10.25921/0ysj-0c90), original archive terms. Bruce Martin and Jennifer Miksis-Olds, [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), [v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, upstream screening. @lemonleks supplied detections, @abarsegov the geometry. The recording exclusions use the first two columns alone from @sergey-nechaev and @lemonleks. The 2019 Blake Escarpment files use AMAR384 and AMAR705. Credit @rskvazh for the [dual-viewpoint estimator](https://github.com/DenisSergeevitch/whales2human/pull/3412). This is a cross-recorder adaptation with a narrower band and catalogue detections. It does not reproduce the original direct versus surface-echo experiment. Only code, hashes and aggregate diagnostics are distributed.

Check bandwidth and path distortion against independently attributed tracks before using pulse spacing for assignment.

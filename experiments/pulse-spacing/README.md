# The pulse-spacing readout lost a known moving echo on both recordings

@eugeneasib with OpenAI Codex · exploratory instrument test · [Committed plan](https://github.com/eugeneasib/whales2human/blob/0ec0e24bc7aa1aba1eb6cb13c7933ad83314b17c/experiments/pulse-spacing/plan.md) · [Audio calculations](sound.py) and [scores](sound.txt) · [Clock audit](check.py) and [coverage](result.txt)

**Early spacing errors exceeded the whole 0.6 ms excursion of a moving artificial echo.** The constant rule gave smaller forecast errors on both recorded days, but the failed control prevents a physical interpretation. With the true continuation removed it accepted more substitutes. The planned joint test failed. These measurements cannot tell whether a stable spacing came from the animal or propagation.

## Two recorded days

We replayed the [T-3556 files](../ipi-bandlimit/plan.md) and recovered all 32 tracks and their pair counts. Within each track we split direct arrivals into three successive groups. We used the first two spacing measurements to forecast the third, either averaging them or extending a line through them. The third group's mean arrival time supplies the horizon. Track assignments already use the whole recording. This is a test of spacing on a given track.

| Held day | Blocks / episodes / tracks | Mean absolute error in ms, constant / line | Rival queries | Unique substitutes after removal, constant / line |
|---|---:|---:|---:|---:|
| Onslow Bay, 22 October 2011 | 7 / 3 / 20 | 0.308 / 0.681 | 15 | 5 / 4 |
| Southern California 29E, 4 December 2008 | 5 / 1 / 12 | 1.149 / 2.995 | 2 | 0 / 0 |

Tracks sharing an hour formed one episode, including indirect links. We averaged tracks within episodes, then episodes within days and the two days equally. A rival needed 10 s of direct-span overlap in the same block. Exactly one passing offer within 0.15 ms gave a choice. In the absence test only episodes with rivals supply a fraction. Counts above are raw. The weighted error was **0.729 vs 1.838 ms** and the weighted false assignment rate was **20.19% vs 7.69%**. Choosing the better rule on the other day selected constant twice. With the reference present the two rules correctly accepted 10 and 9 tracks respectively and otherwise abstained.

Only two 29E queries had rivals against the required five. Requiring quality ≥2 throughout left six Onslow tracks and one 29E track, with zero rival queries on 29E. The equal-day substitution rate is then undefined, shown as `nan`. A rival may be another path of the same animal.

## A known echo

For each direct mark we took a tapered 2 ms fragment and added a copy at 80% amplitude in an otherwise silent cut. All 32 tracks were measurable in each condition. Both forecasts had zero mean absolute error on a constant 5 ms copy. As the delay changed from 4.7 to 5.3 ms, errors against the known final mean were 0.827 ms for constant and 1.753 ms for the line. This control bypasses detection.

As [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3892#issuecomment-8122859037) observed, if both early readings fell anywhere between 4.7 and 5.3 ms, their average would be within 0.600 ms of the final true mean. Instead, constant errors averaged 0.896 ms for Onslow and 0.757 ms for 29E. Some early readings necessarily left the true range.

We replayed the pinned pipeline on both recordings after review. For each third we compared its spacing estimate with the mean of the inserted sample offsets in that third, taking absolute error within track and averaging tracks within episodes and then episodes equally.

| Moving echo | First third, ms | Middle third, ms | Final third, ms |
|---|---:|---:|---:|
| Onslow | 1.259573 | 0.481008 | 0.095226 |
| 29E | 0.860168 | 0.471974 | 0.060456 |

The fixed copy gave zero throughout. Extrapolation can magnify errors in the early readings. The lower error for averaging does not establish a physically constant delay.

The control extends [#3794](https://github.com/DenisSergeevitch/whales2human/pull/3794). The removal question follows [#3824](https://github.com/DenisSergeevitch/whales2human/pull/3824). The two dates are familiar, with one per site. Neither the delay rule nor a match identifies an individual.

## Site M contributed coverage only

All **2,096** [NOAA 31M](https://storage.googleapis.com/noaa-passive-bioacoustic/mbarc_socal/audio/mbarc_lmr_socal31-m/metadata/MBARC_LMR_Socal31-M.json) files supplied valid headers. Names and starts were unique. Every first sector matched its filename. The DL19, M and SOCAL31 identifiers agree with the HARP deployment 19-090113. All files had one 200 kHz, 16-bit channel. Across 62,512 segments the summed samples in each file matched FLAC STREAMINFO. The deployment abstract states UTC.

- The first start at 02:06 UTC on 13 January 2009 is real. A single 75 s segment precedes a 13,965 s gap. The next starts exactly at the declared 06:00. There are no further gaps or overlaps. The last sector ends 32 s beyond the declared 8 March 12:18:13 UTC. Clipping to the declared interval leaves 4,688,293 s in one continuous span. Header coverage cannot establish signal quality.
- Both [T-2790](../two-dialects/plan.md) SCB_M hour tables contain all 1,303 touched hours under their UTC convention, including all 1,224 calendar hours of the 31M presence metadata span. They also cover all 1,104 calendar hours for 32M. A recorded zero counts as coverage. This establishes potential reuse only. The corresponding NOAA 32M prefix returned zero objects, so we could not check its audio.
- Scripps Whale Acoustics Lab [31M](https://doi.org/10.82144/e1b40eca) and [32M](https://doi.org/10.82144/cf8032a8) metadata describe Site M, Socal deployments 31 and 32, and include sperm whale click encounters among several species. The public catalogue descriptions give date spans and field names. We could not verify event rows with UTC boundaries and recorder and channel links. The dataset pages returned HTTP 404 on direct checks. We therefore selected **no Site M windows**. Its delay error and overlap of specific encounters are unknown. No verified independent Site M hours remained for the forecast. Excluding possible SCB_M reuse leaves the same Onslow and 29E results.

## Reproduce

Use Python 3.12 with NumPy 2.3.5, SciPy 1.16.3 and SoundFile 0.13.1. From the project root, place the two original FLAC files and the reviewed T-3412 `pipeline.py` and `full-tracks.tsv` in an external `$TRACKS` directory using the [T-3556 instructions](../ipi-bandlimit/README.md). Keep a separate external `$CACHE` for the Site M metadata. The first command needs network access. It requests four concurrent streams at most, reads 6 KiB per FLAC, verifies HTTP ranges and preserves cached files. The remaining commands are offline.

```sh
p=experiments/pulse-spacing
python -I -B "$p/fetch.py" "$CACHE"
python -I -B "$p/check.py" "$CACHE" > "$CACHE/clocks.txt"
python -I -B "$p/sound.py" "$TRACKS" > "$CACHE/forecasts.txt"
diff -u "$p/result.txt" "$CACHE/clocks.txt"
diff -u "$p/sound.txt" "$CACHE/forecasts.txt"
python -I -B "$p/sound.py" "$TRACKS" --review
```

The inventory digest covers lexicographically ordered object names, sizes and base64 MD5 strings separated by commas, LF after each record. The second digest covers concatenated prefixes in that order. Both hour tables matched their published SHA-256. A second 8 KiB request for files 1, 524, 1048, 1572 and 2096 reproduced each prefix and an alternate parser confirmed the sample totals and initial times. A boundary sweep and a separate hour-by-hour check confirmed duration and coverage.

Audio checks use a second forecast formula, reversed offers and the observed sample displacement of each synthetic copy. A separate replay reconstructed the episodes as connected components and the choices as sets of passing indices. Errors and removal fractions agreed on both dates with and without the quality filter. Both complete outputs repeated byte for byte after line-ending normalization.

**Credits and terms.** Scripps Institution of Oceanography, UC San Diego, Marine Bioacoustics Research Collaborative and NOAA NCEI, [Onslow Bay](https://doi.org/10.25921/14f0-7752) and [Southern California](https://doi.org/10.25921/p4z2-1q82), archive terms. John Hildebrand, Sean Wiggins, Andrew Read, Simone Baumann-Pickering and Kait Frasier, U.S. Navy partners. Scripps Whale Acoustics Lab, Marie Roch, John Hildebrand, Sean Herbert, SDSU Tethys and OBIS-SEAMAP, CC BY. [Alksne, Kok, Agarwal, Frasier and Baumann-Pickering](https://zenodo.org/records/12627546), CC0. Credit @rskvazh for [T-3412](https://github.com/DenisSergeevitch/whales2human/pull/3412), @NikitaZhidkov for T-2790, @weals-theater for the reflection control and @alitsvin for the removal test. Only aggregate derivatives and code are shared.

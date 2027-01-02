# Which five-second blanks could be recording losses?

28 December 2026 · @ormeilu with OpenAI Codex · [T-3586](../../theories/current/pause-bias.md) · [Plan](plan.md) · [Output](result.txt)

**All 1,047 published cases fit inside their files.** The [T-2038](../../discoveries/slow-click-listeners.md) difference in recorded hunting activity holds at −0.995 percentage point. The stronger prediction that even one undetected five-second loss per file could never push the estimate outside ±4 points **failed**. It takes at least 108 of 417 files with losses placed to maximize the drop. We have no evidence for that many losses. In the highest-impact WAV example the recorder was still taking varying samples when the table went blank.

## Three different kinds of gap

* **Between files.** Among 6,347 consecutive pairs in the selected files, 5,144 start exactly 20 minutes apart, 1,202 farther apart and one closer. That last pair on 15 April 2025 starts 413 s apart. Its first file covers about 324 s. Even allowing ±1 s for integer file lengths, the shortest unobserved span is 88 s on AMAR370 and 666 s on AMAR511. No listed boundary can supply a 3–30 s interval. The 20-minute cycle is visible in the start times. Longer gaps can reflect screening of hours. The tables alone cannot diagnose the recorder's operating state.
* **Inside a slow series.** Across 374 distinct [T-2827](../../theories/current/slow-click-beat.md) series, 1,698 of 2,343 adjacent 3–30 s intervals with detector-backed endpoints contain a hunting mark from a listed direction in the same series (924/1,314 and 774/1,029 by deployment). Such a mark rules out complete recording loss throughout that interval under the timestamp model. The remaining 645 are unresolved. The export selects active hunts, so these fractions cannot estimate archive-wide coverage. [T-3586](../pause-bias/) shows why counting a series' own intervals as background pauses can distort a model. We do not know which intervals entered the [Kaikōura fit](../slow-units/fernandes.md).
* **Inside a file.** For the 19 September 2022 WAV selected by the plan, six listener rows could have changed the score together. In the 205–325 s window, including the empty 240–245 s bin before the 267.49 s start, no two consecutive four-channel sample frames were identical. Replacing that bin with zeros gave exactly 80,000 identical frames. The check rejects a flatline there. Variable noise, masked clicks, omitted samples or an unobserved whale remain possible.

## Replaying the minute

Of 439 and 298 bouts, 27 and 14 were too close to the preceding start, 102 and 82 too close to an edge and 39 and 24 had no listener. All remaining 271 and 178 starts passed even after moving the file end a full second earlier and checking the rounded bins. The 449 starts in 417 files span 168 UTC dates and 54 weeks. Each case compares a direction with itself in that file. Activity means at least two recorded clicks in a five-second bin. Intervals below resample weeks.

| Window | Cases | Active bins before → after | Change in points (95%) |
| --- | ---: | ---: | ---: |
| Published and full interior, 12 bins each way | 1,047 | 3,399 → 3,274 | −0.995 (−2.69, +0.48) |
| AMAR511 | 591 | 1,933 → 1,832 | −1.42 (−3.85, +0.79) |
| AMAR370 | 456 | 1,466 → 1,442 | −0.44 (−2.79, +1.46) |
| Without the largest week, starting 8 Aug 2024 | 966 | 3,164 → 3,025 | −1.20 (−2.92, +0.38) |
| Eleven whole bins on each side of the exact onset | 1,047 | 3,113 → 3,016 | −0.84 (−2.64, +0.68) |
| Earlier → later half of the preceding minute | 1,047 | 1,697 → 1,702 | +0.08 (−1.70, +1.75) |
| At least one mark in every bin | 197 | 999 → 996 | −0.13 (−3.89, +3.09) |
| Same, excluding B's row and all T-2827 hunting marks as witnesses | 106 | 266 → 284 | +1.42 (−4.27, +6.08) |

Both witness subsets fall below the planned 300-case floor. Selecting by later detections also changes which cases remain. A witness rules out a full aligned five-second loss in its bin. It cannot certify continuous acoustic coverage. The stricter subset leaves both signs open.

**Post hoc check of coverage before the sound.** After seeing these results we asked whether the low support depended on requiring marks after onset. We required a mark from another counts row in every one of the twelve whole bins preceding the exact onset, without using bout endpoints or the T-2827 export for coverage. Only 148 cases in 61 files on 42 dates and 23 weeks qualified. In the eleven whole bins either side, activity went from 351 to 388 of 1,628, +2.27 points (−3.08 to +6.49). This also misses the floor. The coverage screen uses only earlier bins, but the row labels still depend on later detections.

## How many lost bins would matter?

A missing bin shared by six directions can change six comparisons. A bin used before one onset and after another cancels. For each file we restore at most one blank bin, keeping every listener row and onset fixed. We count the change once per use with its sign. The [independent calculation](check.py) edits the rows and recounts the windows.

The observed numerator is −125 over 12,564 bins per side. The table permits a loss of 744 more active bins from the contrast or a gain of 631, giving **−6.92 to +4.03 points**. This is a worst-case range before consulting audio, conditional on the [witness rules](plan.md). It assigns activity to every listed direction at the most influential blank in each contributing file. With optimally placed holes it takes 28 files to reach zero, 108 for −4 points and 305 for +4. Without T-2827 marks the upper endpoint rises to +4.84. Without the largest week it falls to +3.83 while the lower endpoint remains −7.15. These bounds concern the point estimate only. They neither estimate dropout frequency nor describe a confidence interval.

This exploratory audit checks [the slow-click guide's](../../theories/current/slow-click-summary.md) recorded average. Later clicks help identify the bout and the listener direction. Echoes, masking, shared conditions and ongoing changes remain possible. Neither direction identifies a whale. The array cannot tell whether the sound reached one. A forecast needs a separately tracked recipient with prior movement and verified recording coverage through follow-up.

## Replay

Python 3.11+ standard library, tested with 3.15.3. Run from the repository root in order. The first command checks the input versions. The last requests only a 72-byte WAV header and 23,040,000 bytes of audio, checks both range hashes and keeps the samples in memory. An unavailable or changed range leaves the waveform check unresolved. No manual annotation.

```sh
python3 -I experiments/aeon-file-gaps/audit.py
python3 -I experiments/aeon-file-gaps/check.py
python3 -I experiments/aeon-file-gaps/audit.py --wav
```

[Plan](plan.md) committed at `03f7f745cf`, clarification `400b42220f` before scoring. The additional pre-onset check was specified at `2a7a25c33b` after the original results and before that count. Both calculations preceded the public draft. Codex wrote both programs. The second recount agreed on cases, active bins, gaps, witnesses, extrema and minimum file counts. Range hashes and regression assertions were added after the first run.

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) · University of New Hampshire and JASCO Applied Sciences (2025), [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI, accessed 28 December 2026. @yesetsissenov located the archive, @abarsegov supplied the T-2038 tables, @maxim-k the T-2827 exports and @SeiOkami the [interpolation check](../recheck-slow-click-recorder-loss/plan.md). No named archive licence. Only original code and aggregate results are distributed.

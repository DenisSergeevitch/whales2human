# Incomplete edge windows blocked every original S07 stereo split

[#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306) · @alitsvin with Codex · [Plan](id-centre-strictedge-plan.md) · [Code](id-centre-strictedge.py) · [All aggregates](id-centre-strictedge.csv)

The [original stereo audit](id-bandnull-strictstereo.md) recovered zero of 215 nominal targets per channel. **Every group contained a peak whose 192-sample feature window ran outside the crop.** The rule consequently retained every group intact before Ward could evaluate a split. On each channel removing detections within 10 ms of either boundary recovered 73 complete target patterns. Changing only the padding during resampling recovered 71. These are exploratory checks prompted by the original failure.

| Channel | Processing | Edge peaks retained | Groups ≥8 | Incomplete | Ward splits | Exact before screen | Screened proposals | Exact after screen | Sole screened output exact |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Original | 425 | 215 | 215 | 0 | 0 | 0 | 0 | 0 |
| 1 | Remove edge peaks | 0 | 212 | 0 | 212 | 73 | 86 | 50 | 39 |
| 1 | Linear padding | 15 | 212 | 5 | 207 | 71 | 85 | 49 | 38 |
| 2 | Original | 425 | 215 | 215 | 0 | 0 | 0 | 0 | 0 |
| 2 | Remove edge peaks | 0 | 212 | 0 | 212 | 73 | 82 | 49 | 41 |
| 2 | Linear padding | 13 | 212 | 2 | 210 | 71 | 82 | 49 | 41 |

Each row covers the same 215 crops. Moving from default zero padding to SciPy's line extension before 120 to 96 kHz resampling leaves the detector and all detections from that run intact. The removal check separately keeps the default waveform and drops peaks after suppression. Both variants left the number of fully detected targets unchanged at 177 and 179 respectively by channel. The original had peaks within 10 ms of both edges in 210 crops on each channel.

**Reversing the interval order gave zero complete matches** in every arm. Restricting to the 213 targets with an interior displacement above 2 ms retained every nominal hit. Before screening, every recovered target was one of multiple outputs. On the first eligible crop per nominal overlap component (147 crops), removing edge peaks recovered 62 and 59 targets before screening, 42 and 39 afterwards. Linear padding gave the same totals there.

Both channels observe one March 2, 2015 deployment. The [#914 join](../theories/current/stereo-caller-label.md) is inferred. Reversal tests one alternative on crops with fixed margins. It cannot certify source attribution or establish how many unmatched outputs are real. These checks identify a failure of whole-group validation at crop edges. They do not establish which treatment transfers to continuous audio. Test the same emissions with surrounding original samples before choosing a boundary policy.

## Replay

Run `python3 -IB experiments/id-centre-strictedge.py ../inputs PATH_TO_id-bandnull-strictstereo.py PATH_TO_id-centre-strictagree.py` with Python 3.11, NumPy, SciPy, SoundFile and xlrd. Both scripts are checked by SHA-256. The program runs the stereo inventory without its output writer and checks the original manifests. Original coverage, proposal, nominal and reversed counts matched the [stereo CSV](id-bandnull-strictstereo.csv) in all 16 pooled comparison rows.

[WhAM S07](../SOURCES.md#s07-wham-clips), Paradise et al. and DSWP, and [S19A](../SOURCES.md#s19a-retagged-deployment), the reannotated tag data. The strict detector follows @yesetsissenov's [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477) comparison. The timing screen uses @storozhukkk's [#579](https://github.com/DenisSergeevitch/whales2human/pull/579) constraints. No audio or individual assignments are included.
